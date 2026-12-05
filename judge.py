"""LLM second opinion on the code grader: does the customer get what they need WITHOUT scrolling?

The judge sees only what is visible on the first screen of the widget (text and button labels),
extracted by the same renderer the code grader uses.

  python3 judge.py --judge glm            # judges every top-mode reply in results/replies.jsonl
  python3 judge.py --judge qwen --tasks airline_multipart retail_multipart
Writes results/judge.jsonl and results/judge_summary.md (judge pass rates + agreement with the code grader).
"""
import argparse, collections, concurrent.futures as cf, csv, json, os, re

from grade import Grader, page_html, AREA, PAD
from run import MODELS

HERE = os.path.dirname(os.path.abspath(__file__))
JUDGES = dict(MODELS, qwen=("Qwen/Qwen3.8-Max", "https://frontier-ai-evals-team96--ep-qwen3-8-max-server.us-west.modal.direct/v1"))

VISIBLE_JS = """([top,bottom])=>{const out=[];const cur=document.getElementById('cur');
 const w=document.createTreeWalker(cur,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const rg=document.createRange();rg.selectNodeContents(n);
   for(const r of rg.getClientRects()){if(r.top>=top&&r.bottom<=bottom){const a=n.parentElement.closest('a');
     out.push(a?`[Button: ${n.textContent.trim()}]`:n.textContent);break}}}
 return out.join(' ').replace(/\\s+/g,' ').trim()}"""

PROMPT = """You are checking a customer-support chat widget. The customer sees ONLY the text below on their first screen; anything else requires scrolling, and most customers don't scroll.

Customer's message:
{user}

Visible on the first screen (buttons shown as [Button: label]):
{visible}

The customer's needs:
{needs}

For each need, decide whether, WITHOUT scrolling, the customer knows the answer AND can act on it (a visible button counts; a clear instruction counts when no button is needed). Partial or cut-off sentences do not count.
Reply with JSON only: {{"needs": [{{"need": "...", "met": true/false}}], "all_met": true/false}}"""


def needs_for(task):
    if task.get("needs"):
        return task["needs"]
    return [k["name"].replace("_", " ") for k in task["keys"] if k.get("must_see", True)]


def visible_text(pg, task, reply):
    pg.set_content(page_html(task, reply))
    u = pg.eval_on_selector("#curuser", "e=>e.getBoundingClientRect().top")
    return pg.evaluate(VISIBLE_JS, [u - PAD, u - PAD + AREA])


def ask(client, model, prompt):
    for i in range(3):
        try:
            r = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}],
                                               temperature=0, max_tokens=600, extra_body={"reasoning_effort": "none"})
            txt = r.choices[0].message.content or ""
            return json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
        except Exception as e:
            err = e
    return {"error": str(err)[:200]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", default="qwen", choices=list(JUDGES))
    ap.add_argument("--tasks", nargs="+")
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()
    from openai import OpenAI
    key = os.environ.get("MODAL_PROXY_TOKEN_ID", "proxy") + "." + os.environ.get("MODAL_PROXY_TOKEN_SECRET", "injected")
    client = OpenAI(base_url=JUDGES[args.judge][1], api_key=key, timeout=300)
    tasks = {json.load(open(f))["id"]: json.load(open(f)) for f in [os.path.join(HERE, "tasks", x) for x in os.listdir(os.path.join(HERE, "tasks"))]}
    recs = [json.loads(l) for l in open(os.path.join(HERE, "results", "replies.jsonl"))]
    recs = [r for r in recs if r["task"] in tasks and (not args.tasks or r["task"] in args.tasks)][: args.limit]
    code = {(r["model"], r["condition"], r["task"], r["sample"]): int(r["PASS"])
            for r in csv.DictReader(open(os.path.join(HERE, "results", "results.csv"))) if r["mode"] == "top"}
    with Grader() as g:
        jobs = [(r, PROMPT.format(user=tasks[r["task"]]["user"], visible=visible_text(g.pg, tasks[r["task"]], r["reply"]) or "(nothing)",
                                  needs="\n".join(f"- {n}" for n in needs_for(tasks[r["task"]])))) for r in recs]
    out = []
    with cf.ThreadPoolExecutor(8) as ex:
        for r, res in zip([j[0] for j in jobs], ex.map(lambda j: ask(client, JUDGES[args.judge][0], j[1]), jobs)):
            row = {k: r[k] for k in ("model", "condition", "task", "sample")}
            row.update(judge=args.judge, judge_pass=int(bool(res.get("all_met"))) if "error" not in res else None, judge_raw=res,
                       code_pass=code.get((r["model"], r["condition"], r["task"], str(r["sample"]))))
            out.append(row)
    with open(os.path.join(HERE, "results", f"judge_{args.judge}.jsonl"), "w") as f:
        for row in out:
            f.write(json.dumps(row) + "\n")
    ok = [r for r in out if r["judge_pass"] is not None and r["code_pass"] is not None]
    agree = sum(r["judge_pass"] == r["code_pass"] for r in ok)
    both = collections.Counter((r["code_pass"], r["judge_pass"]) for r in ok)
    g = collections.defaultdict(lambda: [0, 0, 0])
    for r in ok:
        k = (r["model"], r["condition"])
        g[k][0] += r["judge_pass"]; g[k][1] += r["code_pass"]; g[k][2] += 1
    lines = [f"# LLM judge ({args.judge}) vs code grader, top mode", "",
             f"Judged: {len(ok)} replies ({len(out) - len(ok)} judge errors). Agreement: {agree}/{len(ok)} = {100 * agree / max(1, len(ok)):.0f}%", "",
             f"- code pass, judge pass: {both[(1, 1)]}", f"- code fail, judge fail: {both[(0, 0)]}",
             f"- code fail, judge pass (code stricter): {both[(0, 1)]}", f"- code pass, judge fail (judge stricter): {both[(1, 0)]}", "",
             "| model | condition | judge pass | code pass | n |", "|---|---|---|---|---|"]
    lines += [f"| {m} | {c} | {100 * v[0] / v[2]:.0f}% | {100 * v[1] / v[2]:.0f}% | {v[2]} |" for (m, c), v in sorted(g.items())]
    text = "\n".join(lines) + "\n"
    open(os.path.join(HERE, "results", f"judge_{args.judge}_summary.md"), "w").write(text)
    print(text)

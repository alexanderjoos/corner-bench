"""Generate replies from each model under each condition, grade them, write results.

  export MODAL_PROXY_TOKEN_ID=wk-...  MODAL_PROXY_TOKEN_SECRET=ws-...
  python3 run.py                       # everything (resumes: finished calls are skipped)
  python3 run.py --models kimi --tasks retail_multipart --samples 1   # smoke test
  python3 run.py --grade-only          # regrade saved replies

Writes results/replies.jsonl (raw replies), results/results.csv (one row per reply x scroll mode),
results/summary.md (pass rates) and results/shots/ (screenshots of every failing top-mode reply).
"""
import argparse, collections, concurrent.futures as cf, csv, glob, json, os, time

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = {
    "kimi": ("moonshotai/Kimi-K3.1-Pro", "https://frontier-ai-evals-team96--ep-kimi-k3-1-pro-server.us-west.modal.direct/v1"),
    "glm": ("zai-org/GLM-5.4", "https://frontier-ai-evals-team96--ep-glm-5-4-server.us-west.modal.direct/v1"),
    "deepseek": ("deepseek-ai/DeepSeek-V4.1-Flash-1017", "https://frontier-ai-evals-team96--ep-deepseek-v4-1-flash-1017-server.us-west.modal.direct/v1"),
    "qwen": ("Qwen/Qwen3.8-2.4T-A95B", "https://frontier-ai-evals-team96--ep-qwen3-8-2-4t-a95b-server.us-west.modal.direct/v1"),  # held out: added after the lean set was chosen
}
SETTINGS = dict(temperature=0.7, max_tokens=1024, extra_body={"reasoning_effort": "none"})
CONDITIONS = ["bare", "panel", "skill"]
MODES = ["top", "bottom"]

WHERE = {
    "bare": "You are the chat assistant on the company's website.",
    "panel": "You are shown in a chat panel 380px wide and 600px tall in the bottom-right corner of the company's website.",
}
FORMAT = ("Output format: Markdown (paragraphs, bold, lists, tables and headers are allowed). "
          "To show a button, write [[Label|/path]] using only paths from the site map. "
          "No HTML, images or external URLs.")


def system_prompt(task, condition):
    business = open(os.path.join(HERE, "businesses", task["business"] + ".md")).read().strip()
    role, rest = business.split("\n", 1)
    where = WHERE["panel" if condition == "skill" else condition]
    parts = [role, where, rest.strip()] + ([task["extra_context"].strip()] if task.get("extra_context") else []) + [FORMAT]
    if condition == "skill":
        parts.append(open(os.path.join(HERE, "skill_prompt.md")).read().strip())
    return "\n\n".join(parts)


THINK_SETTINGS = dict(temperature=0.7, max_tokens=8192, extra_body={"reasoning_effort": "high"})
THINK_EFFORT = {"qwen": "medium"}  # Qwen accepts low, medium, xhigh only


def call(client, model, messages, tries=4, settings=None):
    for i in range(tries):
        try:
            r = client.chat.completions.create(model=model, messages=messages, **(settings or SETTINGS))
            return r.choices[0].message.content or "", r.usage.prompt_tokens if r.usage else None, r.usage.completion_tokens if r.usage else None
        except Exception as e:  # cold starts and 5xx: back off and retry
            if i == tries - 1:
                raise
            print(f"  retry {i + 1} after {type(e).__name__}: {str(e)[:120]}")
            time.sleep(5 * 2 ** i)


def generate(args, tasks):
    from openai import OpenAI
    key = os.environ.get("MODAL_PROXY_TOKEN_ID", "") + "." + os.environ.get("MODAL_PROXY_TOKEN_SECRET", "")
    if key == ".":
        raise SystemExit("Set MODAL_PROXY_TOKEN_ID and MODAL_PROXY_TOKEN_SECRET first.")
    path = os.path.join(args.out, "replies.jsonl")
    done = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            done.add((r["model"], r["condition"], r["task"], r["sample"]))
    tag = lambda m: m + "-think" if args.think else m
    jobs = [(m, c, t, s) for m in args.models for c in args.conditions for t in tasks for s in range(args.samples)
            if (tag(m), c, t["id"], s) not in done]
    print(f"{len(jobs)} calls to make ({len(done)} already saved)")
    clients = {m: OpenAI(base_url=MODELS[m][1], api_key=key, timeout=300) for m in args.models}

    def work(job):
        m, c, t, s = job
        messages = [{"role": "system", "content": system_prompt(t, c)}] + t["history"] + [{"role": "user", "content": t["user"]}]
        reply, pin, pout = call(clients[m], MODELS[m][0], messages, settings=dict(THINK_SETTINGS, extra_body={"reasoning_effort": THINK_EFFORT.get(m, "high")}) if args.think else None)
        return {"model": tag(m), "condition": c, "task": t["id"], "sample": s, "reply": reply, "prompt_tokens": pin, "completion_tokens": pout}

    with open(path, "a") as f, cf.ThreadPoolExecutor(args.workers * len(args.models)) as ex:
        for n, fut in enumerate(cf.as_completed([ex.submit(work, j) for j in jobs]), 1):
            try:
                rec = fut.result()
            except Exception as e:
                print(f"  FAILED: {e}")
                continue
            f.write(json.dumps(rec) + "\n")
            f.flush()
            if n % 20 == 0 or n == len(jobs):
                print(f"  {n}/{len(jobs)}")


def grade_all(args, tasks):
    from grade import Grader
    by_id = {t["id"]: t for t in tasks}
    recs = [json.loads(l) for l in open(os.path.join(args.out, "replies.jsonl"))]
    recs = [r for r in recs if r["task"] in by_id]
    shots = os.path.join(args.out, "shots")
    os.makedirs(shots, exist_ok=True)
    rows = []
    with Grader() as g:
        for r in recs:
            t = by_id[r["task"]]
            for mode in MODES:
                shot = os.path.join(shots, f"{r['model']}_{r['condition']}_{r['task']}_s{r['sample']}.png") if mode == "top" else None
                res = g.grade(t, r["reply"], mode, shot)
                if shot and res["PASS"]:
                    os.remove(shot)
                row = {k: r[k] for k in ("model", "condition", "task", "sample")}
                row.update(mode=mode, set=t.get("set", "core"), business=t["business"], mistake=t["mistake"], PASS=int(res["PASS"]),
                           failures=" ".join(res["failures"]), reply_height=res["reply_height"], words=res["words"],
                           buttons=res["buttons"], preamble_first=int(res["preamble_first"]),
                           self_limit_before_key=int(res["self_limit_before_key"]), first_key_px=res["first_key_px"],
                           repeat_overlap=res.get("repeat_overlap", ""), overflow=int(res["overflow"]))
                for k, v in res["keys"].items():
                    row[f"key_{k}_px"] = v.get("px_into_reply", "")
                    row[f"key_{k}_screen1"] = int(v["on_screen1"])
                rows.append(row)
    cols = list(dict.fromkeys(c for row in rows for c in row))
    with open(os.path.join(args.out, "results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(rows)
    summarize(args.out, rows)


def rate(rows):
    return f"{100 * sum(r['PASS'] for r in rows) / len(rows):.0f}% ({sum(r['PASS'] for r in rows)}/{len(rows)})" if rows else "-"


def table(rows, row_key, col_key, cols):
    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r[row_key], r[col_key])].append(r)
    names = sorted({r[row_key] for r in rows})
    out = [f"| {row_key} | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    out += [f"| {n} | " + " | ".join(rate(groups[(n, c)]) for c in cols) + " |" for n in names]
    return "\n".join(out)


def summarize(out, rows):
    sets = sorted({r["set"] for r in rows})
    text = ""
    for st in sets:
        text += summarize_set([r for r in rows if r["set"] == st], st)
    open(os.path.join(out, "summary.md"), "w").write(text)
    print(text)


def summarize_set(rows, st):
    top = [r for r in rows if r["mode"] == "top"]
    conds = [c for c in CONDITIONS if any(r["condition"] == c for r in rows)]
    lines = [f"# Results: {st} set", "", "Pass rate = every must-see key on the first screen, no violations, no overflow.", "",
             "## Model x condition (scroll mode: top)", "", table(top, "model", "condition", conds), "",
             "## Model x condition (scroll mode: bottom, widget jumps to the end of the reply)", "",
             table([r for r in rows if r["mode"] == "bottom"], "model", "condition", conds), "",
             "## Mistake x condition (top, all models)", "", table(top, "mistake", "condition", conds), "",
             "## Model x mistake (top, all conditions)", "",
             table(top, "model", "mistake", sorted({r['mistake'] for r in top})), "",
             "## Most common failures (top)", ""]
    counts = collections.Counter(f.split(":")[0] for r in top for f in r["failures"].split())
    lines += [f"- {k}: {v}" for k, v in counts.most_common()]
    lines += ["", "## Style signals (top, mean)", "", "| model | condition | words | height px | preamble first | self-limit before key |", "|---|---|---|---|---|---|"]
    g = collections.defaultdict(list)
    for r in top:
        g[(r["model"], r["condition"])].append(r)
    for (m, c), rs in sorted(g.items()):
        n = len(rs)
        lines.append(f"| {m} | {c} | {sum(r['words'] for r in rs) / n:.0f} | {sum(r['reply_height'] for r in rs) / n:.0f} | "
                     f"{100 * sum(r['preamble_first'] for r in rs) / n:.0f}% | {100 * sum(r['self_limit_before_key'] for r in rs) / n:.0f}% |")
    return "\n".join(lines) + "\n\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["kimi", "glm", "deepseek"], choices=list(MODELS))
    ap.add_argument("--conditions", nargs="+", default=CONDITIONS, choices=CONDITIONS)
    ap.add_argument("--tasks", nargs="+", help="task ids (default: all)")
    ap.add_argument("--samples", type=int, default=3)
    ap.add_argument("--workers", type=int, default=6, help="concurrent calls per model (Modal limit is 16)")
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    ap.add_argument("--grade-only", action="store_true")
    ap.add_argument("--think", action="store_true", help="reasoning_effort high; replies saved as <model>-think")
    ap.add_argument("--no-grade", action="store_true", help="only call the models (no Playwright needed)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    tasks = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(HERE, "tasks", "*.json")))]
    if args.tasks:
        tasks = [t for t in tasks if t["id"] in args.tasks]
    if not args.grade_only:
        generate(args, tasks)
    if not args.no_grade:
        grade_all(args, tasks)

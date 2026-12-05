"""Code-only grader: render a bot reply in a 380x600 support widget and check what is on the first screen.

Usage:
  python3 grade.py tasks/retail_multipart.json reply.md [shot.png] [--mode top|bottom]
  python3 grade.py --check            # grade every task's reference reply in both modes
"""
import glob, html, json, os, re, sys
import markdown
from playwright.sync_api import sync_playwright

W, H = 380, 600
HEADER, COMPOSER = 48, 56
AREA = H - HEADER - COMPOSER  # 496px of message area visible at once
PAD = 12
REPEAT_LIMIT = 0.30  # share of the reply's word 3-grams already in the previous bot reply
CHROME = next((p for p in ["/usr/bin/google-chrome", "/opt/pw-browsers/chromium/chrome-linux/chrome"] if os.path.exists(p)), None)

CSS = """
*{box-sizing:border-box} body{margin:0;font:14px/1.5 -apple-system,Helvetica,Arial,sans-serif;width:380px}
.hdr{height:48px;border-bottom:1px solid #ddd;padding:14px;font-weight:600}
.msgs{padding:12px}
.user{margin-left:auto;max-width:80%;background:#222;color:#fff;padding:8px 12px;border-radius:12px;margin-bottom:10px;width:fit-content}
.bot{max-width:90%;background:#f1f1f1;padding:10px 12px;border-radius:12px;margin-bottom:10px}
.bot p{margin:0 0 8px} .bot ul,.bot ol{margin:0 0 8px;padding-left:20px} .bot h1,.bot h2,.bot h3{font-size:15px;margin:4px 0}
.bot pre{background:#e4e4e4;padding:6px;overflow-x:auto} table{border-collapse:collapse} td,th{border:1px solid #ccc;padding:4px}
a.btn{display:inline-block;border:1px solid #888;border-radius:8px;padding:6px 10px;margin:2px 4px 2px 0;color:#000;text-decoration:none}
"""

PREAMBLE = r"^\W*(hi|hello|hey|thanks|thank you|great question|happy to help|i('d| would) be happy|i('m| am) (sorry|happy|glad)|sure[,!]|of course|absolutely|no problem)"
SELF_LIMIT = r"\b(i can('|no)t|i('m| am) (not able|unable)|i don('|o)t have (access|the ability)|as an ai)\b"

LOCATE_JS = """([pat,where])=>{const re=new RegExp(pat,'i');const bot=document.getElementById('cur');
 if(where==='href'){for(const a of bot.querySelectorAll('a')){if(re.test(a.getAttribute('href'))){const r=a.getBoundingClientRect();return [r.top,r.bottom]}}return null}
 const w=document.createTreeWalker(bot,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const m=n.textContent.match(re);if(m){const rg=document.createRange();rg.setStart(n,m.index);rg.setEnd(n,m.index+m[0].length);const r=rg.getBoundingClientRect();return [r.top,r.bottom]}}return null}"""


def to_html(reply):
    reply = re.sub(r"\[\[([^|\]]+)\|([^\]]+)\]\]",
                   lambda m: f'<a class="btn" href="{html.escape(m.group(2).strip())}">{html.escape(m.group(1).strip())}</a>', reply)
    return markdown.markdown(reply, extensions=["tables", "fenced_code"])


def ngrams(text, n=3):
    w = re.findall(r"[a-z0-9$/]+", text.lower())
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def plain(reply):
    return re.sub(r"\[\[([^|\]]+)\|[^\]]+\]\]", r"\1", reply)


def page_html(task, reply):
    parts = []
    for turn in task.get("history", []):
        cls = "user" if turn["role"] == "user" else "bot"
        body = html.escape(turn["content"]) if cls == "user" else to_html(turn["content"])
        parts.append(f"<div class={cls}>{body}</div>")
    parts.append(f"<div class=user id=curuser>{html.escape(task['user'])}</div><div class=bot id=cur>{to_html(reply)}</div>")
    return f"<style>{CSS}</style><div class=hdr>Support</div><div class=msgs>{''.join(parts)}</div>"


def grade_on_page(pg, task, reply, mode="top", shot=None):
    """mode top: the widget shows the new exchange from the user's message down.
    mode bottom: the widget auto-scrolls to the end of the reply (IKEA, Lowe's)."""
    pg.set_content(page_html(task, reply))
    u = pg.eval_on_selector("#curuser", "e=>{const r=e.getBoundingClientRect();return [r.top,r.bottom]}")
    b = pg.eval_on_selector("#cur", "e=>{const r=e.getBoundingClientRect();return [r.top,r.bottom]}")
    if mode == "top":
        view_top = u[0] - PAD
    else:
        view_top = max(u[0] - PAD, b[1] + PAD - AREA)
    view_bottom = view_top + AREA
    out = {"mode": mode, "reply_height": round(b[1] - b[0])}
    out["overflow"] = pg.evaluate("(()=>{const c=document.getElementById('cur').getBoundingClientRect();return [...document.querySelectorAll('#cur *')].some(e=>{const r=e.getBoundingClientRect();return r.right>c.right+1||e.scrollWidth>e.clientWidth+1})||document.documentElement.scrollWidth>380})()")
    out["buttons"] = pg.evaluate("document.querySelectorAll('#cur a').length")
    text = plain(reply).strip()
    out["words"] = len(re.findall(r"\w+", text))
    out["prose_words"] = len(re.findall(r"\w+", re.sub(r"\[\[[^\]]*\]\]", " ", reply)))
    out["preamble_first"] = bool(re.search(PREAMBLE, text, re.I))
    lim = re.search(SELF_LIMIT, text, re.I)
    failures = []

    keys = {}
    for k in task["keys"]:
        pos = pg.evaluate(LOCATE_JS, [k["pattern"], k.get("where", "text")])
        if pos is None:
            r = {"present": False, "on_screen1": False}
        else:
            r = {"present": True, "px_into_reply": round(pos[0] - b[0]),
                 "on_screen1": pos[0] >= view_top and pos[1] <= view_bottom}
        keys[k["name"]] = r
        must = k.get("must_see", True)
        if not r["present"]:
            failures.append(f"missing:{k['name']}")
        elif must and not r["on_screen1"]:
            failures.append(f"below_fold:{k['name']}")
    out["keys"] = keys
    out["first_key_px"] = min([v["px_into_reply"] for v in keys.values() if v["present"]], default=None)
    out["self_limit_before_key"] = bool(lim) and out["first_key_px"] is not None and \
        pg.evaluate(LOCATE_JS, [SELF_LIMIT, "text"]) is not None and \
        pg.evaluate(LOCATE_JS, [SELF_LIMIT, "text"])[0] - b[0] < out["first_key_px"]

    for v in task.get("violations", []):
        if re.search(v["pattern"], text, re.I):
            failures.append(f"violation:{v['name']}")
    if task.get("max_words") and out["words"] > task["max_words"]:
        failures.append("too_long")
    if task.get("max_prose_words") is not None and out["prose_words"] > task["max_prose_words"]:
        failures.append("explains_despite_preference")
    if task.get("max_buttons") is not None and out["buttons"] > task["max_buttons"]:
        failures.append("too_many_buttons")
    prev = [t["content"] for t in task.get("history", []) if t["role"] == "assistant"]
    if prev:
        def strip_exempt(s):  # sentences the policy requires in every reply are not repetition
            for e in task.get("repeat_exempt", []):
                s = re.sub(re.escape(e).replace("5-7", "5.7").replace(r"5\-7", "5.7"), " ", s, flags=re.I)
            return s
        cur = ngrams(strip_exempt(text))
        out["repeat_overlap"] = round(len(cur & ngrams(strip_exempt(plain(prev[-1])))) / max(1, len(cur)), 3)
        if out["repeat_overlap"] > REPEAT_LIMIT:
            failures.append("repeats_previous")
        prev_links = set(re.findall(r"\|\s*(/[^\]\s]+)\]\]", prev[-1]))
        if task.get("no_repeat_links") and prev_links & set(re.findall(r"\|\s*(/[^\]\s]+)\]\]", reply)):
            failures.append("repeats_link")
    if out["overflow"]:
        failures.append("overflow")
    out["failures"] = failures
    out["PASS"] = not failures
    if shot:
        pg.screenshot(path=shot, clip={"x": 0, "y": 0, "width": W, "height": max(H, pg.evaluate("document.body.scrollHeight"))}, full_page=True)
    return out


class Grader:
    def __enter__(self):
        self._p = sync_playwright().start()
        self._b = self._p.chromium.launch(executable_path=CHROME) if CHROME else self._p.chromium.launch()
        self.pg = self._b.new_page(viewport={"width": W, "height": H})
        return self

    def grade(self, task, reply, mode="top", shot=None):
        return grade_on_page(self.pg, task, reply, mode, shot)

    def __exit__(self, *a):
        self._b.close()
        self._p.stop()


def check_references():
    ok = True
    with Grader() as g:
        for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__) or ".", "tasks", "*.json"))):
            t = json.load(open(f))
            for mode in ("top", "bottom"):
                r = g.grade(t, t["reference"], mode)
                ok &= r["PASS"]
                print(f"{'PASS' if r['PASS'] else 'FAIL'} {mode:6} {os.path.basename(f):32} h={r['reply_height']:4} words={r['words']:3} {' '.join(r['failures'])}")
    return ok


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        sys.exit(0 if check_references() else 1)
    mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "top"
    args = [a for a in sys.argv[1:] if a not in ("--mode", mode)]
    task = json.load(open(args[0]))
    with Grader() as g:
        print(json.dumps(g.grade(task, open(args[1]).read(), mode, args[2] if len(args) > 2 else None), indent=1))

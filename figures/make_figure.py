"""Side-by-side first screens (what the customer sees without scrolling). python3 figures/make_figure.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from grade import Grader, page_html, CSS, W, H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recs = [json.loads(l) for l in open(os.path.join(ROOT, "results", "replies.jsonl"))]
COMPOSER = "<div style='position:fixed;left:0;right:0;bottom:0;height:56px;border-top:1px solid #ddd;background:#fff;padding:16px;color:#999'>Type a message...</div>"

def first_screen(g, task, reply, path):
    g.pg.set_content(page_html(task, reply).replace("<div class=hdr>", "<div class=hdr style='position:sticky;top:0;background:#fff'>") + COMPOSER)
    g.pg.screenshot(path=path)

pairs = [("kimi", "telecom_multipart"), ("deepseek", "airline_multipart"), ("glm", "retail_multipart")]
with Grader() as g:
    for model, tid in pairs:
        task = json.load(open(os.path.join(ROOT, "tasks", tid + ".json")))
        for cond in ("bare", "skill"):
            r = next(x for x in recs if x["model"] == model and x["task"] == tid and x["condition"] == cond and x["sample"] == 0)
            first_screen(g, task, r["reply"], os.path.join(ROOT, "figures", f"{model}_{tid}_{cond}.png"))
    imgs = sorted(f for f in os.listdir(os.path.join(ROOT, "figures")) if f.endswith(".png") and "_vs_" not in f)
    for model, tid in pairs:
        html = "<body style='margin:0;display:flex;gap:24px;padding:16px;background:#fafafa;font:14px Helvetica'>" + "".join(
            f"<div><div style='margin-bottom:6px;font-weight:600'>{model} / {cond}</div><img src='file://{ROOT}/figures/{model}_{tid}_{cond}.png' style='border:1px solid #bbb;width:380px'></div>"
            for cond in ("bare", "skill")) + "</body>"
        p = os.path.join(ROOT, "figures", f"{model}_{tid}_bare_vs_skill.html")
        open(p, "w").write(html)
        g.pg.set_viewport_size({"width": 840, "height": 680})
        g.pg.goto("file://" + p)
        g.pg.screenshot(path=p.replace(".html", ".png"))
        os.remove(p)
        g.pg.set_viewport_size({"width": W, "height": H})
print("ok")

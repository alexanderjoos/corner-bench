"""Render the 1280x720 slides and stitch them into video/corner_bench_slides.mp4.  python3 video/make_video.py"""
import os, subprocess
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "video")
import base64
img = lambda p: ("data:image/png;base64," if p.endswith(".png") else "data:image/jpeg;base64,") + base64.b64encode(open(os.path.join(ROOT, p), "rb").read()).decode()
CSS = """*{box-sizing:border-box}body{margin:0;width:1280px;height:720px;font-family:Helvetica,Arial,sans-serif;background:#111;color:#f4f4f4;
display:flex;flex-direction:column;justify-content:center;padding:56px 80px}h1{font-size:60px;margin:0 0 18px;line-height:1.1}
h2{font-size:40px;margin:0 0 22px;line-height:1.15}p{font-size:27px;line-height:1.4;margin:0 0 14px;color:#ddd}
.k{color:#ffcf4a}.row{display:flex;gap:36px;align-items:center}.row img{max-height:470px;border-radius:8px;border:1px solid #444}
.q{font-size:26px;border-left:4px solid #ffcf4a;padding-left:18px;margin:10px 0 18px;color:#eee}.s{font-size:20px;color:#999}
table{border-collapse:collapse;font-size:27px;margin:4px 0 18px}td,th{padding:8px 22px;border-bottom:1px solid #333;text-align:center}th{color:#aaa;font-weight:500}
td:first-child,th:first-child{text-align:left}.bad{color:#ff6b6b}.good{color:#7ee08a}"""

SLIDES = [
 (5, """<h1>Corner Bench</h1><p>Does a support chatbot put the answer where the customer can actually <span class=k>see</span> it?</p>
 <p class=s>A code-graded eval of 4 models in a real-size chat widget · Team 93 · Cornell Frontier AI Evals Hackathon</p>"""),
 (9, f"""<h2>The answer exists. The customer never sees it.</h2><div style="display:flex;gap:20px">
 <img style="width:550px;height:auto" src="{img('shots/ikea_4_multipart_reply_autoscrolled_to_end.jpg')}"><img style="width:550px;height:auto" src="{img('shots/lowes_mylow_2_multipart_670px_headed.jpg')}"></div>
 <div><p>Live bots we tested: IKEA and Lowe's jump to the <span class=k>end</span> of a long reply.</p><p>Multi-part questions: answers below the fold in 3 of 4 bots.</p></div>"""),
 (9, """<h2>Why it matters</h2><div class=q>"A longer answer was not a better answer." Users missed a suggestion because it was in the second paragraph.<br><span class=s>Nielsen Norman Group, Less Chat, More Answer (2026)</span></div>
 <div class=q>"There is no reason why Mr. Moffatt should know that one section of Air Canada's webpage is accurate, and another is not."<br><span class=s>Moffatt v. Air Canada (2024): the airline was liable for what its chatbot showed</span></div>"""),
 (9, """<h2>How it works</h2><p>1. Same support prompt (retail, airline, telecom), 3 conditions: <span class=k>bare</span>, <span class=k>panel size stated</span>, <span class=k>layout rules</span>.</p>
 <p>2. Render each reply in a 380×600 widget with a real browser.</p><p>3. Code finds every must-see item (the answer, the button, the safety warning) and checks it is on the <span class=k>first screen</span>.</p>
 <p class=s>No LLM judge in the score. Every task has a human reference reply that fits on one screen.</p>"""),
 (8, """<h2>The tasks: real support asks, several needs at once</h2>
 <p>"My data stopped working, I'm going to Mexico, and why is my bill $5 higher?"</p>
 <p>Return two items and exchange a third (one hasn't shipped, so it must be <span class=k>cancelled</span>).</p>
 <p>Unlock my phone and switch carriers, keeping my number.</p>
 <p>"My blender sparked, can I return it?" The answer must start with <span class=k>stop using it</span>.</p>
 <p class=s>27 tasks in retail, airline and telecom. 8 hard ones form the headline set.</p>"""),
 (10, f"""<div class=row><img src="{img('figures/kimi_telecom_multipart_bare_vs_skill.png')}" style="max-height:600px"><div>
 <h2>Same model, same question</h2><p>Left, as deployed: only 1 of 3 answers visible. The roaming and late-fee answers are below the fold.</p><p>Right, with layout rules: all 3 answers and buttons on screen.</p></div></div>"""),
 (11, """<h2>Results: 8 hard tasks, first screen</h2><table><tr><th>Model</th><th>as deployed</th><th>panel size stated</th><th>layout rules</th></tr>
 <tr><td>Kimi K3.1 Pro</td><td class=bad>25%</td><td class=bad>29%</td><td class=good>88%</td></tr>
 <tr><td>GLM 5.4</td><td class=bad>25%</td><td class=bad>21%</td><td class=good>79%</td></tr>
 <tr><td>DeepSeek V4.1 Flash</td><td class=bad>17%</td><td class=bad>17%</td><td class=good>83%</td></tr>
 <tr><td>Qwen3.8 2.4T (held out)</td><td class=bad>12%</td><td class=bad>12%</td><td>46%</td></tr></table>
 <p>Telling the model the panel size does nothing. Only explicit layout rules work.</p>"""),
 (9, """<h2>Will a better model fix it? <span class=bad>No.</span></h2><p>The <span class=k>largest</span> model (Qwen3.8, 2.4T) is the <span class=k>worst</span>: replies average almost two screens.</p>
 <p>Turning <span class=k>thinking</span> on: average 20% → 25%. It plans the content, not where it lands.</p>
 <p>When the widget jumps to the end, DeepSeek stays at 17%: its buttons sit mid-reply.</p>"""),
 (8, """<h2>Can you trust the grader?</h2><p>27 human reference replies pass in both scroll modes (54/54).</p><p>An <span class=k>independent LLM judge</span> reading only the visible screen agrees with the code on <span class=k>90%</span> of replies.</p>
 <p>Held-out model scored lower than all others: the hard set isn't tuned to the models we built it on.</p>"""),
 (8, """<h1>The chat window isn't treated as an interface.</h1>
 <p>Models write for a full page, then get squeezed into a corner. As agents gain tools (refunds, bookings, account changes), more of what they show is an <span class=k>action</span> the customer has to see.</p>
 <p class=s>github.com/alexanderjoos/frontier-ai-evals-hackathon · python3 run.py reruns everything</p>"""),
]

with sync_playwright() as p:
    exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    lines = []
    for i, (secs, body) in enumerate(SLIDES):
        f = os.path.join(OUT, f"slide{i:02d}.png")
        pg.set_content(f"<style>{CSS}</style>{body}")
        pg.wait_for_timeout(300)
        pg.screenshot(path=f)
        lines += [f"file '{f}'", f"duration {secs}"]
    lines.append(lines[-2])
    b.close()
open(os.path.join(OUT, "slides.txt"), "w").write("\n".join(lines) + "\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "slides.txt"),
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-movflags", "+faststart", os.path.join(OUT, "corner_bench_slides.mp4")], check=True)
print("total seconds:", sum(s for s, _ in SLIDES))

"""Add a voiceover to the slides (run make_video.py first). Needs kokoro-onnx and the model files in $KOKORO_DIR.
  KOKORO_DIR=... python3 video/narrate.py   ->  video/corner_bench_tts.mp4"""
import os, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

OUT = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("KOKORO_DIR", ".")
LINES = [
    "Corner Bench. Does a support chatbot put the answer where the customer can actually see it?",
    "Support bots live in a small corner panel. When we tested live bots, IKEA and Lowe's jumped to the end of long replies, so the opening answer was never seen. On multi-part questions, three of four bots left answers below the fold.",
    "This matters. Nielsen Norman Group found that a longer answer was not a better answer: users missed suggestions in the second paragraph. And in Moffatt versus Air Canada, the airline was held liable for what its chatbot showed.",
    "So we render every reply in a real three eighty by six hundred pixel widget with Playwright, and code checks that each must-see item, the answer, the button, and the caveat, sits fully on the first screen. We test three prompt conditions across retail, airline, and telecom.",
    "Same model, same question. As deployed, only one of three answers is visible. With layout rules, all three answers and buttons fit on screen.",
    "On our eight hard tasks, models as deployed pass only twelve to twenty-five percent of the time. Telling the model the panel size does nothing. Only explicit layout rules lift them to around eighty percent.",
    "Will a better model fix it? No. The largest model, Qwen three point eight at two point four trillion parameters, held out until the end, scored worst. And turning on thinking did not fix it either.",
    "Can you trust the grader? Every human reference reply passes in both scroll modes, bad replies fail on purpose, and an independent LLM judge agrees with the code on ninety percent of replies.",
    "Scale does not buy a usable reply. Layout has to be prompted or trained for, and this eval measures it. The code and a one-command rerun are on GitHub.",
]
k = Kokoro(os.path.join(D, "kokoro.onnx"), os.path.join(D, "voices-v1.0.bin"))
audio, durs, sr = [], [], 24000
for line in LINES:
    s, sr = k.create(line, voice="am_michael", speed=1.05, lang="en-us")
    pad = np.zeros(int(sr * 0.7), dtype=s.dtype)
    seg = np.concatenate([pad[: int(sr * 0.3)], s, pad])
    audio.append(seg); durs.append(len(seg) / sr)
sf.write(os.path.join(OUT, "voice.wav"), np.concatenate(audio), sr)
lst = []
for i, d in enumerate(durs):
    lst += [f"file '{os.path.join(OUT, f'slide{i:02d}.png')}'", f"duration {d:.3f}"]
lst.append(f"file '{os.path.join(OUT, f'slide{len(durs) - 1:02d}.png')}'")
open(os.path.join(OUT, "slides_vo.txt"), "w").write("\n".join(lst) + "\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "slides_vo.txt"),
                "-i", os.path.join(OUT, "voice.wav"), "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
                "-shortest", os.path.join(OUT, "corner_bench_tts.mp4")], check=True)
print("total seconds:", round(sum(durs), 1))

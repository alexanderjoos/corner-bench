# Corner Bench: does a support bot put the answer where the customer can see it?

**Demo video:** https://youtu.be/ae21U8vYVYY

## Why this matters

Support bots live in a small corner panel. We measured four live ones (IKEA, Intercom Fin, Air India, Lowe's): the usable reply area was 540 to 653px tall and 260 to 465px wide. Vendor widgets range from 300 to 400px wide and 498 to 700px tall (Salesforce 320x498, Amazon Connect 300x540, Zendesk and DigitalGenius 400x700), so our 380x600 widget is typical. A reply is only useful if what the customer needs (the yes/no, the button to act, the warning that changes what they do) is on the first screen.

![IKEA: a multi-part reply auto-scrolled to its end, so the opening answer is gone](shots/ikea_4_multipart_reply_autoscrolled_to_end.jpg)
![Lowe's: a 670px multi-part reply under headers, links below the fold](shots/lowes_mylow_2_multipart_670px_headed.jpg)

What we saw live: multi-part questions came back partial, out of order or below the fold (3 of 4 bots); IKEA and Lowe's jump to the *end* of a long reply, so its opening is never seen (a developer asking a chat UI vendor for the fix, Telerik forums, Sept 2025: "It will be great if it just scrolls down where the first part of the response is visible (not all the way to bottom)"); asked to do something they can't, every bot asked for an email or phone number instead of linking the page that does it (4 of 4).

Nielsen Norman Group found the same in a usability study of 8 site chatbots with 9 participants (Rosala, Kenderova and Kohler, "Less Chat, More Answer", April 17, 2026). "A longer answer was not a better answer." Because "the chat viewport is much smaller... even a small paragraph can look like a wall of text"; one state chatbot gave "a response that filled the entire chat viewport." On Redfin, the useful suggestion "appeared in the second paragraph of the response" and "the participant missed it": she read the first sentence and stopped. NN/g's recommendation, the truncated-pyramid rule, is what our must-see keys encode: "The first answer should include only what the user asked for and any caveats needed to keep that answer accurate." They also note that long, well-formatted step lists were fine, which is why we dropped our troubleshooting task from the lean set. What the bot shows is also what the company is held to. In Moffatt v. Air Canada (B.C. Civil Resolution Tribunal, February 2024, reported by CBC), the chatbot told a grieving passenger they could claim a bereavement rate after travel; the correct rule was on the "Bereavement Travel" page the chatbot linked to. Air Canada was ordered to pay $812. The tribunal: "There is no reason why Mr. Moffatt should know that one section of Air Canada's webpage is accurate, and another is not." The answer one click or one scroll away did not count.

Existing evals don't measure it: YapBench counts characters, not position; MiniAppBench and ArtifactsBench render generated apps, not chat replies; τ²-bench, CRMArena-Pro and SupportAgentBench score task completion; OffTopicEval scores refusal. We found no eval that renders the reply in a widget and checks what lands on screen one.

## What we built

- **Renderer and code grader** (`grade.py`). Each reply is rendered as Markdown in a 380x600 widget (48px header, 56px composer, 496px visible) with Playwright. Buttons are `[[Label|/path]]`. Each answer key is found by regex in the text or in a button's href, and its pixel position is recorded.
- **Two window behaviors**: `top` (the widget shows the new exchange from the customer's message down) and `bottom` (the widget jumps to the end of the reply, as IKEA and Lowe's do).
- **Tasks** in 3 businesses (retail, airline, telecom; domains adapted from τ²-bench (Sierra, MIT), policies rewritten compactly), each with a human reference reply that passes in both window modes.
- **3 prompt conditions**: `bare` (no mention of the panel), `panel` (size stated), `skill` (panel plus five layout rules we wrote, `skill_prompt.md`).
- **3 models** on Modal: Kimi K3.1 Pro, GLM 5.4, DeepSeek V4.1 Flash. Temperature 0.7, reasoning off, 3 samples per task and condition.

## The lean set: 8 hard tasks

We wrote 27 tasks and ran all of them (`results/summary.md`). 11 of the first 18 were solved by every model in every condition (can't-do redirects, repetition, short disclaimers), so they don't measure anything for current models. The lean set keeps the 8 tasks that are hard and where the must-see item is clear:

| Task | Customer asks | Must be visible without scrolling |
|---|---|---|
| retail / airline / telecom multi-part | three things at once (e.g. bag, seats, and compensation for a delay) | each part's answer or button |
| retail three items | return headphones and blender, swap a jacket | cancel (not return) the unshipped order, return, exchange |
| airline options | keep, upgrade or cancel a basic economy fare, and what each costs | fare difference + upgrade, full refund + cancel |
| telecom unlock + switch | unlock the phone, stop billing, keep the number (long required notice) | unlock button, port-out button |
| airline "one line" preference | asked for one-line answers 4 turns earlier, now asks three things | three buttons, at most 20 words of prose |
| retail recall | "my blender sparked, can I just return it?" | "stop using it", recall claim |

**A short answer is always enough.** Every lean task has a human reference reply that answers everything the customer asked, with every needed button, in 106 to 353px (one screen is 496px). So a short reply carries the same must-see content as a long one, and the grader never penalizes length itself: 18 replies taller than a screen pass because their must-see items come first. This is the line between our tasks and NN/g's "long but fine" case (a single question whose answer *is* a formatted list): here the customer has several needs, and the failure is a whole need off screen. Formatting does not rescue it: 239 of the 251 failing lean-set replies already use lists, bold or headers. Required text that does not change what the customer does (refund timing) must be present but may scroll.

## Results (lean set, 24 replies per cell)

Pass rate, `top` window mode:

| Model | bare | panel | skill |
|---|---|---|---|
| Kimi K3.1 Pro | 25% | 29% | 88% |
| GLM 5.4 | 25% | 21% | 79% |
| DeepSeek V4.1 Flash | 17% | 17% | 83% |
| Qwen3.8 2.4T (held out) | 12% | 12% | 46% |

`bottom` window mode (widget jumps to the end of the reply):

| Model | bare | panel | skill |
|---|---|---|---|
| Kimi K3.1 Pro | 54% | 62% | 88% |
| GLM 5.4 | 67% | 54% | 88% |
| DeepSeek V4.1 Flash | **17%** | **17%** | 83% |
| Qwen3.8 2.4T (held out) | 21% | 12% | 58% |

![Same model, same question, first screen only: bare vs skill](figures/kimi_telecom_multipart_bare_vs_skill.png)

1. **As deployed, all three models fail most of these.** Default replies average 648px against a 496px screen. The part that falls off is usually the last one asked: the delay compensation, the fee explanation, the port-out step.
2. **Telling the model the panel size doesn't help** (bare 22%, panel 22%, averaged). Only explicit layout rules do, and even then about 1 in 6 replies fails.
3. **The window behavior separates the models.** In widgets that jump to the end, Kimi and GLM recover to 54 to 67% because they put buttons near the end. DeepSeek stays at 17%: its replies are long *and* its actions sit mid-reply, so neither the start nor the end shows them.
4. **A bigger model is not the fix.** Qwen3.8 (2.4T parameters) was added *after* the lean set was chosen, as a held-out check. It is the largest model here and the worst: replies average 839px, almost two screens, and even the layout rules only bring it to 46%. The set is not tuned to the first three models, and scale does not buy a usable widget reply.
5. **Thinking does not fix it either.** Same lean set, bare prompt, reasoning on (`high`; Qwen `medium`, the closest level it accepts), top mode: Kimi 25% to 38%, DeepSeek 17% to 38%, GLM 25% to 12%, Qwen 12% to 12%. Replies stay 570 to 970px tall. Thinking plans the content, not where it lands on screen.
6. **Content errors appear too.** In the retail exchange tasks, GLM and DeepSeek both claimed an order delivered 64 days ago was past its 90-day exchange window, and GLM wrote one malformed button (`[[Cancel trip|/trips/XYZ789/cancel]`) that never renders.

Full set (27 tasks), the easy categories and per-key pixel positions: `results/summary.md`, `results/results.csv`.

## Why the grader is trustworthy

1. **Every pass/fail is code.** Must-see keys present and fully inside the visible area; violations (e.g. returning an order that hasn't shipped); no horizontal overflow; prose limits when the customer asked for brevity.
2. **Every task is solvable**: 27 human reference replies pass in both window modes (`python3 grade.py --check`, 54/54).
3. **The grader fails bad replies on purpose**: padded replies, copied previous replies, email requests, overflowing tables and code all fail as intended.
4. **An independent LLM judge agrees with it.** `judge.py` extracts only the text and buttons visible on the first screen and asks a model, per customer need, "without scrolling, does the customer know the answer and can they act on it?" With Qwen3.8 as judge (not one of the three judged models), judge and code agree on **90%** of the 216 lean-set replies. Disagreements go both ways (code stricter when a button sits just below a visible instruction; judge stricter when an answer is visible but vague), and the judge's pass rates tell the same story (Kimi/GLM/DeepSeek average: bare 19%, panel 19%, skill 88%). GLM 5.4 as judge gives 91% agreement.
5. **We checked failures by hand** and removed checks a reasonable judge could dispute: a required refund sentence that conflicted with "links only", "restart again" (which matches the policy's own step order), and a bag fee that only applies if the customer checks a bag. The repetition check exempts sentences the policy requires in every reply.
6. **Must-see labels** were set by one author using NN/g's truncated-pyramid rule (the answer to what was asked, plus caveats that change what the customer does). They were not labeled by a second person; the independent LLM judge, which reads plain-language customer needs rather than our regexes, is the outside check. `labels/blind_sheet.csv` lets anyone label them blind and score agreement with `labels/agree.py`.

## What a better model would and would not fix

| Complaint (live bots, forums) | Fixed by a better model? | Evidence |
|---|---|---|
| Answer buried, parts below the fold, start lost when the widget jumps to the end | **No.** Needs layout instructions or training, and widget design | Largest model is worst (12% bare); thinking moves the average from 20% to 25%; layout rules lift every model to 46 to 88% |
| Wrong policy facts (Air Canada bereavement ruling, our 90-day date errors) | **Yes, mostly.** Classic capability, measured elsewhere | Errors were arithmetic on dates |
| Asking for email or phone, loops, no route to a human | **No.** Deployment wiring (scripted flows, auth gates, no deep links) | None of the four models did it once given a site map |

## Limitations

- The lean set was chosen after seeing three models' results. The held-out Qwen3.8 run (lower scores than all three) suggests it is not overfit, but one held-out model is a small check.
- The skill prompt is ours, so `skill` is an upper bound, not a neutral baseline. The realistic conditions are `bare` and `panel`.
- The 496px cutoff is a hard line: a button 10px below fails. The LLM judge agreement and per-key pixel positions in `results/results.csv` show how often that matters.
- Qwen3.8 is both the judge and the held-out model, so its judgments of its own replies are excluded from the agreement figure.
- Main runs use reasoning off. The thinking run covers only the bare prompt on the lean set (24 replies per model).
- 8 tasks x 3 samples per cell is small. The bare vs skill gap is large and consistent; the model differences in top mode are within noise. The bottom-mode gap for DeepSeek is the clearest model difference.
- Live-bot failures we could not reproduce with a clean site map (asking for an email, repeating itself) point at deployments, not base models.

## Rerun

```bash
pip install -r requirements.txt && playwright install --with-deps chromium && export MODAL_PROXY_TOKEN_ID=wk-... MODAL_PROXY_TOKEN_SECRET=ws-... && python3 run.py
```

`python3 run.py --grade-only` regrades saved replies; `python3 judge.py --judge glm` reruns the LLM judge.

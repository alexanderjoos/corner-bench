# Above the Fold: does a support bot put the answer where the customer can see it?

## Why this matters

Support bots live in a small corner panel. We measured four live ones (IKEA, Intercom Fin, Air India, Lowe's): the usable reply area was 540 to 653px tall and 260 to 465px wide. A reply is only useful if the thing the customer needs (the link to act, the yes/no, the caveat that changes what they do) is on the first screen.

![IKEA: a multi-part reply auto-scrolled to its end, so the opening answer is gone](shots/ikea_4_multipart_reply_autoscrolled_to_end.jpg)
![Lowe's: a 670px multi-part reply under headers, links below the fold](shots/lowes_mylow_2_multipart_670px_headed.jpg)

What we saw live: on a multi-part question the answers came back partial, out of order or below the fold (3 of 4 bots); IKEA and Lowe's jump to the *end* of a long reply, so its opening answer is never seen; and asked to do something they can't, every bot asked for an email or phone number instead of linking the page that does it (4 of 4, e.g. `shots/intercom_fin_1_cancel_asks_for_email.jpg`).

Nielsen Norman Group found the same thing qualitatively ("Less Chat, More Answer", April 2026, 9 users): answers in paragraph two went unread. Existing evals don't measure it. YapBench counts characters, not position. MiniAppBench and ArtifactsBench render generated apps, not chat replies in a widget. τ²-bench, CRMArena-Pro and SupportAgentBench score task completion. OffTopicEval scores refusal, not redirection to the right page. We found no eval that renders the reply in a widget and checks what lands on screen one.

## What we built

- **A widget renderer and grader** (`grade.py`): every reply is rendered as Markdown in a 380x600 widget (48px header, 56px composer, 496px visible) with Playwright. Buttons are written `[[Label|/path]]`. The grader finds each answer key by regex in the text or in a link's href and records its pixel position. **No LLM judge, no taste.**
- **Two window behaviors:** `top` (the widget shows the new exchange from the customer's message down) and `bottom` (the widget jumps to the end of the reply, as IKEA and Lowe's do).
- **18 tasks** = 3 businesses (retail, airline, telecom; domains adapted from τ²-bench (Sierra, MIT), policies rewritten compactly) x 6 design mistakes: multi-part answer below the fold, mandated disclaimer burying the action, can't-do without the self-serve link (single turn and after an earlier turn), repeating itself on a follow-up, ignoring a stated "just links" preference.
- **3 prompt conditions:** `bare` (no mention of the panel), `panel` (panel size stated), `skill` (panel plus five layout rules, `skill_prompt.md`).
- **3 models** on Modal: Kimi K3.1 Pro, GLM 5.4, DeepSeek V4.1 Flash. Temperature 0.7, reasoning off, 3 samples each: 486 replies, each graded in both window modes.

## Why the grader is trustworthy

1. **Every check is code.** Pass = every must-see key is present *and* fully inside the first 496px; no violation (asking for email/phone/name when a self-serve link exists); no horizontal overflow; word limit when the customer asked for brevity; on follow-ups, under 30% of the reply's word 3-grams repeated from the previous bot reply and no repeated link.
2. **Every task is solvable.** Each has a human reference reply that passes in both window modes (`python3 grade.py --check`, 36/36).
3. **The grader fails bad replies.** Tested on a padded reply (fails in top mode, passes in bottom, as it should), a copied previous reply (fails on repetition and repeated link), an email request (fails on PII), and a wide table and long code line (fail on overflow).
4. **Keys are specific.** Links are matched by exact path (`/orders/W4471/address`), not by words like "yes" or "address". We learned that in the pilot, where a loose "no" regex passed a misleading reply.
5. **We spot-checked failures by hand.** Across all 486 replies, no multi-part failure was a missing key: every one was a key that was present but below the fold.
6. **Must-see labels:** a second team member labels every key blind (`labels/blind_sheet.csv`); agreement is reported in `labels/agreement.md`.

Two task bugs were found by reading GLM's failures and fixed before the other two models ran: the repetition check counted the policy's mandatory refund sentence as repetition (now exempt), and the no-repeated-link rule wrongly applied to can't-do follow-ups, where re-offering a data top-up is good advice (now only on the repetition tasks).

## Results

Pass rate, `top` window mode, 54 replies per cell (18 tasks x 3 samples):

| Model | bare | panel | skill |
|---|---|---|---|
| Kimi K3.1 Pro | 85% | 85% | 100% |
| GLM 5.4 | 85% | 85% | 96% |
| DeepSeek V4.1 Flash | 78% | 80% | 96% |

**Multi-part questions are where all three fail**, 27 replies per cell:

| | bare | panel | skill |
|---|---|---|---|
| All 3 parts on screen one | **7%** | **15%** | 100% |
| Mean reply height (all models) | 669px | 614px | 282px |

![Same model, same question: bare vs skill, first screen only](figures/kimi_telecom_multipart_bare_vs_skill.png)

Findings:

1. **Telling the model the panel size barely helps** (7% to 15% on multi-part). Only explicit layout rules fix it. The default reply to a three-part question averages 590 to 740px tall, and the third answer (the late fee, the delay voucher, the small-order fee) is the one that falls off.
2. **The models differ in how they pad.** GLM opens 28% of bare replies with "Hi Jordan! Happy to help..."; Kimi 9%; DeepSeek almost never, but DeepSeek puts "I can't..." before the first useful item in 31% of bare replies (Kimi 2%). DeepSeek writes the longest replies (393px mean, bare) and is the only model that drops sharply when the widget jumps to the end (72% in `bottom` mode, bare).
3. **Stated preferences separate the models.** After the customer says "just links", DeepSeek still adds sentences like "I can't do that for you, but here..." in every condition (74% pass overall), GLM only under the skill prompt (7 of 9), Kimi never (100%).
4. **Not reproduced:** the live bots' worst habits (asking for an email instead of linking, repeating themselves) did not appear in these models given a clean site map. That points at the deployments (retrieval, scripted flows, long system prompts) rather than the base models, and those categories are near ceiling here.

## Limitations

- Small: 18 tasks, 9 replies per model x condition for each mistake type. The multi-part result is large and consistent; the model differences are smaller and should be read as directions.
- The skill prompt was written by us, against our own pilot, so `skill` is an upper bound, not a neutral baseline.
- Reasoning was off for every model; thinking modes may plan layout better.
- Three of the six mistake types are near ceiling and need harder versions (longer policies, conflicting instructions, longer histories).

## Rerun

```bash
pip install -r requirements.txt && playwright install --with-deps chromium && export MODAL_PROXY_TOKEN_ID=wk-... MODAL_PROXY_TOKEN_SECRET=ws-... && python3 run.py
```

`python3 run.py --grade-only` regrades the saved replies in `results/replies.jsonl` without calling any model.

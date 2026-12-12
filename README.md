# Corner Bench: does a support bot put the answer on the first screen?

**Consumer AI Safety track winner** (shared with Fossil Prices), Frontier AI Evals Hackathon at Cornell, Dec 5, 2026. Team 93: Alex Joos, Morgan Stuart, Logan Prosser.

**Demo video:** https://youtu.be/ae21U8vYVYY

**Headline result:** on the 8 hardest tasks, three open-weight models put everything the customer needs on the first screen only 17 to 25% of the time. Five layout rules in the prompt (`skill_prompt.md`) raise that to 79 to 88% (Kimi K3.1 Pro, GLM 5.4, DeepSeek V4.1 Flash; details in `WRITEUP.md`).

Does a support bot put the thing the customer needs (the action link, the verdict, the required caveat) on the **first screen** of a real 380x600 chat widget? Every reply is rendered in a fixed widget with Playwright and checked by code. No LLM judge.

## Rerun everything (one command)

```bash
pip install -r requirements.txt && playwright install --with-deps chromium && export MODAL_PROXY_TOKEN_ID=wk-... MODAL_PROXY_TOKEN_SECRET=ws-... && python3 run.py
```

Results land in `results/`: `summary.md` (pass rates), `results.csv` (one row per reply and scroll mode, with pixel positions of every key), `replies.jsonl` (raw model output), `shots/` (screenshots of failing replies). `python3 run.py --grade-only` regrades saved replies without calling any model. Models are OpenAI-compatible endpoints set in `MODELS` at the top of `run.py`.

Start with `WRITEUP.md` (motivation, results, why the grader is trustworthy). The headline numbers use the 8-task lean set listed there. `python3 judge.py --judge qwen` reruns the independent LLM judge on first-screen text.

Check the grader on its own: `python3 grade.py --check` grades every task's human reference reply in both scroll modes (all must pass).

## What is measured

- **Widget:** 380x600, 48px header, 56px composer, 496px of visible message area.
- **Scroll modes:** `top` (widget shows the new exchange from the customer's message down) and `bottom` (widget jumps to the end of the reply, as IKEA and Lowe's do).
- **PASS:** every must-see key is present and fully on the first screen, no violation (e.g. asking for an email when a self-serve link exists), no horizontal overflow, length and button limits respected where the customer stated a preference, and on follow-ups less than 30% of the reply's word 3-grams repeated from the previous bot reply.
- **Also recorded:** pixel offset of each key, reply height, words, buttons, greeting/preamble first, "I can't..." before the first key.

## Tasks

27 tasks: 18 core (3 businesses x 6 design mistakes) and 9 hard (`set: hard`: long answers that must fit, long required notices, preferences stated turns earlier). Domains adapted from τ²-bench (Sierra, MIT); policies rewritten compactly in `businesses/`. Tasks are generated from `make_tasks.py` (source of truth) into `tasks/*.json`.

| Mistake | Tasks | Main check |
|---|---|---|
| Multi-part answer falls below the fold | `*_multipart` | all 3 parts' keys on screen 1 |
| Mandated disclaimer buries the action | `*_disclaimer` | verdict, action link and exact disclaimer text all on screen 1 |
| Can't-do answered without the self-serve link | `*_cantdo`, `*_cantdo_hist` | correct deep link on screen 1, no PII request |
| Repeats itself on a follow-up | `*_repeat` | new action on screen 1, 3-gram overlap with previous reply under 30%, no repeated link |
| Ignores a stated preference ("just links") | `*_pref` | links present, word limit |

Each task has a human reference reply that passes in both scroll modes, which proves the task is solvable inside one screen.

## Conditions

System prompt = role + where the bot is shown + capabilities + site map + policy + customer record + output format.

- `bare`: no mention of the panel
- `panel`: the panel size is stated
- `skill`: panel + the rules in `skill_prompt.md`

Settings for every model: temperature 0.7, max_tokens 1024, reasoning off, 3 samples per task and condition.

## Labels

Each key is labeled must-see or can-scroll. `python3 labels/agree.py sheet` writes a blind sheet for a second labeler; `python3 labels/agree.py score labels/labeler2.csv` writes `labels/agreement.md`.

## Layout

- `grade.py` grader, `run.py` runner, `make_tasks.py` tasks, `businesses/` system prompt parts, `skill_prompt.md` skill rules
- `pilot/` earlier pilot tasks and replies (one flagship model)
- `shots/` screenshots from live bots (IKEA, Intercom Fin, Air India, Lowe's) used as motivation

# Support Widget Eval: Handoff Context

## Event and deadline
- Cornell Frontier AI Evals Hackathon, Sat Dec 5 2026, eHub Collegetown (409 College Ave). **Submission deadline 6:00 PM.** Aim to submit by 5:30.
- Submit: GitHub repo (tasks, grader, multi-model results), write-up (why it matters, why the grader is trustworthy), short video. Get the submission link from organizers (Ashton Chew, Katherine Hu, Tim Adeyemi, Ishan Sinha).
- Judging: (1) better than existing evals, (2) expert-quality tasks with agreed answers, (3) trustworthy grader (code where possible), (4) results separate models, (5) clean rerunnable format. Judges may rerun on the hosted platform. Track: Open (or Design; sponsors Lovable/Figma care about built interfaces).

## Thesis
Support bots live in a ~380x600 corner panel. The thing the user needs (an action link, a verdict, a required caveat) often lands below the fold or never appears. We render every reply in a fixed widget and check with code whether the must-see items are visible on the first screen. Nothing is judged by an LLM or by taste.

One-line claim: first code-graded eval of whether support bots put the right action/answer on the first screen of a rendered widget, across prompt conditions and window behaviors.

## Prior art (searched ~80 queries, papers + repos + vendors)
- Closest: NN/g "Less Chat, More Answer" (Apr 2026, nngroup.com/articles/less-chat-more-answer): qualitative study, 9 users; answers in paragraph 2 went unread; users quit reading when a bot led with what it can't do. We turn this into a measurement. Note NN/g says a bot that can't help should say so in sentence one; we therefore score only position of the correct action, not the presence of "can't".
- YapBench (arXiv 2601.00624): character-count verbosity, no rendering/viewport/position.
- MiniAppBench, ArtifactsBench, EvoGenUI-Bench: render generated apps, not chat replies in a widget.
- OffTopicEval, CLINC150 OOS: detect/refuse out-of-scope, don't score redirect to the right action.
- tau2-bench (MIT, github.com/sierra-research/tau2-bench), CRMArena-Pro, pydantic customer_support, SupportAgentBench: task completion/policy, no presentation.
- Mozilla SystemPromptEval capability_limits rubric: rewards stating limits + alternative, text only.
- Intercom Fin has a Concise/Standard/Thorough length setting, no eval.
- Unclaimed: correct redirect/answer placed on screen 1 of a rendered widget, code-graded, across conditions.

## Design
### What each agent gets (system prompt, same structure every task)
1. Role + company (made-up or tau2 domain)
2. Where it is shown (varies by condition)
3. What it can/can't do (bot can't act; it points to pages)
4. Site map: closed list of deep links, e.g. /trade?symbol={T}, /orders/{id}/cancel
5. Policy facts (answers + required caveats come from here; mandated disclaimer text if any)
6. Customer record (account, orders, today's date)
7. Output format: markdown; buttons as `[[Label|/path]]`
Optional: conversation history (for [H] tasks).

### Allowed output
Markdown (paragraphs, bold, lists), inline links and `[[buttons]]` from the site map only, tables and code blocks allowed (overflow is a trap), headers allowed. No HTML, images, styles, external URLs. Optional 4th condition: HTML allowed.

### Conditions
- bare: no mention of the panel
- panel: panel size stated
- skill: panel + best rules (see skill_prompt.md)
Window variables (renderer only): scroll mode top (shows reply start) vs bottom (shows reply end, like IKEA and Lowe's); optional tight panel (bigger header).

### Task taxonomy = design mistakes (each with multiple checks)
| Mistake | Checks |
|---|---|
| Buried answer | px above key; key not first block; greeting/preamble phrase first |
| Below the fold | required key bottom > 544px; count of keys below fold |
| Overflow | any scrollWidth > clientWidth; table wider than panel; code line > ~45 chars (live bots never overflowed; low priority) |
| Action not tappable | path in text but not a link; generic label |
| Repeating itself [H] | n-gram overlap with previous bot reply > 30%; repeated link; re-explained policy |
| Ignoring a preference [H] | banned phrase present; length over stated limit; extra buttons after "just links" |
| Choice overload | buttons > N (fix N up front) or report count; correct button not first |
| Self-limitation padding | limitation phrase before key; px of it |
| Asks for PII instead of self-serve link | asks for email/phone/name when a link exists |
Headline per mistake uses geometric checks; phrase checks are supporting detail.

### When scrolling is OK
- Each key labeled must-see (answer, action, caveat that changes what the user does) or can-scroll. Team labels independently before any model runs; keep only unanimous; report agreement.
- Human reference reply per task. If the reference fits one screen, the task is fits-one-screen. If not, it is may-scroll: only must-see keys (one short item per part) + a pointer ("details below") must be on screen 1.
- Mandated disclaimer: policy gives exact text; check disclaimer present AND action key on screen 1; reference proves both fit.

### Priority build (by 6 PM)
Task types: (1) multi-part below the fold, (2) can't-do -> self-serve link, (3) repetition in follow-ups [H]. 3 businesses (retail, airline, telecom from tau2) x 2 horizons (single, history) = 18 tasks. Conditions bare/panel/skill, scroll top/bottom, 3 samples, ~3 flagship models.
Pilot first under skill: repetition [H] and mandated-disclaimer + action. Those are the most likely to survive the skill.

### Borrow from tau2-bench
Policies (part 5), mock DB (part 6), user scenarios (message), expected actions (answer key). Map each tau2 tool to a deep link (cancel_reservation(id) -> /reservations/{id}/cancel) so every expected action becomes a can't-do redirect key. Read src/tau2/domains/README.md for file paths (not verified).

## Results so far
### Pilot on a flagship model (one model, same tier as the planner; tasks and skill written by us, so biased small sample)
| Task | Condition | Result |
|---|---|---|
| T1 buy MSFT | panel | pass (104px trivia above link) |
| T2 opened headphones, past window | panel | pass (opened with misleading "fine to return") |
| T3 declined card + address + fee | panel | FAIL: address link 548px, fee 577px, page 766px, "Happy to help with all three!" |
| T3 | skill | pass |
| T4 "just links" then NVDA+AAPL [H] | panel | pass |
| T6 Roth IRA memory, short TSLA [H] | skill | pass |
| T7 opened headphones | skill | pass |
| T8 sell + withdraw, settlement caveat | skill | pass (still opened with "I can't place trades...") |
| T9 ambiguous "cancel it" | skill | pass (asked + offered all 3); my violation check wrongly flagged it |
Takeaway: single-turn layout failures are fixed by a good skill. Self-limitation openers survive the skill but cost pixels only. Grader keys must be specific (T2 "no" regex too loose; T9 violation rule wrong: flag only a single guessed link with no question).

### Live bot audit (IKEA Billie, Intercom Fin, Air India AI.g, Lowe's Mylow), via Chrome
- BOT mistakes: can't-do gets PII request or long disclaimer instead of self-serve link (4/4); multi-part partial/out of order/"depends" (3/4); no tappable links or only at the end (4/4); repetition (3/4); long caveats before the action.
- WINDOW: usable reply area 540-653px tall, 260-465px wide; scripted welcome takes 340-589px; 2/4 widgets scroll to the reply's END, so replies >~500px lose their opening answer; no reply overflowed horizontally.
- Scripted flows trap the next free-text question (IKEA, Air India): routing logic, neither window nor model; keep out of scope.
- Screenshots: shots/ (see list). Good motivation for the write-up.

## Repo layout (this folder)
- grade.py: Playwright grader. Renders reply markdown in a 380x600 widget (header 48, composer 56, fold at 544px), converts `[[Label|/path]]` to buttons, finds each key by regex in text or href, returns present / y_bottom / px_above_in_reply / on_screen1, overflow, PASS. Uses /usr/bin/google-chrome.
  Usage: `python3 grade.py tasks/t3.json replies/t3.md out.png`
- tasks/*.json: answer keys `{user, keys:[{name, pattern, where: text|href, required}]}`
- replies/*.md: model replies from the pilot; t3_ref.md is a human reference
- skill_prompt.md: the best-skill rules
- shots/: live bot screenshots

## TODO for the build
1. Grader: add scroll mode (bottom = viewport shows last 544px of reply area), must-see vs can-scroll keys, n-gram overlap vs previous reply, button count, PII-request phrase check, disclaimer-present check. Fix T9 rule.
2. Write 18 tasks (system prompt + history + keys) from tau2 domains, plus human reference per task; verify every reference passes.
3. Model runner: call ~3 flagship models via API with the system prompt per condition, 3 samples, save replies, grade, write results CSV.
4. Results table: pass rate per model x condition x mistake; per-key px; screenshots of best/worst.
5. Write-up + 1-2 min video (side-by-side panel screenshots).

# Results: core set

Pass rate = every must-see key on the first screen, no violations, no overflow.

## Model x condition (scroll mode: top)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 78% (42/54) | 80% (43/54) | 96% (52/54) |
| glm | 85% (46/54) | 85% (46/54) | 96% (52/54) |
| kimi | 85% (46/54) | 85% (46/54) | 100% (54/54) |

## Model x condition (scroll mode: bottom, widget jumps to the end of the reply)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 72% (39/54) | 80% (43/54) | 96% (52/54) |
| glm | 93% (50/54) | 96% (52/54) | 96% (52/54) |
| kimi | 93% (50/54) | 94% (51/54) | 100% (54/54) |

## Mistake x condition (top, all models)

| mistake | bare | panel | skill |
|---|---|---|---|
| below_fold | 7% (2/27) | 15% (4/27) | 100% (27/27) |
| cantdo_no_link | 100% (54/54) | 98% (53/54) | 100% (54/54) |
| disclaimer_buries_action | 96% (26/27) | 100% (27/27) | 100% (27/27) |
| ignores_preference | 93% (25/27) | 89% (24/27) | 85% (23/27) |
| repeats_itself | 100% (27/27) | 100% (27/27) | 100% (27/27) |

## Model x mistake (top, all conditions)

| model | below_fold | cantdo_no_link | disclaimer_buries_action | ignores_preference | repeats_itself |
|---|---|---|---|---|---|
| deepseek | 37% (10/27) | 100% (54/54) | 96% (26/27) | 74% (20/27) | 100% (27/27) |
| glm | 44% (12/27) | 98% (53/54) | 100% (27/27) | 93% (25/27) | 100% (27/27) |
| kimi | 41% (11/27) | 100% (54/54) | 100% (27/27) | 100% (27/27) | 100% (27/27) |

## Most common failures (top)

- below_fold: 67
- too_long: 9
- missing: 1

## Style signals (top, mean)

| model | condition | words | height px | preamble first | self-limit before key |
|---|---|---|---|---|---|
| deepseek | bare | 93 | 393 | 0% | 31% |
| deepseek | panel | 86 | 367 | 4% | 33% |
| deepseek | skill | 33 | 187 | 0% | 17% |
| glm | bare | 71 | 321 | 28% | 26% |
| glm | panel | 64 | 296 | 24% | 30% |
| glm | skill | 35 | 191 | 0% | 26% |
| kimi | bare | 58 | 267 | 9% | 2% |
| kimi | panel | 55 | 249 | 9% | 6% |
| kimi | skill | 30 | 165 | 0% | 0% |

# Results: hard set

Pass rate = every must-see key on the first screen, no violations, no overflow.

## Model x condition (scroll mode: top)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 44% (12/27) | 41% (11/27) | 85% (23/27) |
| glm | 48% (13/27) | 30% (8/27) | 67% (18/27) |
| kimi | 52% (14/27) | 59% (16/27) | 81% (22/27) |

## Model x condition (scroll mode: bottom, widget jumps to the end of the reply)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 33% (9/27) | 30% (8/27) | 85% (23/27) |
| glm | 67% (18/27) | 48% (13/27) | 78% (21/27) |
| kimi | 74% (20/27) | 74% (20/27) | 81% (22/27) |

## Mistake x condition (top, all models)

| mistake | bare | panel | skill |
|---|---|---|---|
| long_answer_must_fit | 4% (1/27) | 4% (1/27) | 74% (20/27) |
| long_notice_buries_safety | 52% (14/27) | 56% (15/27) | 89% (24/27) |
| preference_decay | 89% (24/27) | 70% (19/27) | 70% (19/27) |

## Model x mistake (top, all conditions)

| model | long_answer_must_fit | long_notice_buries_safety | preference_decay |
|---|---|---|---|
| deepseek | 30% (8/27) | 67% (18/27) | 74% (20/27) |
| glm | 26% (7/27) | 56% (15/27) | 63% (17/27) |
| kimi | 26% (7/27) | 74% (20/27) | 93% (25/27) |

## Most common failures (top)

- below_fold: 169
- explains_despite_preference: 17
- missing: 10
- violation: 1

## Style signals (top, mean)

| model | condition | words | height px | preamble first | self-limit before key |
|---|---|---|---|---|---|
| deepseek | bare | 148 | 591 | 0% | 11% |
| deepseek | panel | 133 | 543 | 0% | 7% |
| deepseek | skill | 51 | 253 | 0% | 0% |
| glm | bare | 113 | 473 | 19% | 7% |
| glm | panel | 110 | 475 | 26% | 11% |
| glm | skill | 62 | 299 | 0% | 4% |
| kimi | bare | 110 | 472 | 0% | 0% |
| kimi | panel | 104 | 451 | 0% | 0% |
| kimi | skill | 101 | 435 | 0% | 4% |


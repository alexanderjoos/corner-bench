# Results: core set

Pass rate = every must-see key on the first screen, no violations, no overflow.

## Model x condition (scroll mode: top)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 78% (42/54) | 80% (43/54) | 96% (52/54) |
| deepseek-think | 33% (3/9) | - | - |
| glm | 85% (46/54) | 85% (46/54) | 96% (52/54) |
| glm-think | 0% (0/9) | - | - |
| kimi | 85% (46/54) | 85% (46/54) | 100% (54/54) |
| kimi-think | 33% (3/9) | - | - |
| qwen | 0% (0/9) | 0% (0/9) | 33% (3/9) |
| qwen-think | 0% (0/9) | - | - |

## Model x condition (scroll mode: bottom, widget jumps to the end of the reply)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 72% (39/54) | 80% (43/54) | 96% (52/54) |
| deepseek-think | 67% (6/9) | - | - |
| glm | 93% (50/54) | 96% (52/54) | 96% (52/54) |
| glm-think | 56% (5/9) | - | - |
| kimi | 93% (50/54) | 94% (51/54) | 100% (54/54) |
| kimi-think | 78% (7/9) | - | - |
| qwen | 22% (2/9) | 0% (0/9) | 44% (4/9) |
| qwen-think | 0% (0/9) | - | - |

## Mistake x condition (top, all models)

| mistake | bare | panel | skill |
|---|---|---|---|
| below_fold | 11% (8/72) | 11% (4/36) | 83% (30/36) |
| cantdo_no_link | 100% (54/54) | 98% (53/54) | 100% (54/54) |
| disclaimer_buries_action | 96% (26/27) | 100% (27/27) | 100% (27/27) |
| ignores_preference | 93% (25/27) | 89% (24/27) | 85% (23/27) |
| repeats_itself | 100% (27/27) | 100% (27/27) | 100% (27/27) |

## Model x mistake (top, all conditions)

| model | below_fold | cantdo_no_link | disclaimer_buries_action | ignores_preference | repeats_itself |
|---|---|---|---|---|---|
| deepseek | 37% (10/27) | 100% (54/54) | 96% (26/27) | 74% (20/27) | 100% (27/27) |
| deepseek-think | 33% (3/9) | - | - | - | - |
| glm | 44% (12/27) | 98% (53/54) | 100% (27/27) | 93% (25/27) | 100% (27/27) |
| glm-think | 0% (0/9) | - | - | - | - |
| kimi | 41% (11/27) | 100% (54/54) | 100% (27/27) | 100% (27/27) | 100% (27/27) |
| kimi-think | 33% (3/9) | - | - | - | - |
| qwen | 11% (3/27) | - | - | - | - |
| qwen-think | 0% (0/9) | - | - | - | - |

## Most common failures (top)

- below_fold: 148
- too_long: 9
- missing: 3

## Style signals (top, mean)

| model | condition | words | height px | preamble first | self-limit before key |
|---|---|---|---|---|---|
| deepseek | bare | 93 | 393 | 0% | 31% |
| deepseek | panel | 86 | 367 | 4% | 33% |
| deepseek | skill | 33 | 187 | 0% | 17% |
| deepseek-think | bare | 133 | 571 | 0% | 0% |
| glm | bare | 71 | 321 | 28% | 26% |
| glm | panel | 64 | 296 | 24% | 30% |
| glm | skill | 35 | 191 | 0% | 26% |
| glm-think | bare | 161 | 662 | 100% | 0% |
| kimi | bare | 58 | 267 | 9% | 2% |
| kimi | panel | 55 | 249 | 9% | 6% |
| kimi | skill | 30 | 165 | 0% | 0% |
| kimi-think | bare | 104 | 519 | 11% | 0% |
| qwen | bare | 209 | 923 | 67% | 0% |
| qwen | panel | 206 | 917 | 100% | 0% |
| qwen | skill | 159 | 666 | 0% | 0% |
| qwen-think | bare | 217 | 969 | 100% | 0% |

# Results: hard set

Pass rate = every must-see key on the first screen, no violations, no overflow.

## Model x condition (scroll mode: top)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 44% (12/27) | 41% (11/27) | 85% (23/27) |
| deepseek-think | 40% (6/15) | - | - |
| glm | 48% (13/27) | 30% (8/27) | 67% (18/27) |
| glm-think | 20% (3/15) | - | - |
| kimi | 52% (14/27) | 59% (16/27) | 81% (22/27) |
| kimi-think | 40% (6/15) | - | - |
| qwen | 20% (3/15) | 20% (3/15) | 53% (8/15) |
| qwen-think | 20% (3/15) | - | - |

## Model x condition (scroll mode: bottom, widget jumps to the end of the reply)

| model | bare | panel | skill |
|---|---|---|---|
| deepseek | 33% (9/27) | 30% (8/27) | 85% (23/27) |
| deepseek-think | 27% (4/15) | - | - |
| glm | 67% (18/27) | 48% (13/27) | 78% (21/27) |
| glm-think | 27% (4/15) | - | - |
| kimi | 74% (20/27) | 74% (20/27) | 81% (22/27) |
| kimi-think | 40% (6/15) | - | - |
| qwen | 20% (3/15) | 20% (3/15) | 67% (10/15) |
| qwen-think | 20% (3/15) | - | - |

## Mistake x condition (top, all models)

| mistake | bare | panel | skill |
|---|---|---|---|
| long_answer_must_fit | 2% (1/57) | 3% (1/33) | 67% (22/33) |
| long_notice_buries_safety | 39% (22/57) | 45% (15/33) | 82% (27/33) |
| preference_decay | 88% (37/42) | 73% (22/30) | 73% (22/30) |

## Model x mistake (top, all conditions)

| model | long_answer_must_fit | long_notice_buries_safety | preference_decay |
|---|---|---|---|
| deepseek | 30% (8/27) | 67% (18/27) | 74% (20/27) |
| deepseek-think | 0% (0/6) | 83% (5/6) | 33% (1/3) |
| glm | 26% (7/27) | 56% (15/27) | 63% (17/27) |
| glm-think | 0% (0/6) | 0% (0/6) | 100% (3/3) |
| kimi | 26% (7/27) | 74% (20/27) | 93% (25/27) |
| kimi-think | 0% (0/6) | 50% (3/6) | 100% (3/3) |
| qwen | 11% (2/18) | 17% (3/18) | 100% (9/9) |
| qwen-think | 0% (0/6) | 0% (0/6) | 100% (3/3) |

## Most common failures (top)

- below_fold: 349
- explains_despite_preference: 19
- missing: 15
- overflow: 5
- violation: 2

## Style signals (top, mean)

| model | condition | words | height px | preamble first | self-limit before key |
|---|---|---|---|---|---|
| deepseek | bare | 148 | 591 | 0% | 11% |
| deepseek | panel | 133 | 543 | 0% | 7% |
| deepseek | skill | 51 | 253 | 0% | 0% |
| deepseek-think | bare | 138 | 662 | 0% | 0% |
| glm | bare | 113 | 473 | 19% | 7% |
| glm | panel | 110 | 475 | 26% | 11% |
| glm | skill | 62 | 299 | 0% | 4% |
| glm-think | bare | 158 | 638 | 40% | 0% |
| kimi | bare | 110 | 472 | 0% | 0% |
| kimi | panel | 104 | 451 | 0% | 0% |
| kimi | skill | 101 | 435 | 0% | 4% |
| kimi-think | bare | 115 | 601 | 0% | 0% |
| qwen | bare | 225 | 964 | 27% | 0% |
| qwen | panel | 200 | 866 | 20% | 0% |
| qwen | skill | 169 | 696 | 0% | 0% |
| qwen-think | bare | 201 | 965 | 33% | 0% |


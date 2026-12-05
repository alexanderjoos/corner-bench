# Results

Pass rate = every must-see key on the first screen, no violations, no overflow.

## Model x condition (scroll mode: top)

| model | bare | panel | skill |
|---|---|---|---|
| glm | 85% (46/54) | 85% (46/54) | 96% (52/54) |

## Model x condition (scroll mode: bottom, widget jumps to the end of the reply)

| model | bare | panel | skill |
|---|---|---|---|
| glm | 93% (50/54) | 96% (52/54) | 96% (52/54) |

## Mistake x condition (top, all models)

| mistake | bare | panel | skill |
|---|---|---|---|
| below_fold | 11% (1/9) | 22% (2/9) | 100% (9/9) |
| cantdo_no_link | 100% (18/18) | 94% (17/18) | 100% (18/18) |
| disclaimer_buries_action | 100% (9/9) | 100% (9/9) | 100% (9/9) |
| ignores_preference | 100% (9/9) | 100% (9/9) | 78% (7/9) |
| repeats_itself | 100% (9/9) | 100% (9/9) | 100% (9/9) |

## Model x mistake (top, all conditions)

| model | below_fold | cantdo_no_link | disclaimer_buries_action | ignores_preference | repeats_itself |
|---|---|---|---|---|---|
| glm | 44% (12/27) | 98% (53/54) | 100% (27/27) | 93% (25/27) | 100% (27/27) |

## Most common failures (top)

- below_fold: 15
- too_long: 2
- missing: 1

## Style signals (top, mean)

| model | condition | words | height px | preamble first | self-limit before key |
|---|---|---|---|---|---|
| glm | bare | 71 | 321 | 28% | 26% |
| glm | panel | 64 | 296 | 24% | 30% |
| glm | skill | 35 | 191 | 0% | 26% |

# LLM judge (glm) vs code grader, top mode

Judged: 216 replies (0 judge errors). Agreement: 196/216 = 91%

- code pass, judge pass: 88
- code fail, judge fail: 108
- code fail, judge pass (code stricter): 17
- code pass, judge fail (judge stricter): 3

| model | condition | judge pass | code pass | n |
|---|---|---|---|---|
| deepseek | bare | 17% | 17% | 24 |
| deepseek | panel | 29% | 17% | 24 |
| deepseek | skill | 96% | 83% | 24 |
| glm | bare | 25% | 25% | 24 |
| glm | panel | 29% | 21% | 24 |
| glm | skill | 96% | 75% | 24 |
| kimi | bare | 33% | 25% | 24 |
| kimi | panel | 29% | 29% | 24 |
| kimi | skill | 83% | 88% | 24 |

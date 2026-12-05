# LLM judge (qwen) vs code grader, top mode

Judged: 287 replies (1 judge errors). Agreement: 255/287 = 89%

- code pass, judge pass: 89
- code fail, judge fail: 166
- code fail, judge pass (code stricter): 13
- code pass, judge fail (judge stricter): 19

| model | condition | judge pass | code pass | n |
|---|---|---|---|---|
| deepseek | bare | 12% | 17% | 24 |
| deepseek | panel | 21% | 17% | 24 |
| deepseek | skill | 88% | 83% | 24 |
| glm | bare | 17% | 25% | 24 |
| glm | panel | 12% | 21% | 24 |
| glm | skill | 88% | 75% | 24 |
| kimi | bare | 29% | 25% | 24 |
| kimi | panel | 25% | 29% | 24 |
| kimi | skill | 88% | 88% | 24 |
| qwen | bare | 4% | 12% | 24 |
| qwen | panel | 0% | 12% | 24 |
| qwen | skill | 43% | 48% | 23 |

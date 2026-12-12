# Example explanations (sdqnprmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=645s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 17 / W 6. Why: the north approach (0 car(s) queued) pushes towards East-West (+10.66); the east approach (17 car(s) queued) pushes towards East-West (+9.80); the current phase (North-South green) pushes towards North-South (-6.03). (score +18.50)
- **rush demand, t=2580s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 2 / W 7. Why: the north approach (0 car(s) queued) pushes towards East-West (+14.81); the current phase (North-South green) pushes towards North-South (-4.98); the east approach (2 car(s) queued) pushes towards North-South (-3.07). (score +10.20)
- **rush demand, t=2925s** - A0: switches to East-West green (now North-South). Queued cars N 1 / S 0 / E 3 / W 3. Why: the north approach (1 car(s) queued) pushes towards East-West (+3.06); the south approach (0 car(s) queued) pushes towards East-West (+2.03); the current phase (North-South green) pushes towards North-South (-1.10). (score +6.62)
- **rush demand, t=1770s** - A0: switches to North-South green (now East-West). Queued cars N 3 / S 2 / E 0 / W 5. Why: the north approach (3 car(s) queued) pushes towards North-South (-6.24); the east approach (0 car(s) queued) pushes towards North-South (-4.38); the west approach (5 car(s) queued) pushes towards North-South (-1.73). (score -10.59)
- **uneven demand, t=1080s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 3 / E 0 / W 3. Why: the west approach (3 car(s) queued) pushes towards East-West (+3.35); the east approach (0 car(s) queued) pushes towards North-South (-1.84); the south approach (3 car(s) queued) pushes towards North-South (-1.18). (score +2.20)
- **uneven demand, t=840s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 0 / E 0 / W 5. Why: the north approach (1 car(s) queued) pushes towards East-West (+7.04); the east approach (0 car(s) queued) pushes towards North-South (-4.64); the current phase (East-West green) pushes towards East-West (+2.40). (score +7.96)
- **uneven demand, t=420s** - A0: keeps East-West green (now East-West). Queued cars N 9 / S 0 / E 0 / W 1. Why: the north approach (9 car(s) queued) pushes towards North-South (-10.59); the west approach (1 car(s) queued) pushes towards East-West (+6.00); the current phase (East-West green) pushes towards East-West (+2.78). (score +2.74)
- **uneven demand, t=1695s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 2 / E 0 / W 7. Why: the west approach (7 car(s) queued) pushes towards East-West (+2.47); the current phase (East-West green) pushes towards East-West (+2.39); the north approach (2 car(s) queued) pushes towards East-West (+1.97). (score +5.75)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=645s** (queued cars N/S/E/W = 0/0/17/6): If the north queue had been 6 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2580s** (queued cars N/S/E/W = 0/0/2/7): If the north queue had been 4 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2925s** (queued cars N/S/E/W = 1/0/3/3): If the north queue had been 2 instead of 1 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1770s** (queued cars N/S/E/W = 3/2/0/5): If the east queue had been 1 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=1080s** (queued cars N/S/E/W = 3/3/0/3): If the south queue had been 4 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=840s** (queued cars N/S/E/W = 1/0/0/5): If the north queue had been 4 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=420s** (queued cars N/S/E/W = 9/0/0/1): If the west queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=1695s** (queued cars N/S/E/W = 2/2/0/7): If the north queue had been 4 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 79% | 79% | 81% | 70% |
| A1 | 76% | 76% | 100% | 70% |
| B0 | 81% | 81% | n/a | 69% |
| B1 | 77% | 75% | 86% | 62% |

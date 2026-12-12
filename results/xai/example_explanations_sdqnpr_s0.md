# Example explanations (sdqnpr_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=1215s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 0 / W 7. Why: the west approach (7 car(s) queued) pushes towards East-West (+3.89); the north approach (0 car(s) queued) pushes towards East-West (+3.80); the south approach (0 car(s) queued) pushes towards East-West (+1.63). (score +12.13)
- **rush demand, t=2325s** - A0: switches to North-South green (now East-West). Queued cars N 6 / S 2 / E 0 / W 4. Why: the north approach (6 car(s) queued) pushes towards North-South (-3.03); the south approach (2 car(s) queued) pushes towards North-South (-2.73); the east approach (0 car(s) queued) pushes towards North-South (-1.72). (score -3.35)
- **rush demand, t=2970s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 4 / W 7. Why: the east approach (4 car(s) queued) pushes towards East-West (+5.35); the north approach (0 car(s) queued) pushes towards East-West (+4.25); the west approach (7 car(s) queued) pushes towards East-West (+1.99). (score +14.86)
- **rush demand, t=1845s** - A0: switches to East-West green (now North-South). Queued cars N 2 / S 0 / E 1 / W 7. Why: the west approach (7 car(s) queued) pushes towards East-West (+4.38); the north approach (2 car(s) queued) pushes towards North-South (-3.16); the east approach (1 car(s) queued) pushes towards East-West (+2.95). (score +7.25)
- **uneven demand, t=2325s** - A0: keeps East-West green (now East-West). Queued cars N 6 / S 1 / E 0 / W 1. Why: the north approach (6 car(s) queued) pushes towards North-South (-2.33); the east approach (0 car(s) queued) pushes towards North-South (-1.94); the current phase (East-West green) pushes towards East-West (+1.08). (score +0.66)
- **uneven demand, t=2265s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 0 / E 0 / W 5. Why: the north approach (1 car(s) queued) pushes towards East-West (+2.53); the west approach (5 car(s) queued) pushes towards East-West (+1.49); the east approach (0 car(s) queued) pushes towards North-South (-1.24). (score +6.49)
- **uneven demand, t=2265s** - A0: keeps East-West green (now East-West). Queued cars N 4 / S 1 / E 1 / W 0. Why: the west approach (0 car(s) queued) pushes towards North-South (-1.65); the north approach (4 car(s) queued) pushes towards North-South (-1.29); the current phase (East-West green) pushes towards East-West (+0.96). (score +2.16)
- **uneven demand, t=105s** - A0: keeps East-West green (now East-West). Queued cars N 7 / S 1 / E 0 / W 0. Why: the west approach (0 car(s) queued) pushes towards East-West (+3.90); the north approach (7 car(s) queued) pushes towards North-South (-2.46); the current phase (East-West green) pushes towards East-West (+1.35). (score +4.72)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=1215s** (queued cars N/S/E/W = 0/0/0/7): If the north queue had been 11 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2325s** (queued cars N/S/E/W = 6/2/0/4): If the south queue had been 0 instead of 2 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=2970s** (queued cars N/S/E/W = 0/0/4/7): If the north queue had been 17 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1845s** (queued cars N/S/E/W = 2/0/1/7): If the east queue had been 6 instead of 1 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=2325s** (queued cars N/S/E/W = 6/1/0/1): If the south queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2265s** (queued cars N/S/E/W = 1/0/0/5): If the north queue had been 5 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2265s** (queued cars N/S/E/W = 4/1/1/0): If the west queue had been 1 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=105s** (queued cars N/S/E/W = 7/1/0/0): If the west queue had been 1 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 81% | 81% | 100% | 69% |
| A1 | 77% | 77% | 100% | 67% |
| B0 | 75% | 75% | n/a | 60% |
| B1 | 75% | 74% | 100% | 58% |

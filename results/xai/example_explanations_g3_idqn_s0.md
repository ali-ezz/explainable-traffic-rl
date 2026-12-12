# Example explanations (g3_idqn_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **uneven demand, t=3510s** - A0: switches to North-South green (now East-West). Queued cars N 2 / S 0 / E 29 / W 33. Why: the west approach (33 car(s) queued) pushes towards North-South (-0.82); the south approach (0 car(s) queued) pushes towards North-South (-0.47); the east approach (29 car(s) queued) pushes towards North-South (-0.11). (score -1.33)
- **uneven demand, t=240s** - A0: switches to North-South green (now East-West). Queued cars N 4 / S 1 / E 0 / W 3. Why: the south approach (1 car(s) queued) pushes towards North-South (-1.24); the west approach (3 car(s) queued) pushes towards East-West (+1.09); the east approach (0 car(s) queued) pushes towards North-South (-0.57). (score -0.12)
- **uneven demand, t=2745s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 53 / W 53. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.78); the west approach (53 car(s) queued) pushes towards North-South (-0.60); the south approach (0 car(s) queued) pushes towards North-South (-0.36). (score -0.03)
- **rush demand, t=3105s** - A0: switches to East-West green (now North-South). Queued cars N 30 / S 53 / E 6 / W 23. Why: the south approach (53 car(s) queued) pushes towards East-West (+1.43); the north approach (30 car(s) queued) pushes towards North-South (-0.90); the east approach (6 car(s) queued) pushes towards North-South (-0.57). (score +0.58)
- **uneven demand, t=2235s** - A0: keeps North-South green (now North-South). Queued cars N 0 / S 0 / E 53 / W 53. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.46); the south approach (0 car(s) queued) pushes towards North-South (-0.43); the west approach (53 car(s) queued) pushes towards North-South (-0.42). (score -0.11)
- **rush demand, t=1695s** - A0: keeps North-South green (now North-South). Queued cars N 21 / S 53 / E 8 / W 31. Why: the west approach (31 car(s) queued) pushes towards North-South (-1.33); the north approach (21 car(s) queued) pushes towards North-South (-0.95); the east approach (8 car(s) queued) pushes towards North-South (-0.82). (score -1.79)
- **uneven demand, t=3285s** - A0: keeps North-South green (now North-South). Queued cars N 0 / S 0 / E 52 / W 53. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.67); the west approach (53 car(s) queued) pushes towards North-South (-0.60); the south approach (0 car(s) queued) pushes towards North-South (-0.40). (score -0.10)
- **uneven demand, t=1875s** - A0: keeps North-South green (now North-South). Queued cars N 0 / S 0 / E 53 / W 53. Why: the west approach (53 car(s) queued) pushes towards North-South (-0.62); the north approach (0 car(s) queued) pushes towards East-West (+0.49); the south approach (0 car(s) queued) pushes towards North-South (-0.35). (score -0.03)

## Counterfactual explanations of the same kind of decisions

- **uneven demand, t=3510s** (queued cars N/S/E/W = 2/0/29/33): If the west queue had been 13 instead of 33 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=240s** (queued cars N/S/E/W = 4/1/0/3): If the north queue had been 2 instead of 4 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=2745s** (queued cars N/S/E/W = 0/0/53/53): If the west queue had been 26 instead of 53 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **rush demand, t=3105s** (queued cars N/S/E/W = 30/53/6/23): If the south queue had been 26 instead of 53 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=2235s** (queued cars N/S/E/W = 0/0/53/53): If the west queue had been 26 instead of 53 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **rush demand, t=1695s** (queued cars N/S/E/W = 21/53/8/31): If the west queue had been 25 instead of 31 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **uneven demand, t=3285s** (queued cars N/S/E/W = 0/0/52/53): If the east queue had been 26 instead of 52 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **uneven demand, t=1875s** (queued cars N/S/E/W = 0/0/53/53): If the west queue had been 26 instead of 53 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 34% | 38% | 9% | 52% |
| A1 | 78% | 79% | 77% | 61% |
| A2 | 53% | 51% | 62% | 54% |
| B0 | 96% | 97% | 93% | 62% |
| B1 | 100% | 100% | 100% | 64% |
| B2 | 79% | 83% | 27% | 71% |
| C0 | 71% | 63% | 96% | 57% |
| C1 | 68% | 69% | 0% | 64% |
| C2 | 93% | 99% | 68% | 72% |

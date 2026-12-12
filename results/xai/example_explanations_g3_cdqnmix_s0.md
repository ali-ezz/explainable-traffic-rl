# Example explanations (g3_cdqnmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **uneven demand, t=2415s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 9 / W 14. Why: the west approach (14 car(s) queued) pushes towards East-West (+0.46); the east approach (9 car(s) queued) pushes towards East-West (+0.23); the north approach (0 car(s) queued) pushes towards East-West (+0.20). (score +1.09)
- **rush demand, t=2055s** - A0: switches to North-South green (now East-West). Queued cars N 16 / S 1 / E 0 / W 1. Why: the north approach (16 car(s) queued) pushes towards North-South (-0.54); the current phase (East-West green) pushes towards North-South (-0.10); the east approach (0 car(s) queued) pushes towards North-South (-0.06). (score -0.77)
- **uneven demand, t=960s** - A0: switches to North-South green (now East-West). Queued cars N 8 / S 1 / E 0 / W 1. Why: the north approach (8 car(s) queued) pushes towards North-South (-0.14); the current phase (East-West green) pushes towards North-South (-0.09); the east approach (0 car(s) queued) pushes towards North-South (-0.08). (score -0.32)
- **rush demand, t=1380s** - A0: switches to North-South green (now East-West). Queued cars N 17 / S 2 / E 0 / W 0. Why: the north approach (17 car(s) queued) pushes towards North-South (-0.58); the south approach (2 car(s) queued) pushes towards North-South (-0.12); the current phase (East-West green) pushes towards North-South (-0.09). (score -0.85)
- **uneven demand, t=1140s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 1 / E 0 / W 7. Why: the west approach (7 car(s) queued) pushes towards East-West (+0.21); the east approach (0 car(s) queued) pushes towards North-South (-0.11); the current phase (East-West green) pushes towards North-South (-0.09). (score +0.03)
- **rush demand, t=2790s** - A0: keeps North-South green (now North-South). Queued cars N 7 / S 1 / E 1 / W 2. Why: the north approach (7 car(s) queued) pushes towards North-South (-0.06); the west approach (2 car(s) queued) pushes towards North-South (-0.06); the east approach (1 car(s) queued) pushes towards North-South (-0.04). (score -0.05)
- **uneven demand, t=3300s** - A0: keeps East-West green (now East-West). Queued cars N 7 / S 0 / E 0 / W 3. Why: the west approach (3 car(s) queued) pushes towards East-West (+0.16); the north approach (7 car(s) queued) pushes towards North-South (-0.11); the east approach (0 car(s) queued) pushes towards North-South (-0.02). (score +0.04)
- **uneven demand, t=900s** - A0: keeps East-West green (now East-West). Queued cars N 6 / S 1 / E 0 / W 0. Why: the west approach (0 car(s) queued) pushes towards East-West (+0.25); the north approach (6 car(s) queued) pushes towards North-South (-0.08); the east approach (0 car(s) queued) pushes towards North-South (-0.06). (score +0.16)

## Counterfactual explanations of the same kind of decisions

- **uneven demand, t=2415s** (queued cars N/S/E/W = 0/0/9/14): If the south queue had been 24 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2055s** (queued cars N/S/E/W = 16/1/0/1): If the west queue had been 5 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=960s** (queued cars N/S/E/W = 8/1/0/1): If the west queue had been 2 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1380s** (queued cars N/S/E/W = 17/2/0/0): If the neighbour east queue (fraction of lane) had been 0.6 instead of 0.0, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=1140s** (queued cars N/S/E/W = 3/1/0/7): If the north queue had been 4 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **rush demand, t=2790s** (queued cars N/S/E/W = 7/1/1/2): If the east queue had been 2 instead of 1 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **uneven demand, t=3300s** (queued cars N/S/E/W = 7/0/0/3): If the south queue had been 1 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=900s** (queued cars N/S/E/W = 6/1/0/0): If the west queue had been 1 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 96% | 95% | 100% | 81% |
| A1 | 99% | 99% | 100% | 80% |
| A2 | 93% | 93% | n/a | 78% |
| B0 | 100% | 100% | n/a | 85% |
| B1 | 100% | 100% | n/a | 73% |
| B2 | 99% | 99% | 100% | 77% |
| C0 | 100% | 100% | n/a | 77% |
| C1 | 100% | 100% | n/a | 82% |
| C2 | 98% | 99% | 88% | 77% |

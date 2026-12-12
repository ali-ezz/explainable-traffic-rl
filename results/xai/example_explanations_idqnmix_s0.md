# Example explanations (idqnmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=3300s** - A0: switches to North-South green (now East-West). Queued cars N 9 / S 4 / E 0 / W 4. Why: the north approach (9 car(s) queued) pushes towards North-South (-0.22); the south approach (4 car(s) queued) pushes towards North-South (-0.20); the current phase (East-West green) pushes towards North-South (-0.16). (score -0.65)
- **rush demand, t=2355s** - A0: switches to North-South green (now East-West). Queued cars N 7 / S 0 / E 1 / W 5. Why: the north approach (7 car(s) queued) pushes towards North-South (-0.14); the east approach (1 car(s) queued) pushes towards North-South (-0.13); the current phase (East-West green) pushes towards North-South (-0.09). (score -0.19)
- **rush demand, t=2415s** - A0: switches to North-South green (now East-West). Queued cars N 11 / S 1 / E 4 / W 5. Why: the current phase (East-West green) pushes towards North-South (-0.25); the north approach (11 car(s) queued) pushes towards North-South (-0.23); the west approach (5 car(s) queued) pushes towards North-South (-0.11). (score -0.36)
- **rush demand, t=1860s** - A0: switches to North-South green (now East-West). Queued cars N 12 / S 1 / E 2 / W 3. Why: the north approach (12 car(s) queued) pushes towards North-South (-0.32); the current phase (East-West green) pushes towards North-South (-0.21); the west approach (3 car(s) queued) pushes towards North-South (-0.08). (score -0.51)
- **uneven demand, t=2955s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 2 / E 0 / W 4. Why: the north approach (1 car(s) queued) pushes towards East-West (+0.17); the south approach (2 car(s) queued) pushes towards North-South (-0.10); the east approach (0 car(s) queued) pushes towards North-South (-0.06). (score +0.02)
- **uneven demand, t=2520s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 1 / E 0 / W 4. Why: the east approach (0 car(s) queued) pushes towards East-West (+0.16); the south approach (1 car(s) queued) pushes towards East-West (+0.05); the west approach (4 car(s) queued) pushes towards East-West (+0.02). (score +0.32)
- **uneven demand, t=1410s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 3 / E 0 / W 2. Why: the north approach (1 car(s) queued) pushes towards East-West (+0.21); the south approach (3 car(s) queued) pushes towards North-South (-0.15); the east approach (0 car(s) queued) pushes towards North-South (-0.07). (score +0.03)
- **uneven demand, t=435s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 0 / E 4 / W 1. Why: the north approach (1 car(s) queued) pushes towards East-West (+0.18); the south approach (0 car(s) queued) pushes towards East-West (+0.06); the west approach (1 car(s) queued) pushes towards East-West (+0.05). (score +0.42)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=3300s** (queued cars N/S/E/W = 9/4/0/4): If the west queue had been 12 instead of 4 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=2355s** (queued cars N/S/E/W = 7/0/1/5): If the east queue had been 0 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=2415s** (queued cars N/S/E/W = 11/1/4/5): If the south queue had been 3 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1860s** (queued cars N/S/E/W = 12/1/2/3): If the south queue had been 3 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=2955s** (queued cars N/S/E/W = 1/2/0/4): If the north queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2520s** (queued cars N/S/E/W = 3/1/0/4): If the east queue had been 3 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=1410s** (queued cars N/S/E/W = 1/3/0/2): If the south queue had been 4 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=435s** (queued cars N/S/E/W = 1/0/4/1): If the east queue had been 7 instead of 4 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 94% | 95% | 72% | 78% |
| A1 | 96% | 98% | 58% | 90% |
| B0 | 100% | 100% | n/a | 90% |
| B1 | 94% | 99% | 75% | 72% |

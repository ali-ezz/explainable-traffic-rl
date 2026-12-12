# Example explanations (cdqnprmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=600s** - A0: switches to North-South green (now East-West). Queued cars N 21 / S 11 / E 8 / W 1. Why: the neighbouring intersections' queues push towards North-South (-8.85); the east approach (8 car(s) queued) pushes towards East-West (+4.82); the south approach (11 car(s) queued) pushes towards North-South (-4.22). (score -8.51)
- **rush demand, t=2220s** - A0: switches to East-West green (now North-South). Queued cars N 18 / S 0 / E 0 / W 5. Why: the north approach (18 car(s) queued) pushes towards East-West (+6.64); the neighbouring intersections' queues push towards North-South (-4.69); the current phase (North-South green) pushes towards East-West (+3.80). (score +13.87)
- **rush demand, t=2295s** - A0: switches to East-West green (now North-South). Queued cars N 23 / S 0 / E 2 / W 4. Why: the north approach (23 car(s) queued) pushes towards East-West (+4.57); the current phase (North-South green) pushes towards East-West (+4.39); the neighbouring intersections' queues push towards North-South (-4.25). (score +14.59)
- **rush demand, t=960s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 6 / W 4. Why: the west approach (4 car(s) queued) pushes towards East-West (+4.84); the neighbouring intersections' queues push towards North-South (-4.12); the south approach (0 car(s) queued) pushes towards East-West (+3.89). (score +12.27)
- **uneven demand, t=1050s** - A0: keeps East-West green (now East-West). Queued cars N 6 / S 2 / E 0 / W 1. Why: the neighbouring intersections' queues push towards North-South (-8.59); the north approach (6 car(s) queued) pushes towards North-South (-4.13); the south approach (2 car(s) queued) pushes towards East-West (+3.57). (score +0.87)
- **uneven demand, t=840s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 1 / E 0 / W 6. Why: the west approach (6 car(s) queued) pushes towards East-West (+7.09); the south approach (1 car(s) queued) pushes towards East-West (+5.61); the neighbouring intersections' queues push towards North-South (-5.53). (score +13.53)
- **uneven demand, t=825s** - A0: keeps East-West green (now East-West). Queued cars N 8 / S 3 / E 0 / W 3. Why: the neighbouring intersections' queues push towards North-South (-8.38); the west approach (3 car(s) queued) pushes towards East-West (+6.56); the north approach (8 car(s) queued) pushes towards North-South (-5.64). (score +0.95)
- **uneven demand, t=2220s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 0 / E 0 / W 5. Why: the neighbouring intersections' queues push towards North-South (-8.92); the west approach (5 car(s) queued) pushes towards East-West (+5.33); the south approach (0 car(s) queued) pushes towards East-West (+5.16). (score +7.58)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=600s** (queued cars N/S/E/W = 21/11/8/1): If the west queue had been 3 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=2220s** (queued cars N/S/E/W = 18/0/0/5): If the neighbour west queue (fraction of lane) had been 0.1 instead of 0.0, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2295s** (queued cars N/S/E/W = 23/0/2/4): If the neighbour west queue (fraction of lane) had been 0.1 instead of 0.0, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=960s** (queued cars N/S/E/W = 0/0/6/4): If the neighbour east queue (fraction of lane) had been 0.25 instead of 0.03, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=1050s** (queued cars N/S/E/W = 6/2/0/1): If the south queue had been 3 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=840s** (queued cars N/S/E/W = 1/1/0/6): If the south queue had been 4 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=825s** (queued cars N/S/E/W = 8/3/0/3): If the south queue had been 4 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2220s** (queued cars N/S/E/W = 3/0/0/5): If the west queue had been 2 instead of 5 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 67% | 69% | 41% | 62% |
| A1 | 76% | 77% | 45% | 69% |
| B0 | 70% | 70% | 100% | 59% |
| B1 | 75% | 73% | 100% | 57% |

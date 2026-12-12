# Example explanations (cdqnmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=3510s** - A0: switches to East-West green (now North-South). Queued cars N 4 / S 0 / E 4 / W 3. Why: the north approach (4 car(s) queued) pushes towards North-South (-0.11); the current phase (North-South green) pushes towards East-West (+0.09); the west approach (3 car(s) queued) pushes towards North-South (-0.08). (score +0.02)
- **rush demand, t=2625s** - A0: switches to North-South green (now East-West). Queued cars N 6 / S 3 / E 0 / W 0. Why: the west approach (0 car(s) queued) pushes towards North-South (-0.13); the current phase (East-West green) pushes towards North-South (-0.12); the north approach (6 car(s) queued) pushes towards North-South (-0.10). (score -0.38)
- **rush demand, t=2685s** - A0: switches to North-South green (now East-West). Queued cars N 8 / S 3 / E 0 / W 0. Why: the north approach (8 car(s) queued) pushes towards North-South (-0.18); the west approach (0 car(s) queued) pushes towards North-South (-0.16); the current phase (East-West green) pushes towards North-South (-0.11). (score -0.51)
- **rush demand, t=2205s** - A0: switches to North-South green (now East-West). Queued cars N 16 / S 2 / E 0 / W 2. Why: the north approach (16 car(s) queued) pushes towards North-South (-0.33); the current phase (East-West green) pushes towards North-South (-0.05); the east approach (0 car(s) queued) pushes towards North-South (-0.03). (score -0.39)
- **uneven demand, t=2850s** - A0: keeps East-West green (now East-West). Queued cars N 0 / S 2 / E 1 / W 3. Why: the current phase (East-West green) pushes towards North-South (-0.17); the north approach (0 car(s) queued) pushes towards East-West (+0.12); the east approach (1 car(s) queued) pushes towards North-South (-0.01). (score +0.02)
- **uneven demand, t=2505s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 0 / E 1 / W 3. Why: the current phase (East-West green) pushes towards North-South (-0.12); the west approach (3 car(s) queued) pushes towards East-West (+0.10); the south approach (0 car(s) queued) pushes towards East-West (+0.02). (score +0.06)
- **uneven demand, t=2025s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 2 / E 0 / W 5. Why: the west approach (5 car(s) queued) pushes towards East-West (+0.17); the current phase (East-West green) pushes towards East-West (+0.10); the neighbouring intersections' queues push towards East-West (+0.09). (score +0.46)
- **uneven demand, t=255s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 1 / E 0 / W 5. Why: the east approach (0 car(s) queued) pushes towards East-West (+0.23); the west approach (5 car(s) queued) pushes towards East-West (+0.20); the north approach (2 car(s) queued) pushes towards East-West (+0.12). (score +0.69)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=3510s** (queued cars N/S/E/W = 4/0/4/3): If the north queue had been 7 instead of 4 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2625s** (queued cars N/S/E/W = 6/3/0/0): If the south queue had been 0 instead of 3 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=2685s** (queued cars N/S/E/W = 8/3/0/0): If the neighbour south queue (fraction of lane) had been 0.65 instead of 0.0, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=2205s** (queued cars N/S/E/W = 16/2/0/2): If the west queue had been 4 instead of 2 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=2850s** (queued cars N/S/E/W = 0/2/1/3): If the east queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2505s** (queued cars N/S/E/W = 3/0/1/3): If the east queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2025s** (queued cars N/S/E/W = 1/2/0/5): If the south queue had been 4 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=255s** (queued cars N/S/E/W = 2/1/0/5): If the west queue had been 3 instead of 5 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 98% | 98% | 95% | 82% |
| A1 | 96% | 96% | 93% | 85% |
| B0 | 100% | 100% | 100% | 91% |
| B1 | 96% | 99% | 79% | 83% |

# Example explanations (sdqnmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=750s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 9 / W 4. Why: the east approach (9 car(s) queued) pushes towards East-West (+0.20); the current phase (North-South green) pushes towards East-West (+0.20); the north approach (0 car(s) queued) pushes towards East-West (+0.12). (score +0.74)
- **rush demand, t=2970s** - A0: switches to North-South green (now East-West). Queued cars N 3 / S 1 / E 0 / W 3. Why: the current phase (East-West green) pushes towards North-South (-0.07); the south approach (1 car(s) queued) pushes towards North-South (-0.03); the north approach (3 car(s) queued) pushes towards North-South (-0.02). (score -0.03)
- **rush demand, t=3555s** - A0: switches to North-South green (now East-West). Queued cars N 12 / S 2 / E 0 / W 0. Why: the north approach (12 car(s) queued) pushes towards North-South (-0.56); the west approach (0 car(s) queued) pushes towards North-South (-0.28); the current phase (East-West green) pushes towards North-South (-0.15). (score -0.94)
- **rush demand, t=120s** - A0: switches to East-West green (now North-South). Queued cars N 3 / S 0 / E 4 / W 2. Why: the current phase (North-South green) pushes towards East-West (+0.10); the north approach (3 car(s) queued) pushes towards East-West (+0.07); the east approach (4 car(s) queued) pushes towards East-West (+0.06). (score +0.37)
- **uneven demand, t=2490s** - A0: keeps East-West green (now East-West). Queued cars N 4 / S 2 / E 1 / W 3. Why: the west approach (3 car(s) queued) pushes towards East-West (+0.17); the current phase (East-West green) pushes towards North-South (-0.08); the north approach (4 car(s) queued) pushes towards North-South (-0.07). (score +0.10)
- **uneven demand, t=2430s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 1 / E 1 / W 6. Why: the current phase (East-West green) pushes towards North-South (-0.10); the west approach (6 car(s) queued) pushes towards East-West (+0.08); the east approach (1 car(s) queued) pushes towards East-West (+0.05). (score +0.16)
- **uneven demand, t=2430s** - A0: keeps East-West green (now East-West). Queued cars N 0 / S 2 / E 1 / W 8. Why: the current phase (East-West green) pushes towards North-South (-0.20); the west approach (8 car(s) queued) pushes towards East-West (+0.16); the south approach (2 car(s) queued) pushes towards North-South (-0.13). (score +0.04)
- **uneven demand, t=675s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 0 / E 0 / W 7. Why: the west approach (7 car(s) queued) pushes towards East-West (+0.34); the east approach (0 car(s) queued) pushes towards East-West (+0.12); the south approach (0 car(s) queued) pushes towards East-West (+0.10). (score +0.64)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=750s** (queued cars N/S/E/W = 0/0/9/4): If the west queue had been 19 instead of 4 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2970s** (queued cars N/S/E/W = 3/1/0/3): If the west queue had been 4 instead of 3 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=3555s** (queued cars N/S/E/W = 12/2/0/0): If the east queue had been 22 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=120s** (queued cars N/S/E/W = 3/0/4/2): If the north queue had been 7 instead of 3 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=2490s** (queued cars N/S/E/W = 4/2/1/3): If the east queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2430s** (queued cars N/S/E/W = 3/1/1/6): If the north queue had been 5 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2430s** (queued cars N/S/E/W = 0/2/1/8): If the south queue had been 3 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=675s** (queued cars N/S/E/W = 3/0/0/7): If the north queue had been 9 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 95% | 95% | 93% | 76% |
| A1 | 96% | 97% | 75% | 81% |
| B0 | 99% | 99% | n/a | 75% |
| B1 | 96% | 97% | 88% | 68% |

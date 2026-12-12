# Example explanations (g3_sdqnmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **uneven demand, t=1980s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 4 / W 4. Why: the current phase (North-South green) pushes towards East-West (+0.19); the north approach (0 car(s) queued) pushes towards East-West (+0.12); the east approach (4 car(s) queued) pushes towards East-West (+0.09). (score +0.50)
- **rush demand, t=3450s** - A0: switches to East-West green (now North-South). Queued cars N 3 / S 0 / E 6 / W 6. Why: the east approach (6 car(s) queued) pushes towards East-West (+0.13); the west approach (6 car(s) queued) pushes towards East-West (+0.13); the current phase (North-South green) pushes towards East-West (+0.12). (score +0.45)
- **uneven demand, t=1065s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 2 / W 13. Why: the west approach (13 car(s) queued) pushes towards East-West (+0.77); the north approach (0 car(s) queued) pushes towards East-West (+0.21); the current phase (North-South green) pushes towards North-South (-0.05). (score +1.02)
- **rush demand, t=3225s** - A0: switches to North-South green (now East-West). Queued cars N 10 / S 2 / E 1 / W 0. Why: the north approach (10 car(s) queued) pushes towards North-South (-0.18); the west approach (0 car(s) queued) pushes towards North-South (-0.13); the south approach (2 car(s) queued) pushes towards North-South (-0.11). (score -0.40)
- **uneven demand, t=1320s** - A0: keeps East-West green (now East-West). Queued cars N 4 / S 2 / E 0 / W 4. Why: the west approach (4 car(s) queued) pushes towards East-West (+0.07); the south approach (2 car(s) queued) pushes towards North-South (-0.06); the north approach (4 car(s) queued) pushes towards North-South (-0.03). (score +0.04)
- **uneven demand, t=2370s** - A0: keeps East-West green (now East-West). Queued cars N 6 / S 1 / E 4 / W 5. Why: the current phase (East-West green) pushes towards North-South (-0.08); the west approach (5 car(s) queued) pushes towards East-West (+0.07); the north approach (6 car(s) queued) pushes towards North-South (-0.05). (score +0.00)
- **uneven demand, t=975s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 2 / E 0 / W 12. Why: the west approach (12 car(s) queued) pushes towards East-West (+1.14); the east approach (0 car(s) queued) pushes towards East-West (+0.27); the north approach (1 car(s) queued) pushes towards East-West (+0.18). (score +1.68)
- **uneven demand, t=1200s** - A0: keeps East-West green (now East-West). Queued cars N 8 / S 0 / E 0 / W 4. Why: the west approach (4 car(s) queued) pushes towards East-West (+0.14); the north approach (8 car(s) queued) pushes towards North-South (-0.08); the current phase (East-West green) pushes towards North-South (-0.06). (score +0.08)

## Counterfactual explanations of the same kind of decisions

- **uneven demand, t=1980s** (queued cars N/S/E/W = 0/0/4/4): If the south queue had been 16 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=3450s** (queued cars N/S/E/W = 3/0/6/6): If the north queue had been 20 instead of 3 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=1065s** (queued cars N/S/E/W = 0/0/2/13): If the south queue had been 9 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=3225s** (queued cars N/S/E/W = 10/2/1/0): If the west queue had been 9 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=1320s** (queued cars N/S/E/W = 4/2/0/4): If the north queue had been 6 instead of 4 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2370s** (queued cars N/S/E/W = 6/1/4/5): If the south queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=975s** (queued cars N/S/E/W = 1/2/0/12): If the south queue had been 9 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=1200s** (queued cars N/S/E/W = 8/0/0/4): If the south queue had been 1 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 95% | 95% | 92% | 81% |
| A1 | 99% | 100% | 60% | 91% |
| A2 | 98% | 99% | 33% | 95% |
| B0 | 100% | 100% | n/a | 88% |
| B1 | 100% | 100% | 100% | 84% |
| B2 | 99% | 99% | 92% | 80% |
| C0 | 100% | 100% | 0% | 90% |
| C1 | 100% | 100% | 100% | 87% |
| C2 | 97% | 98% | 84% | 79% |

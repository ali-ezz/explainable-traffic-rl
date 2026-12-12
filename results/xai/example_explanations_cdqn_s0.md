# Example explanations (cdqn_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=1485s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 7 / W 5. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.20); the east approach (7 car(s) queued) pushes towards East-West (+0.08); the south approach (0 car(s) queued) pushes towards East-West (+0.07). (score +0.47)
- **rush demand, t=1515s** - A0: switches to North-South green (now East-West). Queued cars N 7 / S 4 / E 0 / W 0. Why: the west approach (0 car(s) queued) pushes towards North-South (-0.16); the north approach (7 car(s) queued) pushes towards North-South (-0.14); the east approach (0 car(s) queued) pushes towards North-South (-0.11). (score -0.42)
- **rush demand, t=1770s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 10 / W 12. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.20); the current phase (North-South green) pushes towards East-West (+0.05); the east approach (10 car(s) queued) pushes towards North-South (-0.04). (score +0.31)
- **rush demand, t=1050s** - A0: switches to East-West green (now North-South). Queued cars N 1 / S 1 / E 2 / W 2. Why: the west approach (2 car(s) queued) pushes towards North-South (-0.12); the north approach (1 car(s) queued) pushes towards East-West (+0.06); the neighbouring intersections' queues push towards East-West (+0.04). (score +0.08)
- **uneven demand, t=1725s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 4 / E 0 / W 7. Why: the east approach (0 car(s) queued) pushes towards North-South (-0.12); the west approach (7 car(s) queued) pushes towards East-West (+0.09); the south approach (4 car(s) queued) pushes towards North-South (-0.09). (score +0.01)
- **uneven demand, t=1260s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 2 / E 0 / W 9. Why: the east approach (0 car(s) queued) pushes towards North-South (-0.20); the south approach (2 car(s) queued) pushes towards East-West (+0.17); the west approach (9 car(s) queued) pushes towards East-West (+0.17). (score +0.34)
- **uneven demand, t=960s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 2 / E 0 / W 9. Why: the south approach (2 car(s) queued) pushes towards East-West (+0.08); the east approach (0 car(s) queued) pushes towards North-South (-0.05); the current phase (East-West green) pushes towards North-South (-0.05). (score +0.14)
- **uneven demand, t=2490s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 2 / E 3 / W 11. Why: the east approach (3 car(s) queued) pushes towards North-South (-0.32); the west approach (11 car(s) queued) pushes towards East-West (+0.23); the south approach (2 car(s) queued) pushes towards East-West (+0.05). (score +0.14)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=1485s** (queued cars N/S/E/W = 0/0/7/5): If the north queue had been 5 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1515s** (queued cars N/S/E/W = 7/4/0/0): If the neighbour east queue (fraction of lane) had been 0.25 instead of 0.03, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1770s** (queued cars N/S/E/W = 0/0/10/12): If the north queue had been 3 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1050s** (queued cars N/S/E/W = 1/1/2/2): If the north queue had been 0 instead of 1 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=1725s** (queued cars N/S/E/W = 2/4/0/7): If the north queue had been 3 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=1260s** (queued cars N/S/E/W = 3/2/0/9): If the east queue had been 2 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=960s** (queued cars N/S/E/W = 3/2/0/9): If the neighbour west queue (fraction of lane) had been 0.05 instead of 0.0, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2490s** (queued cars N/S/E/W = 3/2/3/11): If the south queue had been 1 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 90% | 92% | 80% | 75% |
| A1 | 88% | 92% | 33% | 84% |
| B0 | 99% | 99% | n/a | 87% |
| B1 | 98% | 100% | 92% | 70% |

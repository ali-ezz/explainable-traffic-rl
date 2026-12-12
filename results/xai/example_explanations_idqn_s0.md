# Example explanations (idqn_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=540s** - A0: switches to North-South green (now East-West). Queued cars N 16 / S 3 / E 4 / W 4. Why: the north approach (16 car(s) queued) pushes towards North-South (-0.77); the east approach (4 car(s) queued) pushes towards East-West (+0.36); the current phase (East-West green) pushes towards East-West (+0.22). (score -0.11)
- **rush demand, t=1740s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 8 / W 7. Why: the east approach (8 car(s) queued) pushes towards East-West (+0.47); the north approach (0 car(s) queued) pushes towards East-West (+0.41); the current phase (North-South green) pushes towards North-South (-0.18). (score +0.60)
- **rush demand, t=1800s** - A0: switches to North-South green (now East-West). Queued cars N 15 / S 2 / E 0 / W 0. Why: the north approach (15 car(s) queued) pushes towards North-South (-0.18); the east approach (0 car(s) queued) pushes towards North-South (-0.14); the west approach (0 car(s) queued) pushes towards North-South (-0.07). (score -0.25)
- **rush demand, t=840s** - A0: switches to North-South green (now East-West). Queued cars N 13 / S 5 / E 0 / W 1. Why: the north approach (13 car(s) queued) pushes towards North-South (-0.21); the east approach (0 car(s) queued) pushes towards North-South (-0.18); the south approach (5 car(s) queued) pushes towards East-West (+0.14). (score -0.05)
- **rush demand, t=1665s** - A0: keeps North-South green (now North-South). Queued cars N 1 / S 0 / E 0 / W 5. Why: the south approach (0 car(s) queued) pushes towards North-South (-0.17); the east approach (0 car(s) queued) pushes towards North-South (-0.13); the north approach (1 car(s) queued) pushes towards East-West (+0.09). (score -0.01)
- **rush demand, t=840s** - A0: keeps North-South green (now North-South). Queued cars N 9 / S 0 / E 7 / W 3. Why: the north approach (9 car(s) queued) pushes towards North-South (-0.30); the east approach (7 car(s) queued) pushes towards East-West (+0.29); the south approach (0 car(s) queued) pushes towards North-South (-0.21). (score -0.14)
- **uneven demand, t=1725s** - A0: keeps East-West green (now East-West). Queued cars N 0 / S 4 / E 0 / W 7. Why: the west approach (7 car(s) queued) pushes towards East-West (+0.18); the east approach (0 car(s) queued) pushes towards North-South (-0.08); the north approach (0 car(s) queued) pushes towards North-South (-0.07). (score +0.17)
- **uneven demand, t=720s** - A0: keeps East-West green (now East-West). Queued cars N 8 / S 5 / E 0 / W 12. Why: the west approach (12 car(s) queued) pushes towards East-West (+0.57); the east approach (0 car(s) queued) pushes towards North-South (-0.04); the north approach (8 car(s) queued) pushes towards East-West (+0.02). (score +0.75)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=540s** (queued cars N/S/E/W = 16/3/4/4): If the west queue had been 3 instead of 4 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1740s** (queued cars N/S/E/W = 0/0/8/7): If the north queue had been 11 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1800s** (queued cars N/S/E/W = 15/2/0/0): If the east queue had been 3 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=840s** (queued cars N/S/E/W = 13/5/0/1): If the south queue had been 6 instead of 5 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1665s** (queued cars N/S/E/W = 1/0/0/5): If the east queue had been 1 instead of 0 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **rush demand, t=840s** (queued cars N/S/E/W = 9/0/7/3): If the west queue had been 2 instead of 3 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **uneven demand, t=1725s** (queued cars N/S/E/W = 0/4/0/7): If the west queue had been 4 instead of 7 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=720s** (queued cars N/S/E/W = 8/5/0/12): If the west queue had been 4 instead of 12 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 82% | 83% | 67% | 76% |
| A1 | 38% | 37% | 44% | 44% |
| B0 | 66% | 69% | 0% | 69% |
| B1 | 57% | 50% | 81% | 49% |

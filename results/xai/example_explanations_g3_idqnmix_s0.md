# Example explanations (g3_idqnmix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **uneven demand, t=2880s** - A0: switches to North-South green (now East-West). Queued cars N 6 / S 0 / E 0 / W 3. Why: the north approach (6 car(s) queued) pushes towards North-South (-0.14); the current phase (East-West green) pushes towards East-West (+0.04); the south approach (0 car(s) queued) pushes towards East-West (+0.04). (score -0.14)
- **rush demand, t=1695s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 2 / W 6. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.24); the west approach (6 car(s) queued) pushes towards East-West (+0.15); the east approach (2 car(s) queued) pushes towards East-West (+0.09). (score +0.40)
- **uneven demand, t=1575s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 1 / W 6. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.28); the west approach (6 car(s) queued) pushes towards East-West (+0.15); the current phase (North-South green) pushes towards North-South (-0.11). (score +0.25)
- **rush demand, t=765s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 4 / W 3. Why: the north approach (0 car(s) queued) pushes towards East-West (+0.22); the east approach (4 car(s) queued) pushes towards East-West (+0.09); the west approach (3 car(s) queued) pushes towards East-West (+0.05). (score +0.26)
- **uneven demand, t=1875s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 0 / E 0 / W 3. Why: the south approach (0 car(s) queued) pushes towards East-West (+0.06); the north approach (3 car(s) queued) pushes towards East-West (+0.03); the current phase (East-West green) pushes towards East-West (+0.01). (score +0.07)
- **rush demand, t=945s** - A0: keeps North-South green (now North-South). Queued cars N 3 / S 0 / E 3 / W 0. Why: the west approach (0 car(s) queued) pushes towards North-South (-0.16); the current phase (North-South green) pushes towards North-South (-0.11); the north approach (3 car(s) queued) pushes towards North-South (-0.06). (score -0.34)
- **uneven demand, t=2565s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 1 / E 0 / W 3. Why: the east approach (0 car(s) queued) pushes towards East-West (+0.09); the north approach (3 car(s) queued) pushes towards East-West (+0.05); the south approach (1 car(s) queued) pushes towards North-South (-0.04). (score +0.11)
- **uneven demand, t=735s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 0 / E 0 / W 4. Why: the west approach (4 car(s) queued) pushes towards East-West (+0.22); the current phase (East-West green) pushes towards East-West (+0.09); the north approach (2 car(s) queued) pushes towards East-West (+0.06). (score +0.39)

## Counterfactual explanations of the same kind of decisions

- **uneven demand, t=2880s** (queued cars N/S/E/W = 6/0/0/3): If the west queue had been 5 instead of 3 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1695s** (queued cars N/S/E/W = 0/0/2/6): If the north queue had been 8 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=1575s** (queued cars N/S/E/W = 0/0/1/6): If the north queue had been 3 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=765s** (queued cars N/S/E/W = 0/0/4/3): If the north queue had been 7 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=1875s** (queued cars N/S/E/W = 3/0/0/3): If the south queue had been 1 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **rush demand, t=945s** (queued cars N/S/E/W = 3/0/3/0): If the north queue had been 1 instead of 3 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **uneven demand, t=2565s** (queued cars N/S/E/W = 3/1/0/3): If the west queue had been 2 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=735s** (queued cars N/S/E/W = 2/0/0/4): If the west queue had been 1 instead of 4 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 93% | 93% | 88% | 75% |
| A1 | 95% | 96% | 62% | 80% |
| A2 | 96% | 96% | 100% | 81% |
| B0 | 100% | 100% | n/a | 76% |
| B1 | 100% | 100% | n/a | 74% |
| B2 | 100% | 100% | 89% | 77% |
| C0 | 100% | 100% | 100% | 80% |
| C1 | 100% | 100% | n/a | 77% |
| C2 | 98% | 100% | 81% | 74% |

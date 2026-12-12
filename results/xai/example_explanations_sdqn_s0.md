# Example explanations (sdqn_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=765s** - A0: switches to North-South green (now East-West). Queued cars N 1 / S 5 / E 7 / W 8. Why: the east approach (7 car(s) queued) pushes towards North-South (-0.36); the north approach (1 car(s) queued) pushes towards North-South (-0.28); the west approach (8 car(s) queued) pushes towards East-West (+0.23). (score -0.20)
- **rush demand, t=1215s** - A0: switches to East-West green (now North-South). Queued cars N 4 / S 0 / E 9 / W 15. Why: the north approach (4 car(s) queued) pushes towards North-South (-0.18); the current phase (North-South green) pushes towards East-West (+0.10); the east approach (9 car(s) queued) pushes towards North-South (-0.10). (score +0.08)
- **rush demand, t=1530s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 2 / E 2 / W 5. Why: the east approach (2 car(s) queued) pushes towards North-South (-0.41); the west approach (5 car(s) queued) pushes towards East-West (+0.20); the south approach (2 car(s) queued) pushes towards East-West (+0.12). (score +0.05)
- **rush demand, t=195s** - A0: switches to East-West green (now North-South). Queued cars N 6 / S 0 / E 6 / W 2. Why: the south approach (0 car(s) queued) pushes towards East-West (+0.28); the north approach (6 car(s) queued) pushes towards North-South (-0.24); the east approach (6 car(s) queued) pushes towards North-South (-0.24). (score +0.05)
- **rush demand, t=1680s** - A0: keeps East-West green (now East-West). Queued cars N 13 / S 33 / E 22 / W 26. Why: the east approach (22 car(s) queued) pushes towards East-West (+0.80); the west approach (26 car(s) queued) pushes towards North-South (-0.73); the north approach (13 car(s) queued) pushes towards North-South (-0.57). (score +0.30)
- **rush demand, t=1440s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 53 / E 30 / W 26. Why: the east approach (30 car(s) queued) pushes towards East-West (+1.60); the south approach (53 car(s) queued) pushes towards North-South (-0.64); the west approach (26 car(s) queued) pushes towards North-South (-0.40). (score +0.83)
- **rush demand, t=3465s** - A0: keeps East-West green (now East-West). Queued cars N 9 / S 53 / E 27 / W 26. Why: the east approach (27 car(s) queued) pushes towards East-West (+1.22); the west approach (26 car(s) queued) pushes towards North-South (-0.72); the north approach (9 car(s) queued) pushes towards North-South (-0.38). (score +0.13)
- **rush demand, t=2385s** - A0: keeps North-South green (now North-South). Queued cars N 0 / S 51 / E 17 / W 17. Why: the south approach (51 car(s) queued) pushes towards North-South (-0.49); the current phase (North-South green) pushes towards North-South (-0.35); the north approach (0 car(s) queued) pushes towards North-South (-0.27). (score -1.11)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=765s** (queued cars N/S/E/W = 1/5/7/8): If the north queue had been 0 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1215s** (queued cars N/S/E/W = 4/0/9/15): If the north queue had been 5 instead of 4 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1530s** (queued cars N/S/E/W = 0/2/2/5): If the east queue had been 1 instead of 2 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=195s** (queued cars N/S/E/W = 6/0/6/2): If the east queue had been 5 instead of 6 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1680s** (queued cars N/S/E/W = 13/33/22/26): If the east queue had been 20 instead of 22 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **rush demand, t=1440s** (queued cars N/S/E/W = 2/53/30/26): If the north queue had been 8 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **rush demand, t=3465s** (queued cars N/S/E/W = 9/53/27/26): If the east queue had been 26 instead of 27 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **rush demand, t=2385s** (queued cars N/S/E/W = 0/51/17/17): If the west queue had been 7 instead of 17 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 67% | 74% | 38% | 72% |
| A1 | 58% | 65% | 8% | 69% |
| B0 | 77% | 77% | 100% | 72% |
| B1 | 88% | 93% | 51% | 77% |

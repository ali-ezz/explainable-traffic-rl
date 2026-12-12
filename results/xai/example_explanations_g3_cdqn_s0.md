# Example explanations (g3_cdqn_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **uneven demand, t=2805s** - A0: switches to North-South green (now East-West). Queued cars N 7 / S 0 / E 0 / W 9. Why: the west approach (9 car(s) queued) pushes towards North-South (-0.54); the current phase (East-West green) pushes towards East-West (+0.47); the north approach (7 car(s) queued) pushes towards North-South (-0.36). (score -0.50)
- **rush demand, t=3015s** - A0: switches to North-South green (now East-West). Queued cars N 12 / S 1 / E 0 / W 0. Why: the north approach (12 car(s) queued) pushes towards North-South (-0.45); the west approach (0 car(s) queued) pushes towards East-West (+0.23); the current phase (East-West green) pushes towards East-West (+0.08). (score -0.11)
- **uneven demand, t=1935s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 0 / W 11. Why: the west approach (11 car(s) queued) pushes towards East-West (+0.21); the north approach (0 car(s) queued) pushes towards East-West (+0.15); the current phase (North-South green) pushes towards North-South (-0.14). (score +0.28)
- **rush demand, t=1095s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 4 / W 8. Why: the west approach (8 car(s) queued) pushes towards East-West (+0.12); the north approach (0 car(s) queued) pushes towards East-West (+0.11); the east approach (4 car(s) queued) pushes towards East-West (+0.10). (score +0.38)
- **uneven demand, t=3495s** - A0: keeps East-West green (now East-West). Queued cars N 6 / S 1 / E 2 / W 7. Why: the current phase (East-West green) pushes towards East-West (+0.61); the north approach (6 car(s) queued) pushes towards North-South (-0.42); the east approach (2 car(s) queued) pushes towards East-West (+0.20). (score +0.01)
- **rush demand, t=345s** - A0: keeps North-South green (now North-South). Queued cars N 6 / S 0 / E 3 / W 2. Why: the west approach (2 car(s) queued) pushes towards North-South (-0.08); the east approach (3 car(s) queued) pushes towards East-West (+0.06); the north approach (6 car(s) queued) pushes towards North-South (-0.03). (score -0.01)
- **uneven demand, t=885s** - A0: keeps East-West green (now East-West). Queued cars N 6 / S 0 / E 0 / W 1. Why: the north approach (6 car(s) queued) pushes towards North-South (-0.25); the west approach (1 car(s) queued) pushes towards East-West (+0.15); the current phase (East-West green) pushes towards East-West (+0.13). (score +0.01)
- **uneven demand, t=3255s** - A0: keeps East-West green (now East-West). Queued cars N 4 / S 0 / E 0 / W 9. Why: the current phase (East-West green) pushes towards East-West (+0.49); the west approach (9 car(s) queued) pushes towards North-South (-0.18); the north approach (4 car(s) queued) pushes towards North-South (-0.09). (score +0.21)

## Counterfactual explanations of the same kind of decisions

- **uneven demand, t=2805s** (queued cars N/S/E/W = 7/0/0/9): If the neighbour east queue (fraction of lane) had been 0.05 instead of 0.02, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=3015s** (queued cars N/S/E/W = 12/1/0/0): If the neighbour north queue (fraction of lane) had been 0.15 instead of 0.08, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=1935s** (queued cars N/S/E/W = 0/0/0/11): If the neighbour east queue (fraction of lane) had been 0.15 instead of 0.0, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1095s** (queued cars N/S/E/W = 0/0/4/8): If the neighbour south queue (fraction of lane) had been 0.2 instead of 0.0, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=3495s** (queued cars N/S/E/W = 6/1/2/7): If the neighbour east queue (fraction of lane) had been 0.0 instead of 0.01, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **rush demand, t=345s** (queued cars N/S/E/W = 6/0/3/2): If the north queue had been 5 instead of 6 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **uneven demand, t=885s** (queued cars N/S/E/W = 6/0/0/1): If the north queue had been 5 instead of 6 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=3255s** (queued cars N/S/E/W = 4/0/0/9): If the neighbour south queue (fraction of lane) had been 0.1 instead of 0.0, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 80% | 82% | 55% | 72% |
| A1 | 74% | 76% | 40% | 70% |
| A2 | 53% | 58% | 0% | 62% |
| B0 | 95% | 95% | 100% | 81% |
| B1 | 85% | 85% | n/a | 78% |
| B2 | 75% | 77% | 66% | 69% |
| C0 | 97% | 98% | 0% | 83% |
| C1 | 89% | 89% | n/a | 80% |
| C2 | 74% | 79% | 49% | 72% |

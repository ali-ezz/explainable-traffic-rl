# Example explanations (g3_sdqn_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **uneven demand, t=1500s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 0 / W 6. Why: the current phase (North-South green) pushes towards East-West (+0.12); the west approach (6 car(s) queued) pushes towards North-South (-0.09); the north approach (0 car(s) queued) pushes towards East-West (+0.09). (score +0.10)
- **rush demand, t=1770s** - A0: switches to North-South green (now East-West). Queued cars N 13 / S 1 / E 0 / W 0. Why: the north approach (13 car(s) queued) pushes towards North-South (-0.47); the current phase (East-West green) pushes towards North-South (-0.40); the east approach (0 car(s) queued) pushes towards North-South (-0.13). (score -1.12)
- **uneven demand, t=1095s** - A0: switches to North-South green (now East-West). Queued cars N 2 / S 1 / E 1 / W 7. Why: the current phase (East-West green) pushes towards North-South (-0.38); the north approach (2 car(s) queued) pushes towards East-West (+0.19); the east approach (1 car(s) queued) pushes towards North-South (-0.12). (score -0.21)
- **rush demand, t=1215s** - A0: switches to North-South green (now East-West). Queued cars N 7 / S 2 / E 0 / W 0. Why: the west approach (0 car(s) queued) pushes towards North-South (-0.15); the current phase (East-West green) pushes towards North-South (-0.13); the north approach (7 car(s) queued) pushes towards North-South (-0.07). (score -0.35)
- **uneven demand, t=1140s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 2 / E 0 / W 15. Why: the west approach (15 car(s) queued) pushes towards East-West (+0.92); the current phase (East-West green) pushes towards North-South (-0.33); the north approach (2 car(s) queued) pushes towards East-West (+0.14). (score +0.83)
- **uneven demand, t=195s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 0 / E 2 / W 4. Why: the north approach (2 car(s) queued) pushes towards East-West (+0.18); the current phase (East-West green) pushes towards North-South (-0.06); the west approach (4 car(s) queued) pushes towards North-South (-0.04). (score +0.11)
- **uneven demand, t=3075s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 1 / E 1 / W 15. Why: the west approach (15 car(s) queued) pushes towards East-West (+0.51); the current phase (East-West green) pushes towards North-South (-0.35); the east approach (1 car(s) queued) pushes towards North-South (-0.06). (score +0.17)
- **uneven demand, t=945s** - A0: keeps North-South green (now North-South). Queued cars N 0 / S 0 / E 6 / W 9. Why: the east approach (6 car(s) queued) pushes towards North-South (-0.42); the current phase (North-South green) pushes towards East-West (+0.18); the west approach (9 car(s) queued) pushes towards East-West (+0.13). (score -0.17)

## Counterfactual explanations of the same kind of decisions

- **uneven demand, t=1500s** (queued cars N/S/E/W = 0/0/0/6): If the north queue had been 5 instead of 0 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=1770s** (queued cars N/S/E/W = 13/1/0/0): If the east queue had been 9 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=1095s** (queued cars N/S/E/W = 2/1/1/7): If the east queue had been 0 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1215s** (queued cars N/S/E/W = 7/2/0/0): If the east queue had been 7 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=1140s** (queued cars N/S/E/W = 2/2/0/15): If the north queue had been 8 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=195s** (queued cars N/S/E/W = 2/0/2/4): If the east queue had been 3 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=3075s** (queued cars N/S/E/W = 3/1/1/15): If the south queue had been 0 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=945s** (queued cars N/S/E/W = 0/0/6/9): If the west queue had been 10 instead of 9 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 94% | 95% | 83% | 80% |
| A1 | 96% | 96% | 83% | 82% |
| A2 | 93% | 94% | 67% | 85% |
| B0 | 99% | 99% | n/a | 78% |
| B1 | 99% | 99% | n/a | 76% |
| B2 | 95% | 95% | 100% | 77% |
| C0 | 98% | 98% | 0% | 84% |
| C1 | 99% | 100% | 67% | 81% |
| C2 | 94% | 96% | 85% | 75% |

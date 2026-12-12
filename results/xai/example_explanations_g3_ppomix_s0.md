# Example explanations (g3_ppomix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=3555s** - A0: switches to North-South green (now East-West). Queued cars N 3 / S 4 / E 2 / W 0. Why: the west approach (0 car(s) queued) pushes towards North-South (-6.33); the south approach (4 car(s) queued) pushes towards North-South (-5.59); the north approach (3 car(s) queued) pushes towards North-South (-4.47). (score -19.22)
- **rush demand, t=1980s** - A0: switches to North-South green (now East-West). Queued cars N 10 / S 3 / E 0 / W 2. Why: the north approach (10 car(s) queued) pushes towards North-South (-10.63); the south approach (3 car(s) queued) pushes towards North-South (-7.05); the east approach (0 car(s) queued) pushes towards North-South (-2.96). (score -26.08)
- **uneven demand, t=3300s** - A0: switches to North-South green (now East-West). Queued cars N 7 / S 0 / E 0 / W 0. Why: the north approach (7 car(s) queued) pushes towards North-South (-5.38); the south approach (0 car(s) queued) pushes towards East-West (+2.61); the east approach (0 car(s) queued) pushes towards North-South (-2.43). (score -5.38)
- **rush demand, t=780s** - A0: switches to North-South green (now East-West). Queued cars N 11 / S 1 / E 0 / W 0. Why: the north approach (11 car(s) queued) pushes towards North-South (-13.46); the west approach (0 car(s) queued) pushes towards North-South (-7.22); the east approach (0 car(s) queued) pushes towards North-South (-5.17). (score -28.83)
- **uneven demand, t=930s** - A0: keeps East-West green (now East-West). Queued cars N 10 / S 2 / E 1 / W 7. Why: the west approach (7 car(s) queued) pushes towards East-West (+22.89); the north approach (10 car(s) queued) pushes towards North-South (-13.99); the south approach (2 car(s) queued) pushes towards North-South (-2.20). (score +4.65)
- **rush demand, t=2790s** - A0: keeps North-South green (now North-South). Queued cars N 6 / S 0 / E 3 / W 2. Why: the north approach (6 car(s) queued) pushes towards North-South (-8.22); the east approach (3 car(s) queued) pushes towards East-West (+4.95); the south approach (0 car(s) queued) pushes towards East-West (+1.08). (score -3.24)
- **uneven demand, t=3000s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 3 / E 2 / W 0. Why: the east approach (2 car(s) queued) pushes towards East-West (+6.60); the north approach (3 car(s) queued) pushes towards East-West (+5.86); the south approach (3 car(s) queued) pushes towards North-South (-4.83). (score +4.00)
- **uneven demand, t=735s** - A0: keeps East-West green (now East-West). Queued cars N 6 / S 1 / E 0 / W 0. Why: the north approach (6 car(s) queued) pushes towards East-West (+2.63); the south approach (1 car(s) queued) pushes towards East-West (+1.69); the east approach (0 car(s) queued) pushes towards North-South (-1.57). (score +2.11)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=3555s** (queued cars N/S/E/W = 3/4/2/0): If the north queue had been 0 instead of 3 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=1980s** (queued cars N/S/E/W = 10/3/0/2): If the west queue had been 7 instead of 2 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=3300s** (queued cars N/S/E/W = 7/0/0/0): If the north queue had been 5 instead of 7 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=780s** (queued cars N/S/E/W = 11/1/0/0): If the east queue had been 10 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=930s** (queued cars N/S/E/W = 10/2/1/7): If the east queue had been 0 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **rush demand, t=2790s** (queued cars N/S/E/W = 6/0/3/2): If the west queue had been 3 instead of 2 cars, the agent would have chosen to switch to East-West green (instead of to keep North-South green).
- **uneven demand, t=3000s** (queued cars N/S/E/W = 3/3/2/0): If the west queue had been 1 instead of 0 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=735s** (queued cars N/S/E/W = 6/1/0/0): If the south queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 91% | 91% | 89% | 75% |
| A1 | 96% | 96% | 100% | 76% |
| A2 | 96% | 96% | 100% | 83% |
| B0 | 96% | 96% | n/a | 70% |
| B1 | 97% | 97% | 100% | 74% |
| B2 | 95% | 95% | 100% | 63% |
| C0 | 96% | 96% | 100% | 75% |
| C1 | 97% | 97% | 100% | 75% |
| C2 | 92% | 92% | 100% | 69% |

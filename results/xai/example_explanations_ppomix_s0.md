# Example explanations (ppomix_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=2850s** - A0: switches to North-South green (now East-West). Queued cars N 3 / S 3 / E 1 / W 1. Why: the current phase (East-West green) pushes towards North-South (-9.76); the north approach (3 car(s) queued) pushes towards North-South (-2.19); the south approach (3 car(s) queued) pushes towards North-South (-1.93). (score -6.23)
- **rush demand, t=2115s** - A0: switches to East-West green (now North-South). Queued cars N 6 / S 0 / E 0 / W 12. Why: the current phase (North-South green) pushes towards East-West (+12.42); the north approach (6 car(s) queued) pushes towards North-South (-3.47); the west approach (12 car(s) queued) pushes towards East-West (+2.75). (score +20.99)
- **rush demand, t=2160s** - A0: switches to North-South green (now East-West). Queued cars N 15 / S 7 / E 0 / W 0. Why: the north approach (15 car(s) queued) pushes towards North-South (-11.70); the current phase (East-West green) pushes towards North-South (-10.81); the south approach (7 car(s) queued) pushes towards North-South (-5.99). (score -19.77)
- **rush demand, t=1695s** - A0: switches to East-West green (now North-South). Queued cars N 2 / S 0 / E 6 / W 7. Why: the current phase (North-South green) pushes towards East-West (+10.83); the east approach (6 car(s) queued) pushes towards East-West (+1.45); the west approach (7 car(s) queued) pushes towards East-West (+1.10). (score +23.97)
- **uneven demand, t=165s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 2 / E 0 / W 6. Why: the current phase (East-West green) pushes towards North-South (-8.21); the west approach (6 car(s) queued) pushes towards East-West (+3.98); the north approach (1 car(s) queued) pushes towards East-West (+2.52). (score +6.22)
- **uneven demand, t=120s** - A0: keeps East-West green (now East-West). Queued cars N 3 / S 1 / E 0 / W 3. Why: the current phase (East-West green) pushes towards North-South (-8.46); the west approach (3 car(s) queued) pushes towards East-West (+5.62); the south approach (1 car(s) queued) pushes towards East-West (+0.55). (score +5.67)
- **uneven demand, t=2310s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 3 / E 3 / W 0. Why: the current phase (East-West green) pushes towards North-South (-9.02); the north approach (1 car(s) queued) pushes towards East-West (+2.21); the east approach (3 car(s) queued) pushes towards East-West (+1.57). (score +1.68)
- **uneven demand, t=810s** - A0: keeps East-West green (now East-West). Queued cars N 8 / S 1 / E 0 / W 7. Why: the current phase (East-West green) pushes towards North-South (-9.08); the west approach (7 car(s) queued) pushes towards East-West (+4.20); the north approach (8 car(s) queued) pushes towards North-South (-3.98). (score +0.64)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=2850s** (queued cars N/S/E/W = 3/3/1/1): If the west queue had been 4 instead of 1 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=2115s** (queued cars N/S/E/W = 6/0/0/12): If the north queue had been 22 instead of 6 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2160s** (queued cars N/S/E/W = 15/7/0/0): No single queue change within 0-26 cars would change this decision (switch to North-South green).
- **rush demand, t=1695s** (queued cars N/S/E/W = 2/0/6/7): If the north queue had been 24 instead of 2 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **uneven demand, t=165s** (queued cars N/S/E/W = 1/2/0/6): If the north queue had been 4 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=120s** (queued cars N/S/E/W = 3/1/0/3): If the west queue had been 1 instead of 3 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2310s** (queued cars N/S/E/W = 1/3/3/0): If the north queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=810s** (queued cars N/S/E/W = 8/1/0/7): If the south queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 96% | 96% | 92% | 78% |
| A1 | 93% | 97% | 5% | 86% |
| B0 | 97% | 97% | 100% | 72% |
| B1 | 91% | 90% | 97% | 62% |

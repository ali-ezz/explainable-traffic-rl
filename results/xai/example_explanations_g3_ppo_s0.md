# Example explanations (g3_ppo_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **uneven demand, t=795s** - A0: switches to East-West green (now North-South). Queued cars N 1 / S 0 / E 9 / W 13. Why: the current phase (North-South green) pushes towards East-West (+1.90); the west approach (13 car(s) queued) pushes towards East-West (+0.67); the east approach (9 car(s) queued) pushes towards East-West (+0.34). (score +3.20)
- **rush demand, t=1485s** - A0: switches to East-West green (now North-South). Queued cars N 1 / S 0 / E 8 / W 5. Why: the current phase (North-South green) pushes towards East-West (+1.90); the east approach (8 car(s) queued) pushes towards East-West (+0.23); the north approach (1 car(s) queued) pushes towards East-West (+0.17). (score +2.45)
- **uneven demand, t=3255s** - A0: switches to North-South green (now East-West). Queued cars N 2 / S 0 / E 0 / W 11. Why: the current phase (East-West green) pushes towards North-South (-1.63); the west approach (11 car(s) queued) pushes towards East-West (+0.75); the east approach (0 car(s) queued) pushes towards North-South (-0.25). (score -0.84)
- **rush demand, t=315s** - A0: switches to East-West green (now North-South). Queued cars N 2 / S 0 / E 6 / W 2. Why: the current phase (North-South green) pushes towards East-West (+1.92); the north approach (2 car(s) queued) pushes towards North-South (-0.28); the east approach (6 car(s) queued) pushes towards East-West (+0.17). (score +1.89)
- **uneven demand, t=2715s** - A0: keeps East-West green (now East-West). Queued cars N 0 / S 0 / E 0 / W 16. Why: the current phase (East-West green) pushes towards North-South (-1.62); the west approach (16 car(s) queued) pushes towards East-West (+1.45); the north approach (0 car(s) queued) pushes towards East-West (+0.24). (score +0.14)
- **uneven demand, t=3465s** - A0: keeps East-West green (now East-West). Queued cars N 1 / S 0 / E 1 / W 15. Why: the current phase (East-West green) pushes towards North-South (-1.62); the west approach (15 car(s) queued) pushes towards East-West (+1.31); the north approach (1 car(s) queued) pushes towards East-West (+0.20). (score +0.00)
- **uneven demand, t=3555s** - A0: keeps East-West green (now East-West). Queued cars N 0 / S 0 / E 0 / W 15. Why: the current phase (East-West green) pushes towards North-South (-1.66); the west approach (15 car(s) queued) pushes towards East-West (+1.19); the north approach (0 car(s) queued) pushes towards East-West (+0.29). (score +0.02)
- **uneven demand, t=990s** - A0: keeps East-West green (now East-West). Queued cars N 2 / S 0 / E 0 / W 14. Why: the current phase (East-West green) pushes towards North-South (-1.60); the west approach (14 car(s) queued) pushes towards East-West (+1.11); the north approach (2 car(s) queued) pushes towards East-West (+0.20). (score +0.07)

## Counterfactual explanations of the same kind of decisions

- **uneven demand, t=795s** (queued cars N/S/E/W = 1/0/9/13): No single queue change within 0-26 cars would change this decision (switch to East-West green).
- **rush demand, t=1485s** (queued cars N/S/E/W = 1/0/8/5): No single queue change within 0-26 cars would change this decision (switch to East-West green).
- **uneven demand, t=3255s** (queued cars N/S/E/W = 2/0/0/11): If the east queue had been 12 instead of 0 cars, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **rush demand, t=315s** (queued cars N/S/E/W = 2/0/6/2): No single queue change within 0-26 cars would change this decision (switch to East-West green).
- **uneven demand, t=2715s** (queued cars N/S/E/W = 0/0/0/16): If the west queue had been 14 instead of 16 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=3465s** (queued cars N/S/E/W = 1/0/1/15): If the west queue had been 14 instead of 15 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=3555s** (queued cars N/S/E/W = 0/0/0/15): If the west queue had been 14 instead of 15 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=990s** (queued cars N/S/E/W = 2/0/0/14): If the west queue had been 13 instead of 14 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 96% | 100% | 15% | 100% |
| A1 | 99% | 100% | 0% | 100% |
| A2 | 99% | 100% | 0% | 100% |
| B0 | 100% | 100% | n/a | 100% |
| B1 | 100% | 100% | n/a | 100% |
| B2 | 100% | 100% | 0% | 100% |
| C0 | 100% | 100% | n/a | 100% |
| C1 | 100% | 100% | n/a | 100% |
| C2 | 96% | 100% | 0% | 100% |

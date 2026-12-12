# Example explanations (ppo_s0, intersection A0)

Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values (summed per approach) in the same units.

- **rush demand, t=1995s** - A0: switches to East-West green (now North-South). Queued cars N 1 / S 0 / E 4 / W 5. Why: the current phase (North-South green) pushes towards East-West (+1.48); the west approach (5 car(s) queued) pushes towards North-South (-0.10); the east approach (4 car(s) queued) pushes towards North-South (-0.04). (score +1.85)
- **rush demand, t=2685s** - A0: switches to East-West green (now North-South). Queued cars N 0 / S 0 / E 6 / W 2. Why: the current phase (North-South green) pushes towards East-West (+1.49); the west approach (2 car(s) queued) pushes towards North-South (-0.37); the north approach (0 car(s) queued) pushes towards East-West (+0.06). (score +1.72)
- **rush demand, t=3030s** - A0: switches to North-South green (now East-West). Queued cars N 3 / S 4 / E 0 / W 0. Why: the current phase (East-West green) pushes towards North-South (-1.69); the west approach (0 car(s) queued) pushes towards North-South (-0.51); the south approach (4 car(s) queued) pushes towards North-South (-0.05). (score -1.77)
- **rush demand, t=1035s** - A0: switches to East-West green (now North-South). Queued cars N 1 / S 0 / E 6 / W 5. Why: the current phase (North-South green) pushes towards East-West (+1.48); the west approach (5 car(s) queued) pushes towards North-South (-0.26); the east approach (6 car(s) queued) pushes towards North-South (-0.02). (score +1.76)

## Counterfactual explanations of the same kind of decisions

- **rush demand, t=1995s** (queued cars N/S/E/W = 1/0/4/5): No single queue change within 0-26 cars would change this decision (switch to East-West green).
- **rush demand, t=2685s** (queued cars N/S/E/W = 0/0/6/2): No single queue change within 0-26 cars would change this decision (switch to East-West green).
- **rush demand, t=3030s** (queued cars N/S/E/W = 3/4/0/0): No single queue change within 0-26 cars would change this decision (switch to North-South green).
- **rush demand, t=1035s** (queued cars N/S/E/W = 1/0/6/5): No single queue change within 0-26 cars would change this decision (switch to East-West green).

## Rule-based sanity check
Rule: give green to the axis with the longer queue. Computed on actionable decisions (minimum green passed); 'clear' = the queues differ by at least 3 cars.

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 84% | 100% | 0% | 100% |
| A1 | 95% | 100% | 0% | 100% |
| B0 | 100% | 100% | n/a | 100% |
| B1 | 90% | 100% | 3% | 100% |

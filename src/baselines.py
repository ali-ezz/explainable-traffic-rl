"""Baseline controllers.

fixed-time : SUMO's static program of the grid: 42 s green NS, 3 s yellow, 42 s green EW, 3 s yellow.
actuated   : SUMO's own actuated program (grid2x2_actuated.net.xml). Each phase has min 5 s / max 50 s
             and is extended while detectors see cars; the logic runs inside SUMO, not in Python.
Both are run through the same environment with `fixed_ts=True`, which makes sumo-rl ignore agent actions
so the SUMO signal program stays in control.
"""
FIXED = dict(fixed_ts=True, actuated=False)
ACTUATED = dict(fixed_ts=True, actuated=True)

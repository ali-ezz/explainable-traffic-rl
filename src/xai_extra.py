"""Counterfactual and decision-tree explanations, used by the XAI script and by the web GUI.

1. COUNTERFACTUAL explanations ("what would have to be different for the agent to decide otherwise?")
   For one decision we change ONE thing at a time - the queue (cars) on one approach, or a neighbour's queue for
   communication agents - and search for the smallest change that flips the agent's choice.
   Output example: "If the north queue had been 3 instead of 9 cars, it would have kept East-West green."
   When an approach queue is changed, its lane densities are scaled by the same factor (so the state stays consistent).

2. RULE-BASED explanation: the agent's behaviour is distilled into a small decision tree over readable features
   (cars queued per approach, current phase, minimum-green flag). We report the FIDELITY of the tree (how often the
   tree gives the same action as the neural network on held-out decisions) and print the rules.
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CAP = 200 / 7.5               # cars that fit in one 200 m lane; sumo-rl scales density/queue by this number
AXIS = {0: "North-South", 1: "East-West"}
SIDES = ["north", "south", "east", "west"]


def side_cars(names, obs):
    """Number of queued cars on each approach (sum over its lanes)."""
    return {s: float(sum(obs[i] for i, n in enumerate(names) if n.startswith(f"queue_{s}_")) * CAP) for s in SIDES}


def current_phase(obs):
    return 0 if obs[0] > 0.5 else 1


def decide(score_f, obs):
    """Action (0 = North-South, 1 = East-West) the network prefers: score > 0 means East-West."""
    return int(score_f(np.asarray(obs, dtype=np.float32)[None])[0] > 0)


def _with_cars(names, obs, side, cars):
    """Copy of `obs` where the queue of `side` is `cars` cars (densities scaled by the same factor)."""
    o = np.array(obs, dtype=np.float32)
    old = side_cars(names, obs)[side]
    lanes_q = [i for i, n in enumerate(names) if n.startswith(f"queue_{side}_")]
    lanes_d = [i for i, n in enumerate(names) if n.startswith(f"density_{side}_")]
    if old > 1e-6:
        f = cars / old
        for i in lanes_q + lanes_d:
            o[i] = min(1.0, o[i] * f)
    else:                                     # empty approach: spread the cars evenly over its lanes
        for i in lanes_q + lanes_d:
            o[i] = min(1.0, cars / CAP / len(lanes_q))
    return o


def counterfactuals(score_f, names, obs, max_cars=26):
    """For each approach (and each neighbour queue) find the closest queue value that flips the decision.
    Returns a list of dicts sorted by the size of the change, plus the original action."""
    obs = np.asarray(obs, dtype=np.float32)
    act = decide(score_f, obs)
    cars = side_cars(names, obs)
    out = []
    for s in SIDES:
        best = None
        for c in range(0, max_cars + 1):
            if abs(c - cars[s]) < 0.5:
                continue
            if decide(score_f, _with_cars(names, obs, s, c)) != act:
                if best is None or abs(c - cars[s]) < abs(best - cars[s]):
                    best = c
        if best is not None:
            out.append(dict(feature=f"{s} queue", old=round(cars[s]), new=best, new_action=1 - act,
                            size=abs(best - cars[s])))
    for i, n in enumerate(names):                                   # neighbour features (communication agents)
        if n.startswith("nbr_") and n.endswith("_queue"):
            best = None
            for v in np.linspace(0, 1, 21):
                o = obs.copy(); o[i] = v
                if decide(score_f, o) != act and (best is None or abs(v - obs[i]) < abs(best - obs[i])):
                    best = v
            if best is not None:
                out.append(dict(feature=n.replace("nbr_", "neighbour ").replace("_queue", " queue (fraction of lane)"),
                                old=round(float(obs[i]), 2), new=round(float(best), 2), new_action=1 - act,
                                size=abs(best - obs[i]) * CAP))
    out.sort(key=lambda d: d["size"])
    return act, out


def cf_sentence(act, cur, cf, min_green_ok=True):
    """Plain-language counterfactual for the smallest change in `cf`."""
    def verb(a):
        return f"keep {AXIS[a]} green" if a == cur else f"switch to {AXIS[a]} green"
    if not cf:
        return f"No single queue change within 0-26 cars would change this decision ({verb(act)})."
    c = cf[0]
    unit = "" if "neighbour" in c["feature"] else " cars"
    s = (f"If the {c['feature']} had been {c['new']} instead of {c['old']}{unit}, "
         f"the agent would have chosen to {verb(c['new_action'])} (instead of to {verb(act)}).")
    if not min_green_ok:
        s += " (Right now the minimum green time has not passed, so the signal cannot change anyway.)"
    return s


# ------------------------------------------------------------------ decision-tree distillation
TREE_FEATURES = ["north_cars", "south_cars", "east_cars", "west_cars", "NS_queue_cars", "EW_queue_cars",
                 "EW_minus_NS_cars", "current_phase_is_EW", "min_green_passed"]


def tree_features(names, obs):
    c = side_cars(names, obs)
    ns, ew = c["north"] + c["south"], c["east"] + c["west"]
    return [c["north"], c["south"], c["east"], c["west"], ns, ew, ew - ns, float(current_phase(obs)), float(obs[2] > 0.5)]


def fit_tree(names, X, y, depth=3, seed=0):
    """Fit a depth-limited decision tree to imitate the agent. Returns (tree, fidelity on held-out 30%)."""
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.model_selection import train_test_split
    F = np.array([tree_features(names, o) for o in X])
    Ftr, Fte, ytr, yte = train_test_split(F, y, test_size=0.3, random_state=seed)
    t = DecisionTreeClassifier(max_depth=depth, random_state=seed, min_samples_leaf=10).fit(Ftr, ytr)
    return t, float((t.predict(Fte) == yte).mean()), float(max(np.mean(yte), 1 - np.mean(yte))), (Fte, yte)


def tree_to_dict(t, fidelity):
    tr = t.tree_
    return dict(features=TREE_FEATURES, fidelity=fidelity, left=tr.children_left.tolist(), right=tr.children_right.tolist(),
                feature=tr.feature.tolist(), threshold=tr.threshold.tolist(),
                value=[int(np.argmax(v)) for v in tr.value[:, 0, :]],
                classes=[int(c) for c in t.classes_])


def tree_path(tree, feats):
    """Walk a tree dict (from tree_to_dict) with feature values; return (action, list of readable conditions)."""
    n, conds = 0, []
    while tree["left"][n] != -1:
        f, th = tree["feature"][n], tree["threshold"][n]
        name = tree["features"][f]
        if feats[f] <= th:
            conds.append(f"{name} <= {th:.1f}" if "phase" not in name and "green" not in name else f"{name} is no"); n = tree["left"][n]
        else:
            conds.append(f"{name} > {th:.1f}" if "phase" not in name and "green" not in name else f"{name} is yes"); n = tree["right"][n]
    return tree["classes"][tree["value"][n]], conds


def rules_text(t):
    from sklearn.tree import export_text
    return export_text(t, feature_names=TREE_FEATURES, class_names=["NS green", "EW green"], decimals=1)


def distill(kind, seed=0, grid=2, depths=(2, 3, 4, 5), extra_demands=None):
    """Collect real decisions of a trained controller, fit trees of several depths and save the results."""
    from xai import load, collect_states, XAI_DIR
    ctrl = load(kind, seed, grid)
    S, names_all = collect_states(ctrl, grid=grid)
    df = pd.DataFrame(S)
    df = df[[o[2] > 0.5 for o in df.obs]]                      # only decisions that can change the signal
    names = names_all[ctrl.ts_ids[0]]
    X = np.stack(df.obs.values); y = df.action.values
    res = []
    best = None
    for d in depths:
        t, fid, maj, _ = fit_tree(names, X, y, d)
        res.append(dict(depth=d, fidelity=fid, majority_baseline=maj, leaves=int(t.get_n_leaves())))
        if d == 3:
            best = (t, fid)
    pre = "g3_" if grid == 3 else ""
    tag = f"{pre}{kind}_s{seed}"
    pd.DataFrame(res).to_csv(os.path.join(XAI_DIR, f"tree_fidelity_{tag}.csv"), index=False)
    open(os.path.join(XAI_DIR, f"tree_rules_{tag}.txt"), "w").write(rules_text(best[0]))
    json.dump(tree_to_dict(*best), open(os.path.join(XAI_DIR, f"tree_{tag}.json"), "w"))
    return res, rules_text(best[0])

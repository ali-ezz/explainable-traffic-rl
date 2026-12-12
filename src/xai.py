"""Explainable AI for the trained agents.

Every agent has 2 actions (0 = give green to North-South, 1 = give green to East-West), so one number
summarises its preference:
        score(s) = Q(s, EW) - Q(s, NS)          (DQN)      or   logit(EW) - logit(NS)   (PPO)
score > 0  -> the agent wants East-West green;  score < 0 -> North-South green.

Method 1 - SHAP (KernelExplainer): how much each state feature pushed the score of ONE decision
           up or down, relative to a background of typical states (Shapley values).
Method 2 - Permutation feature importance: shuffle one feature over many real decisions and count how
           often the chosen action changes. Big change = the agent relies on that feature.
Plus: a plain-language sentence for each explained decision, and a rule-based sanity check
      ("does the agent give green to the axis with the longer queue?").

   python src/xai.py   -> results/xai/*.png, *.csv, example_explanations.md
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap

XAI_DIR = os.path.join(RESULTS, "xai")
AXIS = {0: "North-South", 1: "East-West"}


def load(kind, seed=0, grid=2):
    from evaluate import load_controller
    return load_controller(grid, kind, seed)


def score_fn(ctrl, ts):
    """Return f(X) -> preference score for East-West over North-South, for a batch X."""
    import torch
    if hasattr(ctrl, "agents"):
        net = ctrl.agents[ts].q
        f = lambda X: (lambda q: q[:, 1] - q[:, 0])(net(torch.tensor(np.asarray(X), dtype=torch.float32)))
    else:
        f = lambda X: (lambda lg: lg[:, 1] - lg[:, 0])(ctrl.ac(torch.tensor(np.asarray(X), dtype=torch.float32))[0])
    return lambda X: f(X).detach().numpy()


def collect_states(ctrl, demands=("normal", "rush", "uneven"), seeds=(10, 11), every=3, grid=2):
    """Run the controller (greedy) and record the real decisions: (intersection, state, action)."""
    S = []
    for d in demands:
        for sd in seeds:
            env = make_env(d, sd, sumo_seed=sd, grid=grid, comm=getattr(ctrl, "comm", False))
            obs = env.reset(); names = None
            if names is None:
                names = {ts: feature_names(env, ts, getattr(ctrl, 'comm', False)) for ts in env.ts_ids}
            done, k = False, 0
            while not done:
                acts = apply_max_green(env, ctrl.act(obs))
                if k % every == 0:
                    for ts in obs:
                        S.append(dict(ts=ts, demand=d, t=env.sim_step, obs=obs[ts].copy(), action=acts[ts]))
                obs, _, dones, _ = env.step(acts); done = dones["__all__"]; k += 1
            env.close()
    return S, names


def lane_table(names, obs):
    return dict(zip(names, obs))


from xai_extra import CAP, side_cars, counterfactuals, cf_sentence, current_phase, distill   # CAP: cars per 200 m lane


def group_shap(names, shap_vals):
    """Add up the SHAP values of features that belong together (additivity of Shapley values makes this valid):
    one group per approach (north/south/east/west: density + queue of its lanes), the current phase,
    and the minimum-green flag."""
    g = {}
    for n, v in zip(names, shap_vals):
        key = next((s for s in ["north", "south", "east", "west"] if f"_{s}_lane" in n), None)
        key = key or ("neighbours" if n.startswith("nbr_") else "current phase" if n.startswith("phase") else "min-green flag")
        g[key] = g.get(key, 0.0) + float(v)
    return g


def explain_sentence(names, obs, action, shap_vals, ts, score):
    """Turn one SHAP explanation into a plain-language sentence."""
    f = dict(zip(names, obs))
    cur = "North-South" if f["phase_NS_green"] > 0.5 else "East-West"
    cars = {s: sum(f[n] for n in names if n.startswith(f"queue_{s}_")) * CAP for s in ["north", "south", "east", "west"]}
    g = group_shap(names, shap_vals)
    top = sorted(g.items(), key=lambda kv: -abs(kv[1]))[:3]
    why = []
    for k, v in top:
        toward = "East-West" if v > 0 else "North-South"
        if k in cars:
            why.append(f"the {k} approach ({cars[k]:.0f} car(s) queued) pushes towards {toward} ({v:+.2f})")
        elif k == "neighbours":
            why.append(f"the neighbouring intersections' queues push towards {toward} ({v:+.2f})")
        elif k == "min-green flag":
            why.append(f"minimum green {'has passed' if f['min_green_passed'] > 0.5 else 'has NOT passed yet'} ({v:+.2f})")
        else:
            why.append(f"the current phase ({cur} green) pushes towards {toward} ({v:+.2f})")
    keep = AXIS[action] == cur
    if f["min_green_passed"] < 0.5:      # the environment ignores the action until the minimum green is over
        verb = f"cannot change yet (minimum green not over, keeps {cur}; network would pick {AXIS[action]})"
    else:
        verb = f"keeps {AXIS[action]} green" if keep else f"switches to {AXIS[action]} green"
    return (f"{ts}: {verb} (now {cur}). "
            f"Queued cars N {cars['north']:.0f} / S {cars['south']:.0f} / E {cars['east']:.0f} / W {cars['west']:.0f}. "
            f"Why: " + "; ".join(why) + ".")


def make_explainer(ctrl, ts, background):
    f = score_fn(ctrl, ts)
    return shap.KernelExplainer(f, background), f


def shap_for(ctrl, ts, background, X, nsamples=200):
    ex, f = make_explainer(ctrl, ts, background)
    return ex.shap_values(X, nsamples=nsamples, silent=True), ex.expected_value


def permutation_importance(ctrl, ts, X, names, repeats=5, rng=None):
    """Fraction of decisions that change when one feature is shuffled across the dataset."""
    rng = rng or np.random.default_rng(0)
    f = score_fn(ctrl, ts)
    base = f(X) > 0
    out = []
    for j, n in enumerate(names):
        ch = []
        for _ in range(repeats):
            Xp = X.copy(); Xp[:, j] = rng.permutation(Xp[:, j])
            ch.append(np.mean((f(Xp) > 0) != base))
        out.append((n, float(np.mean(ch)), float(np.std(ch))))
    return pd.DataFrame(out, columns=["feature", "decision_change", "std"])


def group_of(n):
    for g in ["phase", "min_green", "density", "queue", "nbr"]:
        if n.startswith(g):
            return g
    return n


def run(kind="sdqn", seed=0, grid=2):
    os.makedirs(XAI_DIR, exist_ok=True)
    ctrl = load(kind, seed, grid)
    S, names_all = collect_states(ctrl, grid=grid)
    df = pd.DataFrame(S)
    # Only decisions after the minimum green time has passed can change anything (before that the
    # environment ignores the action), so explanations are computed for those "actionable" decisions.
    df = df[[o[2] > 0.5 for o in df.obs]].reset_index(drop=True)
    tag = f"{'g3_' if grid == 3 else ''}{kind}_s{seed}"
    rng = np.random.default_rng(0)
    results, md = {}, []
    # SHAP is computed for every intersection's own network (identical network when shared)
    all_shap, all_X, all_ts = [], [], []
    for ts in ctrl.ts_ids:
        sub = df[df.ts == ts]
        X = np.stack(sub.obs.values)
        names = names_all[ts]
        background = shap.kmeans(X, 15) if len(X) > 60 else X
        idx = rng.choice(len(X), size=min(120, len(X)), replace=False)
        sv, base = shap_for(ctrl, ts, background.data if hasattr(background, "data") else background, X[idx])
        all_shap.append(sv); all_X.append(X[idx]); all_ts.append(ts)
        pi = permutation_importance(ctrl, ts, X, names)
        pi.insert(0, "ts", ts); results[ts] = pi
        # rule-based sanity check against the rule "serve the axis with the longer queue"
        qsum = lambda o, sides: sum(o[i] for i, n in enumerate(names) if any(n.startswith(f"queue_{s}_") for s in sides)) * CAP
        cur_ax = np.array([0 if o[0] > 0.5 else 1 for o in X])
        diff = np.array([qsum(o, ["east", "west"]) - qsum(o, ["north", "south"]) for o in X])    # >0: EW queue longer
        want = (diff > 0).astype(int)                                  # axis the rule would serve
        clear = np.abs(diff) >= 3                                      # one axis clearly longer (>= 3 cars)
        act = sub.action.values
        switch_rate = float(np.mean(act != cur_ax))
        agree = float(np.mean(act[clear] == want[clear])) if clear.any() else float("nan")
        need_sw = clear & (want != cur_ax); need_keep = clear & (want == cur_ax)
        md.append(dict(ts=ts, agree_rule=agree, switch_rate=switch_rate, n=int(len(X)),
                       switch_when_other_axis_longer=float(np.mean(act[need_sw] != cur_ax[need_sw])) if need_sw.any() else float("nan"),
                       keep_when_current_axis_longer=float(np.mean(act[need_keep] == cur_ax[need_keep])) if need_keep.any() else float("nan")))
    np.savez(os.path.join(XAI_DIR, f"background_{tag}.npz"), **{ts: shap.kmeans(np.stack(df[df.ts == ts].obs.values), 15).data for ts in ctrl.ts_ids})
    pimp = pd.concat(results.values())
    pimp.to_csv(os.path.join(XAI_DIR, f"permutation_importance_{tag}.csv"), index=False)
    # ---- plots: SHAP summary of the first intersection + mean |SHAP| over all, permutation importance
    names0 = names_all[all_ts[0]]
    plt.figure(); shap.summary_plot(all_shap[0], all_X[0], feature_names=names0, show=False, max_display=12)
    plt.title(f"SHAP summary - {tag}, intersection {all_ts[0]}\n(positive = pushes towards East-West green)", fontsize=9)
    plt.tight_layout(); plt.savefig(os.path.join(XAI_DIR, f"shap_summary_{tag}.png"), dpi=130); plt.close()
    mean_abs = np.mean([np.abs(s).mean(0) for s in all_shap], axis=0)
    # side-by-side bars: SHAP vs permutation importance (averaged over intersections)
    pm = pimp.groupby("feature").decision_change.mean().reindex(names0)
    fig, ax = plt.subplots(1, 2, figsize=(11, 5.5))
    o = np.argsort(mean_abs)[::-1][:12][::-1]
    ax[0].barh([names0[i] for i in o], mean_abs[o], color="#2a6fb0"); ax[0].set_title("Mean |SHAP value| (score units)")
    o2 = np.argsort(pm.values)[::-1][:12][::-1]
    ax[1].barh([names0[i] for i in o2], pm.values[o2], color="#d9822b"); ax[1].set_title("Permutation importance\n(fraction of decisions that change)")
    fig.suptitle(f"Which state features drive the decisions? ({tag}, average over 4 intersections)")
    plt.tight_layout(); plt.savefig(os.path.join(XAI_DIR, f"feature_importance_{tag}.png"), dpi=130); plt.close()
    # grouped importance
    gi = pimp.assign(group=pimp.feature.map(group_of)).groupby("group").decision_change.mean()
    gi.to_csv(os.path.join(XAI_DIR, f"group_importance_{tag}.csv"))
    # SHAP dependence-style plot: queue sum difference vs score
    # ---- plain-language examples (8 decisions: switches and holds)
    ts = all_ts[0]; sub = df[df.ts == ts].reset_index(drop=True)
    Xs = np.stack(sub.obs.values); names = names_all[ts]
    f = score_fn(ctrl, ts)
    ex, _ = make_explainer(ctrl, ts, shap.kmeans(Xs, 15).data)
    cur = np.array([0 if o[0] > 0.5 else 1 for o in Xs])
    busy = np.array([sum(o[i] for i, n in enumerate(names) if n.startswith("queue_")) * CAP >= 6 for o in Xs])
    switch = np.where((sub.action.values != cur) & busy)[0]; hold = np.where((sub.action.values == cur) & busy)[0]
    pick = list(rng.choice(switch, size=min(4, len(switch)), replace=False)) + list(rng.choice(hold, size=min(4, len(hold)), replace=False))
    lines = [f"# Example explanations ({tag}, intersection {ts})\n",
             "Each line explains one real decision of the trained agent. `score` = Q(East-West) - Q(North-South); "
             "positive values mean the agent prefers East-West green. The numbers in brackets are SHAP values "
             "(summed per approach) in the same units.\n"]
    for i in pick:
        sv = ex.shap_values(Xs[i:i + 1], nsamples=300, silent=True)[0]
        lines.append(f"- **{sub.demand[i]} demand, t={sub.t[i]:.0f}s** - " + explain_sentence(names, Xs[i], int(sub.action[i]), sv, ts, f(Xs[i:i + 1])[0]) +
                     f" (score {f(Xs[i:i+1])[0]:+.2f})")
    lines.append("\n## Counterfactual explanations of the same kind of decisions\n")
    for i in pick:
        o = Xs[i]; act, cf = counterfactuals(f, names, o)
        lines.append(f"- **{sub.demand[i]} demand, t={sub.t[i]:.0f}s** (queued cars N/S/E/W = "
                     + "/".join(f"{v:.0f}" for v in side_cars(names, o).values()) + "): " + cf_sentence(act, current_phase(o), cf))
    sanity = pd.DataFrame(md); sanity.to_csv(os.path.join(XAI_DIR, f"rule_check_{tag}.csv"), index=False)
    lines.append("\n## Rule-based sanity check\nRule: give green to the axis with the longer queue. Computed on actionable decisions "
                 "(minimum green passed); 'clear' = the queues differ by at least 3 cars.\n")
    lines.append("| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |\n|---|---|---|---|---|")
    pct = lambda x: "n/a" if x != x else f"{x:.0%}"
    for r in sanity.itertuples():
        lines.append(f"| {r.ts} | {pct(r.agree_rule)} | {pct(r.switch_when_other_axis_longer)} | {pct(r.keep_when_current_axis_longer)} | {pct(r.switch_rate)} |")
    open(os.path.join(XAI_DIR, f"example_explanations_{tag}.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(gi)
    fid, rules = distill(kind, seed, grid)                     # method 4: decision-tree distillation
    print(pd.DataFrame(fid)); print(rules)


if __name__ == "__main__":
    # python src/xai.py [--grid 3] kind ...      (default: the 2x2 models used in the documentation)
    args = sys.argv[1:]
    grid = 3 if "--grid" in args else 2
    kinds = [a for a in args if not a.startswith("--") and not a.isdigit()]
    for kind in (kinds or ["sdqn", "idqn", "ppo", "cdqn", "sdqnmix", "cdqnmix"]):
        run(kind, 0, grid)

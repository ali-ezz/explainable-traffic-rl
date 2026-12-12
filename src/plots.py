"""Make all comparison plots and tables from the CSV files.   python src/plots.py
Outputs (results/plots/*.png, results/tables_*.md, results/convergence_*.csv, results/training_time.csv)."""
import os, sys, json, glob, re
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import RESULTS, MODELS, DEMANDS, UNSEEN
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCEN = DEMANDS + UNSEEN
BASE_COL = {"fixed": "#8c8c8c", "actuated": "#2b2b2b", "idqn": "#2a6fb0", "sdqn": "#d9822b", "cdqn": "#8e44ad", "ppo": "#3a9a5b"}
LAB = {"fixed": "Fixed-time", "actuated": "Actuated", "idqn": "Independent DQN", "sdqn": "Shared DQN",
       "cdqn": "Communicating DQN", "ppo": "PPO (shared)"}
PLOTS = os.path.join(RESULTS, "plots")
GROUPS = {"": ["fixed", "actuated", "idqn", "sdqn", "cdqn", "ppo"],                    # trained on normal demand only
          "mix": ["fixed", "actuated", "idqnmix", "sdqnmix", "cdqnmix", "ppomix"]}   # trained on all four demand levels
METRICS = [("avg_wait_all", "Avg waiting time, ALL vehicles (s)", 1), ("avg_wait", "Avg waiting time, completed trips (s)", 1),
           ("wait_unfinished", "Waiting time of vehicles still in the network (s)", 1), ("p95_wait", "95th percentile vehicle wait (s)", 0),
           ("worst_lane_wait", "Worst-lane waiting time (s)", 0), ("avg_queue", "Avg queue (cars per intersection)", 1),
           ("avg_travel", "Avg travel time (s)", 1), ("throughput", "Throughput (trips completed in 1 h)", 0),
           ("vehicles_left", "Vehicles left in the network", 0), ("switches_per_hour", "Signal switches per junction per hour", 0)]


def base(kind):
    return re.sub(r"(mix)$", "", kind)


def name(kind):
    if kind in LAB:
        return LAB[kind]
    b = base(kind); m = " (mixed training)" if kind.endswith("mix") else ""
    for k in ("idqn", "sdqn", "cdqn", "ppo"):
        if b.startswith(k):
            return LAB[k] + (f" [{b[len(k):]}]" if b != k else "") + m
    return kind


def color(kind):
    for k in BASE_COL:
        if base(kind).startswith(k) and not (k == "ppo" and False):
            return BASE_COL[k]
    return "#999"


def comparison(grid, group, metric_list=METRICS):
    tag = f"{grid}x{grid}"
    s = pd.read_csv(os.path.join(RESULTS, f"eval_summary_{tag}.csv"))
    order = [c for c in GROUPS[group] if c in set(s.controller)]
    sfx = f"_{tag}" + (f"_{group}" if group else "")
    w = 0.8 / len(order)
    def bars(ax, m, title, legend=False):
        for i, c in enumerate(order):
            d = s[s.controller == c].set_index("demand").reindex(SCEN)
            ax.bar(np.arange(len(SCEN)) + (i - (len(order) - 1) / 2) * w, d[m], w, yerr=d[m + "_std"], color=color(c),
                   alpha=1 if c in ("fixed", "actuated") or not group else .9, label=name(c), capsize=2,
                   hatch="//" if c in ("cdqn", "cdqnmix") else None)
        ax.set_xticks(range(len(SCEN))); ax.set_xticklabels([x + ("*" if x in UNSEEN else "") for x in SCEN]); ax.set_title(title, fontsize=10)
        ax.grid(axis="y", alpha=.3)
        if m in ("avg_wait_all", "avg_wait", "p95_wait", "worst_lane_wait"):
            ax.set_yscale("log"); ax.set_title(title + " [log scale]", fontsize=10)
        if legend:
            ax.legend(fontsize=8)
    fig, axes = plt.subplots(2, 3, figsize=(17, 8))
    for ax, (m, t, _) in zip(axes.flat, [x for x in metric_list if x[0] in ("avg_wait_all", "avg_wait", "p95_wait", "worst_lane_wait", "avg_queue", "throughput")]):
        bars(ax, m, t, legend=(m == "avg_wait_all"))
    plt.suptitle(f"{tag} grid - {'trained on mixed demand' if group else 'trained on normal demand only'}   (* = scenario never seen in training; mean +/- std)")
    plt.tight_layout(); plt.savefig(os.path.join(PLOTS, f"comparison_all_metrics{sfx}.png"), dpi=130); plt.close()
    fig, ax = plt.subplots(figsize=(9, 4.6)); bars(ax, "avg_wait_all", "Average waiting time of all vehicles (s), lower is better", True)
    plt.tight_layout(); plt.savefig(os.path.join(PLOTS, f"comparison_waiting_time{sfx}.png"), dpi=140); plt.close()
    out = []
    for m, t, nd in metric_list:
        out.append(f"\n**{t}**\n\n| Controller | " + " | ".join(x + ("*" if x in UNSEEN else "") for x in SCEN) + " |\n|---|" + "---|" * len(SCEN))
        for c in order:
            d = s[s.controller == c].set_index("demand").reindex(SCEN)
            out.append(f"| {name(c)} | " + " | ".join(f"{d.loc[x, m]:.{nd}f} ± {d.loc[x, m + '_std']:.{nd}f}" for x in SCEN) + " |")
    open(os.path.join(RESULTS, f"tables{sfx}.md"), "w").write("\n".join(out) + "\n")


def learning_curves(grid, kinds, suffix):
    tag = f"{grid}x{grid}"; pre = "g3_" if grid == 3 else ""
    refp = os.path.join(RESULTS, f"val_reference_{tag}.json")
    ref = json.load(open(refp)) if os.path.exists(refp) else {}
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2)); rows = []
    for kind in kinds:
        logs = [pd.read_csv(f) for f in sorted(glob.glob(os.path.join(MODELS, f"{pre}{kind}_s?_log.csv")))]
        if not logs:
            continue
        n = min(len(l) for l in logs)
        for k, (col, title) in enumerate([("train_reward", "Training return per episode (sum of rewards)"),
                                          ("train_avg_queue", "Average queue length during training (cars/intersection)")]):
            M = np.stack([l[col].values[:n] for l in logs])
            sm = lambda x: pd.Series(x).rolling(10, min_periods=1).mean().values
            m, sd = sm(M.mean(0)), sm(M.std(0))
            ax[k].plot(m, color=color(kind), label=name(kind)); ax[k].fill_between(range(n), m - sd, m + sd, color=color(kind), alpha=.15)
            ax[k].set_title(title, fontsize=9); ax[k].set_xlabel("training episode (1 h of traffic each)")
        V = [l.dropna(subset=["val_wait"]) for l in logs]
        x = V[0].episode.values; nv = min(len(v) for v in V); x = x[:nv]
        M = np.stack([v.val_wait.values[:nv] for v in V])
        ax[2].plot(x, M.mean(0), color=color(kind), label=name(kind), marker="o", ms=3)
        ax[2].fill_between(x, M.mean(0) - M.std(0), M.mean(0) + M.std(0), color=color(kind), alpha=.15)
        best = M.mean(0).min(); conv = x[np.argmax(M.mean(0) <= best * 1.05)]
        rows.append(dict(grid=tag, controller=name(kind), seeds=len(logs), best_val_wait=best,
                         episodes_to_within_5pct_of_best=int(conv), final_val_wait=M.mean(0)[-1]))
    for k_ in ("fixed", "actuated"):
        key = k_ + ("_mix" if suffix else "")
        if key in ref:
            ax[2].axhline(ref[key], color=BASE_COL[k_], ls="--", label=LAB[k_])
    ax[2].set_title("Validation: avg waiting time of all vehicles (s), greedy policy" + ("\n(mean of normal, rush, uneven)" if suffix else ""), fontsize=9)
    ax[2].set_xlabel("training episode"); ax[0].legend(fontsize=8); ax[2].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(os.path.join(PLOTS, f"learning_curves_{tag}{suffix}.png"), dpi=130); plt.close()
    return pd.DataFrame(rows)


def training_time():
    rows = []
    for f in sorted(glob.glob(os.path.join(MODELS, "*_s?_meta.json"))):
        m = json.load(open(f)); nm = os.path.basename(f)[:-10]
        g = 3 if nm.startswith("g3_") else 2
        kind, seed = re.match(r"(?:g3_)?(.*)_s(\d)$", nm).groups()
        rows.append(dict(**{**m, "grid": g}, controller=kind, seed=int(seed)))
    df = pd.DataFrame(rows); df.to_csv(os.path.join(RESULTS, "training_time.csv"), index=False)
    return df


IMPROVE = [("sdqn", "baseline\n(diff-wait reward)"), ("sdqnsp", "+ switching\npenalty 0.3"), ("sdqnq", "queue\nreward"),
           ("sdqnqsp", "queue reward\n+ penalty"), ("sdqnpr", "pressure\nreward"), ("sdqnlong", "2.5x longer\ntraining"),
           ("sdqnqlong", "queue reward,\n2.5x longer")]


def improvements():
    """Improvement experiments (shared DQN, trained on normal demand only, 2x2 grid)."""
    s = pd.read_csv(os.path.join(RESULTS, "eval_summary_2x2.csv"))
    rows = [(k, lab) for k, lab in IMPROVE if k in set(s.controller)]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.3))
    for ax, d in zip(axes, ["normal", "rush", "uneven"]):
        vals = [s[(s.controller == k) & (s.demand == d)].iloc[0] for k, _ in rows]
        ax.bar(range(len(rows)), [v.avg_wait_all for v in vals], yerr=[v.avg_wait_all_std for v in vals], color="#d9822b", capsize=2)
        for k_, c in (("actuated", "#2b2b2b"), ("fixed", "#8c8c8c")):
            ax.axhline(s[(s.controller == k_) & (s.demand == d)].avg_wait_all.iloc[0], color=c, ls="--", label=LAB[k_])
        ax.set_xticks(range(len(rows))); ax.set_xticklabels([l for _, l in rows], fontsize=7); ax.set_title(f"{d} demand: avg wait, all vehicles (s)", fontsize=10)
        ax.set_yscale("log" if d != "normal" else "linear"); ax.grid(axis="y", alpha=.3)
    axes[0].legend(fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(PLOTS, "improvements_2x2.png"), dpi=130); plt.close()


if __name__ == "__main__":
    os.makedirs(PLOTS, exist_ok=True)
    conv = []
    for grid in (2, 3):
        if not os.path.exists(os.path.join(RESULTS, f"eval_summary_{grid}x{grid}.csv")):
            continue
        for g in GROUPS:
            comparison(grid, g)
            conv.append(learning_curves(grid, [k for k in GROUPS[g] if k not in ("fixed", "actuated")], "_mix" if g else ""))
    improvements()
    pd.concat(conv).to_csv(os.path.join(RESULTS, "convergence.csv"), index=False)
    print(training_time().groupby(["grid", "controller"]).train_time_s.mean())

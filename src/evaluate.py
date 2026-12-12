"""Evaluate every controller on every scenario with 3 test seeds (identical traffic files for all).

   python src/evaluate.py --grid 2 [--workers 10]   -> results/eval_raw_2x2.csv, results/eval_summary_2x2.csv
   python src/evaluate.py --grid 3                  -> results/eval_raw_3x3.csv, results/eval_summary_3x3.csv

Scenarios: the 4 demand levels (light, normal, rush, uneven) plus two scenarios NEVER used in training:
  surge   normal demand + a 20-minute burst of extra traffic (per-entry rate in that window:
          750 veh/h on 2x2, above rush (650); 600 veh/h on 3x3, equal to rush)
  blocked normal demand, but one inner road is practically blocked for 20 minutes (speed 0.2 m/s)
Controllers: fixed-time, actuated and every trained model found in results/models (3 training seeds each).
Model names: [g3_]<kind>_s<seed>.pt   kind = idqn | sdqn | cdqn | ppo, optionally with a tag, and "mix" if it was
trained on mixed demand.
"""
import os, sys, glob, json, re, argparse
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from baselines import FIXED, ACTUATED

SCENARIOS = DEMANDS + UNSEEN


def find_kinds(grid):
    """All trained model kinds of this grid, e.g. ['idqn', 'sdqn', ..., 'ppomix']."""
    pre = "g3_" if grid == 3 else ""
    kinds = set()
    for f in glob.glob(os.path.join(MODELS, "*_s*.pt")):
        m = re.match(r"(.*)_s(\d+)\.pt$", os.path.basename(f))
        name = m.group(1)
        if (grid == 3) == name.startswith("g3_"):
            kinds.add(name[len(pre):])
    return sorted(kinds)


def load_controller(grid, kind, seed):
    path = os.path.join(MODELS, f"{'g3_' if grid == 3 else ''}{kind}_s{seed}.pt")
    if kind.startswith("ppo"):
        from ppo import PPOController
        return PPOController.load(path)
    from dqn import DQNController
    return DQNController.load(path)


def job(args):
    grid, kind, train_seed, demand, test_seed = args
    env_args = dict(demand=demand, route_seed=test_seed, sumo_seed=test_seed, grid=grid)
    if kind == "fixed":
        m = run_episode({**env_args, **FIXED})
    elif kind == "actuated":
        m = run_episode({**env_args, **ACTUATED})
    else:
        m = run_episode(env_args, load_controller(grid, kind, train_seed))
    m.update(grid=grid, controller=kind, train_seed=train_seed, demand=demand, test_seed=test_seed)
    return m


COLS = ["avg_wait", "avg_wait_all", "wait_unfinished", "p95_wait", "worst_lane_wait", "avg_queue", "avg_travel",
        "throughput", "vehicles_left", "switches_per_hour", "cum_reward"]


def summarise(df, kinds):
    order = ["fixed", "actuated"] + kinds
    g = df.groupby(["demand", "controller"])[COLS]
    summ = g.mean().join(g.std().add_suffix("_std")).reset_index()
    summ["controller"] = pd.Categorical(summ["controller"], order)
    summ["demand"] = pd.Categorical(summ["demand"], SCENARIOS)
    return summ.sort_values(["demand", "controller"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", type=int, default=2)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--kinds", nargs="*", default=None, help="restrict to these model kinds")
    a = ap.parse_args()
    grid, kinds = a.grid, a.kinds or find_kinds(a.grid)
    pre = "g3_" if grid == 3 else ""
    jobs = []
    for d in SCENARIOS:
        for ts in TEST_SEEDS:
            jobs += [(grid, "fixed", -1, d, ts), (grid, "actuated", -1, d, ts)]
            for kind in kinds:
                for tr in (0, 1, 2):
                    if os.path.exists(os.path.join(MODELS, f"{pre}{kind}_s{tr}.pt")):
                        jobs.append((grid, kind, tr, d, ts))
    with Pool(a.workers) as p:
        rows = p.map(job, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    tag = f"{grid}x{grid}"
    df.to_csv(os.path.join(RESULTS, f"eval_raw_{tag}.csv"), index=False)
    summ = summarise(df, kinds)
    summ.to_csv(os.path.join(RESULTS, f"eval_summary_{tag}.csv"), index=False)
    # reference lines for the learning curves: baselines on the validation traffic (route seed 200)
    ref = {}
    for k, v in (("fixed", FIXED), ("actuated", ACTUATED)):
        ref[k] = run_episode(dict(demand="normal", route_seed=200, sumo_seed=1000, grid=grid, **v))["avg_wait_all"]
        ref[k + "_mix"] = float(np.mean([run_episode(dict(demand=d, route_seed=200, sumo_seed=1000, grid=grid, **v))["avg_wait_all"]
                                         for d in ("normal", "rush", "uneven")]))
    json.dump(ref, open(os.path.join(RESULTS, f"val_reference_{tag}.json"), "w"))
    print(summ[["demand", "controller", "avg_wait", "avg_wait_all", "p95_wait", "worst_lane_wait", "throughput"]].round(2).to_string())

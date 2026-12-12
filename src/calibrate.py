"""Demand calibration: run fixed-time control on a grid with several demand rates and save the metrics.
   python src/calibrate.py 2    -> results/calibration.csv        (2x2)
   python src/calibrate.py 3    -> results/calibration_3x3.csv    (3x3: rates chosen so that the fixed-time wait of
                                   each level is similar to the 2x2 level with the same name)"""
import sys, os, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import make_routes as mr
from multiprocessing import Pool


def job(a):
    grid, name, ew, ns = a
    p = os.path.join(RESULTS, f"_cal_{grid}_{name}.rou.xml")
    n = mr.make("x", 7, p, rates=(ew, ns), grid=grid)
    import common
    common.route_file = lambda d, s, g=2: p
    m = run_episode(dict(demand="x", route_seed=7, sumo_seed=7, fixed_ts=True, grid=grid))
    os.remove(p)
    return dict(m, grid=grid, level=name, ew=ew, ns=ns, vehicles=n)


if __name__ == "__main__":
    grid = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    if grid == 2:
        cand = [("light", 200, 200), ("normal", 400, 400), ("rush", 650, 650), ("uneven", 900, 250)]
    else:   # sweep of symmetric rates + the chosen levels
        cand = [(f"sweep{r}", r, r) for r in (100, 200, 300, 400, 500, 600)] + \
               [(k, *v) for k, v in mr.DEMANDS[3].items()]
    with Pool(6) as p:
        rows = p.map(job, [(grid, *c) for c in cand])
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(RESULTS, "calibration.csv" if grid == 2 else "calibration_3x3.csv"), index=False)
    print(df[["level", "ew", "ns", "vehicles", "avg_wait", "avg_queue", "throughput", "vehicles_left"]].round(2).to_string())

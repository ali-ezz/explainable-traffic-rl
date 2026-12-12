"""Terminal demo: trained agents control the grid; every decision is printed with a SHAP explanation.
(The web dashboard, `python gui/server.py`, is the main demo; this script is the text-only alternative.)

  python demo/run_demo.py                        # shared DQN trained on mixed demand, rush demand, live matplotlib view
  python demo/run_demo.py --gui                  # open sumo-gui instead (needs XQuartz on macOS)
  python demo/run_demo.py --controller ppomix --demand uneven
  python demo/run_demo.py --controller actuated  # a baseline (no explanations; for side-by-side comparison)
  python demo/run_demo.py --grid 3 --controller cdqnmix --no-view
  (controllers: sdqnmix idqnmix cdqnmix ppomix = trained on all demand levels; sdqn idqn cdqn ppo = normal demand only)
  python demo/run_demo.py --no-view              # text only (works anywhere)
"""
import argparse, os, sys, time
# sumo-gui cannot run through libsumo (the fast in-process mode), so switch it off
# before SUMO is imported whenever the visual window is requested.
if "--gui" in sys.argv:
    os.environ.pop("LIBSUMO_AS_TRACI", None)
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from common import *
import xai, shap
from baselines import FIXED, ACTUATED

SIDE_POS = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}
GRID_POS = {"A0": (0, 0), "B0": (1, 0), "A1": (0, 1), "B1": (1, 1)}   # SUMO names: A=left column, 0=bottom row


class Viewer:
    """Simple live picture: each intersection shows its signal (which axis is green) and queue bars."""

    def __init__(self, env, title):
        import matplotlib.pyplot as plt
        self.plt = plt
        plt.ion()
        self.fig, self.ax = plt.subplots(figsize=(7, 7))
        self.title = title
        self.lanes = {ts: lane_sides(env, ts) for ts in env.ts_ids}
        self.env = env

    def draw(self, t, phases, decisions):
        ax = self.ax; ax.clear()
        s = self.env.sumo
        for ts, (gx, gy) in GRID_POS.items():
            cx, cy = gx * 4, gy * 4
            ns_green = phases[ts] == 0
            ax.add_patch(self.plt.Rectangle((cx - .35, cy - .35), .7, .7, color="#2e9b4a" if ns_green else "#c93c3c", alpha=.25))
            ax.plot([cx, cx], [cy - .3, cy + .3], lw=6, color="#2e9b4a" if ns_green else "#c93c3c")
            ax.plot([cx - .3, cx + .3], [cy, cy], lw=6, color="#c93c3c" if ns_green else "#2e9b4a")
            queue = {k: 0 for k in SIDE_POS}
            for lane, name in zip(self.env.traffic_signals[ts].lanes, self.lanes[ts]):
                queue[name.split("_")[0]] += s.lane.getLastStepHaltingNumber(lane)
            for side, (dx, dy) in SIDE_POS.items():
                n = queue[side]
                ax.plot([cx + dx * .5, cx + dx * (.5 + min(n, 20) * .09)], [cy + dy * .5, cy + dy * (.5 + min(n, 20) * .09)],
                        lw=7, color="#e07b00", solid_capstyle="butt")
                ax.text(cx + dx * 1.0 + dy * .25, cy + dy * 1.0 + dx * .25, str(n), fontsize=9, ha="center", va="center")
            ax.text(cx, cy - .55, f"{ts}: {'NS' if ns_green else 'EW'} green\n{decisions.get(ts, '')}", ha="center", va="top", fontsize=8)
        ax.set_xlim(-2, 6); ax.set_ylim(-2, 6); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{self.title}   t = {t:.0f} s\n(orange bars = queued cars on each approach)")
        self.fig.canvas.draw_idle(); self.plt.pause(0.001)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--controller", default="sdqnmix", help="model kind (sdqn, cdqnmix, ppo, ...) or fixed / actuated")
    ap.add_argument("--grid", type=int, default=2, choices=[2, 3])
    ap.add_argument("--demand", default="rush", choices=DEMANDS + UNSEEN)
    ap.add_argument("--seed", type=int, default=0, help="traffic / simulation seed (0-2 = test traffic)")
    ap.add_argument("--duration", type=int, default=600, help="simulated seconds to run")
    ap.add_argument("--delay", type=float, default=0.15, help="real seconds to wait between decisions")
    ap.add_argument("--gui", action="store_true", help="use sumo-gui")
    ap.add_argument("--no-view", action="store_true", help="no matplotlib window")
    ap.add_argument("--no-explain", action="store_true")
    ap.add_argument("--warmup", type=int, default=120, help="simulated seconds to run silently first, so roads are filled with traffic when the demo starts")
    a = ap.parse_args()

    learned = a.controller not in ("fixed", "actuated")
    kw = {}
    if not learned:
        kw = FIXED if a.controller == "fixed" else ACTUATED
    ctrl = xai.load(a.controller, 0, a.grid) if learned else None
    comm = bool(getattr(ctrl, "comm", False))
    if a.grid == 3:
        a.no_view = True                       # the matplotlib picture is drawn for the 2x2 grid only
    env = make_env(a.demand, a.seed, a.seed, use_gui=a.gui, num_seconds=a.duration + a.warmup, grid=a.grid, comm=comm, **kw)
    obs = env.reset()
    print(f"\n=== {a.controller} on {a.demand} demand (seed {a.seed}), {a.duration} s ===")
    if a.warmup:
        print(f"(warming up: first {a.warmup} s run silently so traffic builds up)")
    inner = getattr(env, "env", env)
    names = {ts: feature_names(inner, ts, comm) for ts in env.ts_ids}
    if learned and not a.no_explain:
        bg_path = os.path.join(xai.XAI_DIR, f"background_{'g3_' if a.grid == 3 else ''}{a.controller}_s0.npz")
        bg = np.load(bg_path) if os.path.exists(bg_path) else None
        explainers = {ts: shap.KernelExplainer(xai.score_fn(ctrl, ts), bg[ts] if bg is not None else np.stack([obs[ts]] * 2))
                      for ts in env.ts_ids}
    viewer = None if (a.no_view or a.gui) else Viewer(env, f"{a.controller} / {a.demand}")
    rec = Recorder(env, incident=a.demand == "blocked")
    done = False
    while not done:
        phases = {ts: int(np.argmax(obs[ts][:2])) for ts in obs}
        decisions, acts = {}, {}
        quiet = env.sim_step < a.warmup
        if learned:
            acts = apply_max_green(env, ctrl.act(obs))
        if learned and not quiet:
            print(f"\n--- t = {env.sim_step:.0f} s ---")
            for ts in obs:
                line = ""
                if not a.no_explain:
                    sv = explainers[ts].shap_values(obs[ts][None, :], nsamples=150, silent=True)[0]
                    score = xai.score_fn(ctrl, ts)(obs[ts][None, :])[0]
                    line = xai.explain_sentence(names[ts], obs[ts], acts[ts], sv, ts, score)
                else:
                    line = f"{ts}: action {xai.AXIS[acts[ts]]}"
                print(line)
                decisions[ts] = ("min green" if obs[ts][2] < 0.5 else "keep" if acts[ts] == phases[ts] else "SWITCH") + f" -> {xai.AXIS[acts[ts]]}"
        if viewer and not quiet:
            viewer.draw(env.sim_step, phases, decisions)
        obs, rew, dones, info = env.step(acts)
        if not quiet:
            rec.update(rew)
        done = dones["__all__"]
        if a.delay and learned and not quiet:
            time.sleep(a.delay)
    print(f"\nFinished. Mean queue per intersection: {np.mean(rec.queue):.1f} cars, "
          f"mean waiting time of vehicles in the network: {np.mean(rec.mean_wait_now):.2f} s, "
          f"worst lane wait (avg): {np.mean(rec.worst_wait):.0f} s")
    env.close()


if __name__ == "__main__":
    main()

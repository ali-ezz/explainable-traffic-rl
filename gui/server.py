"""Web dashboard backend (FastAPI + WebSocket).   Start:  python gui/server.py   then open http://localhost:8000

* /ws                websocket: the browser sends commands (start / pause / resume / speed / stop), the server streams one
                     frame per simulated second (vehicle positions, signal states, queues, live metrics, decisions).
* /api/config        what can be selected (grids, controllers, demands)
* /api/network       road geometry of a grid (drawn on the canvas)
* /api/results       evaluation results (CSV) for the comparison view
* /api/explain       "why?" explanation of one decision: SHAP + counterfactual + decision-tree rule
The simulation (SUMO via libsumo) runs in a background thread; only ONE simulation can run at a time.
"""
import os, sys, json, time, math, asyncio, threading, webbrowser
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
os.environ.setdefault("LIBSUMO_AS_TRACI", "1")
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from common import *
from baselines import FIXED, ACTUATED
import xai_extra as X
import torch, dqn, ppo  # noqa: E401,F401  (import torch in the main thread: a lazy import inside the simulation thread can hang)

app = FastAPI(title="Traffic signal control dashboard")
app.mount("/static", StaticFiles(directory=os.path.join(HERE, "static")), name="static")

SCENARIOS = DEMANDS + UNSEEN
LABELS = {  # controller kind -> human-readable name
    "fixed": "Fixed-time", "actuated": "Actuated (SUMO)",
    "idqn": "Independent DQN", "sdqn": "Shared DQN", "cdqn": "Communicating DQN", "ppo": "Shared PPO",
    "idqnmix": "Independent DQN (mixed training)", "sdqnmix": "Shared DQN (mixed training)",
    "cdqnmix": "Communicating DQN (mixed training)", "ppomix": "Shared PPO (mixed training)",
    "sdqnpr": "Shared DQN + pressure reward", "sdqnprmix": "Shared DQN + pressure reward (mixed training)",
    "cdqnprmix": "Communicating DQN + pressure reward (mixed training)",
    "sdqnsp": "Shared DQN + switching penalty", "sdqnq": "Shared DQN + queue reward",
    "sdqnqsp": "Shared DQN + queue reward + penalty", "sdqnlong": "Shared DQN, 500 episodes",
    "sdqnqlong": "Shared DQN + queue reward, 500 episodes",
}


def label(kind):
    if kind in LABELS:
        return LABELS[kind]
    base = kind.replace("mix", "")
    for k in ("idqn", "sdqn", "cdqn", "ppo"):
        if base.startswith(k):
            return LABELS[k + ("mix" if kind.endswith("mix") else "")] + f" [{base[len(k):] or 'variant'}]"
    return kind


def available_models(grid):
    from evaluate import find_kinds
    pre = "g3_" if grid == 3 else ""
    order = ["idqn", "sdqn", "cdqn", "ppo", "idqnmix", "sdqnmix", "cdqnmix", "ppomix"]
    # curated list: the four main learners (normal / mixed training) and the improved pressure-reward variants
    keep = ["idqn", "sdqn", "cdqn", "ppo", "idqnmix", "sdqnmix", "cdqnmix", "ppomix", "sdqnpr", "sdqnprmix", "cdqnprmix"]
    kinds = [k for k in find_kinds(grid) if k in keep and os.path.exists(os.path.join(MODELS, f"{pre}{k}_s0.pt"))]
    return sorted(kinds, key=lambda k: (order.index(k) if k in order else 99, k))


# ------------------------------------------------------------------ static info
@app.get("/")
def index():
    return FileResponse(os.path.join(HERE, "static", "index.html"))


@app.get("/api/config")
def config():
    out = {"grids": {}, "scenarios": SCENARIOS}
    for g in (2, 3):
        out["grids"][g] = [dict(id="fixed", name=LABELS["fixed"]), dict(id="actuated", name=LABELS["actuated"])] + \
                          [dict(id=k, name=label(k)) for k in available_models(g)]
    return out


@app.get("/api/network")
def network(grid: int = 2):
    import sumolib
    net = sumolib.net.readNet(net_file(grid))
    roads = [[[list(p) for p in l.getShape()] for l in e.getLanes()] for e in net.getEdges()]
    lanes = {l.getID(): [list(p) for p in l.getShape()] for e in net.getEdges() for l in e.getLanes()}
    nodes = [dict(id=n.getID(), x=n.getCoord()[0], y=n.getCoord()[1], tls=n.getType() == "traffic_light",
                  shape=[list(p) for p in n.getShape()]) for n in net.getNodes()]
    return dict(roads=roads, lanes=lanes, nodes=nodes)


@app.get("/api/results")
def results():
    out = {}
    for g in (2, 3):
        p = os.path.join(RESULTS, f"eval_summary_{g}x{g}.csv")
        if os.path.exists(p):
            df = pd.read_csv(p)
            df["name"] = df.controller.map(label)
            out[g] = json.loads(df.to_json(orient="records"))
    return out


# ------------------------------------------------------------------ simulation session
class Session:
    """One running simulation. Lives in its own thread; talks to the websocket through a thread-safe queue."""

    def __init__(self, loop, grid, controller, demand, seed, speed):
        self.loop, self.grid, self.kind, self.demand, self.seed = loop, grid, controller, demand, seed
        self.speed = speed
        self.run_ev = threading.Event(); self.run_ev.set()      # cleared = paused
        self.stop_flag = False
        self.out = asyncio.Queue(maxsize=400)
        self.decisions, self.dec_id, self.history = {}, 0, {}     # decision id -> record; recent observations per intersection
        self.latest_ok = {}
        self.latest = {}                                          # ts -> id of its latest decision
        self.ctrl, self.names, self.trees = None, {}, None
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.step_count = 0

    def push(self, msg):
        def put():
            try:
                self.out.put_nowait(msg)
            except asyncio.QueueFull:
                pass                                              # slow client: drop the frame
        self.loop.call_soon_threadsafe(put)

    # ---- the simulation loop
    def run(self):
        env = None
        try:
            kw = {}
            if self.kind == "fixed":
                kw = FIXED
            elif self.kind == "actuated":
                kw = ACTUATED
            else:
                from evaluate import load_controller
                self.ctrl = load_controller(self.grid, self.kind, 0)
            comm = bool(getattr(self.ctrl, "comm", False))
            env = make_env(self.demand, self.seed, self.seed, grid=self.grid, comm=comm, **kw)
            obs = env.reset()
            self.env = env
            self.rec = Recorder(env, incident=self.demand == "blocked")
            inner = getattr(env, "env", env)
            self.names = {ts: feature_names(inner, ts, comm) for ts in env.ts_ids}
            self.side_lanes = {}
            for ts in env.ts_ids:
                ls = lane_sides(inner, ts)
                d = {"north": [], "south": [], "east": [], "west": []}
                for lane, n in zip(inner.traffic_signals[ts].lanes, ls):
                    d[n.split("_")[0]].append(lane)
                self.side_lanes[ts] = d
            self.push(dict(type="started", grid=self.grid, kind=self.kind, name=label(self.kind), demand=self.demand,
                           ts=list(env.ts_ids), controlled={ts: list(env.sumo.trafficlight.getControlledLanes(ts)) for ts in env.ts_ids},
                           learned=self.ctrl is not None))
            orig = inner._sumo_step
            self.pending_decisions = []

            def hooked():
                self.run_ev.wait()                                # pause
                if self.stop_flag:
                    raise StopIteration
                orig()
                self.frame_hook()
            inner._sumo_step = hooked
            # Recorder wrapped _sumo_step before us; our hook wraps the Recorder's hook, so waits are tracked as well
            done = False
            while not done:
                if self.ctrl is not None:
                    acts = apply_max_green(env, self.ctrl.act(obs))
                    for ts, o in obs.items():
                        self.dec_id += 1
                        self.decisions[self.dec_id] = dict(ts=ts, t=env.sim_step, obs=o.copy(), action=int(acts[ts]),
                                                          cur=current_phase_of(o))
                        self.latest[ts] = self.dec_id
                        if o[2] > 0.5:
                            self.latest_ok[ts] = self.dec_id         # latest decision that can actually change the signal
                        self.history.setdefault(ts, []).append(o.copy())
                        self.history[ts] = self.history[ts][-300:]
                        self.pending_decisions.append(dict(id=self.dec_id, ts=ts, t=int(env.sim_step), action=int(acts[ts]),
                                                           switch=bool(int(acts[ts]) != current_phase_of(o) and o[2] > 0.5)))
                    self.decisions = dict(list(self.decisions.items())[-600:])
                else:
                    acts = {}
                obs, rew, dones, info = env.step(acts)
                self.rec.update(rew)
                done = dones["__all__"]
            self.push(dict(type="done", t=env.sim_step, metrics=self.live_metrics()))
        except StopIteration:
            pass
        except Exception as e:                                    # show the error in the browser instead of dying silently
            import traceback; traceback.print_exc()
            self.push(dict(type="error", message=str(e)))
        finally:
            try:
                if env is not None:
                    env.close()
            except Exception:
                pass
            self.push(dict(type="stopped"))

    def live_metrics(self):
        s = self.env.sumo
        w = np.array(list(self.rec.waited.values()) or [0.0])
        q = np.mean(self.rec.queue[-3:]) if self.rec.queue else 0.0
        return dict(vehicles=len(s.vehicle.getIDList()), avg_wait_all=float(w.mean()), avg_queue=float(q),
                    arrived=int(getattr(self, "arrived", 0)), switches=int(self.rec.switches),
                    worst_lane=float(self.rec.worst_wait[-1]) if self.rec.worst_wait else 0.0)

    def frame_hook(self):
        """Called after every simulated second: stream a frame, paced by the speed setting."""
        s = self.env.sumo
        self.arrived = getattr(self, "arrived", 0) + s.simulation.getArrivedNumber()
        self.step_count += 1
        speed = self.speed
        stride = max(1, math.ceil(speed / 20.0))                 # at most ~20 frames per real second
        if self.step_count % stride == 0:
            veh = []
            for v in s.vehicle.getIDList():
                x, y = s.vehicle.getPosition(v)
                veh.append([round(x, 1), round(y, 1), round(s.vehicle.getAngle(v)), 1 if s.vehicle.getSpeed(v) < 0.1 else 0])
            sig = {ts: s.trafficlight.getRedYellowGreenState(ts) for ts in self.env.ts_ids}
            q = {ts: {side: int(sum(s.lane.getLastStepHaltingNumber(l) for l in ls)) for side, ls in d.items()}
                 for ts, d in self.side_lanes.items()}
            msg = dict(type="frame", t=s.simulation.getTime(), veh=veh, sig=sig, q=q, m=self.live_metrics(),
                       dec=self.pending_decisions)
            self.pending_decisions = []
            self.push(msg)
        if speed < 400:
            time.sleep(1.0 / max(speed, 0.1))                    # speed = simulated seconds per real second


def current_phase_of(o):
    return 0 if o[0] > 0.5 else 1


SESSION = {"s": None}


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await websocket.accept()
    loop = asyncio.get_running_loop()
    forward_task = None

    async def forward(sess):
        while True:
            msg = await sess.out.get()
            await websocket.send_text(json.dumps(msg))
            if msg["type"] in ("stopped", "error"):
                if msg["type"] == "stopped":
                    return

    def kill():
        s = SESSION["s"]
        if s is not None:
            s.stop_flag = True; s.run_ev.set()
            s.thread.join(timeout=5)
            SESSION["s"] = None
    try:
        while True:
            msg = json.loads(await websocket.receive_text())
            cmd = msg.get("cmd")
            s = SESSION["s"]
            if cmd == "start":
                if forward_task:
                    forward_task.cancel()
                await asyncio.to_thread(kill)
                sess = Session(loop, int(msg.get("grid", 2)), msg.get("controller", "actuated"), msg.get("demand", "normal"),
                               int(msg.get("seed", 0)), float(msg.get("speed", 10)))
                SESSION["s"] = sess
                sess.thread.start()
                forward_task = asyncio.create_task(forward(sess))
            elif cmd == "pause" and s:
                s.run_ev.clear()
            elif cmd == "resume" and s:
                s.run_ev.set()
            elif cmd == "speed" and s:
                s.speed = float(msg.get("speed", 10))
            elif cmd == "stop":
                await asyncio.to_thread(kill)
    except WebSocketDisconnect:
        pass
    finally:
        if forward_task:
            forward_task.cancel()
        await asyncio.to_thread(kill)


# ------------------------------------------------------------------ explanations
_TREES = {}


def tree_for(grid, kind):
    key = (grid, kind)
    if key not in _TREES:
        p = os.path.join(RESULTS, "xai", f"tree_{'g3_' if grid == 3 else ''}{kind}_s0.json")
        _TREES[key] = json.load(open(p)) if os.path.exists(p) else None
    return _TREES[key]


def explain_decision(sess, dec):
    import shap, xai
    ts, o = dec["ts"], dec["obs"]
    names = sess.names[ts]
    f = xai.score_fn(sess.ctrl, ts)
    score = float(f(o[None])[0])
    hist = np.array(sess.history.get(ts, [o])[-120:])
    bg = hist[:: max(1, len(hist) // 25)]
    bg = np.vstack([bg, np.zeros_like(o)[None]])                  # include the empty-road state
    ex = shap.KernelExplainer(f, bg)
    sv = ex.shap_values(o[None], nsamples=200, silent=True)[0]
    groups = xai.group_shap(names, sv)
    top = sorted(zip(names, o, sv), key=lambda r: -abs(r[2]))[:8]
    act, cf = X.counterfactuals(f, names, o)
    cur = dec["cur"]
    out = dict(ts=ts, t=dec["t"], action=dec["action"], action_name=X.AXIS[dec["action"]], current=X.AXIS[cur],
               switch=dec["action"] != cur, min_green_ok=bool(o[2] > 0.5), score=score, base_score=float(np.ravel(ex.expected_value)[0]),
               cars=X.side_cars(names, o), groups=groups,
               features=[dict(name=n, value=round(float(v), 3), shap=round(float(s), 3)) for n, v, s in top],
               sentence=xai.explain_sentence(names, o, dec["action"], sv, ts, score),
               counterfactual=dict(sentence=X.cf_sentence(act, cur, cf, bool(o[2] > 0.5)), options=cf[:4]))
    tree = tree_for(sess.grid, sess.kind)
    if tree:
        a, conds = X.tree_path(tree, X.tree_features(names, o))
        out["rule"] = dict(action=a, action_name=X.AXIS[a], conditions=conds, fidelity=tree["fidelity"],
                           agrees=a == dec["action"])
    return out


@app.get("/api/explain")
async def explain(ts: str | None = None, id: int | None = None):
    s = SESSION["s"]
    if s is None or s.ctrl is None:
        return JSONResponse(dict(error="Start a simulation with a learned controller (DQN/PPO) to see explanations. "
                                       "Fixed-time and actuated controllers are rule-based and have no neural network to explain."))
    did = id if id is not None else s.latest_ok.get(ts, s.latest.get(ts))
    dec = s.decisions.get(did)
    if dec is None:
        return JSONResponse(dict(error="No decision recorded yet - let the simulation run a few seconds."))
    return await asyncio.to_thread(explain_decision, s, dec)


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    if "--no-browser" not in sys.argv:
        threading.Timer(1.2, lambda: webbrowser.open(f"http://localhost:{port}")).start()
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")

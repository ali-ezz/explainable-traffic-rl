"""Shared helpers: paths, environment creation and metric collection.

The environment is sumo-rl's multi-agent SumoEnvironment (the class that
`sumo_rl.parallel_env` wraps). One agent = one traffic light. `reset()` and
`step()` use dictionaries {intersection_id: value}, exactly like PettingZoo's
parallel API.

State per agent (19 numbers, 2 green phases; the same on the 2x2 and the 3x3 grid):
    [phase one-hot (2), min-green-passed flag (1), lane density (8), lane queue (8)]
With neighbour communication ("comm" agents) 8 more numbers are appended: for each compass side
(N, S, E, W) the mean queue and mean density of the neighbouring intersection (0 if there is none).
Action : index of the green phase to show next (0 = North-South, 1 = East-West).
Reward : decrease of the accumulated waiting time of the cars at the junction
         ("diff-waiting-time"), so less waiting -> positive reward.
"""
import os, sys, time, tempfile, shutil
import numpy as np
import xml.etree.ElementTree as ET

import sumo_setup  # noqa: F401  (sets SUMO_HOME before sumo_rl / sumolib are imported)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sumo"))


def net_file(grid=2, actuated=False):
    """Network file of the grid (2 -> 2x2, 3 -> 3x3); `actuated` = same grid with SUMO's actuated signal program."""
    return os.path.join(ROOT, "sumo", f"grid{grid}x{grid}{'_actuated' if actuated else ''}.net.xml")


NET = net_file(2)
RESULTS = os.path.join(ROOT, "results")
MODELS = os.path.join(RESULTS, "models")
DEMANDS = ["light", "normal", "rush", "uneven"]
UNSEEN = ["surge", "blocked"]          # scenarios never seen in training: demand surge, slowed-down lane
TEST_SEEDS = [0, 1, 2]
TRAIN_ROUTE_SEEDS = [100, 101, 102, 103, 104]

# Environment settings (realistic timing): a decision every 5 s, yellow 3 s,
# at least 10 s of green before a switch is allowed.
ENV_KW = dict(delta_time=5, yellow_time=3, min_green=10, max_green=60,
              reward_fn="diff-waiting-time", time_to_teleport=-1,
              sumo_warnings=False, add_system_info=True, add_per_agent_info=True)
EPISODE_SECONDS = 3600


def route_file(demand, seed, grid=2):
    from make_routes import route_path, make
    if demand == "blocked":                 # "blocked" uses normal traffic; the incident is added in run_episode
        demand = "normal"
    p = route_path(demand, seed, grid)
    if not os.path.exists(p):
        make(demand, seed, p, grid=grid)
    return p


class CommEnv:
    """Wrapper that adds the neighbours' queues to every agent's observation (neighbour-communication agents).
    Everything else is forwarded to the wrapped sumo-rl environment."""

    SIDES = ["north", "south", "east", "west"]

    def __init__(self, env, net_path):
        import sumolib
        self.env = env
        net = sumolib.net.readNet(net_path)
        self.nbr = {}
        for ts in env.ts_ids:
            cx, cy = net.getNode(ts).getCoord()
            d = {}
            for e in net.getNode(ts).getIncoming() + net.getNode(ts).getOutgoing():
                for n in (e.getFromNode(), e.getToNode()):
                    if n.getID() in env.ts_ids and n.getID() != ts:
                        x, y = n.getCoord()
                        d["north" if y > cy else "south" if y < cy else "east" if x > cx else "west"] = n.getID()
            self.nbr[ts] = d

    def __getattr__(self, name):
        return getattr(self.env, name)

    def _augment(self, obs):
        summ = {ts: (float(np.mean(o[3 + 8:])), float(np.mean(o[3:3 + 8]))) for ts, o in obs.items()}   # (queue, density)
        out = {}
        for ts, o in obs.items():
            extra = []
            for side in self.SIDES:
                n = self.nbr[ts].get(side)
                extra += list(summ[n]) if n in summ else [0.0, 0.0]
            out[ts] = np.concatenate([o, np.array(extra, dtype=np.float32)]).astype(np.float32)
        return out

    def reset(self, *a, **k):
        return self._augment(self.env.reset(*a, **k))

    def step(self, acts):
        obs, rew, dones, info = self.env.step(acts)
        return self._augment(obs), rew, dones, info


def make_env(demand, route_seed, sumo_seed, fixed_ts=False, use_gui=False, tripinfo=None,
             num_seconds=EPISODE_SECONDS, actuated=False, grid=2, comm=False, reward="diff-waiting-time"):
    """Create the multi-agent environment. grid 2|3, comm=True adds neighbour queues to the observation,
    reward = sumo-rl reward name ('diff-waiting-time' default, or 'queue')."""
    import sumo_rl
    extra = f"--tripinfo-output {tripinfo}" if tripinfo else None
    kw = dict(ENV_KW, reward_fn=reward)
    net = net_file(grid, actuated)
    env = sumo_rl.SumoEnvironment(net_file=net, route_file=route_file(demand, route_seed, grid),
                                  use_gui=use_gui, num_seconds=num_seconds, sumo_seed=sumo_seed,
                                  fixed_ts=fixed_ts, additional_sumo_cmd=extra, single_agent=False, **kw)
    env._net_path = net_file(grid)
    return CommEnv(env, net) if comm else env


def incident_lanes(env):
    """Lanes of the 'blocked' scenario: both lanes of one inner road that leads into the middle of the grid."""
    import sumolib
    net = sumolib.net.readNet(env._net_path)
    centre = sorted(env.ts_ids)[len(env.ts_ids) // 2 if len(env.ts_ids) > 4 else 1]
    for e in sorted(net.getEdges(), key=lambda e: e.getID()):
        if e.getToNode().getID() == centre and e.getFromNode().getID() in env.ts_ids:
            return [l.getID() for l in e.getLanes()]


INCIDENT = (1200, 2400, 0.2)      # from t=1200 s to 2400 s the road is practically blocked (speed 0.2 m/s)


class Recorder:
    """Collects the evaluation metrics during one episode.
    * every decision step (5 s): queue length, worst lane waiting time, mean waiting time of cars in the network
    * every simulated second (via a hook): how long every vehicle has been standing still, so that vehicles that are
      still in the network at the end are counted too (SUMO's trip statistics only contain finished trips)."""

    def __init__(self, env, incident=False):
        self.env = env
        self.queue, self.worst_wait, self.mean_wait_now, self.rewards = [], [], [], 0.0
        self.lanes = sorted({l for ts in env.ts_ids for l in env.traffic_signals[ts].lanes})
        self.waited, self.switches, self._phase = {}, 0, {}
        self.incident = incident_lanes(env) if incident else None
        inner = getattr(env, "env", env)                      # the real sumo-rl env (CommEnv wraps it)
        orig = inner._sumo_step                              # call self._tick() after every simulated second

        def hooked():
            orig(); self._tick()
        inner._sumo_step = hooked

    def _tick(self):
        s = self.env.sumo
        t = s.simulation.getTime()
        if self.incident:                                     # slow lane during the incident window
            on = INCIDENT[0] <= t < INCIDENT[1]
            for l in self.incident:
                s.lane.setMaxSpeed(l, INCIDENT[2] if on else 13.9)
        for v in s.vehicle.getIDList():
            if s.vehicle.getSpeed(v) < 0.1:
                self.waited[v] = self.waited.get(v, 0) + 1
            else:
                self.waited.setdefault(v, 0)

    def update(self, rewards=None):
        s = self.env.sumo
        q = sum(s.lane.getLastStepHaltingNumber(l) for l in self.lanes)
        self.queue.append(q / len(self.env.ts_ids))                     # avg queue per intersection
        self.worst_wait.append(max(s.lane.getWaitingTime(l) for l in self.lanes))   # worst lane right now
        veh = s.vehicle.getIDList()
        self.mean_wait_now.append(np.mean([s.vehicle.getWaitingTime(v) for v in veh]) if veh else 0.0)
        for ts in self.env.ts_ids:                                      # phase changes (signal switching)
            g = self.env.traffic_signals[ts].green_phase
            if ts in self._phase and g != self._phase[ts]:
                self.switches += 1
            self._phase[ts] = g
        if rewards:
            self.rewards += float(sum(rewards.values()))

    def vehicle_waits(self):
        """(wait of all vehicles seen so far, wait of those still in the network now)"""
        alive = set(self.env.sumo.vehicle.getIDList())
        w = np.array(list(self.waited.values()) or [0.0], dtype=float)
        wl = np.array([self.waited.get(v, 0) for v in alive] or [0.0], dtype=float)
        return w, wl


def read_tripinfo(path):
    """Average waiting time / travel time per completed trip and throughput."""
    root = ET.parse(path).getroot()
    trips = root.findall("tripinfo")
    if not trips:
        return dict(avg_wait=np.nan, avg_travel=np.nan, throughput=0)
    return dict(avg_wait=float(np.mean([float(t.get("waitingTime")) for t in trips])),
                avg_travel=float(np.mean([float(t.get("duration")) for t in trips])),
                throughput=len(trips))


def apply_max_green(env, acts, max_green=ENV_KW["max_green"]):
    """Safety rule (also used by real controllers): a phase may not stay green longer than max_green seconds.
    sumo-rl ignores its own max_green argument, so we enforce it here: if an agent wants to keep the
    current phase after max_green seconds, the other phase is used instead. This prevents starving a road."""
    acts = dict(acts)
    for ts, a in acts.items():
        sig = env.traffic_signals[ts]
        if a == sig.green_phase and sig.time_since_last_phase_change >= max_green:
            acts[ts] = (sig.green_phase + 1) % sig.num_green_phases
    return acts


def run_episode(env_args, policy=None, tmpdir=None):
    """Run one full episode.

    env_args : dict for make_env (demand, route_seed, sumo_seed, grid, ...)
    policy   : object with .reset(env) and .act(obs_dict) -> action dict, or None (fixed-time/actuated)
    Returns a dict of metrics for the episode:
      avg_wait         mean waiting time per COMPLETED trip
      avg_wait_all     mean waiting time over ALL vehicles incl. those still driving at the end
      wait_unfinished  mean waiting time of the vehicles still in the network at the end
      p95_wait         95th percentile of the per-vehicle waiting time (fairness between vehicles)
      worst_lane_wait  mean over time of the longest waiting time of any lane (fairness between roads)
    """
    tmpdir = tmpdir or tempfile.mkdtemp(prefix="trip_")
    trip = os.path.join(tmpdir, "tripinfo.xml")
    env_args = dict(env_args)
    if policy is not None and getattr(policy, "comm", False):
        env_args["comm"] = True
    env = make_env(tripinfo=trip, **env_args)
    obs = env.reset()
    if policy is not None:
        policy.reset(env)
    rec = Recorder(env, incident=env_args.get("demand") == "blocked")
    done = False
    while not done:
        acts = apply_max_green(env, policy.act(obs)) if policy is not None else {}
        obs, rew, dones, info = env.step(acts)
        rec.update(rew)
        done = dones["__all__"]
    left = len(env.sumo.vehicle.getIDList())          # vehicles still in the network at the end
    w_all, w_left = rec.vehicle_waits()
    n_ts = len(env.ts_ids)
    env.close()
    m = read_tripinfo(trip)
    m.update(avg_queue=float(np.mean(rec.queue)), worst_lane_wait=float(np.mean(rec.worst_wait)),
             mean_wait_now=float(np.mean(rec.mean_wait_now)), cum_reward=rec.rewards, vehicles_left=left,
             avg_wait_all=float(w_all.mean()), wait_unfinished=float(w_left.mean()) if left else 0.0,
             p95_wait=float(np.percentile(w_all, 95)), switches_per_hour=rec.switches / n_ts)
    shutil.rmtree(tmpdir, ignore_errors=True)
    return m


# ---------------------------------------------------------------- feature names
def lane_sides(env, ts):
    """Compass side (north/south/east/west) each incoming lane of intersection `ts` comes from,
    plus a lane index within that side, e.g. 'north_lane0'."""
    import sumolib
    net = sumolib.net.readNet(env._net_path)
    cx, cy = net.getNode(ts).getCoord()
    out, seen = [], {}
    for l in env.traffic_signals[ts].lanes:
        x, y = net.getLane(l).getEdge().getFromNode().getCoord()
        s = ("north" if y > cy else "south") if abs(y - cy) > abs(x - cx) else ("east" if x > cx else "west")
        k = seen.get(s, 0); seen[s] = k + 1
        out.append(f"{s}_lane{k}")
    return out


def feature_names(env, ts, comm=False):
    """Readable names for the 19 state features of intersection `ts` (+8 neighbour features if comm)."""
    sig = env.traffic_signals[ts]
    lanes = lane_sides(env, ts)
    names = [f"phase_{n}" for n in ["NS_green", "EW_green"][:sig.num_green_phases]] + ["min_green_passed"]
    names += [f"density_{n}" for n in lanes] + [f"queue_{n}" for n in lanes]
    if comm:
        for side in CommEnv.SIDES:
            names += [f"nbr_{side}_queue", f"nbr_{side}_density"]
    return names


def set_seed(seed):
    import random, torch
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)


def validate(policy, seed=0, demands=("normal",), grid=2):
    """Greedy run(s) on separate validation traffic (route seed 200). Used to pick the best model.
    Returns the metrics averaged over the given demand levels."""
    ms = [run_episode(dict(demand=d, route_seed=200, sumo_seed=1000 + seed, grid=grid), policy) for d in demands]
    return {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}

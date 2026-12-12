"""Deep Q-Network (DQN) written from scratch in PyTorch.

Idea: a neural network Q(s, a) predicts the future discounted reward of showing
green phase `a` in state `s`. We act epsilon-greedily, store transitions in a
replay buffer, and train Q towards the Bellman target
        y = r + gamma * max_a' Q_target(s', a')
with a slowly-updated copy of the network (target network) for stability.

Three multi-agent variants (same code, different number of networks / observations):
  * "independent": every intersection owns its own agent (network + buffer).
  * "shared"     : ONE agent is used by all intersections (parameter sharing);
                   every intersection adds its transitions to the same buffer.
  * "comm"       : like "shared", but the observation also contains the queues/densities of the neighbouring
                   intersections (neighbour communication, see CommEnv in common.py).
Optional improvements: reward "queue" (minus the number of waiting cars) and a switching penalty.
"""
import os, sys, time, json, random
from collections import deque
import numpy as np
import torch, torch.nn as nn
sys.path.insert(0, os.path.dirname(__file__))
from common import *

torch.set_num_threads(1)


class QNet(nn.Module):
    def __init__(self, obs_dim, n_actions, hidden=64):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(obs_dim, hidden), nn.ReLU(),
                                 nn.Linear(hidden, hidden), nn.ReLU(),
                                 nn.Linear(hidden, n_actions))

    def forward(self, x):
        return self.net(x)


class ReplayBuffer:
    """Fixed-size memory of (s, a, r, s') transitions; we train on random mini-batches."""

    def __init__(self, capacity=50_000):
        self.data = deque(maxlen=capacity)

    def add(self, s, a, r, s2):
        self.data.append((s, a, r, s2))

    def sample(self, n):
        batch = random.sample(self.data, n)
        s, a, r, s2 = zip(*batch)
        return (torch.tensor(np.array(s), dtype=torch.float32), torch.tensor(a, dtype=torch.int64),
                torch.tensor(r, dtype=torch.float32), torch.tensor(np.array(s2), dtype=torch.float32))

    def __len__(self):
        return len(self.data)


class DQNAgent:
    def __init__(self, obs_dim, n_actions, lr=1e-3, gamma=0.95, batch=64, target_every=200):
        self.q = QNet(obs_dim, n_actions)
        self.q_target = QNet(obs_dim, n_actions)
        self.q_target.load_state_dict(self.q.state_dict())
        self.opt = torch.optim.Adam(self.q.parameters(), lr=lr)
        self.buffer = ReplayBuffer()
        self.gamma, self.batch, self.target_every = gamma, batch, target_every
        self.n_actions, self.updates = n_actions, 0

    def act(self, obs, epsilon=0.0):
        if random.random() < epsilon:
            return random.randrange(self.n_actions)
        with torch.no_grad():
            return int(self.q(torch.tensor(obs, dtype=torch.float32)).argmax())

    def learn(self):
        if len(self.buffer) < 500:                       # wait until there is enough experience
            return
        s, a, r, s2 = self.buffer.sample(self.batch)
        q_sa = self.q(s).gather(1, a.unsqueeze(1)).squeeze(1)             # Q(s, a) of the taken action
        with torch.no_grad():
            target = r + self.gamma * self.q_target(s2).max(1).values      # Bellman target
        loss = nn.functional.smooth_l1_loss(q_sa, target)                  # Huber loss
        self.opt.zero_grad(); loss.backward()
        nn.utils.clip_grad_norm_(self.q.parameters(), 10.0)
        self.opt.step()
        self.updates += 1
        if self.updates % self.target_every == 0:                          # copy weights to target net
            self.q_target.load_state_dict(self.q.state_dict())


class DQNController:
    """Holds the agent(s) for all intersections and acts greedily (used for evaluation / demo)."""

    def __init__(self, mode, ts_ids, obs_dim, n_actions, comm=False):
        self.mode, self.ts_ids, self.comm, self.obs_dim = mode, list(ts_ids), comm, obs_dim
        if mode == "shared":
            one = DQNAgent(obs_dim, n_actions)
            self.agents = {ts: one for ts in ts_ids}
        else:
            self.agents = {ts: DQNAgent(obs_dim, n_actions) for ts in ts_ids}

    def reset(self, env):
        pass

    def act(self, obs, epsilon=0.0):
        return {ts: self.agents[ts].act(o, epsilon) for ts, o in obs.items()}

    def q_values(self, ts, obs):
        with torch.no_grad():
            return self.agents[ts].q(torch.tensor(obs, dtype=torch.float32)).numpy()

    def save(self, path):
        if self.mode == "shared":
            sd = {"shared": self.agents[self.ts_ids[0]].q.state_dict()}
        else:
            sd = {ts: self.agents[ts].q.state_dict() for ts in self.ts_ids}
        torch.save(dict(mode=self.mode, ts_ids=self.ts_ids, state=sd, comm=self.comm, obs_dim=self.obs_dim), path)

    @staticmethod
    def load(path, n_actions=2):
        d = torch.load(path, weights_only=False)
        c = DQNController(d["mode"], d["ts_ids"], d.get("obs_dim", 19), n_actions, d.get("comm", False))
        for ts in c.ts_ids:
            c.agents[ts].q.load_state_dict(d["state"]["shared" if d["mode"] == "shared" else ts])
        return c


def train(mode, seed, episodes=150, out=None, mix=False, eps_start=1.0, eps_end=0.05, eps_frac=0.6, val_every=5,
          grid=2, comm=False, reward="diff-waiting-time", switch_pen=0.0, tag=""):
    """Train a DQN controller. mode = 'independent' or 'shared' (comm=True: shared + neighbour observations)."""
    base = {"independent": "idqn", "shared": "cdqn" if comm else "sdqn"}[mode]
    name = ("g3_" if grid == 3 else "") + base + tag + ("mix" if mix else "")
    train_demands = DEMANDS if mix else ["normal"]          # "mix": every episode uses a different demand level
    val_demands = ("normal", "rush", "uneven") if mix else ("normal",)
    out = out or os.path.join(MODELS, f"{name}_s{seed}")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    set_seed(seed)
    t0 = time.time()
    log, best = [], (None, 1e9)
    ctrl = None
    for ep in range(episodes):
        # epsilon decays linearly from eps_start to eps_end over the first eps_frac of training
        eps = max(eps_end, eps_start - (eps_start - eps_end) * ep / (eps_frac * episodes))
        demand = train_demands[ep % len(train_demands)]
        rseed = TRAIN_ROUTE_SEEDS[(ep // len(train_demands)) % len(TRAIN_ROUTE_SEEDS)]
        env = make_env(demand, rseed, sumo_seed=seed * 1000 + ep, grid=grid, comm=comm, reward=reward)
        obs = env.reset()
        if ctrl is None:
            ctrl = DQNController(mode, env.ts_ids, len(obs[env.ts_ids[0]]), env.action_space.n, comm)
        rec = Recorder(env)
        prev = {}                                          # last (state, action) of each intersection
        done = False
        while not done:
            acts = apply_max_green(env, ctrl.act(obs, eps))      # executed actions (max-green safety rule)
            for ts in acts:
                sig = env.traffic_signals[ts]
                # switching penalty: the agent asked for a phase change that the environment will carry out
                pen = switch_pen if (acts[ts] != sig.green_phase and obs[ts][2] > 0.5) else 0.0
                prev[ts] = (obs[ts], acts[ts], pen)
            obs2, rew, dones, info = env.step(acts)
            for ts in obs2:                                # an intersection with a new decision point
                if ts in prev:
                    s, a, pen = prev[ts]
                    ag = ctrl.agents[ts]
                    ag.buffer.add(s, a, rew[ts] - pen, obs2[ts])
                    ag.learn()                             # one gradient step per transition
            rec.update(rew)
            obs, done = obs2, dones["__all__"]
        env.close()
        row = dict(episode=ep, epsilon=eps, train_reward=rec.rewards, train_mean_wait=float(np.mean(rec.mean_wait_now)),
                   train_avg_queue=float(np.mean(rec.queue)), time=time.time() - t0)
        if ep % val_every == val_every - 1 or ep == episodes - 1:
            v = validate(ctrl, seed, val_demands, grid)                  # greedy test on separate validation traffic
            row.update(val_wait=v["avg_wait_all"], val_queue=v["avg_queue"], val_reward=v["cum_reward"])
            if v["avg_wait_all"] < best[1]:                              # model selection: wait of ALL vehicles
                best = (ep, v["avg_wait_all"]); ctrl.save(out + ".pt")
        log.append(row)
        print(f"[{name} s{seed}] ep {ep:3d} eps {eps:.2f} R {rec.rewards:8.1f} wait {row['train_mean_wait']:.2f} "
              + (f"VAL {row['val_wait']:.2f}" if "val_wait" in row else ""), flush=True)
    import pandas as pd
    pd.DataFrame(log).to_csv(out + "_log.csv", index=False)
    json.dump(dict(train_time_s=time.time() - t0, best_episode=best[0], best_val_wait=best[1], grid=grid, comm=comm,
                   reward=reward, switch_pen=switch_pen, episodes=episodes), open(out + "_meta.json", "w"))
    return ctrl

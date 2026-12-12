"""Proximal Policy Optimization (PPO) written from scratch in PyTorch.

Actor-critic: one network outputs action probabilities (actor / policy) and a
state value V(s) (critic). All intersections share the same network
(parameter sharing); each intersection is its own trajectory.

Training loop (per update):
  1. collect `rollout_len` decisions with the current policy (all 4 intersections);
  2. compute advantages with GAE(lambda):   A_t = sum (gamma*lambda)^k * delta_{t+k},
        delta_t = r_t + gamma*V(s_{t+1}) - V(s_t);
  3. several epochs of mini-batch updates with the clipped objective
        L = -min( ratio*A, clip(ratio, 1-eps, 1+eps)*A ) + c_v*(V-return)^2 - c_e*entropy
     where ratio = pi_new(a|s) / pi_old(a|s) keeps the new policy close to the old one.
"""
import os, sys, time, json
import numpy as np
import torch, torch.nn as nn
from torch.distributions import Categorical
sys.path.insert(0, os.path.dirname(__file__))
from common import *

torch.set_num_threads(1)


class ActorCritic(nn.Module):
    def __init__(self, obs_dim, n_actions, hidden=64):
        super().__init__()
        self.body = nn.Sequential(nn.Linear(obs_dim, hidden), nn.Tanh(), nn.Linear(hidden, hidden), nn.Tanh())
        self.pi = nn.Linear(hidden, n_actions)     # actor head  -> action logits
        self.v = nn.Linear(hidden, 1)              # critic head -> state value

    def forward(self, x):
        h = self.body(x)
        return self.pi(h), self.v(h).squeeze(-1)


class PPOController:
    """Shared actor-critic used by every intersection."""

    def __init__(self, ts_ids, obs_dim, n_actions):
        self.ts_ids, self.obs_dim, self.comm = list(ts_ids), obs_dim, False
        self.ac = ActorCritic(obs_dim, n_actions)
        self.greedy = True

    def reset(self, env):
        pass

    def act(self, obs, sample=False):
        out = {}
        with torch.no_grad():
            for ts, o in obs.items():
                logits, _ = self.ac(torch.tensor(o, dtype=torch.float32))
                out[ts] = int(Categorical(logits=logits).sample()) if sample else int(logits.argmax())
        return out

    def probs(self, ts, obs):
        with torch.no_grad():
            logits, _ = self.ac(torch.tensor(obs, dtype=torch.float32))
            return torch.softmax(logits, -1).numpy()

    def save(self, path):
        torch.save(dict(ts_ids=self.ts_ids, state=self.ac.state_dict(), obs_dim=self.obs_dim), path)

    @staticmethod
    def load(path, n_actions=2):
        d = torch.load(path, weights_only=False)
        c = PPOController(d["ts_ids"], d.get("obs_dim", 19), n_actions)
        c.ac.load_state_dict(d["state"])
        return c


def gae(rewards, values, last_value, gamma, lam):
    """Generalised Advantage Estimation for one agent's trajectory."""
    adv = np.zeros(len(rewards), dtype=np.float32)
    last = 0.0
    for t in reversed(range(len(rewards))):
        nxt = values[t + 1] if t + 1 < len(rewards) else last_value
        delta = rewards[t] + gamma * nxt - values[t]
        last = delta + gamma * lam * last
        adv[t] = last
    return adv, adv + np.array(values, dtype=np.float32)


def train(seed, episodes=200, out=None, mix=False, gamma=0.95, lam=0.95, lr=3e-4, clip=0.2, epochs=4,
          batch=256, c_v=0.5, c_e=0.01, rollout_len=360, val_every=5, grid=2, reward="diff-waiting-time", tag=""):
    name = ("g3_" if grid == 3 else "") + "ppo" + tag + ("mix" if mix else "")
    train_demands = DEMANDS if mix else ["normal"]          # "mix": every episode uses a different demand level
    val_demands = ("normal", "rush", "uneven") if mix else ("normal",)
    out = out or os.path.join(MODELS, f"{name}_s{seed}")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    set_seed(seed)
    t0 = time.time()
    log, best, ctrl, opt = [], (None, 1e9), None, None
    for ep in range(episodes):
        demand = train_demands[ep % len(train_demands)]
        env = make_env(demand, TRAIN_ROUTE_SEEDS[(ep // len(train_demands)) % len(TRAIN_ROUTE_SEEDS)], sumo_seed=seed * 1000 + ep, grid=grid, reward=reward)
        obs = env.reset()
        if ctrl is None:
            ctrl = PPOController(env.ts_ids, len(obs[env.ts_ids[0]]), env.action_space.n)
            opt = torch.optim.Adam(ctrl.ac.parameters(), lr=lr)
        rec = Recorder(env)
        buf = {ts: dict(s=[], a=[], logp=[], v=[], r=[]) for ts in env.ts_ids}
        pending = {}
        done, steps = False, 0

        def update(last_obs):
            """One PPO update from what is in `buf`, then clear it."""
            S, A, LP, ADV, RET = [], [], [], [], []
            for ts, b in buf.items():
                if not b["r"]:
                    continue
                with torch.no_grad():
                    last_v = float(ctrl.ac(torch.tensor(last_obs[ts], dtype=torch.float32))[1]) if ts in last_obs else 0.0
                adv, ret = gae(b["r"], b["v"], last_v, gamma, lam)
                S += b["s"][:len(b["r"])]; A += b["a"][:len(b["r"])]; LP += b["logp"][:len(b["r"])]
                ADV.append(adv); RET.append(ret)
            if not S:
                return
            S = torch.tensor(np.array(S), dtype=torch.float32); A = torch.tensor(A)
            LP = torch.tensor(LP, dtype=torch.float32)
            ADV = torch.tensor(np.concatenate(ADV)); RET = torch.tensor(np.concatenate(RET))
            ADV = (ADV - ADV.mean()) / (ADV.std() + 1e-8)
            for _ in range(epochs):
                perm = torch.randperm(len(S))
                for i in range(0, len(S), batch):
                    idx = perm[i:i + batch]
                    logits, v = ctrl.ac(S[idx])
                    dist = Categorical(logits=logits)
                    ratio = torch.exp(dist.log_prob(A[idx]) - LP[idx])
                    surr = torch.min(ratio * ADV[idx], torch.clamp(ratio, 1 - clip, 1 + clip) * ADV[idx])
                    loss = -surr.mean() + c_v * (v - RET[idx]).pow(2).mean() - c_e * dist.entropy().mean()
                    opt.zero_grad(); loss.backward()
                    nn.utils.clip_grad_norm_(ctrl.ac.parameters(), 0.5)
                    opt.step()
            for b in buf.values():
                for k in b:
                    b[k] = []

        while not done:
            acts = {}
            with torch.no_grad():
                for ts, o in obs.items():
                    logits, v = ctrl.ac(torch.tensor(o, dtype=torch.float32))
                    d = Categorical(logits=logits); a = d.sample()
                    acts[ts] = int(a)
                    b = buf[ts]
                    b["s"].append(o); b["a"].append(int(a)); b["logp"].append(float(d.log_prob(a))); b["v"].append(float(v))
            # the environment enforces the max-green safety rule; PPO keeps the action it sampled
            executed = apply_max_green(env, acts)
            obs, rew, dones, info = env.step(executed)
            for ts, r in rew.items():
                buf[ts]["r"].append(r)                  # reward for the action just taken
            rec.update(rew)
            steps += 1
            done = dones["__all__"]
            if steps % rollout_len == 0 or done:
                update(obs)
        env.close()
        row = dict(episode=ep, train_reward=rec.rewards, train_mean_wait=float(np.mean(rec.mean_wait_now)),
                   train_avg_queue=float(np.mean(rec.queue)), time=time.time() - t0)
        if ep % val_every == val_every - 1 or ep == episodes - 1:
            v = validate(ctrl, seed, val_demands, grid)
            row.update(val_wait=v["avg_wait_all"], val_queue=v["avg_queue"], val_reward=v["cum_reward"])
            if v["avg_wait_all"] < best[1]:
                best = (ep, v["avg_wait_all"]); ctrl.save(out + ".pt")
        log.append(row)
        print(f"[{name} s{seed}] ep {ep:3d} R {rec.rewards:8.1f} wait {row['train_mean_wait']:.2f} "
              + (f"VAL {row['val_wait']:.2f}" if "val_wait" in row else ""), flush=True)
    import pandas as pd
    pd.DataFrame(log).to_csv(out + "_log.csv", index=False)
    json.dump(dict(train_time_s=time.time() - t0, best_episode=best[0], best_val_wait=best[1], grid=grid, episodes=episodes), open(out + "_meta.json", "w"))
    return ctrl

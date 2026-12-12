"""Training entry point.
   python src/train.py --algo idqn|sdqn|cdqn|ppo --seed 0 [--episodes N] [--mix] [--grid 3]
                       [--reward queue] [--switch-pen 0.5] [--tag NAME]
   idqn = independent DQN, sdqn = shared DQN, cdqn = shared DQN with neighbour communication, ppo = shared PPO."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--algo", required=True, choices=["idqn", "sdqn", "cdqn", "ppo"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--episodes", type=int, default=None)
    ap.add_argument("--mix", action="store_true", help="train on a mix of all 4 demand levels instead of normal only")
    ap.add_argument("--grid", type=int, default=2, choices=[2, 3])
    ap.add_argument("--reward", default="diff-waiting-time", help="sumo-rl reward: diff-waiting-time | queue")
    ap.add_argument("--switch-pen", type=float, default=0.0, help="penalty for switching the phase (DQN only)")
    ap.add_argument("--tag", default="", help="suffix for the model name (experiments)")
    a = ap.parse_args()
    ep = {"episodes": a.episodes} if a.episodes else {}
    if a.algo == "ppo":
        import ppo
        ppo.train(a.seed, mix=a.mix, grid=a.grid, reward=a.reward, tag=a.tag, **ep)
    else:
        import dqn
        dqn.train("independent" if a.algo == "idqn" else "shared", a.seed, mix=a.mix, grid=a.grid,
                  comm=(a.algo == "cdqn"), reward=a.reward, switch_pen=a.switch_pen, tag=a.tag, **ep)

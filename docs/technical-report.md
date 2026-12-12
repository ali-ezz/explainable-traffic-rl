# Technical report

Explainable multi-agent reinforcement learning for adaptive traffic signal control.

## 1. Problem and approach

Most traffic lights run on fixed timing plans that ignore current traffic: cars wait at red in front of empty roads while queues
build elsewhere. Actuated controllers react to detectors but follow hand-written rules, and junctions influence each other,
because cars released by one signal arrive at the next a few seconds later.

We model grids of signalised intersections in SUMO as a multi-agent RL problem: every intersection is an agent that chooses
which direction gets green. The learned decisions are explained with four explainable-AI methods, because a traffic authority
will not trust a network that gives no reasons. A web dashboard runs the controllers, compares them and answers "why?" for each decision.

## 2. System

```mermaid
flowchart LR
    SUMO[SUMO simulator<br/>2x2 and 3x3 grids] <--> ENV[Multi-agent environment<br/>sumo-rl]
    ENV <--> AGENTS[Agents: DQN variants, PPO<br/>baselines: fixed-time, actuated]
    AGENTS --> MODELS[(Trained models)]
    MODELS --> EVAL[Evaluation]
    MODELS --> XAI[Explanations]
    MODELS --> GUI[Web dashboard]
```

* **Simulator** (`sumo/`): 2x2 and 3x3 grids, 200 m links, two lanes per direction, vehicles enter from the border roads.
* **Environment** (`src/common.py`, on `sumo-rl`): dictionary API like PettingZoo's parallel interface. A decision every 5 s, 3 s yellow,
  10 s minimum green, 60 s maximum green (enforced by `apply_max_green`, because sumo-rl ignores its own `max_green`).
* **Learners** (`src/dqn.py`, `src/ppo.py`): implemented from scratch in PyTorch.
* **Baselines**: fixed-time (42 s green, 3 s yellow) and SUMO's actuated controller.

**Traffic demand.** Poisson arrivals on each entry (60 % go straight, 40 % take another exit). Four demand levels were calibrated with
fixed-time control (`src/calibrate.py`, sweeps in `results/calibration*.csv`) so that congestion rises without gridlock.

| Demand | 2x2: EW / NS veh/h per entry | 3x3: EW / NS veh/h per entry | Idea |
|---|---|---|---|
| light | 200 / 200 | 150 / 150 | free flow |
| normal | 400 / 400 | 300 / 300 | busy, no persistent queues |
| rush | 650 / 650 | 600 / 600 | close to capacity |
| uneven | 900 / 250 | 850 / 200 | one direction much busier |
| **surge\*** (unseen) | normal + 350 extra on all entries from t=20 to 40 min | normal + 300 extra | sudden overload (window rate per entry: 750 on 2x2, above rush; 600 on 3x3, equal to rush) |
| **blocked\*** (unseen) | normal demand, but one inner road leading to the centre of the grid is practically closed (speed 0.2 m/s) from t=20 to 40 min | same | incident |

\* scenarios never used in training.

## 3. Agents (MDP design)

There is one agent per intersection (**4 on the 2x2 grid, 9 on the 3x3 grid**). Every agent controls the traffic light of its junction.

| Item | Definition |
|---|---|
| **Role** | Decide, every 5 s, which direction gets the next green phase at its own intersection, so that vehicles wait as little as possible. |
| **State** (19 numbers) | current green phase (one-hot, 2) · flag "minimum green has passed" · density of each of the 8 incoming lanes · queue of each of the 8 incoming lanes (both divided by lane capacity). The state has the same size on both grids, so a network can be trained on one and the code is the same for the other. |
| **State of a communicating agent** (27 numbers) | the 19 local numbers + for each compass side (N, S, E, W) the **mean queue and mean density of the neighbouring intersection** (0 if there is none).  |
| **Action** | next green phase: 0 = North-South, 1 = East-West (3 s yellow when it changes; ignored until the minimum green is over). |
| **Reward** | default: *diff-waiting-time* (decrease of the accumulated waiting time at the junction). Variants: *queue* (− halting cars), *pressure* (− (cars on incoming minus outgoing lanes)) and a switching penalty (Section 6.6). |

**Interaction.** Agents act simultaneously in one shared traffic network and influence each other through traffic (cars released by one signal arrive at the next). We compare: **independent** learners (one network per agent),
**shared** parameters (one network trained on all agents' experience), **communicating** agents (shared network + neighbours' queues), and a shared actor-critic (PPO).

## 4. Algorithms

### 4.1 Deep Q-Network (DQN) – value-based (`src/dqn.py`)

A network Q(s, a) (input → 64 → 64 → 2, ReLU) predicts the discounted future reward of giving green to direction *a* in state *s*. The agent acts ε-greedily (ε: 1.0 → 0.05) and stores transitions in a **replay buffer**;
random mini-batches are trained towards the Bellman target y = r + γ·max Q<sub>target</sub>(s', a') with a slowly updated **target network** and Huber loss.
Three multi-agent versions share the code: **independent DQN** (one network + buffer per agent), **shared DQN** (one network, one buffer fed by all agents) and **communicating DQN** (shared, with 27-number states).

### 4.2 Proximal Policy Optimization (PPO) – actor-critic (`src/ppo.py`)

One network with an **actor** head (action probabilities) and a **critic** head (state value) shared by all agents. Every 360 decisions the trajectories are turned into advantages with **GAE(λ)** and the policy is improved
with the **clipped objective** −min(ρA, clip(ρ, 1−ε, 1+ε)A) + 0.5(V−return)² − 0.01·entropy.

| Hyper-parameter | DQN | PPO |
|---|---|---|
| network | in-64-64-2, ReLU | in-64-64 (tanh) + actor 2 + critic 1 |
| optimiser, lr | Adam, 1e-3 | Adam, 3e-4 |
| discount | 0.95 | 0.95 (GAE λ = 0.95) |
| batch / buffer | 64 / 50 000, target copy every 200 updates | mini-batch 256, 4 epochs, rollout 360, clip 0.2 |
| exploration | ε 1.0 → 0.05 over 60 % of the episodes | entropy bonus 0.01 |
| episodes (1 h each) | 200 (240 mixed) | 300 (400 mixed) |
| seeds | 3 (3x3 mixed-demand runs: 2) | 3 (3x3 mixed: 2) |

**Training settings.** *Normal-only*: train on normal demand, test on everything. *Mix*: every episode uses another of the four demand levels. The best checkpoint on separate validation traffic (route seed 200) is kept;
model selection uses the waiting time of **all** vehicles. Training traffic: route seeds 100–104, tests: 0–2.

## 5. Evaluation

Every controller runs on identical traffic files (test seeds 0–2) in 6 scenarios (4 demand levels + surge + blocked road). Learned controllers: 3 trained models × 3 test seeds = 9 runs per scenario (3x3 mixed: 6). Means ± standard deviations are reported.

| Metric | What it measures / why it matters |
|---|---|
| **Avg waiting time, ALL vehicles** (s) | time standing still (speed < 0.1 m/s), averaged over every vehicle that entered the network, **including those still driving at the end**. Main metric. |
| Avg waiting time, completed trips (s) | the common shortcut. It can be flattered by a blocked road (Section 6.5). |
| Waiting time of vehicles still in the network (s) | how long the unfinished vehicles have been waiting |
| 95th percentile vehicle wait (s) | fairness between vehicles |
| **Worst-lane waiting time** (s) | the longest waiting time of any lane, averaged over time: detects starvation of one road (fairness between roads) |
| Avg queue (cars per intersection), avg travel time, **throughput** (trips completed per hour), vehicles left in network | congestion and flow |
| Signal switches per junction and hour | how nervous the controller is |
| Cumulative reward, **convergence** (episodes to within 5 % of the best validation wait), **training time** | learning behaviour and cost |

## 6. Results

All numbers come from `results/eval_summary_2x2.csv` and `results/eval_summary_3x3.csv` (raw runs in `eval_raw_*.csv`); tables with all ten metrics are in `results/tables_*.md`. **Lower is better except throughput.** \* = scenario never seen in training.

### 6.1 2x2 grid, learners trained on normal demand only

**Avg waiting time, ALL vehicles (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 20.6 ± 0.1 | 21.8 ± 0.1 | 59.0 ± 10.4 | 82.8 ± 7.2 | 44.6 ± 6.6 | 179.1 ± 120.0 |
| Actuated | 3.8 ± 0.2 | 6.2 ± 0.2 | 30.7 ± 8.8 | 14.7 ± 0.9 | 28.3 ± 3.4 | 176.1 ± 136.1 |
| Independent DQN | 8.0 ± 0.2 | 9.9 ± 0.2 | 109.2 ± 65.2 | 54.8 ± 46.0 | 85.4 ± 36.0 | 167.4 ± 74.8 |
| Shared DQN | 7.9 ± 0.1 | 9.9 ± 0.3 | 126.2 ± 86.1 | 119.1 ± 88.0 | 76.3 ± 11.7 | 222.2 ± 108.0 |
| Communicating DQN | 8.1 ± 0.4 | 9.8 ± 0.3 | 116.8 ± 90.8 | 112.9 ± 110.2 | 82.2 ± 65.6 | 138.0 ± 50.2 |
| PPO (shared) | 9.9 ± 0.2 | 11.2 ± 0.1 | 25.4 ± 5.0 | 31.0 ± 4.5 | 22.8 ± 0.7 | 134.9 ± 68.3 |


**Worst-lane waiting time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 32 ± 0 | 49 ± 1 | 382 ± 116 | 788 ± 141 | 221 ± 105 | 6477 ± 7113 |
| Actuated | 4 ± 0 | 10 ± 1 | 185 ± 129 | 53 ± 2 | 132 ± 37 | 6417 ± 7906 |
| Independent DQN | 7 ± 0 | 12 ± 0 | 2751 ± 2045 | 1208 ± 2335 | 2039 ± 2182 | 4606 ± 5186 |
| Shared DQN | 7 ± 0 | 12 ± 0 | 3504 ± 5026 | 2975 ± 5024 | 1096 ± 727 | 6550 ± 5046 |
| Communicating DQN | 8 ± 1 | 12 ± 0 | 2773 ± 3848 | 2935 ± 4472 | 1595 ± 2581 | 3438 ± 2202 |
| PPO (shared) | 5 ± 0 | 10 ± 0 | 66 ± 44 | 43 ± 5 | 43 ± 23 | 3104 ± 2824 |


![2x2, trained on normal demand only (log scale for waiting times)](../results/plots/comparison_all_metrics_2x2.png)

* **Light and normal demand (seen in training).** All learners roughly halve fixed-time waiting (normal: fixed 21.8 s, shared DQN 9.9 s, PPO 11.2 s). **None beats the actuated controller** (6.2 s).
* **Rush and uneven demand (unseen).** Independent, shared and communicating DQN **fail to generalise**: on rush they wait 109.2–126.2 s against 59.0 s for fixed-time, and for shared DQN the worst lane waits 3504 s on average — roads are starved. On uneven demand shared and communicating DQN are again worse than fixed-time; independent DQN beats it (54.8 vs 82.8 s) but stays far behind actuated (14.7 s). The network meets queues far larger than anything it saw in training and its Q-values extrapolate badly.
* **PPO trained on normal demand is robust**: it beats fixed-time everywhere and beats actuated on rush (25.4 s vs 30.7 s) and surge (22.8 vs 28.3 s). Section 7 shows why: this policy has collapsed to an almost fixed fast alternating cycle that ignores queues.

### 6.2 2x2 grid, learners trained on mixed demand

**Avg waiting time, ALL vehicles (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 20.6 ± 0.1 | 21.8 ± 0.1 | 59.0 ± 10.4 | 82.8 ± 7.2 | 44.6 ± 6.6 | 179.1 ± 120.0 |
| Actuated | 3.8 ± 0.2 | 6.2 ± 0.2 | 30.7 ± 8.8 | 14.7 ± 0.9 | 28.3 ± 3.4 | 176.1 ± 136.1 |
| Independent DQN (mixed training) | 8.0 ± 0.2 | 9.6 ± 0.3 | 20.0 ± 2.8 | 17.7 ± 1.1 | 19.7 ± 1.1 | 139.1 ± 66.6 |
| Shared DQN (mixed training) | 8.1 ± 0.3 | 9.7 ± 0.3 | 22.1 ± 4.8 | 17.1 ± 1.7 | 28.5 ± 12.5 | 100.8 ± 30.5 |
| Communicating DQN (mixed training) | 8.2 ± 0.3 | 10.0 ± 0.3 | 20.3 ± 2.5 | 18.5 ± 2.3 | 19.1 ± 1.4 | 156.3 ± 89.8 |
| PPO (shared) (mixed training) | 7.9 ± 0.3 | 9.2 ± 0.2 | 22.3 ± 4.2 | 15.6 ± 1.1 | 20.5 ± 0.9 | 101.5 ± 47.4 |


**Worst-lane waiting time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 32 ± 0 | 49 ± 1 | 382 ± 116 | 788 ± 141 | 221 ± 105 | 6477 ± 7113 |
| Actuated | 4 ± 0 | 10 ± 1 | 185 ± 129 | 53 ± 2 | 132 ± 37 | 6417 ± 7906 |
| Independent DQN (mixed training) | 7 ± 0 | 12 ± 0 | 38 ± 9 | 34 ± 4 | 31 ± 3 | 3933 ± 4735 |
| Shared DQN (mixed training) | 7 ± 0 | 12 ± 0 | 68 ± 59 | 34 ± 4 | 194 ± 248 | 2227 ± 1173 |
| Communicating DQN (mixed training) | 8 ± 1 | 12 ± 0 | 37 ± 6 | 37 ± 5 | 30 ± 5 | 4674 ± 4838 |
| PPO (shared) (mixed training) | 9 ± 1 | 12 ± 0 | 51 ± 27 | 35 ± 2 | 33 ± 5 | 2932 ± 2806 |


![2x2, trained on mixed demand](../results/plots/comparison_all_metrics_2x2_mix.png)

Trained on all four levels, **every learner works in every demand level**. On rush demand they beat actuated control (20.0–22.3 s vs 30.7 s) and beat fixed-time everywhere; on uneven demand they are close to actuated (15.6–18.5 s vs 14.7 s). On light and normal demand actuated control remains better.
With 3 seeds the differences between independent, shared and PPO are small compared with the seed-to-seed spread; we cannot claim that parameter sharing helps on the symmetric 2x2 grid.

### 6.3 Neighbour communication

Communicating DQN (27-number state) against shared DQN (19 numbers), same training:

| Scenario (2x2 avg wait, all vehicles, s) | Shared DQN | Communicating DQN | Shared DQN (mix) | Communicating DQN (mix) |
|---|---|---|---|---|
| light | 7.9 | 8.1 | 8.1 | 8.2 |
| normal | 9.9 | 9.8 | 9.7 | 10.0 |
| rush | 126.2 | 116.8 | 22.1 | 20.3 |
| uneven | 119.1 | 112.9 | 17.1 | 18.5 |
| surge | 76.3 | 82.2 | 28.5 | 19.1 |
| blocked | 222.2 | 138.0 | 100.8 | 156.3 |
| **3x3**: rush | 110.2 | 64.0 | 24.3 | 31.3 |
| **3x3**: uneven | 117.2 | 22.3 | 18.8 | 19.1 |
| **3x3**: blocked | 70.0 | 100.2 | 102.0 | 79.4 |

**Honest finding: neighbour communication did not give a consistent improvement.** The mixed-demand communicating agent is slightly better on 2x2 rush (20.3 vs 22.1 s) and on the 3x3 blocked-road scenario (79.4 vs 102.0 s), but worse on 3x3 rush (31.3 vs 24.3 s), and the differences are within the seed-to-seed spread.
On 2x2 the normal-only communicating agent fails on unseen high demand like the others. On 3x3 it held up much better than normal-only shared DQN (rush 64.0 vs 110.2 s, uneven 22.3 vs 117.2 s), but this advantage does not appear on 2x2 and mostly disappears with mixed training. Likely reasons: the local queues already contain most of the information the policy needs at a 5 s decision interval; the neighbour features are an extra
input that must be learned from the same amount of data (the SHAP / permutation analysis in Section 7 shows they are used only weakly: on 2x2 the permutation importance of the neighbour features is 0.015 (normal-only) and 0.007 (mixed), the smallest of the four feature groups).

### 6.4 3x3 grid (9 agents)

**Avg waiting time, ALL vehicles (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 26.1 ± 0.5 | 28.1 ± 0.2 | 69.4 ± 4.9 | 81.4 ± 6.1 | 40.4 ± 2.7 | 153.2 ± 148.3 |
| Actuated | 4.4 ± 0.1 | 6.3 ± 0.2 | 26.6 ± 2.5 | 15.0 ± 0.9 | 15.7 ± 1.7 | 191.8 ± 137.7 |
| Independent DQN | 11.3 ± 0.4 | 13.7 ± 0.5 | 157.7 ± 65.3 | 117.5 ± 38.4 | 43.2 ± 16.5 | 110.0 ± 74.4 |
| Shared DQN | 10.9 ± 0.1 | 13.0 ± 0.4 | 110.2 ± 69.4 | 117.2 ± 114.4 | 40.1 ± 30.1 | 70.0 ± 28.1 |
| Communicating DQN | 10.8 ± 0.2 | 13.1 ± 0.4 | 64.0 ± 41.7 | 22.3 ± 2.4 | 22.8 ± 6.7 | 100.2 ± 104.7 |
| PPO (shared) | 17.1 ± 0.2 | 17.5 ± 0.2 | 38.1 ± 11.5 | 29.9 ± 1.3 | 23.6 ± 1.8 | 65.5 ± 60.5 |


**Worst-lane waiting time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 32 ± 0 | 48 ± 0 | 719 ± 295 | 573 ± 56 | 99 ± 13 | 6166 ± 7970 |
| Actuated | 4 ± 0 | 8 ± 1 | 147 ± 42 | 52 ± 9 | 45 ± 10 | 9964 ± 7827 |
| Independent DQN | 8 ± 0 | 13 ± 0 | 3774 ± 4370 | 1207 ± 551 | 403 ± 472 | 3894 ± 4016 |
| Shared DQN | 8 ± 0 | 13 ± 0 | 2142 ± 1960 | 598 ± 533 | 403 ± 648 | 1650 ± 1396 |
| Communicating DQN | 8 ± 0 | 13 ± 0 | 1546 ± 1716 | 52 ± 14 | 79 ± 98 | 3556 ± 4857 |
| PPO (shared) | 6 ± 0 | 10 ± 0 | 189 ± 195 | 41 ± 5 | 23 ± 5 | 1593 ± 3077 |


![3x3, trained on normal demand only](../results/plots/comparison_all_metrics_3x3.png)

**Avg waiting time, ALL vehicles (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 26.1 ± 0.5 | 28.1 ± 0.2 | 69.4 ± 4.9 | 81.4 ± 6.1 | 40.4 ± 2.7 | 153.2 ± 148.3 |
| Actuated | 4.4 ± 0.1 | 6.3 ± 0.2 | 26.6 ± 2.5 | 15.0 ± 0.9 | 15.7 ± 1.7 | 191.8 ± 137.7 |
| Independent DQN (mixed training) | 11.2 ± 0.1 | 13.2 ± 0.6 | 24.3 ± 0.8 | 19.8 ± 0.6 | 18.4 ± 1.0 | 151.7 ± 113.8 |
| Shared DQN (mixed training) | 12.6 ± 1.4 | 14.1 ± 0.3 | 24.3 ± 1.0 | 18.8 ± 1.1 | 19.1 ± 1.1 | 102.0 ± 100.6 |
| Communicating DQN (mixed training) | 11.8 ± 0.6 | 13.6 ± 0.4 | 31.3 ± 16.7 | 19.1 ± 0.7 | 18.8 ± 1.6 | 79.4 ± 26.9 |
| PPO (shared) (mixed training) | 9.7 ± 0.8 | 11.9 ± 0.8 | 23.2 ± 1.6 | 17.0 ± 0.5 | 16.6 ± 1.5 | 76.3 ± 91.4 |


**Worst-lane waiting time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 32 ± 0 | 48 ± 0 | 719 ± 295 | 573 ± 56 | 99 ± 13 | 6166 ± 7970 |
| Actuated | 4 ± 0 | 8 ± 1 | 147 ± 42 | 52 ± 9 | 45 ± 10 | 9964 ± 7827 |
| Independent DQN (mixed training) | 9 ± 0 | 13 ± 0 | 41 ± 3 | 33 ± 3 | 22 ± 2 | 7038 ± 6421 |
| Shared DQN (mixed training) | 12 ± 4 | 14 ± 1 | 43 ± 3 | 35 ± 5 | 23 ± 2 | 3642 ± 5131 |
| Communicating DQN (mixed training) | 11 ± 3 | 14 ± 1 | 163 ± 290 | 33 ± 3 | 24 ± 7 | 1483 ± 648 |
| PPO (shared) (mixed training) | 9 ± 0 | 13 ± 0 | 44 ± 6 | 35 ± 4 | 22 ± 2 | 2542 ± 5188 |


![3x3, trained on mixed demand](../results/plots/comparison_all_metrics_3x3_mix.png)

The picture is the same as on 2x2, which shows that the approach scales to 9 agents with the same code: normal-only independent and shared DQN fail on unseen high demand (3x3 rush 157.7 and 110.2 s vs fixed 69.4 s), while normal-only communicating DQN stays slightly below fixed-time (64.0 s); PPO trained on normal demand is robust (38.1 s);
mixed training fixes the problem for all learners (rush 23.2–31.3 s; PPO mix 23.2 s is better than actuated 26.6 s). On light/normal demand actuated control is clearly better (6.3 s vs 11.9–14.1 s) and on uneven demand it is on par (15.0 vs 17.0 s for PPO mix).
Training is more expensive: about 3 to 5× the time per run, depending on the learner (more agents → more transitions and more decisions per episode).

### 6.5 Generalisation tests

*Design.* Every learner is trained twice (normal demand only / mixed demand) and tested on the four demand levels plus two scenarios that no training episode contained: a **demand surge** and a **blocked road**.

* **Normal-only training generalises badly for DQN.** On 2x2 all three DQN variants wait longer than fixed-time on rush (109.2–126.2 vs 59.0 s) and surge (76.3–85.4 vs 44.6 s); on uneven, shared and communicating DQN fail too (112.9–119.1 vs 82.8 s) but independent DQN does not (54.8 s). On 3x3, independent and shared DQN wait far longer than fixed-time on rush (110.2–157.7 vs 69.4 s) and uneven (117.2–117.5 vs 81.4 s) and are about level with it on surge (40.1–43.2 vs 40.4 s), while communicating DQN stays below fixed-time in all three (64.0, 22.3 and 22.8 s). PPO trained on normal demand generalises well, but only because it does not use the queues.
* **Mixed training generalises to the surge** (2x2: 19.1–28.5 s for the mix learners vs 28.3 s actuated and 44.6 s fixed-time; on 3x3 mix learners 16.6–19.1 s vs actuated 15.7 s) – the surge level was never seen, but its per-entry rate stays below that of the busiest direction in the uneven training level.
* **The blocked road is hard for everybody.** Traffic piles up behind the incident for 20 minutes; every controller has waits of 100.8–222.2 s (2x2) and worst-lane waits of thousands of seconds (a car stuck in front of the incident cannot be helped by any signal plan).
  The learned mixed/PPO agents are somewhat better than actuated and fixed-time (100.8–156.3 s vs 176.1 s actuated and 179.1 s fixed-time) because they shift green time to the roads that can still move, but the spread between runs is large; this is a limitation, not a result to boast about.

**Why all vehicles are counted.** Waiting time per *completed* trip hides vehicles that never finish. Same runs, two metrics (2x2):

| Scenario / controller | wait, completed trips (s) | wait, ALL vehicles (s) | trips completed | vehicles still in network |
|---|---|---|---|---|
| rush / Fixed-time | 55.6 | 59.0 | 5011 | 238 |
| rush / Shared DQN | 79.8 | 126.2 | 4246 | 317 |
| rush / PPO (shared) | 24.6 | 25.4 | 5114 | 169 |
| blocked / Fixed-time | 84.5 | 179.1 | 2713 | 226 |
| blocked / Actuated | 68.2 | 176.1 | 2708 | 206 |
| blocked / Shared DQN (mix) | 97.0 | 100.8 | 3040 | 132 |

With fixed-time control and a blocked road the completed-trips metric reports 84.5 s, the all-vehicle metric 179.1 s, and only 2713 trips are completed (vs ≈ 3100 without the incident). Likewise shared DQN on rush demand: 79.8 s looks moderate, but the true value is 126.2 s. We therefore report the all-vehicle metric, p95 and the worst-lane wait together.

### 6.6 Improvement experiments: closing the gap to actuated control

Goal: the mixed-demand learners beat actuated control on rush but lose on light/normal demand (wait 8–10 s vs 4–6 s). We changed one thing at a time (shared DQN, normal-only training, 2 seeds; the best idea was then run with 3 seeds and on mixed demand):

| Controller | light | normal | rush | uneven | surge* |
|---|---|---|---|---|---|
| Fixed-time | 20.6 | 21.8 | 59.0 | 82.8 | 44.6 |
| Actuated | 3.8 | 6.2 | 30.7 | 14.7 | 28.3 |
| Shared DQN | 7.9 | 9.9 | 126.2 | 119.1 | 76.3 |
| Shared DQN + switching penalty | 9.9 | 9.9 | 118.7 | 73.8 | 85.6 |
| Shared DQN + queue reward | 7.1 | 9.0 | 32.9 | 16.5 | 37.6 |
| Shared DQN + queue reward + penalty | 7.3 | 9.1 | 20.0 | 15.9 | 19.7 |
| Shared DQN + pressure reward | 7.6 | 8.8 | 22.9 | 15.3 | 35.2 |
| Shared DQN, 500 episodes | 8.0 | 9.8 | 90.4 | 137.0 | 77.9 |
| Shared DQN + queue reward, 500 episodes | 7.1 | 9.1 | 21.1 | 16.7 | 23.2 |

![Improvement experiments (2x2, shared DQN, normal-only training)](../results/plots/improvements_2x2.png)

* **Switching penalty (0.3 per switch)**: it does reduce switching (table below, about 15–30 % fewer switches on light/normal/rush) but **not the waiting time** on seen demand (normal: no change; light: worse; on unseen demand the effect is mixed and waits stay very long), so switching is not what limits the learners.
* **Queue reward / pressure reward**: the best idea. The *pressure* reward (cars on incoming minus outgoing lanes, which also looks at the downstream roads) lowers the normal-demand wait from 9.9 to **8.8 s** and the light-demand wait from 7.9 to 7.6 s (≈ 11 % and 4 %); the queue reward helps on rush/uneven generalisation. Combining the queue reward with the penalty gave the best generalisation of the normal-only DQNs (rush 20.0 s, surge 19.7 s).
* **Longer training (500 instead of 200 episodes)**: no real gain on light/normal demand or with the default reward overall; with the queue reward it did help on rush (32.9 → 21.1 s) and surge (37.6 → 23.2 s).
* **Mixed-demand training with the pressure reward** (3 seeds, table below): shared and communicating DQN reach the level of actuated control on uneven demand (≈ 15.2 s vs 14.7 s) and are better on rush (20.5 / 20.8 s vs 30.7 s), a little better than the mixed learners with the default reward on light/normal demand, but mixed on the unseen surge (shared 24.9 vs 28.5 s with the default reward; communicating 32.4 vs 19.1 s).

| Controller | light | normal | rush | uneven | surge* |
|---|---|---|---|---|---|
| Actuated | 3.8 | 6.2 | 30.7 | 14.7 | 28.3 |
| Shared DQN (mix) | 8.1 | 9.7 | 22.1 | 17.1 | 28.5 |
| Shared DQN + pressure reward (mix) | 7.1 | 8.8 | 20.5 | 15.2 | 24.9 |
| Communicating DQN (mix) | 8.2 | 10.0 | 20.3 | 18.5 | 19.1 |
| Communicating DQN + pressure reward (mix) | 7.3 | 8.7 | 20.8 | 15.2 | 32.4 |
| PPO (shared) (mix) | 7.9 | 9.2 | 22.3 | 15.6 | 20.5 |

**Verdict: partially successful.** The gap to actuated control on light/normal demand shrinks (normal: 9.9 → 8.8 s against 6.2 s for actuated) but **does not close**: roughly 1/3 of the gap was removed.
The remaining gap seems structural: the agents decide only every 5 s, must hold a phase for 10 s and pay 3 s yellow per switch, while SUMO's actuated controller can end a green after 5 s when the detector sees no car, and it measures arrivals continuously.
Closing the gap would probably require a finer decision interval (e.g. 2 s) and a shorter minimum green, which was not tried. A further caveat: the pressure-reward policies are harder to explain (their decision-tree fidelity is only about 72 %, Section 7.4).

Signal switches per junction and hour of the learned controllers (SUMO's actuated controller runs inside SUMO and is not counted):

| Controller | light | normal | rush |
|---|---|---|---|
| Shared DQN | 198 | 227 | 183 |
| Shared DQN + switching penalty | 136 | 189 | 155 |
| Shared DQN + queue reward | 203 | 228 | 218 |
| Shared DQN + pressure reward | 198 | 222 | 217 |
| PPO (shared) | 239 | 239 | 239 |
| Shared DQN (mix) | 214 | 230 | 228 |

### 6.7 Convergence and training time

![Learning curves, 2x2 normal-demand training](../results/plots/learning_curves_2x2.png)

![Learning curves, 3x3 normal-demand training](../results/plots/learning_curves_3x3.png)

| Grid | Learner | seeds | best validation wait (s) | episodes to within 5% of best |
|---|---|---|---|---|
| 2x2 | Independent DQN | 3 | 9.8 | 4 |
| 2x2 | Shared DQN | 3 | 9.8 | 24 |
| 2x2 | Communicating DQN | 3 | 9.7 | 49 |
| 2x2 | PPO (shared) | 3 | 11.2 | 4 |
| 2x2 | Independent DQN (mixed training) | 3 | 15.0 | 29 |
| 2x2 | Shared DQN (mixed training) | 3 | 14.8 | 44 |
| 2x2 | Communicating DQN (mixed training) | 3 | 14.8 | 39 |
| 2x2 | PPO (shared) (mixed training) | 3 | 14.5 | 214 |
| 3x3 | Independent DQN | 3 | 12.8 | 89 |
| 3x3 | Shared DQN | 3 | 12.4 | 74 |
| 3x3 | Communicating DQN | 3 | 12.6 | 79 |
| 3x3 | PPO (shared) | 3 | 17.2 | 4 |
| 3x3 | Independent DQN (mixed training) | 2 | 19.5 | 109 |
| 3x3 | Shared DQN (mixed training) | 2 | 20.0 | 49 |
| 3x3 | Communicating DQN (mixed training) | 2 | 19.8 | 34 |
| 3x3 | PPO (shared) (mixed training) | 2 | 17.7 | 139 |

Trained on normal demand, PPO reaches its (simple) policy within 4 episodes and DQN needs 4–89 episodes to settle (more on 3x3). With mixed demand DQN needs 29–109 episodes (not always more than on normal demand) and PPO 139–214. The validation curve (all-vehicle wait on separate traffic) has occasional spikes: the greedy DQN policy is unstable between checkpoints, which is why the best checkpoint is kept. Training times are in `results/training_time.csv` (measured with many runs in parallel, so only ratios are meaningful).

### 6.8 Summary of the results

| Question | Answer |
|---|---|
| Do learners beat fixed-time control? | Yes at every demand level, when trained on suitable demand (mixed training, or PPO). Normal-only DQN fails on unseen high demand. |
| Do they beat actuated control? | On rush demand yes for the mixed learners (except communicating DQN on 3x3) and for normal-only PPO on 2x2; on surge sometimes; on uneven close but slightly behind; on light/normal **no** (the pressure reward narrows the gap). |
| Is parameter sharing better than independent learning? | No clear difference. |
| Does neighbour communication help? | Not consistently (Section 6.3). |
| Does it scale to 3x3? | Yes, with the same code; same qualitative picture. |
| Which is more robust? | PPO; DQN needs diverse training demand. |

## 7. Explainability

Four methods are implemented (`src/xai.py`, `src/xai_extra.py`) and applied to the **real decisions** of trained agents (greedy runs on test traffic of normal, rush and uneven demand; only *actionable* decisions are explained, i.e. after the minimum green). Each decision is summarised by a score, Q(East-West) − Q(North-South) (PPO: logit difference); positive means "give green to East-West". `results/xai/` holds the tables, decision trees and example explanations of each explained agent on 2x2 and 3x3; `python src/xai.py <kind>` regenerates them together with the figures.

### 7.1 SHAP (feature attribution)

`shap.KernelExplainer` gives Shapley values: how much each of the 19 (27) features moved the score of one decision away from the average over representative background states. Values of features that belong together are added up per approach (north, south, east, west, current phase, neighbours).

![SHAP summary, mixed-demand shared DQN, intersection A0](../results/xai/shap_summary_sdqnmix_s0.png)

A long East/West queue pushes the score towards East-West green, a long North/South queue towards North-South green, and the current phase has a large effect (agents tend to hand over the green once the minimum green is over unless the current axis still has a long queue) – what a traffic engineer would expect.

### 7.2 Permutation feature importance

For each feature we shuffle its values across the explained decisions and measure the share of decisions in which the action changes.

![SHAP and permutation importance, communicating DQN (mixed training)](../results/xai/feature_importance_cdqnmix_s0.png)

| Agent (2x2) | phase | queue features | density features | neighbour features |
|---|---|---|---|---|
| Shared DQN | 0.085 | 0.106 | 0.087 | nan |
| Independent DQN | 0.071 | 0.112 | 0.093 | nan |
| Communicating DQN | 0.054 | 0.089 | 0.044 | 0.015 |
| PPO (shared) | 0.117 | 0.000 | 0.000 | nan |
| Shared DQN (mix) | 0.164 | 0.067 | 0.046 | nan |
| Communicating DQN (mix) | 0.092 | 0.038 | 0.033 | 0.007 |
| PPO (shared) (mix) | 0.123 | 0.037 | 0.043 | nan |
| Shared DQN + pressure reward | 0.039 | 0.026 | 0.107 | nan |

Both methods agree: the current phase and the queue/density features matter, and the communicating agent uses the neighbour features weakly. The normal-only PPO has almost zero importance for queues and densities (it ignores them), which is what Section 7.5 confirms.

### 7.3 Counterfactual explanations

*Question answered:* "What would have to be different for the agent to decide otherwise?" For each decision we change one thing at a time — the queue (cars) on one approach, or a neighbour's queue — and search for the smallest change that flips the choice (densities are scaled consistently). The result is a sentence a driver or engineer can read. Examples from real decisions of the communicating DQN (mixed training), intersection A0:

- **rush demand, t=3510s** (queued cars N/S/E/W = 4/0/4/3): If the north queue had been 7 instead of 4 cars, the agent would have chosen to keep North-South green (instead of to switch to East-West green).
- **rush demand, t=2685s** (queued cars N/S/E/W = 8/3/0/0): If the neighbour south queue (fraction of lane) had been 0.65 instead of 0.0, the agent would have chosen to keep East-West green (instead of to switch to North-South green).
- **uneven demand, t=2850s** (queued cars N/S/E/W = 0/2/1/3): If the east queue had been 2 instead of 1 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).
- **uneven demand, t=2025s** (queued cars N/S/E/W = 1/2/0/5): If the south queue had been 4 instead of 2 cars, the agent would have chosen to switch to North-South green (instead of to keep East-West green).

Counterfactuals show *sensitivity*: many decisions flip after changing a queue by only 1–3 cars (the agent is often near its decision boundary). They also expose the neighbour features: one decision above would have been different if the neighbour's queue had been 0.65 instead of 0 (fraction of a lane).

### 7.4 Rule-based explanation: decision-tree distillation

We distil each agent into a small decision tree over readable features (cars queued per approach, East-West minus North-South queue, current phase, minimum-green flag), trained on thousands of the agent's real decisions. The **fidelity** is the share of held-out decisions on which tree and network choose the same phase. The tree is a global, readable approximation; here is the depth-3 tree of the communicating DQN (mixed training):

```
|--- EW_minus_NS_cars <= -0.1
|   |--- EW_minus_NS_cars <= -1.3
|   |   |--- EW_queue_cars <= 4.3
|   |   |   |--- class: NS green
|   |   |--- EW_queue_cars >  4.3
|   |   |   |--- class: NS green
|   |--- EW_minus_NS_cars >  -1.3
|   |   |--- north_cars <= 1.1
|   |   |   |--- class: NS green
|   |   |--- north_cars >  1.1
|   |   |   |--- class: NS green
|--- EW_minus_NS_cars >  -0.1
|   |--- south_cars <= 1.1
|   |   |--- north_cars <= 1.6
|   |   |   |--- class: EW green
|   |   |--- north_cars >  1.6
|   |   |   |--- class: EW green
|   |--- south_cars >  1.1
|   |   |--- west_cars <= 2.7
|   |   |   |--- class: EW green
|   |   |--- west_cars >  2.7
|   |   |   |--- class: EW green
```

Reading: "if North-South has at least 0.1 more queued cars than East-West → North-South green; otherwise East-West green" — the agent implements a *longest-queue-first* rule. Fidelity of trees of different depth:

| Agent | majority-class baseline | depth 2 | depth 3 | depth 4 | depth 5 |
|---|---|---|---|---|---|
| 2x2 Independent DQN | 58% | 83% | 83% | 87% | 87% |
| 2x2 Shared DQN | 61% | 86% | 87% | 89% | 88% |
| 2x2 Communicating DQN | 52% | 88% | 88% | 89% | 89% |
| 2x2 PPO (shared) | 52% | 100% | 100% | 100% | 100% |
| 2x2 Independent DQN (mix) | 55% | 88% | 89% | 88% | 91% |
| 2x2 Shared DQN (mix) | 58% | 89% | 90% | 90% | 90% |
| 2x2 Communicating DQN (mix) | 57% | 95% | 95% | 94% | 93% |
| 2x2 PPO (shared) (mix) | 66% | 90% | 90% | 90% | 91% |
| 2x2 Shared DQN + pressure reward | 65% | 73% | 73% | 73% | 73% |
| 2x2 Communicating DQN + pressure reward (mix) | 66% | 72% | 71% | 74% | 73% |
| 3x3 Shared DQN (mix) | 56% | 96% | 96% | 96% | 96% |
| 3x3 Communicating DQN (mix) | 54% | 89% | 93% | 93% | 93% |
| 3x3 PPO (shared) (mix) | 57% | 79% | 80% | 80% | 80% |

* Mixed-demand DQN/communicating agents are explained well by 3 rules (≈ 89–96 % fidelity at depth 3 vs. 54–58 % for always predicting the majority class): they follow the queues.
* The **normal-only PPO has 100 % fidelity with a one-line rule** ("give green to the phase that is not currently green") — it is a fixed fast alternation. This tree explanation is the clearest evidence for the earlier SHAP finding.
* The pressure-reward agents have only ≈ 71–73 % fidelity (barely above the 65–66 % majority baseline): their behaviour depends on more than the queues (e.g. the densities, i.e. the pressure idea), so their policy is *less* transparent although it waits less. This is a real trade-off between performance and interpretability.

### 7.5 Sanity check and what we learned

Check against the rule "give green to the axis with the longer queue" on clear cases (queue difference ≥ 3 cars):

**Communicating DQN, mixed training (2x2)**

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 98% | 98% | 95% | 82% |
| A1 | 96% | 96% | 93% | 85% |
| B0 | 100% | 100% | 100% | 91% |
| B1 | 96% | 99% | 79% | 83% |

**PPO, normal-only training (2x2)**

| Intersection | agrees with rule (clear cases) | switches when other axis is longer | keeps when current axis is longer | overall switch rate |
|---|---|---|---|---|
| A0 | 84% | 100% | 0% | 100% |
| A1 | 95% | 100% | 0% | 100% |
| B0 | 100% | 100% | n/a | 100% |
| B1 | 90% | 100% | 3% | 100% |

* The mix-trained agents follow the queues (DQN variants: agreement 94–100 % in clear cases); SHAP, permutation importance and trees say the same – plausible, transparent behaviour.
* XAI **revealed** that the normal-only PPO agent is a fixed alternation: switch rate 100 %, queue importance ≈ 0, a one-line tree. It looks good in the averages for rush demand but cannot react to uneven demand (worse than actuated there).
* The normal-only independent-DQN agents follow the longer-queue rule in only 38–66 % of clear cases at three of the four intersections, which the average waiting time does not show.
* The four methods complement each other: SHAP/permutation say *which inputs* matter, counterfactuals say *what would change a given decision*, trees say *what rule the agent follows globally* and with what fidelity.

## 8. Web dashboard

`python gui/server.py` starts a FastAPI backend (SUMO runs in a background thread, the browser connects over a WebSocket). The frontend is plain
HTML/CSS/JavaScript. It shows the live grid and metrics, a "why?" panel (SHAP bars, a sentence, a counterfactual and the decision-tree rule path)
and a comparison view over all evaluation results. Deep links such as `/?auto=1&grid=3&controller=cdqnmix&demand=rush&pauseAt=1000&explain=B1`
reproduce a given view.

![Live 3x3 simulation with an explanation](../results/gui/live_3x3_why.png)

![Controller comparison view](../results/gui/compare_3x3.png)

## 9. Conclusions and limitations

**Conclusions.**

1. Multi-agent RL controllers (DQN, PPO) cut waiting time to about half of fixed-time control or less on light, normal, rush and uneven demand, on 2x2 and 3x3 grids. With mixed-demand training they beat SUMO's actuated controller on rush demand (except communicating DQN on 3x3) and come close to it on uneven demand.
2. At both network sizes, DQN trained only on normal demand does not generalise to unseen demand; training on a mix of demand levels solves it. PPO is robust but, as XAI shows, partly because it learned a fixed fast cycle.
3. Neighbour communication and parameter sharing gave no consistent advantage in this setting; reward design mattered more (pressure/queue rewards).
4. Evaluation must include vehicles that have not finished their trip: otherwise blocked or starved roads make a controller look better than it is.
5. Four XAI methods give consistent, complementary explanations and caught problems the averages hide.
6. A web dashboard makes the whole pipeline demonstrable and explainable interactively.

**Limitations (honest list).**

* Actuated control still wins on light and normal demand; the improvement attempts only closed about a third of the gap. A finer decision interval was not tried.
* Only 3 training seeds (2 for 3x3 mixed demand); many differences between learners are within the seed-to-seed spread.
* Simulated, synthetic traffic (Poisson arrivals, symmetric grid, identical cars, no pedestrians/buses); results may not transfer to real networks.
* The blocked-road scenario is extreme (a practically closed road); nobody handles it well, and its variance is large.
* Counterfactuals change one feature at a time and assume densities scale with queues; the trees are approximations (fidelity < 100 % and low for pressure-reward agents); SHAP values of near-tied decisions are small and noisy.
* Training times were measured while many runs shared the machine; the GUI shows one simulation at a time and the comparison view uses precomputed CSVs.

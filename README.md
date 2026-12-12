# Explainable Multi-Agent RL for Adaptive Traffic Signal Control

**Every traffic light is a learning agent, and every decision it makes can be asked "why?"**

[![CI](https://github.com/ali-ezz/explainable-traffic-rl/actions/workflows/ci.yml/badge.svg)](https://github.com/ali-ezz/explainable-traffic-rl/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
![SUMO 1.29](https://img.shields.io/badge/SUMO-1.29-2e9b4a)
![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)

![Live dashboard: 2x2 grid with the "why?" panel](docs/images/dashboard.png)

## What it does

* Simulates 2x2 and 3x3 signalised grids in [SUMO](https://eclipse.dev/sumo/); one agent controls each junction.
* Trains **independent, shared-parameter and communicating DQN** and **shared PPO**, written from scratch in PyTorch.
* Compares them with fixed-time and actuated control on six traffic scenarios, two of them never seen in training.
* Explains real decisions with **SHAP, permutation importance, counterfactuals and decision-tree distillation**.
* Streams everything to a **live web dashboard**. Trained models are included, so it works right after install.

<p align="center"><img src="docs/images/demo.gif" alt="Vehicles and signals in the live dashboard" width="640"></p>

## Results

Average waiting time in seconds over **all** vehicles (also those that never finish their trip), 2x2 grid, mixed-demand
training, 3 training seeds × 3 traffic seeds. Lower is better. Source: [`results/eval_summary_2x2.csv`](results/eval_summary_2x2.csv).

| Controller | light | normal | rush | uneven | surge\* | blocked road\* |
|---|---:|---:|---:|---:|---:|---:|
| Fixed-time | 20.6 | 21.8 | 59.0 | 82.8 | 44.6 | 179.1 |
| Actuated (SUMO) | **3.8** | **6.2** | 30.7 | **14.7** | 28.3 | 176.1 |
| Independent DQN | 8.0 | 9.6 | **20.0** | 17.7 | 19.7 | 139.1 |
| Shared DQN | 8.1 | 9.7 | 22.1 | 17.1 | 28.5 | **100.8** |
| Communicating DQN | 8.2 | 10.0 | 20.3 | 18.5 | **19.1** | 156.3 |
| Shared PPO | 7.9 | 9.2 | 22.3 | 15.6 | 20.5 | 101.5 |

\* never seen in training.

What the numbers do and do not show:

* All learners cut waiting far below fixed-time, and beat actuated control at rush demand.
* **Actuated control is still better in light and normal traffic.** Pressure and queue rewards narrow the gap but do not close it.
* DQN trained only on normal demand breaks down on unseen heavy demand (up to 126 s at rush). Demand diversity in training fixes it.
* Neighbour communication and parameter sharing gave no consistent advantage.
* The blocked-road scenario is handled poorly by everyone, with large variance between runs.

![All metrics, 2x2 grid, mixed-demand training](results/plots/comparison_all_metrics_2x2_mix.png)

## Explanations

**SHAP**: which inputs pushed a junction towards East-West or North-South green.

<img src="results/xai/shap_summary_sdqnmix_s0.png" alt="SHAP summary of the shared DQN" width="640">

**Counterfactual**, from a real decision: *"If the north queue had been 7 instead of 4 cars, the agent would have chosen to keep
North-South green."*

**Decision-tree distillation** shows that the mixed-demand DQN agents behave like a longest-queue-first rule (about 90 % fidelity
at depth 3). It also exposed a failure the averages hid: PPO trained only on normal demand scores well at rush hour, but its
tree has one line ("switch to the other phase"). It learned a fixed cycle and ignores the queues.

<img src="results/xai/feature_importance_cdqnmix_s0.png" alt="SHAP and permutation importance of the communicating DQN" width="760">

## Architecture

```mermaid
flowchart LR
    R[Demand generator] --> SUMO
    SUMO[SUMO via libsumo] <--> ENV[Multi-agent env<br/>sumo-rl, 5 s decisions]
    ENV <--> A[DQN variants / PPO]
    A --> M[(results/models)]
    M --> E[Evaluation<br/>metrics and plots]
    M --> X[XAI<br/>SHAP, importance,<br/>counterfactuals, trees]
    M --> G[Dashboard<br/>FastAPI + WebSocket]
    X --> G
    E --> G
```

| | |
|---|---|
| **State** (19 numbers) | current phase, minimum-green flag, density and queue of 8 incoming lanes (+8 neighbour values for communicating agents) |
| **Action** | which axis gets green next (North-South or East-West) |
| **Reward** | decrease in accumulated waiting time at the junction (queue and pressure variants available) |
| **Timing** | decision every 5 s, 3 s yellow, 10 s minimum and 60 s maximum green |

Full method and results: **[technical report](docs/technical-report.md)**.

## Install

Requires Python 3.12. SUMO comes from pip (`eclipse-sumo`), so no system installation is needed.

```bash
git clone https://github.com/ali-ezz/explainable-traffic-rl.git
cd explainable-traffic-rl
python3.12 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

* **`SUMO_HOME`** is set automatically from the installed package. Set it yourself only to use another SUMO installation.
* **Linux**: for a CPU-only PyTorch (much smaller), first run `pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`.
* **Windows**: the dashboard and demo use the same commands; the `.sh` scripts need Git Bash or WSL.
* Keep `pettingzoo` at 1.24.3; newer releases break `sumo-rl` 1.4.5.

## Quickstart

**Dashboard** at <http://localhost:8000> (`--no-browser` to not open a tab, `PORT=9000` to change the port):

```bash
python gui/server.py
```

Pick grid, controller and demand, press **Start**, then click a junction to see why it acted.

**Terminal demo** with a SHAP explanation per decision:

```bash
python demo/run_demo.py --controller sdqnmix --demand rush --duration 120 --no-view
```

**Train** (`idqn`, `sdqn`, `cdqn` or `ppo`; add `--mix` for mixed demand, `--grid 3` for 3x3):

```bash
python src/train.py --algo sdqn --seed 0 --episodes 240 --mix
```

`bash scripts/train_all.sh <comm2x2|improve|improve2|improve3|grid3|grid3mix>` runs the experiment stages in parallel.
Training overwrites the model with the same name in `results/models/`; use `--tag` to keep the shipped ones.

**Evaluate and explain**:

```bash
python src/evaluate.py --grid 2            # all controllers x 6 scenarios x 3 seeds
python src/plots.py                        # figures and tables
python src/xai.py sdqnmix cdqnmix ppo      # explanations (add --grid 3 for the 3x3 grid)
```

**Tests**: `pip install -r requirements-dev.txt && pytest -q`

## Project structure

```
src/        environment wrapper, DQN, PPO, baselines, training, evaluation, XAI
sumo/       networks, demand generator (route files are created on demand)
gui/        FastAPI + WebSocket server and plain HTML/CSS/JS front end
demo/       terminal / matplotlib demo
results/    trained models, evaluation CSVs, figures, explanations
docs/       technical report and images
scripts/    batch training
tests/      smoke tests
```

## Limitations and future work

* Synthetic traffic on symmetric grids (identical cars, no pedestrians or buses); results may not transfer to real networks.
* Only 3 training seeds (2 for 3x3 mixed demand), so many differences between learners are within seed-to-seed spread.
* A shorter decision interval and minimum green are the obvious next step against actuated control.
* Counterfactuals change one feature at a time; trees are approximations, with low fidelity for pressure-reward agents.
* Next: real road networks and demand data, turning phases, coordination through learned messages.

## Team

Built by a team of six.

<!-- TEAM: add names -->

## License

[MIT](LICENSE)

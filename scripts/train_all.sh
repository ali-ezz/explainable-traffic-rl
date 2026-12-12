#!/bin/bash
# Parallel training runs, grouped in stages. The idqn/sdqn/ppo (+mix) 2x2 models are trained
# directly with src/train.py (see README).
# Usage: bash scripts/train_all.sh comm2x2 | improve | improve2 | improve3 | grid3 | grid3mix
# Each stage starts its runs in parallel (one process per run) and waits for them. Logs go to logs/.
cd "$(dirname "$0")/.."
mkdir -p logs
run() { # name, args...
  n=$1; shift; python src/train.py "$@" > logs/train_$n.log 2>&1 &
}
case "$1" in
comm2x2)   # neighbour-communication DQN on the 2x2 grid: normal-only and mixed training
  for s in 0 1 2; do
    run cdqn_s$s --algo cdqn --seed $s --episodes 200
    run cdqnmix_s$s --algo cdqn --seed $s --episodes 240 --mix
  done ;;
improve)   # try to close the gap to actuated: switching penalty, queue reward, both, longer training (shared DQN, normal)
  for s in 0 1; do
    run sdqnsp_s$s  --algo sdqn --seed $s --episodes 200 --switch-pen 0.3 --tag sp
    run sdqnq_s$s   --algo sdqn --seed $s --episodes 200 --reward queue --tag q
    run sdqnqsp_s$s --algo sdqn --seed $s --episodes 200 --reward queue --switch-pen 0.3 --tag qsp
    run sdqnlong_s$s --algo sdqn --seed $s --episodes 500 --tag long
  done ;;
improve2)  # second round: pressure reward, queue reward with longer training
  for s in 0 1; do
    run sdqnpr_s$s  --algo sdqn --seed $s --episodes 200 --reward pressure --tag pr
    run sdqnqlong_s$s --algo sdqn --seed $s --episodes 500 --reward queue --tag qlong
  done ;;
improve3)  # best improvement (pressure reward): third seed, plus mixed-demand training (shared and communicating)
  run sdqnpr_s2 --algo sdqn --seed 2 --episodes 200 --reward pressure --tag pr
  for s in 0 1 2; do
    run sdqnprmix_s$s --algo sdqn --seed $s --episodes 240 --mix --reward pressure --tag pr
    run cdqnprmix_s$s --algo cdqn --seed $s --episodes 240 --mix --reward pressure --tag pr
  done ;;
grid3)     # 3x3 grid, normal-demand training
  for s in 0 1 2; do
    for a in idqn sdqn cdqn; do run g3_${a}_s$s --algo $a --seed $s --episodes 200 --grid 3; done
    run g3_ppo_s$s --algo ppo --seed $s --episodes 300 --grid 3
  done ;;
grid3mix)  # 3x3 grid, mixed-demand training (2 seeds to save time)
  for s in 0 1; do
    for a in idqn sdqn cdqn; do run g3_${a}mix_s$s --algo $a --seed $s --episodes 240 --grid 3 --mix; done
    run g3_ppomix_s$s --algo ppo --seed $s --episodes 400 --grid 3 --mix
  done ;;
esac
wait

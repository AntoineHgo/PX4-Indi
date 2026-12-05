#!/usr/bin/env bash
# S327 P6.G5.7 AMEND (10 edges with INDI mode). Usage: fly.sh <name> <seed>. Repo root = indi_flight parent.
set -u
ROOT=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
NAME=$1; SEED=$2
cd "$ROOT" || exit 1
timeout 900 indi_flight/bench/run_wt_control.sh -n "g57i_${NAME}" -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- \
  python3 indi_flight/bench/run_scenario.py --scenario mode_switch10_indi --stick-mode posctl --controller pid_default \
  --model quad5in --seed "$SEED" --speed 4 --sim v2 --params indi_flight/results/p6_g5_7_s327/params.params \
  --gps-dly 110 --gnss-delay 110 --out "indi_flight/results/p6_g5_7_s327/runs/${NAME}"

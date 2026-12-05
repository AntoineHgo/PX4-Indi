#!/usr/bin/env bash
# S346 G4 chatter probe: cruise typical seed 2 at 50 Hz setpoint stream (INDI, PID) + PID at the default ~33 Hz stream (control). Serial. Repo root.
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi; cd $R
BIN=/tmp/indi_pr_control/build/px4_sitl_indi; D=indi_flight/results/p6_g4_chatter50_s346; B=build/p6_g4_chatter50_s346
[ "$(sha256sum $BIN/bin/px4 | cut -c1-8)" = 356c9d3a ] || { echo REFUSE sha; exit 2; }
fly() { # NAME MODE GRID
  docker ps -q --filter name=px4-indi-s346_ | xargs -r docker stop >/dev/null 2>&1
  echo "$(date +%T) fly $1"
  timeout -k 20 510 indi_flight/bench/run_wt_control.sh -n s346_$1 -t 420 -e PX4_INDI_BUILD=$BIN -e S346_MODE=$2 -e S346_GRID=$3 -e INDI_SP_PERIOD=0.02 -- python3 $D/drive.py cruise typical 2 $1 > $B/run_$1.out 2>&1
  echo "$1 rc=$?"; cp $D/$1/flight.ulg $B/$1.ulg 2>/dev/null
}
fly indi_sp50 indi 1
fly pid_sp50 pid 1
fly pid_sp33 pid 0
echo done

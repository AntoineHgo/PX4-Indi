#!/bin/bash
# usage: brk.sh  (runs inside docker)
D=/tmp/indi_pr_control/src/modules/mc_indi_control
B=/tmp/indi_pr_control/build/px4_sitl_test
brk() { # name file sed-expr test
  local name=$1 file=$2 expr=$3 test=$4
  cp $D/$file /tmp/brk_backup
  sed -i "$expr" $D/$file
  if cmp -s $D/$file /tmp/brk_backup; then echo "BREAK $name: SED DID NOT CHANGE"; return; fi
  ( ninja -C $B unit-SetpointHold unit-IndiControlCycle >/tmp/brk_build.log 2>&1 ) || { echo "BREAK $name: BUILD FAILED"; tail -5 /tmp/brk_build.log; cp /tmp/brk_backup $D/$file; return; }
  ( cd $B && ./$test 2>&1 | grep -E "^\[  FAILED  \] [A-Za-z]+\.[A-Za-z]+$|PASSED" | sort -u | tr '\n' ' ' )
  echo " <= BREAK $name"
  cp /tmp/brk_backup $D/$file
}
brk missing-rotor-uses-zero IndiControlCycle.cpp 's/input.u_meas_valid ? input.u_meas : _u_prev/input.u_meas/' unit-IndiControlCycle
brk config-min-above-hover IndiControlCycle.cpp 's/(config.thrust_min < config.hover_thrust)/true/' unit-IndiControlCycle
brk config-max-below-hover IndiControlCycle.cpp 's/(config.hover_thrust < config.thrust_max)/true/' unit-IndiControlCycle
brk config-max-above-one IndiControlCycle.cpp 's/(config.thrust_max <= 1.f)/true/' unit-IndiControlCycle
ninja -C $B unit-SetpointHold unit-IndiControlCycle >/dev/null 2>&1; cd $B; ./unit-SetpointHold | tail -1; ./unit-IndiControlCycle | tail -1

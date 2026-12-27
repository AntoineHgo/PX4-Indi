#!/bin/bash
# Build one review program against a PR source tree. Host g++, no simulator.
#   PR_TREE=/tmp/<worktree> build.sh law/t3.cpp /tmp/out/t3
#   PR_TREE=/tmp/<worktree> build.sh law/touchdown_position_lost.cpp /tmp/out/tpl   (R1 recheck)
# CYCLE=zero_base   link the reviewer's trial of the zero-base change instead of the tree's IndiControlCycle.cpp
# ACCEL=ff_zeroed   link the reviewer's trial of the zeroed jerk feedforward instead of the tree's library
# GEN=<build dir>   generated uORB/parameter headers (default: the main checkout's px4_sitl_test build)
set -eu
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
P=${PR_TREE:?set PR_TREE to a checkout of the PR branch}
GEN=${GEN:-$(cd "$HERE/../../.." && pwd)/build/px4_sitl_test}
M=$P/src/modules
src=$(realpath "$1"); out=$2

cycle=$M/mc_indi_control/IndiControlCycle.cpp; flags=
[ "${CYCLE:-tree}" = zero_base ] && cycle=$HERE/variants/IndiControlCycle_zero_base.cpp
accel=$P/src/lib/indi_accel_control/indi_accel_control.cpp
[ "${ACCEL:-tree}" = ff_zeroed ] && accel=$HERE/variants/indi_accel_control_ff_zeroed.cpp

# the alloc programs define the variant switches themselves; the others get defaults
tmp=$(mktemp -d); trap 'rm -r "$tmp"' EXIT
if ! grep -q 'g_fix' "$src"; then
	echo 'bool g_nohold=false; bool g_fix=true;' >"$tmp/flags.cpp"; flags=$tmp/flags.cpp
fi

g++ -std=gnu++17 -O2 -w -include "$P/src/include/visibility.h" -D__PX4_POSIX -D__PX4_LINUX \
	-DCONFIG_ARCH_BOARD_PX4_SITL -D__CUSTOM_FILE_IO__ '-DMODULE_NAME="t"' "-Dnoreturn_function=__attribute__((noreturn))" \
	-I"$HERE/law" -I"$P/platforms/posix/src/px4/common/include" -I"$P/platforms/posix/src/px4/generic/generic/include" \
	-I"$P/platforms/common" -I"$P/platforms/common/include" -I"$P/platforms/posix/include" -I"$P/boards/px4/sitl/src" \
	-I"$P/src" -I"$P/src/include" -I"$P/src/lib" -I"$P/src/lib/matrix" -I"$P/src/lib/mathlib" -I"$M" -I"$M/mc_indi_control" \
	-I"$M/mc_pos_control/PositionControl" -I"$M/mc_att_control/AttitudeControl" -I"$P/src/lib/indi_rate_control" \
	-I"$P/src/lib/indi_accel_control" -I"$GEN" -I"$GEN/src/lib" -I"$GEN/uORB" \
	"$src" $flags "$cycle" "$M"/mc_indi_control/{IndiRateLoop,IndiPositionLoop,IndiAllocator,SetpointHold,MeasuredRotor}.cpp \
	"$P/src/lib/indi_rate_control/indi_rate_control.cpp" "$accel" \
	"$M"/mc_pos_control/PositionControl/{PositionControl,ControlMath}.cpp "$M/mc_att_control/AttitudeControl/AttitudeControl.cpp" \
	"$HERE/law/stub.cpp" "$P/src/lib/control_allocation/actuator_effectiveness/ActuatorEffectiveness.cpp" -o "$out"

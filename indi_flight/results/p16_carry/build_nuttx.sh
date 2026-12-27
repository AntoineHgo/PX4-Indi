#!/usr/bin/env bash
# Build one NuttX target ($1) in /tmp/indi_pr_control, same docker command as bench/p15_verify/build_nuttx.sh
set -euo pipefail
T="${1:?target}"
mkdir -p /tmp/indi_pr_control/build
# The version header only depends on the superproject HEAD/index: one generated before the mavlink submodule was
# initialised stays without MAVLINK_LIB_GIT_VERSION_* and the link fails. Force it to be regenerated.
rm -f "/tmp/indi_pr_control/build/$T/src/lib/version/build_git_version.h"
exec docker run --rm --init --cpus=6 --name "px4-indi-p16v5x-$T" --workdir /tmp/indi_pr_control --user 1001:1001 \
	--env HOME=/tmp --env GIT_SUBMODULES_ARE_EVIL=1 \
	--volume /tmp/indi_pr_control:/tmp/indi_pr_control:rw \
	--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/.git:/home/ahugo/Documents/Drotek/Codes/PX4-Indi/.git:ro \
	px4io/px4-dev:v1.16.0-rc1-258-g0369abd556 timeout --signal=TERM --kill-after=15 1800 bash -c "make $T > build/nuttx_$T.log 2>&1; rc=\$?; echo rc=\$rc; grep -c 'warning:' build/nuttx_$T.log; grep -n -m3 -A6 'FAILED\|error:' build/nuttx_$T.log | cut -c1-250 | head -20; tail -3 build/nuttx_$T.log | cut -c1-200; exit \$rc"

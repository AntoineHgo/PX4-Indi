#!/usr/bin/env bash
# Build px4_sitl_indi of /tmp/indi_upstream_c in the px4-indi-sim image
set -euo pipefail
mkdir -p /tmp/indi_upstream_c/build
exec docker run --rm --init --name px4-indi-p15c --workdir /tmp/indi_upstream_c --user 1001:1001 \
	--env HOME=/tmp --env CCACHE_DIR=/home/ahugo/.ccache --env GIT_SUBMODULES_ARE_EVIL=1 \
	--volume /home/ahugo/.ccache:/home/ahugo/.ccache:rw \
	--volume /tmp/indi_upstream_c:/tmp/indi_upstream_c:rw \
	--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/.git:/home/ahugo/Documents/Drotek/Codes/PX4-Indi/.git:ro \
	px4-indi-sim timeout --signal=TERM --kill-after=15 1800 bash -c 'make px4_sitl_indi > build/make.log 2>&1; rc=$?; echo rc=$rc; grep -n -m3 -A8 "FAILED\|error:" build/make.log | cut -c1-250 | head -30; tail -3 build/make.log | cut -c1-200'

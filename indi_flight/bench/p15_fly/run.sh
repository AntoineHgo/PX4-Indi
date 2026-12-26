#!/usr/bin/env bash
# One headless INDI flight of the built tree /tmp/indi_upstream_c. Usage: run.sh [run_name]
# Mount sources are literal on purpose (guard.sh); to fly another tree, edit all /tmp/indi_upstream_c below.
set -euo pipefail
NAME=${1:-run_$(date +%Y%m%d_%H%M%S)}
mkdir -p /home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p15_fly
exec docker run --rm --init --name "px4-indi-p15fly-$$" --user 1001:1001 --env HOME=/tmp \
	--volume /tmp/indi_upstream_c:/tmp/indi_upstream_c:ro \
	--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/p15_fly:/p15:ro \
	--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p15_fly:/out:rw \
	px4-indi-sim timeout --signal=TERM --kill-after=15 600 \
	python3 -B /p15/fly.py --tree /tmp/indi_upstream_c --out "/out/$NAME"

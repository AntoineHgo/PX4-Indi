#!/usr/bin/env bash
# One headless INDI flight of a built tree. Usage: run.sh [run_name [new|old [fly.py args...]]]
# new = /tmp/indi_upstream_c (default), old = /tmp/indi_upstream_old.
# Mount sources are literal on purpose (guard.sh), hence one docker command per tree.
set -euo pipefail
NAME=${1:-run_$(date +%Y%m%d_%H%M%S)}
TREE=${2:-new}
shift $(($# < 2 ? $# : 2))
mkdir -p /home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p15_fly
case $TREE in
new)
	exec docker run --rm --init --name "px4-indi-p15fly-$$" --user 1001:1001 --env HOME=/tmp \
		--volume /tmp/indi_upstream_c:/tmp/indi_upstream_c:ro \
		--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/p15_fly:/p15:ro \
		--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p15_fly:/out:rw \
		px4-indi-sim timeout --signal=TERM --kill-after=15 600 \
		python3 -B /p15/fly.py --tree /tmp/indi_upstream_c --out "/out/$NAME" "$@"
	;;
old)
	exec docker run --rm --init --name "px4-indi-p15fly-$$" --user 1001:1001 --env HOME=/tmp \
		--volume /tmp/indi_upstream_old:/tmp/indi_upstream_old:ro \
		--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/p15_fly:/p15:ro \
		--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p15_fly:/out:rw \
		px4-indi-sim timeout --signal=TERM --kill-after=15 600 \
		python3 -B /p15/fly.py --tree /tmp/indi_upstream_old --out "/out/$NAME" "$@"
	;;
*)
	echo "tree must be new or old" >&2
	exit 2
	;;
esac

#!/usr/bin/env bash
# Why: indi_project/docker/run.sh does not mount git worktrees; this copy also mounts /tmp/indi_pr_control.
# Usage as run.sh: run_wt.sh [-n NAME] [-t SECONDS] [-e VAR=VAL] -- <command>
set -euo pipefail
NAME=$$
TIMEOUT_S=3600
DOCKER_ARGS=()
while getopts "n:t:c:e:" opt; do
	case "$opt" in
	n) NAME=$OPTARG ;;
	t) TIMEOUT_S=$OPTARG ;;
	c) DOCKER_ARGS+=(--cpus "$OPTARG") ;;
	e) DOCKER_ARGS+=(--env "$OPTARG") ;;
	*) exit 64 ;;
	esac
done
shift $((OPTIND - 1))
[ "${1:-}" = "--" ] && shift
[ $# -eq 1 ] && set -- /bin/bash -c "$1"
mkdir -p /home/ahugo/.ccache
exec docker run --rm --init --name "px4-indi-${NAME}" \
	--workdir /home/ahugo/Documents/Drotek/Codes/PX4-Indi --user "$(id -u):$(id -g)" \
	--env CCACHE_DIR=/home/ahugo/.ccache --env PX4_INDI_REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi \
	--volume /home/ahugo/.ccache:/home/ahugo/.ccache:rw \
	--volume /home/ahugo/Documents/Drotek/Codes/PX4-Indi:/home/ahugo/Documents/Drotek/Codes/PX4-Indi:rw \
	--volume /tmp/indi_pr_control_f5:/tmp/indi_pr_control_f5:rw \
	--stop-timeout 10 "${DOCKER_ARGS[@]}" px4-indi-sim \
	timeout --signal=TERM --kill-after=15 "${TIMEOUT_S}" "$@"

#!/usr/bin/env bash
# S330 P6.G2.RATE margin batch: 15 flights, sequential, no scoring.
# Same invocation as the S329 pre-test (p6_g2_rate_s329/README.md), only AXIS, RATE, seed change.
# Resume: rerun this script; cells with a finished line in PROGRESS.txt are skipped.
set -u
REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
RES=$REPO/indi_flight/results/p6_g2_rate_s330
PROG=$RES/PROGRESS.txt
RUNNER=$REPO/indi_flight/bench/run_wt_control.sh
DRIVE=$REPO/indi_flight/results/p6_g2_rate_s329/drive.py
BUILD=/tmp/indi_pr_control/build/px4_sitl_indi
TP=10
AMP=0.003
SPEED=4
PRE_WALL_S=44          # pre-test flight wall time
TMO=$((PRE_WALL_S * 3)) # wall-clock timeout per flight

cd "$REPO" || exit 1
touch "$PROG"

# cells: axis rate seed
CELLS=""
for rate in 800 400; do for seed in 1 2; do for axis in roll pitch yaw; do
  CELLS+="$axis $rate $seed"$'\n'
done; done; done
for axis in roll pitch yaw; do CELLS+="$axis 267 1"$'\n'; done   # reported only

while read -r axis rate seed; do
  [ -z "$axis" ] && continue
  cell="${axis}_${rate}_s${seed}"
  if grep -q "^${cell} " "$PROG"; then echo "skip $cell (finished)"; continue; fi
  # stop stray containers before each flight
  ids=$(docker ps -q --filter name=px4-indi-) ; [ -n "$ids" ] && docker stop $ids >/dev/null 2>&1
  OUT=build/g2_rate_s330/$cell
  mkdir -p "$REPO/$OUT"
  echo "$(date -Is) start $cell" 
  t0=$(date +%s)
  "$RUNNER" -n "s330_${cell}" -t "$TMO" -e PX4_INDI_BUILD="$BUILD" -- \
    python3 "$DRIVE" "$SPEED" "$REPO/$OUT" "$seed" "$axis" "$TP" "$AMP" "$rate" \
    > "$REPO/$OUT/batch_stdout.log" 2>&1
  rc=$?
  wall=$(( $(date +%s) - t0 ))
  echo "$cell exit=$rc wall=${wall}s" >> "$PROG"
  echo "$(date -Is) done  $cell exit=$rc wall=${wall}s"
done <<< "$CELLS"
echo "$(date -Is) batch finished"

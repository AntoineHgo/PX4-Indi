#!/usr/bin/env bash
# Mirror the per-flight set status files into one file while the chain pid lives,
# so WAIT_BATCH sees a change after every flight (chain_status.txt changes per set only).
D=indi_flight/results/p12_refly
PID=${1:?chain pid}
while kill -0 "$PID" 2>/dev/null; do
  cat $D/chain_status.txt $D/step_rp/status.txt $D/g5/status.txt $D/r6/status.txt $D/g3/status.txt 2>/dev/null > $D/.fs.tmp
  cmp -s $D/.fs.tmp $D/flight_status.txt || cp $D/.fs.tmp $D/flight_status.txt
  sleep 60
done
cat $D/chain_status.txt $D/*/status.txt > $D/flight_status.txt 2>/dev/null
echo "chain pid $PID exited $(date -u +%FT%TZ)" >> $D/flight_status.txt

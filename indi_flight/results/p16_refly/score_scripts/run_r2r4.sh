set -u
R=build/p16_refly/g2g4; B=indi_flight/bench; P=/usr/bin/python3
O=build/p16_refly/score/r2
for run in $(ls $R | grep '^indi_g2accel_[a-z_0-9.]*$' | grep -v '\.out'); do
  ax=$(echo $run | sed 's/indi_g2accel_\(.\)_.*/\1/'); Tp=20; [ $ax = z ] && Tp=10
  $P $B/g2_accel_cell.py $R/$run/z.ulg --axis $ax --Tp $Tp --dist-csv $R/$run/disturbance.csv --mass 0.61 --out-json $O/accel_$run.json --out-md $O/accel_$run.md > $O/accel_$run.stdout 2>&1; echo "$run rc $?" >> $O/rc.txt
done
O=build/p16_refly/score/r4
for run in $(ls $R | grep '^indi_g2rate_[a-z_0-9]*$'); do
  ax=$(echo $run | cut -d_ -f3); hz=$(echo $run | sed 's/.*_\([0-9]*\)hz_.*/\1/')
  $P $B/g2_rate_cell.py $R/$run --axis $ax --rate-hz $hz --out-json $O/rate_k1_$run.json > $O/rate_k1_$run.stdout 2>&1; echo "k1 $run $?" >> $O/rc.txt
  $P $B/g2_rate_key2_cli.py $R/$run --axis $ax --rate-hz $hz --out-json $O/rate_k2_$run.json > $O/rate_k2_$run.stdout 2>&1; echo "k2 $run $?" >> $O/rc.txt
  $P $B/hole_report.py $R/$run/z.ulg --out $O/rate_holes_$run.json > $O/rate_holes_$run.stdout 2>&1; echo "hole $run $?" >> $O/rc.txt
done
$P $B/g2_step_metrics.py --sp-source trajectory_setpoint $O/step_yaw_k1.json $R/indi_g2step_yaw_s{1,2,3} > $O/step_yaw_k1.stdout 2>&1
for n in 1 2 3; do $P $B/t127_step_metrics_key.py --sp-source trajectory_setpoint $R/indi_g2step_yaw_s$n $O/step_yaw_k2_s$n.md > $O/step_yaw_k2_s$n.stdout 2>&1; done

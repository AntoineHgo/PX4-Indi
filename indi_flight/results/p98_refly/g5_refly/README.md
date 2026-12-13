# G5 position-mode re-fly on the new INDI freeze

Flown: G5.2 (3 seeds), G5.3M (3), G5.3H (3), G5.5 (24 = o1 lem6 x3, offb_vel_step x3, o2-o7 x18). 33 flights.
Same drivers, scenarios, seeds and params as p85 (results/p85_plan/RUNS.txt; lem6/vstep from results/p84b_campaign/CAMPAIGN.txt).
Binary: /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a.
Runner: results/p98_refly/run_wt_f5.sh (docker image px4-indi-sim, /tmp wrapper). Per-flight timeouts 700 s (G5.2, G5.3M), 600 s (G5.3H), 420 s (G5.5); wall-clock cap = timeout + 90 s.

Outputs: build/p98_g5/<cell>/ (flight.ulg, run dir) and build/p98_g5/<cell>.out (console). Nothing per-run in results/.
Status: results/p98_refly/g5_refly/status.txt, one line per cell: `cell rc ulg_path UTC_time`; final line DONE when all cells are flown.

Resume (detached, survives exit):
  cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi && setsid nohup bash indi_flight/results/p98_refly/g5_refly/g5_loop.sh > build/p98_g5/loop.log 2>&1 < /dev/null &
Cells already at rc 0 are skipped. Restrict with CELLS="name ..." (no DONE written then). TMO_CAP caps the flight timeout.

Pre-test: indi_g52_s1 flown in foreground (docker cap 300 s), flight.ulg written, run completed. Key 1 (g52_check.py) PASS; key 2 (g51_g52_key2.py) VERDICT G52 PASS.

Progress: `tail -n 5 indi_flight/results/p98_refly/g5_refly/status.txt`; `grep -c ' 0 ' .../status.txt` (expect 33 successes); DONE means the batch ended.
Scoring is not part of this batch: run the p85 key-1 and key-2 scorers on build/p98_g5/ cells (see results/p85_g5_indi/SCORES.md) after DONE.

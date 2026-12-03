# v1 ground-truth angular velocity check

Commands:
- `grep -rn -i "sim_ground_truth" indi_flight/bench/`
- `grep -rn -i -E "angular_velocity|angvel|ang_vel|rollspeed|omega_true|gt_rate|true_rate" indi_flight/bench/`

Hits that read `sim_ground_truth` angular_velocity (file:line -> use):
- bench/g3_checks.py:480 -> G3 per-run checker (truth only); w feeds item6_rate_hold (l.356-364) and evaluate() oscillation/rate checks (l.370-402). Gate metric.
- bench/g3_checks_key2.py:414 -> second implementation of G3 items 1-6 (key2); item 2 oscillation and item 6 rate hold. Gate metric.
- bench/g511_check.py:160 -> G5.11 estimator-reset check; pqr feeds the oscillation detector (l.104). Gate metric.
- bench/second_key_s29.py:104 -> second-key rate tracking RMS (truth - setpoint). Metric.
- bench/metrics.py:168 -> estimator_error(): truth - estimate rate diagnostic. Metric (diagnostic).
- bench/metrics.py:566 -> primary rate_tracking (truth vs setpoint). Metric.
- bench/g3_win_detail_s191.py:28, bench/g3_line_trace_s191.py:43 -> q-line diagnostic (rate line detector). Diagnostic.
- bench/a15_truth_equal.py:31 -> compares sim_ground_truth vs stock groundtruth topics (A-15 check). Validation.
- bench/loc_timeline.py:31 -> reads vehicle_angular_velocity only (estimator), excluded.

Excluded: all other angvel hits read vehicle_angular_velocity (estimator), setpoints or plotting.

Conclusion: scripts g3_checks.py, g3_checks_key2.py, g511_check.py, second_key_s29.py and metrics.py read the ground-truth angular velocity for gate or metric values (G3 items 2 and 6, G5.11 oscillation, rate tracking); diagnostics/validation only elsewhere.

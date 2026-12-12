# P9.5 F5b probe: G3 B150 draw 100, one flight (clamp 2.0 m/s^2)

Binary /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (checked before flying; no containers running).
Flight: `timeout 900 /tmp/run_wt_f5.sh -n f5bprobe_100 -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control_f5/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index 100 --out-dir build/g3p6/f5bprobe --speed 1` (rc 0, full run).
Score: g3_checks_early_exit.py (key 1, --wind --skip-nav-change) and g3_checks_key2_early_exit.py (key 2, --wind), PYTHONPATH=/tmp/f1_pydeps, /usr/bin/python3; diag: bench/f5_diag.py. Raw output build/g3p6/f5bprobe/ (untracked; k1/k2 json+txt, st/out).

| draw 100 | F5 (clamp 1.0) | F5b (clamp 2.0) |
|---|---|---|
| fault: quiet-window max xy err | 0.69 m | 0.68 m (peak 0.66-0.68 at 2.8 s) |
| fault: last time err > 0.3 m | 12 s (floor 0.30) | 8.2 s; err 0.28 at 8 s, 0.19 at 10 s, 0.12 at 14 s |
| gust: quiet-window max err / band | 0.52 m / re-entered 7.5 s, FAIL | 0.148 m / in band at event (t_back 0.0005 s), PASS |
| items 1/2/3/4/5, key 1 | P/F/P/F/F | P/F/P/F/F |
| items 1/2/3/4/5, key 2 | P/F/P/F/F | P/F/P/F/F |
| held demand \|a_c\| late | 1.42 | 1.43-1.45 (unchanged, as it is the weak-motor bias) |
| \|I_est\| peak vs clamp | hit 1.0 at 5.5 s | 0.98 at 5 s, 1.13 at 7 s, 1.34 at 13 s, still rising slowly; never near 2.0 |

Item 5 fault event fails on pass_a (peak 0.68 > 0.3) and pass_b (b-window pos 0.52 m > limit); known onset peak, goes to F4. Item 5 gust event passes (both keys). Item 4 horizontal rms 0.54 vs 0.5. Item 2: p axis 2 Hz line at 51 s, 3 flagged windows (key 1 and key 2 both sustained).

Verdict: floor removed YES. Error keeps decaying through the old 0.30 m floor (0.28 at 8 s, 0.12 at 14 s) because the integral passes the old 1.0 clamp, and the gust event is now quiet (0.15 m). Overturn test of D-P95-F5D passes on the floor; the item 5 fault-event pass fails only on the onset peak.

Unverified: one flight (sim not bit-repeatable); f5_diag.py I_rec still rebuilds the old 1.0 clamp, so its max |I_est - I_rec| 0.33 and the late floor_pred 0.30 are not meaningful for F5b (I_est itself is valid: a_c - a_P); whether the item 2 fails (2 Hz p line at 51 s, already failing at F5 probe) are related to F5b; draws 18 and 113 not flown; late-time integral value (settling) beyond 14 s not read.

# P9.5 F3 fix probe: t_f through the delay and low-pass of a_f, G3 draw 104 hover

Verdict (D-P95-F3 rule, >= 5x lower): NOT a fix candidate -> stated limit. Probe line 13.6/12.7 dps vs baseline 14.9/13.7 dps (q/p), ratio 1.09 (q) / 1.08 (p).

Commits: baseline pr/indi-control bb1063494f (F1+F2+M1); probe branch probe/f3-tf 1d7dea2c2a in worktree /tmp/indi_pr_control_f3 (not merged anywhere).
Probe code (src/lib/indi_accel_control): t_f = LowPass2p<Vector3f>(z_b delayed by _delay_samples * -g_t*(u_delayed + blend)), same cutoff (MC_INDI_POS_LPF) and delay (MC_INDI_POS_DLY) as a_f; replaces z_b*(-g_t*u_f) (u_f already was delayed and filtered, z_b was not).
Binaries (built in Docker, make px4_sitl_indi -j8): probe e0f91f6378ccbad01ad5bb31af14d94746dd8f70db5dc4e7628bfe5941b94e9f; baseline eef0cb6fd26be224c5ee3741976a0bac08f37ca7e75257ba42c401c4906aa111.
Command (per binary, wrapper /tmp/run_wt_f3.sh = run_wt_control.sh plus a mount of the f3 worktree):
`timeout 900 /tmp/run_wt_f3.sh -n f3fly_V -t 600 -e PX4_INDI_BUILD=<build dir> -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index 104 --out-dir build/f3probe/V --speed 1` (same sample file run_104.json, V = probe, base; run once each, sequential).
Measure: /tmp/f3s/scan.py (TRACE.md method: nav 23 hover windows with trajectory velocity NaN, 4 s Hann, band 1.7-2.3 Hz, gyro q/p, median of 12 windows). Logs: build/f3probe/{probe,base}/ (untracked).

| flight | q line dps med (max) | p line dps med (max) | nav states | result |
|---|---|---|---|---|
| baseline | 14.87 (15.32) | 13.73 (14.29) | 2,4,17,18,23 | flew to OK, disarmed |
| probe | 13.63 (14.23) | 12.69 (12.91) | 2,4,17,18,23 | flew to OK, disarmed |

Health: both flights completed (hover, lemniscate, hold, back to POSCTL, land); no nav-state failsafe; max |roll or pitch| of ground truth 42.1 deg (probe) / 40.7 deg (baseline) over the whole flight. The probe is otherwise healthy, no LOC seen in the log nav states.
Unverified: one flight per variant (sim not bit-repeatable); line amplitudes here are about 1.4x the 10 dps of TRACE (older binary); no frequency or damping fit; LOC checked only by nav_state and the runner finishing, not by the G3 scorer; no unit test (probe).

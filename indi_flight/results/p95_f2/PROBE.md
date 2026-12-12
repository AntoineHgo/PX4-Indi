# P9.5 F2+M1 fix probe: G3 B150 draws 58 and 140 (INDI, one flight each)

Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 eef0cb6fd26be224c5ee3741976a0bac08f37ca7e75257ba42c401c4906aa111 (checked before flying; pr/indi-control bb1063494f per task, git log -1 of /tmp/indi_pr_control agrees).
Samples: existing build/g3p6/b150_samples. Raw logs: build/g3p6/f2probe/ (untracked). Draw 140 file name is run_140_corner_C5 (as the old B150 file), 58 is run_058_lhs.

Flight (per draw I, same as F1 probe line 8, only --out-dir and name differ):
`timeout 900 indi_flight/bench/run_wt_control.sh -n f2probe_I -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index I --out-dir build/g3p6/f2probe --speed 1`
Score as the F1 probe: g3_checks_early_exit.py (key 1, --skip-nav-change, --json) and g3_checks_key2_early_exit.py (key 2). scipy/pyulog via PYTHONPATH=/tmp/f1_pydeps.
Checks json: indi_flight/results/p95_f2/probe_checks/. Nav/tilt/event read ad hoc with pyulog (no script saved).

| draw | | item 1 (key 1 / key 2) | max truth tilt, onset to exit+5 s | time > 60 deg | commander exit (nav 23 -> 5) / re-entry (5 -> 23) | LOC |
|---|---|---|---|---|---|---|
| 58 | old (8bd32ce9b5, ITEM1.md) | FAIL | 85.7 deg after re-entry | 0.378 s | fs +0.34 s after onset 62.987 / re +2.14 s | yes |
| 58 | new (bb1063494f) | PASS / PASS | 11.7 deg (scorer window 57.76-68.79 s) | 0 | 63.00 s / 64.78 s (re-entry 1.78 s after exit, not refused) | no |
| 140 | old | FAIL | 68.6 deg after re-entry | 0.249 s | fs +0.34 / re +2.22 s | yes |
| 140 | new | PASS / PASS | 21.7 deg (window 59.64-66.65 s) | 0 | 61.61 s / 63.42 s (re-entry 1.81 s after exit, not refused) | no |

Both flights: nav_state 23 -> 5 -> 23 once, later 23 -> 18 (landing) and 18 -> 23 again at end of the run (sequence as the scenario, not examined). Items 2-5 NOT REACHED (early exit), as in B150 scoring.

Caveats / unverified:
- One flight per draw; the sim is not bit-repeatable, so this shows the LOC path absent in these two flights, not a pass rate.
- Fault onset (erpm loss) time was not extracted separately; the exit-to-onset offset for the new runs is not stated (run.json event_us 57.773 / 59.646 s is the weak-motor event, not the rpm loss). Exit times are from vehicle_status.
- Re-entry was not refused in either flight (it occurred 1.8 s after exit, as before). I did NOT confirm the arming-check reason or `mc_indi_control_not_ready` reasons 6/7/8: the log has events with arg 8 at the exit/re-entry times (ids 0x105c2d9), but I did not map event ids to reasons. Whether F2 gate (tilt/rate) or M1 acted is therefore unverified; tilt stayed low (<22 deg), consistent with the gate not being needed.
- Whether motor gains and trim were kept on re-entry (F2 mechanism) was not read from indi_control_status in this probe.

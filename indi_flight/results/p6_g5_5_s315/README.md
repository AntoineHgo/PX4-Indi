# P6 G5.5 re-fly (S315): INDI o5/o6 z-sine rows with the INDI thrust floor

Purpose: re-fly the failed INDI o5_zsine_com_shift and o6_zsine_mass rows of the S311 batch
(p6_g5_5_s311, V RMS 0.585-0.642 m) with the thrust-floor fix, and score them.

Commit: 239324bec3 (`fix(mc_indi_control): set the INDI thrust floor of the 5-inch SITL quad`), worktree /tmp/indi_pr_control (pr/indi-control).
Airframe 4040_gz_quad5in: `param set-default MC_INDI_THR_MIN 0.05`.
Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
sha256: 17c0d96214ca478329ded408ed5261c25f29adfb906bc659dd1612ce7022385e
Build: `make px4_sitl_indi` in /tmp/indi_pr_control inside the px4-indi-sim Docker image via bench/run_wt_control.sh (log: build_sitl.log, exit 0).

## Command
Per flight (same as batch_g55.sh, 420 s wall timeout, serial, one run.sh call each):

    indi_flight/bench/run_wt_control.sh -n g55s315 -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- \
        python3 indi_flight/results/p6_g5_5_s315/drive.py SCENARIO indi_SCENARIO_sSEED SEED indi

drive.py is a byte-identical copy of p6_g5_5_s311/drive.py placed here so the run folders land in this folder (the original writes next to itself).
Scoring: score_g55.py (from p6_g5_5_s311, unchanged) with `--nav 23`, run inside Docker (pyulog is not on the host), key 1 and key 2 as the s311 README describes.

## Pre-flight check
Flight 1 (indi_o5_zsine_com_shift_s1) flew, exit ok, nav_state 23 at all samples, indi_control_status ~100 Hz.
Thrust floor: the built init script contains `MC_INDI_THR_MIN 0.05`. The flight parameter store has no MC_INDI_THR_MIN entry, i.e. the value is the default and not an overridden value. The px4.log does not print the value itself, so this is indirect evidence, not a direct readback.

## Results (INDI, nav 23)

| run | key 1 H / V (m) | key 2 H / V (m) | H_lim / V_lim | verdict |
|---|---|---|---|---|
| indi_o5_zsine_com_shift_s1 | 0.060 / 0.107 | 0.060 / 0.107 | 0.5 / 0.3 | PASS / PASS |
| indi_o5_zsine_com_shift_s2 | 0.039 / 0.086 | 0.039 / 0.086 | 0.5 / 0.3 | PASS / PASS |
| indi_o5_zsine_com_shift_s3 | 0.037 / 0.099 | 0.037 / 0.099 | 0.5 / 0.3 | PASS / PASS |
| indi_o6_zsine_mass_s1 | 0.043 / 0.053 | 0.043 / 0.053 | 0.5 / 0.3 | PASS / PASS |
| indi_o6_zsine_mass_s2 | 0.037 / 0.076 | 0.037 / 0.076 | 0.5 / 0.3 | PASS / PASS |
| indi_o6_zsine_mass_s3 | 0.039 / 0.063 | 0.039 / 0.063 | 0.5 / 0.3 | PASS / PASS |

All six: invalid [], LOC none, nav_not_expected 0, v_rms 14400 (horizontal limit H_lim = max(0.5, 0.125 v_rms) = 0.5 m applies as in s311).

Overall (G5.5 rows o5 and o6, INDI, seeds 1-3): PASS on both keys, 6/6.

## Unverified
- MC_INDI_THR_MIN = 0.05 is shown by the built airframe script and the absence of an override in the parameter store, not by a direct readback.
- Only the two z-sine scenarios were re-flown; the other G5.5 rows are not re-run here (they passed in s311 with the older binary e544a526e2).
- Raw logs (flight.ulg, px4.log, rootfs, etc.) are in the run folders and are not committed.

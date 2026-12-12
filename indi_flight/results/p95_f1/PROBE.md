# P9.5 F1 fix probe: G3 B150 draws 70 and 103 (INDI, one flight each)

Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 827e9e3726c0311440ea428053f5e4b229fb23e80605040f8e8f9154c4dab53d
(pr/indi-control 6a129c5d4b; binary mtime 11:48:27 is after the last edited source, 11:48:12, and was linked by the previous agent; not rebuilt here).
Samples: existing build/g3p6/b150_samples (master seed 20261207). Raw logs: build/g3p6/f1probe/ (untracked).

Flight (per draw I, as pretest_loop.sh, only --out-dir and the container name differ; wrapper /tmp/f1probe_loop.sh 70 103):
`timeout 900 indi_flight/bench/run_wt_control.sh -n f1probe_I -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index I --out-dir build/g3p6/f1probe --speed 1`
Score (early_exit draws, as g3p6_final_score.sh): `g3_checks_early_exit.py LOG --run-json RJ [--wind] [--sag] --skip-nav-change --json ...` (key 1) and
`g3_checks_key2_early_exit.py` (key 2). g3p6_post.sh could not score them (it calls g3_checks.py directly, no hold event on early-exit draws). scipy via pip --target /tmp/f1_pydeps.
Checks json: indi_flight/results/p95_f1/probe_checks/run_{070,103}_lhs.key{1,2}.json.

| draw | | item 1 (key 1 / key 2) | max truth tilt, onset to exit+5 s | time > 60 deg | commander exit (nav 23 -> 5) after onset | LOC |
|---|---|---|---|---|---|---|
| 70 | old (8bd32ce9b5, ITEM1 / LOC070_CAUSE) | FAIL / FAIL | 136.2 deg (89 at exit) | 0.26 s | +0.44 s | yes |
| 70 | new (6a129c5d4b) | PASS / PASS | 3.9 deg (2.3 before exit) | 0 | +0.43 s (stale flag +0.05 s, motor 0) | no |
| 103 | old | FAIL (ITEM1 M1) | 99 deg (91 at exit) | not logged here | +1.19 s (stale +0.82 s, motor 3) | yes |
| 103 | new | PASS / PASS | 39.7 deg (37.8 before exit) | 0 | +1.17 s (stale +0.82 s, motor 3) | no |

Log reading (ulg indi_control_status, vehicle_status, vehicle_attitude_groundtruth): the exit was taken in both runs (nav 23 -> 5, INDI re-entered 1.8-1.9 s later).
allocator_valid stayed 1 from stale flag to exit in both (old: 0). rpm_usable false: motor 0 (stale mask 0b0001) on 70, motor 3 (stale mask 0b1000, also frozen mask 0b1000
from +1.09 s) on 103. Frozen motor 2 on draw 103 was still not flagged (masks never include bit 2), but with the fix this did not cause a divergence in this flight.

Caveats: one flight per draw, the sim is not bit-repeatable run to run (fault onset times differ from the old flights by up to 0.1 s), so this shows the M1 path is
removed in these two draws, not a pass rate. Draw 103 tilt reaches 38-40 deg around the exit (saturation flag set), a smaller margin than draw 70; not analysed further.
Items 2-5 NOT REACHED (early exit), as in the B150 scoring.

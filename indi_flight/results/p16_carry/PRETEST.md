# P16 pre-test: pr/indi-control 2b6258fd9d (PR #4 fixes)

## Build
- px4_sitl_indi, image px4-indi-sim, wrapper /tmp/build_p16_indi.sh, log /tmp/indi_pr_control/build/indi_build.log.
- binary sha256 cdb0d9c49f1a2be265d8d0bfda370bf1878d25774e6d7d441a50134c0ad3033c
- First link failed (px4_mavlink_lib_version_binary, submodule copied without .git). Fix, no source change: stub
  W/src/modules/mavlink/mavlink/.git (HEAD = gitlink 2e2b6af990, empty objects/ refs/); files identical to R's submodule.
  The stub is still there (untracked). Build also printed a harmless "could not lock .git/config: read-only".

## Checks
- a3764f9dab (gz_bridge esc_status counter): not an ancestor of 2b6258fd9d, 03b1f01046 or 84a820713c. v4 flew without it. Not merged.
- MC_INDI_INC_MAX: not set in bench/ drivers, v4 params or ROMFS/module. Hits are old logs under p6_refly2 and bench/pr4_review/compat.hpp.
  4040 booted in 3/3 flights, no parameter-not-found line in px4.log.

## Scripts: indi_flight/results/p16_refly/ (chain.sh not started)
- BIN_SHA in bin_sha.sh; OUT build/p16_refly/{g2g4,g5,r6,step}; containers p16_*.
- Beyond the recipe: STATUS/OUT env overrides; r6_loop.sh got a CELLS filter and skips the G7 gate and DONE line when CELLS is set.

## Flights (all rc 0; build/p16_pretest/, not evidence; scores in build/p16_pretest/score/)
| cell | flew | key 1 (PM / GM dB / DM ms) | key 2 | v4 (688d81b6) |
|---|---|---|---|---|
| pitch_400hz_s1 | rc 0 | 50.06 / 8.42 / 39.75 PASS valid | 50.07 / 8.42 / 39.77 PASS | 51.14 / 8.14 / 40.75; key 2 51.15 / 8.14 / 40.77 (re-fly) |
| x_amp1.0_s3 | rc 0 | 44.75 / 8.16 / 310.7 FAIL (PM<45) | single scorer | 44.96 / 8.08 / 319.1 FAIL |
| n1n4_hover_seed1 | rc 0 | N1 0.33 % thrust, dip 0.008 m; N4 0.17 %, tilt 0.05 deg; PASS | hole report PASS (max 5 ms) | N1 0.50 %, 0.006 m; N4 1.14 %, 0.04 deg; hole PASS |

## Open
- pitch_400hz_s1 hole_report FAIL: indi_control_status 1 hole, 538.75 ms (1.10 % missing); logger class 0 holes. Margins stay valid
  (c source gap 6.25 ms). v4 chain run of this cell had a 280 ms hole on the same topic. Cause not looked at.
- x_amp1.0_s3 per-bin breach at 0.20/0.30/0.35 Hz (worst 0.65 dB / 13.5 deg): needs an ANOMALIES.md entry if it counts.
- r6_loop.sh resume without CELLS: a skipped g57_s1 leaves LAST_VALID=no, so it exits 3 "PRETEST FAILED" (inherited from r3f).
- Not run: G7 defaults gate on this binary; g5/step/g4 loops; other scorers. Scorer wrappers in r3f/score_scripts still point to r3f_688d.

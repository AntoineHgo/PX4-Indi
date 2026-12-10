# P8.2.f3 freeze build (pr/indi-control, 2026-12-10)

HEAD 8bd32ce9b59c5f1f65f5545e4e139c9c796a5597 (worktree /tmp/indi_pr_control, base bc212d2c7f). Not pushed. Worktree clean.
Commits added (ZFIX_KEY2.md MINOR 1 and 3; no behaviour change, indi_accel_control.cpp untouched):
- 6bf8f7b748 docs(indi_accel_control): document the collective as a thrust-axis projection (header: c = -t_c . z_b, omega_ff / |t_c|)
- 8bd32ce9b5 test(indi_accel_control): cover the thrust-axis collective projection (3 tests, IndiAccelControlTest.cpp)

## Unit tests (Docker, build/px4_sitl_test, ninja + ctest)
IndiAccelControl 69 (66 + 3 new), IndiAllocator 30, IndiControlCycle 17, IndiPositionLoop 48, IndiRateLoop 27, MeasuredRotor 15.
Total 206 pass, 0 fail; ctest 6 of 6. The build dir was recreated (cmake -DCONFIG=px4_sitl_test); only these 6 unit targets were built, not the whole unit suite.

## Break checks (each: edit indi_accel_control.cpp, rebuild, run, `git checkout --` restore, 69 pass again)
- (a) CollectiveProjectsOnMeasuredThrustAxis: thrust_along_z_b = t_c.norm() -> fails (9 fail in all, incl. the 2 other new projection tests).
- (b) FrozenWhileProjectedCollectiveAtMinimum: `(thrust <= _thr_min)` removed from coll_clamped -> only this test fails (68 pass).
- (c) RateFeedforwardUsesDesiredForceNormNotCollective: omega_ff divides by the collective instead of c = |t_c| -> this test and JerkCircleAnalyticBodyRates fail.

## Format
Tools/astyle/check_code_style.sh on both changed files: rc 0, clean. `make format` itself not run (it formats the whole tree). No new line over 120 characters.

## Binary
`make px4_sitl_indi` in Docker, rc=0. /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
sha256 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06 (previous f2 binary 43fbe784...). Log build/zf3_sitl.out.

## Airframe 4040_gz_quad5in INDI defaults in effect (ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in)
MC_INDI_THR_MIN 0.05, THR_HOV 0.137, ACT_TC 0.033, W_MAX 2700, K_R 8.5, K_P 8.5, ROLL_P 9, PITCH_P 9, XY_P 0.6.
MC_INDI_XY_VP is not set there: module default 2.4 (mc_indi_control_params.yaml), i.e. gain set F.

## Freeze declared: D-FREEZE-8bd32ce9 (S421, decision D-FREEZE-F)
Frozen: pr/indi-control 8bd32ce9b5, binary sha256 7dd93a74...0f06, gain set F via airframe 4040 defaults
(XY_VP = module default 2.4; 2.88 was the step-3 test value, not adopted). The airframe defaults equal the params
the P8.2.f2 flights set explicitly, so f2 evidence stands; the new commits after 46dc60edf1 are tests, a header
comment and ROMFS defaults (no change to indi_accel_control.cpp or the module).

## Limits for the report (P8.2 tuning)
- Vel step 2 m/s: plateau vx ~1.87 m/s from 0.77 to 1.05 s, t95 1.17-1.18 s (structural: P-law tail Kv 2.4 + 1.1-1.3 deg
  attitude undershoot at att P 9; results/p82f1_vstep_diag). Measured remedy: XY_VP 2.88 removes it (t95 0.59 s) at
  GM 7.3 dB, overshoot 2.4-2.9 %, z dip 15 cm, one seed (results/p82f3_vp_test); not adopted (D-FREEZE-F).
- Sensitivity: XY_VP +20 % holds PM 48.0 / GM 7.3 dB (seed 2, x and y); other +-20 % points not flown.
- +-20 % margin shortfall structural (D-OWNER-Q59); xy break-point cells x s1, y s3 invalid on cross-check phase only.
- Hover z_rms 0.070 m (single seed, mostly a mean offset).

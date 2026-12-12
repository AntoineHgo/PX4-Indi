# F5b key 2: independent review of ba446c3aa1 (clamp 1 -> 2 m/s^2)

Verdict: AGREES WITH MINORS. No BLOCKER, no MAJOR.
Reviewed: `git show ba446c3aa1` in /tmp/indi_pr_control_f5 against D-P95-F5D item (1), plus IndiPositionLoop.cpp and
IndiControlCycle.cpp read in full around every use of the integral. Firmware not modified, nothing committed.

## 1. Diff vs specification: matches
- Exactly one behavioural line: IndiPositionLoop.hpp:136 `kVelocityIntegralLimit_m_s2` 1.f -> 2.f. Gain (MC_INDI_XY_VI_Z, default 0.2),
  freeze logic, and every other bound are untouched in the diff.
- Consistency: the constant is used in one place (IndiPositionLoop.cpp:97-98, setVelocityIntegral, which is also the only clamp);
  its other mentions are the doc comments at hpp:135 and hpp:156, both by name, no number. The only documented number
  was the yaml text (mc_indi_control_params.yaml:294), now "2 m/s^2". grep for "1 m/s^2", "1.0 m/s" in src/modules/mc_indi_control
  and docs: no stale 1.0 left. Test comments: "unlimited integral would reach 4 m/s^2" (test:1117) is still true (0.48*0.2 north, 0.48*0.1 east
  over 40 s gives norm 4.3), so the clamp binds.
- MINOR-1: commit body says 2 m/s^2 is "far below the tilt limit". That holds for the default 45 deg only; MC_INDI_TILT_MAX allows 1..89 deg
  (yaml:365-366). Behaviour is safe for small limits (see 2), the wording is just loose. No change needed.

## 2. Interaction with other bounds (read, cited)
- Tilt: the integral is added to the acceleration demand before the accel loop (cpp:202-203), whose own tilt limit (setLimits, cpp:73-74)
  still applies to the sum. Freeze: tilt_limited (cpp:239) and thrust_limited (cpp:240-241), allocator_saturated, still_limited all gate the
  only growth site (cpp:243-248). A user tilt limit below 11.5 deg just freezes growth earlier, as it did before below 5.7 deg. The freeze
  holds, it does not bleed the integral; this is unchanged by the diff, but a held value can now be up to 2 instead of 1 while the tilt
  limit is smaller than that tilt. The accel-loop tilt limit still bounds the commanded attitude, so no unsafe state.
- Entry/re-entry: reset() zeroes the integral (cpp:128). IndiControlCycle::enter restores a retained value (cycle.cpp:116, 177-179) only
  within kReentryKeepWindow_us = 10 s (cycle.hpp:121); the restore goes through setVelocityIntegral, so it is clamped to 2. The restored
  demand is then eased in by limitDemand with the entry jerk limit (cpp:198-206, `_entry_limit_active` set by reset at cpp:131), so a retained 2 m/s^2
  is not a step. Growth is also held while that limiter is active (still_limited).
- Landed / take-off ramp: `landed` zeroes (cpp:197-199) and blocks growth (cpp:246), so nothing winds on the ground. After lift-off the rate
  is 0.096 m/s^2 per s per 1 m/s xy error at default gain, so reaching 2 takes ~20 s of 1 m/s error; the larger clamp changes the ceiling, not
  the rate. `maybe_landed` is not gated, same as before.
- Non-finite: setVelocityIntegral ignores a non-finite input (cpp:90-92); the growth site also needs a finite error (cpp:246);
  the clamp scale norm/limit cannot divide by zero (only taken when norm > limit). Unchanged.
- No state found that the 1.0 clamp prevented that 2.0 newly allows, other than a larger held tilt offset (2 m/s^2 ~ 11.5 deg) inside
  the already bounded accel loop. The remaining risk is dynamic (larger saturation level in a G2 velocity/position re-fly), which the README
  correctly lists as unverified; small-signal loop is unchanged.

## 3. Tests
- Read all three changed or new tests. VelocityIntegralIsLimitedInMagnitude (pins norm 2.0 and error direction, plus setpoint = P + integral),
  SetVelocityIntegralIsLimitedAndIgnoresNonFiniteValues (30,-40 -> norm 2.0, ratio -0.75, NaN ignored), new
  VelocityIntegralBetweenOneAndTwoIsKept (sets 0.9,-1.2 = norm 1.5, expects it kept exactly, then saturates at 2.0). Literals, not the constant: good.
- Break-check is credible: with clamp 1 all three expectations fail by construction (2.0 vs 1.0, 0.9 vs 0.6, 1.5 vs 1.0). The README's
  3 FAILED / 57 passed is consistent. I did not repeat the break-check build.
- Ran (Docker px4-indi-sim, existing build dir, ninja unit-IndiPositionLoop, ctest and gtest filter *VelocityIntegral*): 12/12 integral tests
  pass, unit-IndiPositionLoop passes. Did not run the other unit targets or SITL.
- MINOR-2 (optional): no test that a retained integral between 1 and 2 survives a stock exit and re-entry at cycle level (IndiControlCycleTest
  ~760-830 use thresholds 0.2). The path is the same setVelocityIntegral call that the new test covers, so low value.

## 4. F-10 style of the changed lines
- hpp:136 and yaml:294: unchanged wording apart from the number, no ids or paths, unit suffix in the name kept, tab-indented, line
  lengths ok. New test: name explicit, comments short ("within the limit of 2 m/s^2", "grows from there ... up to the limit and not beyond"),
  no project ids/paths. Commit subject is conventional with module scope, trailer present. astyle result is taken from the README (not rerun).

## Not verified
- Flown effect (draw 100 floor), G2 PM with the bigger clamp, the SITL binary hash in the README, make format on the whole tree.

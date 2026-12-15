# C7B: item 25, delays and increment limit in seconds

Commit 79eeb5f535 on pr/indi-control (worktree /tmp/indi_pr_control), parent 71e4d09b4a. Type `fix` (behaviour change at loop rates other than 800 Hz), trailer `Assisted-by: Claude Code`. Not pushed.

## Files
docs/en/flight_modes_mc/indi.md, IndiAllocator.{cpp,hpp}, IndiAllocatorTest.cpp, IndiControlCycle.{cpp,hpp}, IndiControlCycleTest.cpp, McIndiControl.{cpp,hpp}, mc_indi_control_params.yaml (all under src/modules/mc_indi_control/).

## Conversion location
- IndiControlCycle.hpp: inline `delaySamples(delay_s, period_s, max_samples)` = clamp(lround(delay/period), 0, max), 0 for non finite or period <= 0; `limitPerSample(rate_per_s, period_s)` = rate*period.
- McIndiControl.cpp: `rateConfig(dt_s)` (DELAY via `modelDelaySamples`, ERPM_DLY, INC_MAX), `positionConfig()` (POS_DLY with fixed kPositionPeriod_s 0.01 s, max IndiAccelControl::kMaxDelaySamples), allocator `setActuatorModel(..., modelDelaySamples(dt))`.
- Latched at entry: `enterMode(now, dt_s)` calls setRateConfig(rateConfig(dt_s)) and setActuatorModel with the gyro period of that run (last SamplePeriod value; the entry run is one sample after the rate restore). updateConfiguration() (init, deferred param update while not running) uses the last gyro period `_gyro_dt_s`, superseded at entry. Held for the activation because config only changes at entry (existing ConfigLatch).
- Allocator: kMaxDelaySamples 16 -> 4 (= rate library max, static_assert in IndiControlCycle.cpp), clamp was max-1 = 15, line buffer now max+1 slots, clamp to max.

## Defaults and ranges (yaml, type float now)
- MC_INDI_DELAY: 0 s, 0..0.005, decimal 4, increment 0.0005.
- MC_INDI_ERPM_DLY: 0.0015 s, 0..0.005, decimal 4, increment 0.0005.
- MC_INDI_POS_DLY: 0.01 s, 0..0.04, decimal 3, increment 0.005.
- MC_INDI_INC_MAX: 800 1/s, 8..8000, decimal 0, increment 10. Range: min 8 = old 0.01 per cycle at 800 Hz; max 8000 = 1 per cycle at the fastest valid rate (8 kHz, kMinDt), i.e. never binding.
- Descriptions say "converted to cycles when the mode is entered, at most 4".

## Sample counts of the defaults (round(s/dt), clamp 4)
| rate | DELAY 0 s | ERPM_DLY 0.0015 s | INC_MAX 800/s per step | POS_DLY (100 Hz) |
| 800 Hz (1.25 ms) | 0 | 1 (1.2) | 1.0 | 1 |
| 400 Hz (2.5 ms) | 0 | 1 (0.6) | 2.0 | 1 |
| 250 Hz (4 ms) | 0 | 0 (0.375) | 3.2 | 1 |
Max 0.005 s: 4 samples at 800 Hz, 2 at 400 Hz, 1 at 250 Hz. Old defaults were DELAY 0, ERPM 1, POS 1, INC 1.0.

## ROMFS, docs, params files
No file under ROMFS, Tools or the PR tree other than the yaml and docs/en/flight_modes_mc/indi.md sets or names the four parameters (grep of the whole worktree; 4040_gz_quad5in and the other airframes do not set them). indi.md: 4 table rows converted (units, defaults). Nothing to convert in airframes. No param translation (unreleased parameters, name unchanged, type int to float).

## Tests added (all in existing gtest binaries)
IndiControlCycle (59 -> 66): DelayConversionTest x7 (rounding at 800/400 Hz, clamp at max incl. huge and negative, non finite/zero period, defaults give old counts 0/1 at 800 and 400 Hz, 0 at 250 Hz for ERPM, POS 1 at 100 Hz, ranges fit the library maxima and allocator max equals the rate library max, INC_MAX*dt = 1.0 at 800 Hz and 2.0 at 400 Hz and 0.01 at the min rate, cycle accepts the limit and rejects 0).
IndiAllocator (39 -> 40): ModelDelayIsTheRequestedSamplesUpToTheMaximum (observes the model state step after n updates for 0..4, 5, 100, -3). The gain test fixture delay 6 became kMaxDelaySamples (4).
Other binaries unchanged: MeasuredRotor 15, IndiAccelControl 71, IndiRateLoop 28, SetpointHold 14, EstimatorResets 5, ArmingCheckEvents 4, ModeActivation 19, IndiPositionLoop 65, indi_rate_control_test 83. All pass.

## Break-checks (each alone, rebuilt, restored)
- drop the clamp in delaySamples -> SamplesAreLimitedToTheMaximum fails.
- truncate instead of round -> DefaultsGiveTheCyclesOfTheirOldDefaults, SamplesAreTheDelayOverThePeriodRounded fail.
- limitPerSample without dt -> IncrementLimitIsTheRateOverTheLoopRate fails.
- seconds used as cycles (no division by dt) -> 4 DelayConversionTest cases fail (Defaults, RangeFits, Limited, Rounded).
- allocator clamp 2 -> ModelDelayIsTheRequestedSamples... and the existing GainIsHeldWhileTheMeasuredStateIsNotUsable fail.
- allocator clamp 15 (old) -> ModelDelayIsTheRequestedSamples... fails.
- First draft of the allocator test (gain closed loop, delay 100) did not fail with clamp 2: replaced by the direct model state test.

## Build, format
- Unit targets built in /tmp/indi_pr_control_build_s482 (PYTHONPATH=/tmp/indi_pr_pydeps_s482), run directly. SITL: `ninja -C build/px4_sitl_indi px4` links.
- fix_code_style.sh reformatted McIndiControl.cpp (continuation line), check_code_style.sh clean. Diff grepped for project ids, paths, owner/gate/freeze: empty. No hook blocked anything.

## Compile-only / unverified
- Entry wiring in McIndiControl.cpp (enterMode conversion, _gyro_dt_s, kPositionPeriod_s, Param float types, yaml metadata generation for the SITL build) compiles and links but is not run: no SITL flight, no check of the actual dt at entry, no param show comparison on 4040 old vs new.
- Rounding at an exact .5 (e.g. 0.0015 s at 1 kHz = 2 samples) depends on the entry dt, which is a single gyro sample period, not averaged; at 800 Hz the margin is large (1.2).
- Position loop delay conversion uses the fixed 0.01 s, not the adaptive _position_period_s.

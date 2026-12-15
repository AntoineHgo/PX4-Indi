# P12 C5 implementation (S485)

Commit: 90afa574f0 on pr/indi-control (parent f90b26eabe), `fix(mc_indi_control): low-pass the measured acceleration at its own rate`.

## Found
- Lib already had the native path (IndiAccelControl::sampleSpecificForce, _native_fed -> update() uses _force_native_last); it was just never fed. IndiPositionLoop::sampleSpecificForce only fed the seed EMA.
- McIndiControl already calls _cycle.sampleSpecificForce for each new vehicle_acceleration generation (_acceleration_sub.update, timestamp_sample based dt). So the feed is already once per published sample; only the loop forwarding was missing.
- Wiring chosen: per-cycle generation check (uORB update() true once per published sample, no queue; uORB topic is not queued). The module runs on every vehicle_angular_velocity callback, at least as fast as the accel publication, so a sample is skipped only if the publisher outruns the cycle (the native filter's dt-based rate estimate tolerates this: 20 % deviation must persist 16 samples). No McIndiControl wiring change for the feed.
- Native filter is configured from the sample dt (rate learned), cutoff from setFilter (measurement_cutoff_hz). setFilter keeps the native state and re-seeds all filters from their outputs (no step).

## Changes
- IndiPositionLoop.cpp sampleSpecificForce ~l.125: also feeds _accel_control.sampleSpecificForce (seed EMA unchanged, same feed).
- IndiPositionLoop.cpp/.hpp: new setSampleRate(hz) (ignored within 10 % of the designed rate, non finite/<=0 ignored, else setFilter at new rate with stored cutoff; returns true if redesigned); members _measurement_cutoff_hz, _designed_sample_rate_hz set in setConfig.
- IndiControlCycle.hpp: setPositionSampleRate forwarding.
- McIndiControl.cpp ~l.656: after the learned period update, if _cycle_running -> _cycle.setPositionSampleRate(1/_position_period_s). Entry still applies positionConfig() (resets the designed rate).
- Deviation/detail: the redesign re-applies only the filter design (setFilter), not the whole position config; nothing else in the law changes.
- IndiPositionLoopTest.cpp: 3 new tests (end of file).

## Tests (/tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482)
Before: IndiPositionLoop 62. After 65. IndiControlCycle 48, IndiAccelControl 71, IndiAllocator 39, IndiRateLoop 28, indi_rate_control_test 80, MeasuredRotor 15 unchanged. All pass (346). Existing tests needed no adaptation.
New: ToneAbovePositionNyquistIsRemovedFromTheMeasurementAtTheSampleRate (140 Hz tone at 1 kHz, 50 Hz position rate, 10 Hz cutoff: unfed path peak > 50 % of amplitude, fed < 5 %), ASampleRateChangeOfMoreThanTenPercentRedesignsTheFilters (changed 50->100 equals designed 100, 54 ignored, NaN/0 ignored, new reference), RedesigningTheFiltersDoesNotStepTheMeasurement (fed and unfed, steady input, 80 Hz redesign: measured, thrust, setpoint within 1e-3).

## Break-checks (each alone, rebuilt, run, restored)
1. forward to _accel_control removed from sampleSpecificForce -> Tone test fails.
2. setSampleRate without setFilter -> Redesigns test fails.
3. accel_control.reset(...) after setFilter in setSampleRate -> NoStep test fails.
4. threshold 0.01 instead of 0.1 -> Redesigns test fails (54 Hz redesigns).
(An attempted 4th variant with threshold edit did not compile, discarded.) Restored: 65/65.
Not break-checked: the McIndiControl.cpp call site (no harness).

## Build, format
- fix_code_style / check_code_style clean on mc_indi_control. Diff grepped for project ids/paths: none.
- SITL: run_wt_control.sh -n c5build ... ninja -C build/px4_sitl_indi, px4 relinked, no errors.
- Not simulated: no SITL flight; G2.ACCEL / G4 overturn check not done.

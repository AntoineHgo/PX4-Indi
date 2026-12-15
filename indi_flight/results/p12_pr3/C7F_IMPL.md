# C7F
Commit: 40086e7b9d on pr/indi-control (parent f9875a4e85).
Change: MeanPeriod (first-order, gain 0.05, first sample seeds) in IndiControlCycle.hpp; McIndiControl updates it every gyro run at the full callback rate (not the 10 ms limited runs while inactive, which would bias it; the mean persists across activations); enterMode and the config latch convert delays/increment limit with its value. Per-run dt for the control law unchanged.
Test: MeanPeriodTest.OneOutlierBeforeEntryDoesNotChangeTheDelaySamples (5 ms and 0.3 ms outliers keep 1 sample for 1.5 ms delay).
Break-check: update replaced by raw period -> that test FAILED (76 passed); restored -> 77 passed.
gtest: IndiControlCycle 76 -> 77; Allocator 40, PositionLoop 65, RateLoop 28, AccelControl 71, ModeActivation 19, SetpointHold 14, MeasuredRotor 15, EstimatorResets 5, ArmingCheckEvents 4 all pass.
Build: /tmp/indi_pr_control_build_s482 unit targets; SITL px4 links; fix/check_code_style clean; diff grep for ids/paths/owner/gate/freeze empty.

# C7G
Commit: 24ca6854a8 on pr/indi-control (parent 40086e7b9d).
Change: MeanPeriod no longer replaces its seed with the first sample; McIndiControl constructor seeds it with 1/IMU_GYRO_RATEMAX (DEFINE_PARAMETERS ParamInt), keeps the 1.25 ms nominal if the param is <= 0.
Test: MeanPeriodTest.OneOutlierFirstSampleDoesNotChangeTheDelaySamples (5 ms, 0.3 ms outliers keep 1 sample for 1.5 ms at 800 Hz seed).
Break-check: first-sample replacement restored -> that test FAILED (76 passed); restored -> 77 passed.
Build: unit-IndiControlCycle in /tmp/indi_pr_control_build_s482; SITL px4 links; fix/check_code_style clean; diff grep empty.

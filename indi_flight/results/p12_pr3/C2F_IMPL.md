# P12 C2F implementation (S483)

Commit: bac581dccc on pr/indi-control (parent 559856b9ab), `fix(mc_indi_control): form the increments against the clamped motor base`.

Change (IndiControlCycle.cpp, updateRate): the measured torque and motor state given to the rate loop, and the
base the increments are formed against, use clamp(u, 0, gain) per motor, the base the allocator adds them to.
Reported allocation torque_meas / thrust_z_meas and u_state_feedback keep the unclamped measured state (no status field changes meaning).

Test: IndiControlCycleBaseTest.MeasuredStateAboveTheMotorGainDoesNotMissTheTargetTorque (learned gain ~0.81, motor 1 measured at gain + 0.15, roll/pitch/yaw request, delivered torque equals target).
Note: the thrust may fall short in this case (the position loop thrust follows the unclamped measured thrust), so only the torque is asserted.

Break-check: with IndiControlCycle.cpp reverted the new test fails (torque mismatch every cycle); restored, it passes.

Test counts (all passed, 0 failed): IndiAllocator 39, IndiControlCycle 42, IndiRateLoop 28, IndiAccelControl 71, IndiPositionLoop 62, indi_rate_control_test 80.

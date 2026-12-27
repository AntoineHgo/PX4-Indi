# IndiRateControl unit tests on pr/indi-control (only IndiRateControlTest.cpp changed, not committed)

## Result
- unit-IndiRateControl: builds, 82/82 tests pass, none removed. astyle clean.
- All INDI targets, IndiRateControl included: 12/12 test binaries pass (/tmp/run_p16_rate_all.sh).

## Removed getters and their observable replacement
- Torque base: command - getTorqueIncrement() (helper torqueBase).
- Measured torque: base if in use without blend, else base - blend (helper measuredTorque).
- Model torque / model-measurement gap: a twin controller without measurement / without blend.
- Angular accel, nu, lead gain: from the increment with known K, G1.
- Setpoint derivative: rate on the setpoint, increment * G1 / c (helper spDotAfter).

## Changed expectations
- LandedKeepsActuatorModelRunning: airborne roll 0.05+ramp -> 0.1+ramp (the increment limit no longer exists).
  Model tracking on ground is now checked after the 8-cycle ramp (base = 0.1).
- InvalidInputs: "states untouched" = same next command as a controller that never saw the bad sample;
  "reset after hold" = same as a fresh controller.
- NonFiniteMeasurement: "filtered value finite" -> |blend| > 0.1 (a NaN filter would zero the blend).
- DisabledBlend: exact t_f == t_f_meas -> base == model - gap within 1e-6.
- SteadyStateReset: a_f tolerance applied to the increment as tolerance / G1.
- BlendIsBounded, AllocatedTorqueIsBounded: an acceleration offset keeps commands unsaturated.

## Assertions dropped inside kept tests (not observable or redundant)
- max_step_sum (measured + blend): identical to the base step in flight.
- r_dot == 0 on each landed cycle (now command == 0; restart at 0 on takeoff still checked).
- r_dot == 0 right after a NaN sample (the next valid cycle is still checked).
- r_dot zero / non-zero at lead scale 0 in LeadZeroIsPreviousLaw (no effect on outputs; so that test
  no longer proves its reset call changed an internal state).
- lead gain == 0 when landed, and lead gain reads already implied by the asserted command.

## Break-checks (library broken, then restored; diff shows only the test file)
- blend not added to t_f: SteadyGapConvergesToModel, SwitchFromModelToMeasurementIsBumpless,
  TelemetryRecovery..., WeakMotorStandingError... fail.
- landed no longer restarts r_dot: LandedHoldsZeroAndTakeoffStartsAtZero fails.

## Suspected library defects
- None found.

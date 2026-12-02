# Commit 2 key 2 review (85f874b526, rate module consumes allocator torque)

Method: read the removed code (85f874b526^) against the new code and the allocator publisher. No build, no flight.

## Findings

### MAJOR 1: measured torque is one rate cycle older than before (violates A2 "no extra delay")
- McIndiRateControl.cpp:519-520 reads the topic at the end of Run(). ControlAllocator and the rate module share wq:rate_ctrl
  (ControlAllocator.cpp:59, McIndiRateControl.cpp:52), FIFO. Order: Run k publishes torque setpoint (:503-515), then reads (:520);
  the allocator only runs after Run k returns and publishes the ESC data of that run. Run k+1 (:292) therefore uses the message
  from the allocator run after Run k-1.
- Old code (85f874b526^ McIndiRateControl.cpp:166-221) polled esc_status itself at the end of Run k and used ESC data up to that
  instant. New data is up to one cycle older when ESC updates come at least at the loop rate: 2.5 ms at 400 Hz, 1.25 ms at 800 Hz
  (less on average for slower telemetry). MC_INDI_ERPM_DLY=1 was tuned for the old age.
- Fix: call updateMeasuredTorque() just before runIndiRateControl() (inside Run, after the angular velocity update). The allocator
  run triggered by setpoint k has finished by then, so the age equals the old one. Verify in SITL with a log of
  now - timestamp_sample.

### MINOR 2: age bound is ERPM_TO only (old: min(ERPM_TO, 20 ms))
- McIndiRateControl.cpp:292 + IndiMeasuredTorqueGate.hpp:isUsable. Allocator stops publishing on telemetry loss and `valid` cannot
  expire, so with MC_INDI_ERPM_TO up to its max 0.5 (yaml) a stale message is used up to 0.5 s (old: 20 ms, SAMPLE_MAX_AGE_US
  inside compute at every cycle). Default 0.02: no change. Same for W_MAX set to 0 in flight: the last message is used for
  <= ERPM_TO (old: dropped at once, `_torque_measured` zeroed).
- Fix: bound the effective timeout by the allocator constant (min(timeout, MeasuredRotorControl::SAMPLE_MAX_AGE_US)) or lower
  the yaml max of MC_INDI_ERPM_TO to 0.02. Notes already state the behaviour; agreed it is not a default regression.

### MINOR 3: docs/en still document removed parameters
- docs/en/config_mc/indi_control.md:30,55,94,119,151,185,194,216,225 reference MC_INDI_W_MAX and MC_INDI_ERPM_FRZ. Fix in this
  or a named later commit (rename to CA_ROTOR_W_MAX / CA_RPM_FRZ_T).

### MINOR 4: lost test coverage
- Removed IndiMeasuredTorqueQuadXTest (hover gives zero, one motor faster gives roll/pitch/yaw signs, diagonal pair yaw sign,
  unnormalised torque) has no equivalent: MeasuredRotorControlTest.cpp:150 round-trips through the allocator, which would stay
  green if the effectiveness sign or frame were flipped. Add a quad X sign test with a fixed expected sign.
- Also gone: negative frozen window, saturated constant command stays valid (old IndiFrozenRpmTest 425, 440). The
  actuator_function range guard (ControlAllocator.cpp:869) and error-count handling are covered only by DroppedFrame (:314);
  the guard was untested before as well.
- No test ties McIndiRateControl wiring (topic -> setMeasuredTorque, :290-293) to the gate; acceptable, trivial code.

### MINOR 5: style
- Library name IndiMeasuredTorqueUse (CMakeLists.txt:60) is vague: it holds the gate and the arming check only. No
  indi_flight/indi_project paths or project ids in added src/ROMFS/msg lines.

## Checked and fine
1. Torque: same expression (E*(u-trim)).emult(scale), elements 0..2, same u=(omega/W_MAX)^2 clamp, same actuator_function and
   online-bit mapping (MeasuredRotorControl.cpp compute; ControlAllocator.cpp:866-878). 4040 sets CA_ROTOR_W_MAX 2700 (same value),
   CA_RPM_FRZ_T default 0.5 = old ERPM_FRZ default. Only intended difference: handled-failed motor ignored.
2. Validity at default ERPM_TO 0.02: telemetry stop or freeze, offline motor (setMotorOffline, valid false on next ESC update),
   invalid geometry (num_rotors 0, valid false, timestamp_sample 0 fails the gate), non-finite torque: all fall back as early as before.
3. Arming: W_MAX 0/negative/NaN refused (IndiErpmArmingCheck.cpp:52-56); missing topic via _torque_measured_received=false,
   num_rotors 0, stale, invalid, any of the first 8 rotors missing in motor_valid_mask (rotor count from the new num_rotors field)
   refused; armed never refuses; valid case allowed; old refusals all kept. param_get of CA_ROTOR_W_MAX reads the live value.
4. Tests: arming and gate tests assert each refusal separately and would fail on removal of the matching guard (notes list break-checks).
5. Parameters: git grep MC_INDI_W_MAX / MC_INDI_ERPM_FRZ in src/ ROMFS/ msg/ finds nothing except renamed uses; CMake no longer links
   ControlAllocation/VehicleActuatorEffectiveness; no Kconfig change needed.

## Reply to COMMIT2_NOTES.md
I disagree with the Unverified item on timing: the notes say the read happens at the same point as the old poll and leave only
the allocator's publication delay open. The shared rate_ctrl queue order makes it a full cycle (MAJOR 1), not a small delay,
and a read at the start of the cycle removes it. I agree with the Age bound section (MINOR 2) and the normalisation section;
the notes do not mention the stale docs/en parameter names (MINOR 3).

# PR_CONTROL D28 notes: docs page for mc_indi_control

Commit 344a15f1a9 on pr/indi-control (on top of 1b02a292d6), not pushed.
Files: docs/en/flight_modes_mc/indi.md (new, 235 lines), docs/en/SUMMARY.md (entry after Offboard Mode (MC)).
Badges copied from docs/en/neural_networks/raptor.md (Multicopter, Experimental, warning block). Prettier not run (npx not installed).

## TODO resolution
1. Loop rate: IndiRateLoop clamps dt to kMinDt 0.000125 s .. kMaxDt 0.02 s (lib/indi_rate_control/indi_rate_control.hpp:284-285); gyro older than 100 ms gives code 5 (McIndiControl.hpp kAngularVelocityMaxAge_us, McIndiControl.cpp:200). Written as 50 Hz to 8 kHz.
2. make command: boards/px4/sitl/indi.px4board has CONFIG_MODULES_MC_INDI_CONTROL=y (D27 notes). `make px4_sitl_indi gz_x500` kept from D27 notes; NOT RUN, and that gz_x500 provides rpm feedback is UNVERIFIED (page says "the simulated vehicle has to provide rotor-speed feedback").
3. rc.mc_apps:62 `mc_indi_control start` under MC_INDI_EN 1; param in mc_indi_control_params.yaml.
4. Ground station / RC switch: not verifiable in code; claim reduced to "ground stations that support external modes"; RC binding claim dropped.
5. Failsafe on unavailable mode: not verifiable in code; claim dropped, page says stock modes are the fallback (user switches). Rotor loss: kRotorSpeedLoss_us 100000 (McIndiControl.hpp).
6. Identification procedure: no tooling or procedure in code; page keeps the general fit-from-logs approach and says there is no identification tool. UNVERIFIED as a method. Also "simulation tests with identified values used 20 rad/s" comes from MODE_DESIGN.md section E, not code.
7. Logging: logged_topics.cpp:347 add_topic("indi_control_status", 50) in add_debug_topics; SDLOG_PROFILE bit 5 Debug (logger module.yaml). Page says up to 20 Hz logged. Module publish interval kStatusInterval_us 10000 (McIndiControl.hpp:117), page says up to 100 Hz.
8. esc_status (logged_topics.cpp:71), trajectory_setpoint (:138), actuator_motors (:261), vehicle_angular_velocity (:142), vehicle_acceleration (:140) are in add_default_topics (lines 46-316). Confirmed.
9. Missing rpm blocks entering not arming: reply.mode_req_prevent_arming=false, can_arm_and_run = (_not_ready==None) (McIndiControl.cpp:250,261).

## Other checks
- All parameter defaults/units compared with mc_indi_control_params.yaml: match (33 params listed).
- Reason codes match enum NotReady (McIndiControl.hpp:102-109). 10 s repeat: kNotReadyReportInterval_us.
- Table links in parameter tables replaced by backticked names (docs rule), links kept in prose.
- Unverified: "about 600 g" and "5-inch" for the sim defaults come from the owner requirement, not code. Page says "take-off mass of about 600 g".

## Orchestrator amendment (S286)
Commit amended to f741b3f9b1 (was 344a15f1a9): dropped "simulation tests with identified values used 20 rad/s" (no new-design evidence yet). Carried to P6 docs refresh: the margin sentences (ACT_TC over-estimate x2, G2_Y side) are v1 evidence; the gz_x500 build example runs 5-inch G1 defaults on an x500 (check in the retest pre-test, change the example or the text).

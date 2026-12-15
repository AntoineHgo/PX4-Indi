# P12 C6 commit 3 implementation: arming check events, prevent-arming, inactive rate, timers (items 13, 15, 19, S3)

Commit: 1131d8eae5 on pr/indi-control (parent 287b5c81cf), `fix(mc_indi_control): report readiness through arming check events, limit inactive rate`. Not pushed.

## Found
- 13: the commander copies `reply.events[0..num_events)` into its report, writes the navigation modes of the registration into the first 4 bytes of `arguments` (externalChecks.cpp), and trims trailing zero bytes. The argument layout of a reply event is therefore: u32 modes, u8 health component index, then the event arguments (the layout of `reporter.armingCheckFailureExt` in Tools/px4events/srcparser.py, the call the ROS 2 library uses; the parser prepends `modes` and `health_component_index` and shifts the message placeholders, so the message writes `{1}` for the first own argument and the metadata shows `{3}`).
- 13: the parser only finds that call under a `/* EVENT` comment with the template arguments spelled out (`events::px4::enums::...`, an alias gave "enum 'Reason' definition not found"). mc_nn_control keeps a standalone events::send for its reason; this module no longer does.
- 13: enums come from src/lib/events/enums.json (generated into `events::px4::enums`), so the reason enum is added there (`mc_indi_not_ready_reason_t`, values 1..8 as in the documentation).
- 15: with `set_interval_us` on the gyro callback the sample period of the first run after a restore is that of the limited rate. The first entry takes dt from `SamplePeriod`, so entry is attempted on the run after the one that restored the rate (extra latency one gyro sample).
- 19: UserModeIntention allows selecting the mode on the ground; with prevent-arming true arming in INDI is refused, so the docs sentence "cannot be selected while landed" was wrong on the ground and is replaced.
- S3: REQUEST_TIMEOUT is 50 ms, UPDATE_INTERVAL 300 ms (externalChecks.hpp). The fallback was kAngularVelocityMaxAge_us / 2 = 50 ms, equal to the timeout.
- C6B events::send for a refused rate/position config in updateConfiguration is a parameter event, kept.

## Changes
- src/lib/events/enums.json: `mc_indi_not_ready_reason_t`.
- ArmingCheckEvents.hpp (new): `ArmingCheckEvents::armingCheckFailureExt` queues an event in `arming_check_reply_s` (5 slots, returns false when full); `setModeRequirements()` (the requirement flags, prevent-arming true).
- ModeActivation.hpp: `GyroCallbackRate` (10 ms interval while inactive, restore, entry allowed one run after the restore, fallback delay 30 ms, reply timeout constant 50 ms mirrored from the commander), `modeRequestId(entropy)` (hash of the start time to one byte).
- McIndiControl.cpp/.hpp: reportNotReady, its 10 s throttle and its members removed; the reply carries the event only while not ready; `setModeRequirements`; `set_interval_us` applied from `GyroCallbackRate`; the entry waits for `entry_allowed`; `ScheduleDelayed(GyroCallbackRate::kFallbackDelay_us)`; `_mode_request_id` set in init() from `hrt_absolute_time()`.
- docs/en/flight_modes_mc/indi.md: events in the reply, entry/arming text, inactive rate.

## Tests (/tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482, binaries run directly)
Before (C6B head): ModeActivation 14, no ArmingCheckEvents test; IndiControlCycle 59, IndiAllocator 39, IndiPositionLoop 65, IndiRateLoop 28, MeasuredRotor 15, EstimatorResets 5, SetpointHold 14, IndiAccelControl 71, indi_rate_control_test 83.
After: ModeActivation 19 (+5), ArmingCheckEvents 4 (new); the others unchanged. All pass.
New tests: GyroCallbackRateTest x4 (limited while inactive and set once; full rate restored, entry allowed one run later; limited again after leaving; inactive interval and fallback delay below the reply timeout with 10 ms margin), ModeRequestIdTest (spread over 64 start times, differs for neighbouring times), ArmingCheckEventsTest x4 (event layout and reason, capacity, enum values 1..8, requirements incl. prevent-arming).

## Break-checks (each alone, rebuilt, run, restored; final run all passing)
- interval always the inactive one (never restored) -> 2 GyroCallbackRate tests fail.
- entry allowed on the restore run -> same 2 tests fail.
- fallback delay 50 ms -> TheCommanderGetsAnAnswerBeforeItGivesUpWaiting fails.
- inactive interval 0 -> 3 GyroCallbackRate tests fail.
- modeRequestId returns 232 -> ModeRequestIdTest fails.
- prevent-arming false -> ArmingCheckEventsTest requirements test fails.
- num_events not incremented -> 2 ArmingCheckEvents tests fail.
- capacity check removed -> StopsWhenTheReplyIsFull fails (then stack smashing).
- reason not written into the arguments -> QueuesTheEvent... fails.

## Build, format
- Tools/astyle fix_code_style.sh + check_code_style.sh clean on all changed C/C++. Diff grepped for project ids and paths: none.
- SITL: ninja -C build/px4_sitl_indi px4 (PYTHONPATH for kconfiglib) links; the generated events json holds mc_indi_control_not_ready with arguments modes, health_component_index, reason enum.
- The full px4_sitl_test ninja fails in idl generation (environment); only the unit targets are built.

## Compile-only
- Shell wiring in McIndiControl.cpp: `set_interval_us` call, the early return for `entry_allowed`, the fallback ScheduleDelayed, `_mode_request_id` from init(), the events::px4 enum cast and its static_asserts, the reply conditional on `_not_ready`.
- Not verified in SITL or on a GCS: the event shown for the INDI mode only, the real Run rate while inactive (gyro rate and interval gate of SubscriptionCallback), reply latency under load, arming refusal message.

## Open
- Reply events are added every request (every 300 ms) while not ready; the commander's reporter decides what reaches the GCS. Not measured.
- The 50 ms value of REQUEST_TIMEOUT is mirrored in ModeActivation.hpp (commander not touched); a change there is not caught by the test.
- request_id is a hash of the start time, not a hardware random number (none is used elsewhere in PX4 modules).

## Disagreements with the spec
- The reply event goes through a small local `reporter` object with the armingCheckFailureExt name, so the event generator picks it up; the spec only said "events enum, reply buffer".
- Entry is attempted one gyro sample after the rate restore (spec: restore before the first attempt), to keep the period measured for the entry correct.

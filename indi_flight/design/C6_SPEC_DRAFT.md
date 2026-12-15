# C6 spec draft: INDI mode shell (PR #3). Head 90afa574f0, src/modules/mc_indi_control/ (M = McIndiControl.cpp)
Owner rulings final. All items below still unfixed on this head (lines re-read, not from the TSV).

**9** now: M:621 configureMode() on activation edge, before enterMode() (M:690); also on re-entry after kill. Req: setpoint_config(DIRECT_ACTUATORS) is published only when enterMode() returns true (once per entry), and a stock type is sent on kill/leave. Test: harness with unusable estimates, assert no setpoint_config published; then usable, assert exactly one. Risk: kill/re-arm; type stays Direct after release (ModeManagement:590), so leave must send stock type; check kill-then-release cannot leave no allocator output.
**10** now: enterMode M:337 checks entryEstimatesUsable only; entryAllowedAtAttitudeAndRate in evaluateReadiness M:222 (not on the entry path), landed unchecked. Req: enterMode() returns false when tilt/rate bound or landed fails, including kill re-entry. Test: enterMode at 90 deg tilt with a 300 ms old ready reply returns false, no setpoint_config. Risk: mode entry; do not reject on re-entry after kill when in the air within bound.
**11** now: updateConfiguration M:119-123 configures on every parameter_update; publishMotors M:464-478 copies u_cmd without allocation.valid; allocate() gives zero u_cmd when invalid (IndiAllocator.cpp). Req: latch geometry+gains at entry (apply CA_*/gain updates only while inactive); never publish an invalid allocation, hold the last valid one. Test: CA_* edit while active, assert published motors equal last valid, never all zero. Risk: in-flight param edit, kill/re-arm (reset the hold on stopAndReset); check C2 did not already touch publishMotors.
**12** now: Run M:556-566 unregisters on should_exit() with no armed check; custom_command M:731 only handles unknown. Req: `mc_indi_control stop` while armed and active is refused with a message and the module keeps running. Test: command test, armed+active returns error and module still alive; disarmed stop succeeds. Risk: needs interception before ModuleBase stop (the owner accepts the crash window as documented). Mode exit: none.
**13** now: replyToArmingCheck M:274 calls reportNotReady() for every request, any mode (events::send Warning, M:237-259). Req: no events::send from reportNotReady; the reason goes through arming_check_reply events (events enum, num_events/event buffer), only for the INDI mode mask. Test: not-ready on ground yields zero events::send and a reply event carrying the enum. Risk: link-loss/failsafe do not read it; enum values must stay 1..8 as in the doc.
**15** now: registerCallback M:64, Run does copies+rotor+readiness every gyro sample before the inactive return (M:~655). Req: while inactive Run() is rate-limited (set_interval_us on the callback, e.g. 10 ms, restored on entry) and replies still arrive within the request timeout. Test: inactive, count Run work per second <= limit; active restores the gyro rate. Risk: entry latency of one interval; restore before the first enterMode attempt.
**16** now: now = hrt_absolute_time() at M:587, topic copies M:629-668. Req: now is read after the copies (or sample age is clamped at 0), so a newer sample never wraps. Test: acceleration timestamp_sample > now still counts as fresh. Risk: low; check the M:381 area and MeasuredRotor has_fresh_time compare.
**17** now: _last_gyro_sample_us written only at M:687, after the inactive return, so entry dt clamps to kMaxDt (20 ms). Req: it is updated on every gyro sample incl. inactive. Test: first enterMode gets dt of the real gyro period. Risk: mode entry only.
**18** now (not re-read in code, from TSV: invalid flags to NaN, loop holdOutput unbounded). Req: after N ms (pick, e.g. 1 s) of invalid position/velocity while active, command level attitude with hover thrust and report reason 7. Test: NaN state for >bound switches the output off the held q_d. Risk: RC/link loss with position lost; must not fight the commander failsafe switch.
**19** now: M:283 mode_req_prevent_arming=false. Req: true. Test: reply field true. Risk: none on flight paths; arming in INDI refused (intended). indi.md:86 fix.
**20** now: _rate_config_valid set true M:122, never false. Req: either validate rate gains (finite, positive) and keep the previous set, or delete the flag and fix indi.md:72. Test: NaN gain is refused and previous kept (or doc diff). Risk: low.
**S3** now: ScheduleDelayed(kAngularVelocityMaxAge_us/2)=50 ms M:573 (REQUEST_TIMEOUT 50 ms); _mode_request_id{232} hpp:188. Req: fallback delay < REQUEST_TIMEOUT (e.g. 30 ms); request_id random per boot. Test: constants check + two boots differ. Risk: none.
**8** now: settleRateControl IndiRateLoop.cpp:100-122 runs up to 526 update() calls in one cycle at entry. Req (owner: reset, not loop): set filter/delay state directly, or bound calls per cycle and spread over cycles. Test: entry cost O(1) calls and state equals the old settled one. Risk: entry; deferred if setters absent (open question).

## Commit split
1. fix(mc_indi_control): enter mode before taking over setpoint (9,10,17,16,8)
2. fix(mc_indi_control): latch config at entry, never publish invalid allocation, refuse stop armed (11,12,18,20)
3. fix(mc_indi_control): arming check events, prevent-arming, rate while inactive, timers (13,15,19,S3)

## Decisions (DECISIONS.md style)
- D1 setpoint_config at entry success. Alt: ack via setpoint_config_reply (not used by commander here).
- D2 Stock type sent on leave/kill. Alt: rely on nav_state change (fails on kill release).
- D3 Hold last valid allocation. Alt: fallback to hover/zero (zero thrust is the bug).
- D4 Latch geometry+gains at entry. Alt: validate each update (still allows mid-flight change).
- D5 Refuse stop in custom command path. Alt: still exit with an unregister (stays frozen ~1.2 s).
- D6 Readiness reasons as reply events. Alt: keep events::send but gate on mode selected.
- D7 Rate-limit Run inactive via set_interval_us. Alt: early return only (still wakes at gyro rate).
- D8 Rate gains: validate. Alt: delete flag and fix docs (cheaper).
- D9 Pos-loss bound 1 s then level+hover. Alt: rely on the commander failsafe.
- D10 Filter reset by setters, not the 526-call loop. Alt: spread the settle over several cycles.

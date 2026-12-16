# N2 rule B, independent check (key 2)
Verdict: ACCEPT WITH MINORS

Source facts (/tmp/indi_pr_control McIndiControl.cpp): module never publishes vehicle_torque_setpoint (grep: no hit);
it stamps actuator_motors with _angular_velocity.timestamp_sample (L522, L551 stopAndReset) and publishes only when
flag_control_allocation_enabled is false (L516). Allocator copies the torque setpoint stamp, so a module record can share the allocator stamp.

1. Cannot excuse a real module publication: HOLDS for the normal case. Module record with allocator stamp S gives a dd==0 interval but
   torque carries S once (count 1), so it is counted. Independent guard: module output requires allocation flag false, which fails check b
   separately (alloc_enabled_always) regardless of rule B. Severity MINOR: if an upstream duplicate (torque twice) and a module record
   coincide at one stamp, 3 motor records give two dd==0 intervals, both excused (count==2 test is per stamp, not per interval budget).
   Only the alloc-flag guard then catches it. Suggest capping excusals per stamp at (torque count - 1).
2. Float equality: SAFE. Both stamps are integer us * 1e-6 by the same expression (same int -> identical double); dd==0 and tq==mt[i] compare
   the same conversion. No arithmetic between them. NIT: torque_ts not filtered by t_req (harmless, only widens count).
3. Self-test: ran /usr/bin/python3 with PYTHONPATH=/tmp/p12_pydeps -> OK. Cases: updup passes with upstream==1 and a note (new branch hit);
   dup (distinct stamps) fails, upstream 0; motdup_only (torque once) fails, n_motor_dup==1. Pass and fail both covered. MINOR: no case
   for torque_ts=None or for three records at one stamp (item 1).
4. Unchanged: diff touches only the motor-interval block, new kwarg and plumbing; 0.5 x median threshold, alloc check, nav, status,
   refusal and thrust checks untouched. n_motor_dup is now None-or-int as before; n_motor_dup_upstream is 0 (not None) when torque_ts is None, NIT.

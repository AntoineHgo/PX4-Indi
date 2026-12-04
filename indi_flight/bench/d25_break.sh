#!/usr/bin/env bash
# one mutation of IndiPositionLoop.cpp at a time: build, run, list failing tests, restore
cd /tmp/indi_pr_control || exit 1
F=src/modules/mc_indi_control/IndiPositionLoop.cpp
M=(
"position gain hardcoded|setPositionGains(config.position_p_gain)|setPositionGains(Vector3f(1.2f, 1.2f, 1.f))"
"position gain x and y swapped|setPositionGains(config.position_p_gain)|setPositionGains(Vector3f(config.position_p_gain(1), config.position_p_gain(0), config.position_p_gain(2)))"
"position gain z and x swapped|setPositionGains(config.position_p_gain)|setPositionGains(Vector3f(config.position_p_gain(2), config.position_p_gain(1), config.position_p_gain(0)))"
"velocity gain hardcoded|setVelocityGains(config.velocity_p_gain, Vector3f(), Vector3f())|setVelocityGains(Vector3f(2.4f, 2.4f, 4.f), Vector3f(), Vector3f())"
"velocity gain x and y swapped|setVelocityGains(config.velocity_p_gain, Vector3f(), Vector3f())|setVelocityGains(Vector3f(config.velocity_p_gain(1), config.velocity_p_gain(0), config.velocity_p_gain(2)), Vector3f(), Vector3f())"
"velocity integral gain nonzero|setVelocityGains(config.velocity_p_gain, Vector3f(), Vector3f())|setVelocityGains(config.velocity_p_gain, Vector3f(0.5f, 0.5f, 0.5f), Vector3f())"
"velocity derivative gain nonzero|setVelocityGains(config.velocity_p_gain, Vector3f(), Vector3f())|setVelocityGains(config.velocity_p_gain, Vector3f(), Vector3f(0.2f, 0.2f, 0.2f))"
"horizontal velocity limit hardcoded|setVelocityLimits(config.velocity_xy_max_m_s, config.velocity_up_max_m_s,|setVelocityLimits(12.f, config.velocity_up_max_m_s,"
"up velocity limit from the down limit|setVelocityLimits(config.velocity_xy_max_m_s, config.velocity_up_max_m_s,|setVelocityLimits(config.velocity_xy_max_m_s, config.velocity_down_max_m_s,"
"tilt limit hardcoded|config.tilt_max_rad, config.thrust_min, config.thrust_max);|0.7854f, config.thrust_min, config.thrust_max);"
"tilt limit in degrees|config.tilt_max_rad, config.thrust_min, config.thrust_max);|math::degrees(config.tilt_max_rad), config.thrust_min, config.thrust_max);"
"thrust min and max swapped|config.tilt_max_rad, config.thrust_min, config.thrust_max);|config.tilt_max_rad, config.thrust_max, config.thrust_min);"
"thrust min hardcoded|config.tilt_max_rad, config.thrust_min, config.thrust_max);|config.tilt_max_rad, 0.12f, config.thrust_max);"
"thrust max hardcoded|config.tilt_max_rad, config.thrust_min, config.thrust_max);|config.tilt_max_rad, config.thrust_min, 1.f);"
"hover thrust hardcoded in the thrust model|kGravity / math::max(config.hover_thrust, kMinHoverThrust)|kGravity / 0.5f"
"thrust model gain inverted|setThrustModel(accel_per_thrust_m_s2, 1.f)|setThrustModel(accel_per_thrust_m_s2, 1.1f)"
"filter rate hardcoded|setFilter(config.sample_rate_hz, config.measurement_cutoff_hz)|setFilter(100.f, config.measurement_cutoff_hz)"
"filter cutoff hardcoded|setFilter(config.sample_rate_hz, config.measurement_cutoff_hz)|setFilter(config.sample_rate_hz, 10.f)"
"filter rate and cutoff swapped|setFilter(config.sample_rate_hz, config.measurement_cutoff_hz)|setFilter(config.measurement_cutoff_hz, config.sample_rate_hz)"
"measurement delay hardcoded|setMeasurementDelay(config.measurement_delay_samples)|setMeasurementDelay(1)"
"blend time constant hardcoded|setBlendTimeConstant(config.blend_time_constant_s)|setBlendTimeConstant(0.3f)"
"jerk feedforward forced on|setFeedforward(config.jerk_feedforward)|setFeedforward(true)"
"jerk feedforward forced off|setFeedforward(config.jerk_feedforward)|setFeedforward(false)"
"reset skips the acceleration loop reset|_accel_control.reset(state.specific_force_body_m_s2, collective_thrust, state.mean_u);|(void)0;"
"reset passes no measured thrust|collective_thrust, state.mean_u);|collective_thrust, NAN);"
"reset passes the thrust as zero collective|collective_thrust, state.mean_u);|0.f, state.mean_u);"
"reset keeps the blend|_accel_control.resetBlend();|(void)0;"
"reset output thrust zero|_output.thrust = collective_thrust;|_output.thrust = 0.f;"
"reset output attitude level|_output.q_d = (state.q.isAllFinite() \&\& state.q.norm() > 0.5f) ? state.q.normalized() : Quatf();|_output.q_d = Quatf();"
"reset output attitude not checked|(state.q.isAllFinite() \&\& state.q.norm() > 0.5f) ?|true ?"
"reset negative thrust not clamped|PX4_ISFINITE(state.collective_thrust) ? math::max(state.collective_thrust, 0.f) : 0.f|PX4_ISFINITE(state.collective_thrust) ? state.collective_thrust : 0.f"
"cycle time check removed|if (!(input.dt_s >= IndiAccelControl::kMinDt \&\& input.dt_s <= IndiAccelControl::kMaxDt)) {|if (false) {"
"position and velocity swapped in the state|states.position = input.position_m;|states.position = input.velocity_m_s;"
"velocity state from position|states.velocity = input.velocity_m_s;|states.velocity = input.position_m;"
"setpoint velocity and acceleration swapped|input.setpoint.velocity_m_s.copyTo(setpoint.velocity);|input.setpoint.velocity_m_s.copyTo(setpoint.acceleration);"
"setpoint acceleration not passed|input.setpoint.acceleration_m_s2.copyTo(setpoint.acceleration);|(void)0;"
"setpoint yaw not passed|setpoint.yaw = input.setpoint.yaw_rad;|(void)0;"
"setpoint yawspeed not passed|setpoint.yawspeed = input.setpoint.yawspeed_rad_s;|(void)0;"
"stock controller failure not held|if (!_position_control.update(input.dt_s)) {|if (false) {"
"acceleration reference negated|accel_input.a_ref = Vector3f(local_setpoint.acceleration);|accel_input.a_ref = -Vector3f(local_setpoint.acceleration);"
"acceleration reference zero|accel_input.a_ref = Vector3f(local_setpoint.acceleration);|accel_input.a_ref = Vector3f();"
"jerk difference from the feedback acceleration|accel_input.a_ff = input.setpoint.acceleration_m_s2;|accel_input.a_ff = Vector3f(local_setpoint.acceleration);"
"jerk setpoint not passed|accel_input.j_ref = input.setpoint.jerk_m_s3;|accel_input.j_ref = Vector3f(NAN, NAN, NAN);"
"yaw reference not passed|accel_input.yaw_ref = local_setpoint.yaw;|accel_input.yaw_ref = NAN;"
"yawspeed reference not passed|accel_input.yawspeed_ref = local_setpoint.yawspeed;|accel_input.yawspeed_ref = NAN;"
"specific force validity forced|accel_input.f_b_valid = input.specific_force_valid;|accel_input.f_b_valid = true;"
"measured thrust validity forced off|accel_input.mean_u_valid = input.mean_u_valid;|accel_input.mean_u_valid = false;"
"measured thrust validity forced on|accel_input.mean_u_valid = input.mean_u_valid;|accel_input.mean_u_valid = true;"
"measured thrust not passed|accel_input.mean_u = input.mean_u;|accel_input.mean_u = NAN;"
"saturation flag not passed|accel_input.alloc_saturated = input.allocator_saturated;|accel_input.alloc_saturated = false;"
"specific force not passed|accel_input.f_b = input.specific_force_body_m_s2;|accel_input.f_b = Vector3f(0.f, 0.f, -IndiAccelControl::kGravity);"
"acceleration loop failure not held|if (!_accel_control.update(accel_input, accel_output)) {|if (false) {"
"output attitude not updated|_output.q_d = accel_output.q_d;|(void)0;"
"output thrust not updated|_output.thrust = accel_output.thrust;|(void)0;"
"output yawspeed not updated|_output.yawspeed_rad_s = accel_output.yawspeed_ff;|(void)0;"
"output rate feedforward not updated|_output.rate_feedforward_rad_s = accel_output.omega_ff;|(void)0;"
"output acceleration setpoint not updated|_output.acceleration_setpoint_m_s2 = accel_output.a_c;|(void)0;"
"output measured acceleration not updated|_output.acceleration_measured_m_s2 = accel_output.a_f;|(void)0;"
"output blend not updated|_output.blend = accel_output.blend;|(void)0;"
"output blend frozen not updated|_output.blend_frozen = accel_output.blend_frozen;|(void)0;"
"held flag never cleared|_output.held = false;|(void)0;"
"held flag not set|output.held = true;|output.held = false;"
)
for m in "${M[@]}"; do
	IFS='|' read -r name old new <<<"$m"
	[[ "$name" =~ ${D25_ONLY:-.} ]] || continue
	cp $F /tmp/d25_orig.cpp
	python3 - "$F" "$old" "$new" <<'PY'
import sys
p,o,n=sys.argv[1:4]
o=o.replace('\\&','&'); n=n.replace('\\&','&')
s=open(p).read()
if s.count(o)!=1:
    sys.exit(1)
open(p,'w').write(s.replace(o,n))
PY
	if [ $? -ne 0 ]; then echo "RESULT|$name|MUTATION NOT APPLIED"; cp /tmp/d25_orig.cpp $F; continue; fi
	out=$(ninja -C build/px4_sitl_test unit-IndiPositionLoop 2>&1 | grep -c "error")
	if [ "$out" != "0" ]; then echo "RESULT|$name|BUILD ERROR"; else
	res=$(build/px4_sitl_test/unit-IndiPositionLoop 2>&1 | grep "^\[  FAILED  \] IndiPositionLoopTest\.[A-Za-z0-9]*$" | sed 's/.*IndiPositionLoopTest\.//' | tr '\n' ' ')
	echo "RESULT|$name|${res:-NOT KILLED}"; fi
	cp /tmp/d25_orig.cpp $F
done
echo DONE

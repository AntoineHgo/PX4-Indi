#!/usr/bin/env bash
# one mutation of IndiRateLoop.cpp at a time, build, run, list failing tests, restore
cd /tmp/indi_pr_control || exit 1
F=src/modules/mc_indi_control/IndiRateLoop.cpp
M=(
"yaw_weight hardcoded 0.4|config.attitude_p_gain, config.yaw_weight|config.attitude_p_gain, 0.4f"
"rate_limit hardcoded 6|setRateLimit(config.rate_limit_rad_s)|setRateLimit(matrix::Vector3f(6.f, 6.f, 6.f))"
"rate_limit axes swapped|setRateLimit(config.rate_limit_rad_s)|setRateLimit(matrix::Vector3f(config.rate_limit_rad_s(2), config.rate_limit_rad_s(1), config.rate_limit_rad_s(0)))"
"ref_model_frequency hardcoded 50|setRefModelFrequency(config.ref_model_frequency_rad_s)|setRefModelFrequency(50.f)"
"ref_feedforward_gain hardcoded 0|setFeedForwardGain(config.ref_feedforward_gain)|setFeedForwardGain(0.f)"
"ref_feedforward_limit hardcoded 100 deg/s|setFeedForwardLimit(config.ref_feedforward_limit_rad_s)|setFeedForwardLimit(math::radians(100.f))"
"g2_yaw hardcoded 27|setG2Yaw(config.g2_yaw_rad_s)|setG2Yaw(27.f)"
"blend time constant hardcoded 1|setActuatorBlendTimeConstant(config.actuator_blend_time_constant_s)|setActuatorBlendTimeConstant(1.f)"
"delay_samples hardcoded 0|setDelaySamples(config.delay_samples)|setDelaySamples(0)"
"measurement_delay hardcoded 1|setMeasurementDelaySamples(config.measurement_delay_samples)|setMeasurementDelaySamples(1)"
"max_increment hardcoded 1|setMaxIncrement(config.max_increment)|setMaxIncrement(1.f)"
"yaw_cutoff hardcoded 0|setYawCutoff(config.yaw_cutoff_hz)|setYawCutoff(0.f)"
"gyro and derivative cutoff swapped|setFilterCutoffs(config.gyro_cutoff_hz, config.gyro_derivative_cutoff_hz)|setFilterCutoffs(config.gyro_derivative_cutoff_hz, config.gyro_cutoff_hz)"
"gyro cutoff hardcoded 40|setFilterCutoffs(config.gyro_cutoff_hz, config.gyro_derivative_cutoff_hz)|setFilterCutoffs(40.f, config.gyro_derivative_cutoff_hz)"
"derivative cutoff hardcoded 20|setFilterCutoffs(config.gyro_cutoff_hz, config.gyro_derivative_cutoff_hz)|setFilterCutoffs(config.gyro_cutoff_hz, 20.f)"
"yawspeed setpoint hardcoded 0|setAttitudeSetpoint(input.q_d, input.yawspeed_setpoint_rad_s, dt_s)|setAttitudeSetpoint(input.q_d, 0.f, dt_s)"
"yawspeed setpoint negated|setAttitudeSetpoint(input.q_d, input.yawspeed_setpoint_rad_s, dt_s)|setAttitudeSetpoint(input.q_d, -input.yawspeed_setpoint_rad_s, dt_s)"
"landed and maybe_landed swapped|input.torque_allocated_prev, dt_s, input.landed, input.maybe_landed)|input.torque_allocated_prev, dt_s, input.maybe_landed, input.landed)"
"maybe_landed dropped|input.torque_allocated_prev, dt_s, input.landed, input.maybe_landed)|input.torque_allocated_prev, dt_s, input.landed, false)"
"maybe_landed passed as landed too|input.torque_allocated_prev, dt_s, input.landed, input.maybe_landed)|input.torque_allocated_prev, dt_s, input.landed || input.maybe_landed, input.maybe_landed)"
"landed dropped|input.torque_allocated_prev, dt_s, input.landed, input.maybe_landed)|input.torque_allocated_prev, dt_s, false, input.maybe_landed)"
)
for m in "${M[@]}"; do
	IFS='|' read -r name old new <<<"$m"
	[[ "$name" =~ ${K22_ONLY:-.} ]] || continue
	cp $F /tmp/k22_orig.cpp
	python3 - "$F" "$old" "$new" <<'PY'
import sys
p,o,n=sys.argv[1:4]
s=open(p).read()
assert s.count(o)==1,(o,s.count(o))
open(p,'w').write(s.replace(o,n))
PY
	if [ $? -ne 0 ]; then echo "RESULT|$name|MUTATION NOT APPLIED"; cp /tmp/k22_orig.cpp $F; continue; fi
	out=$(ninja -C build/px4_sitl_test unit-IndiRateLoop 2>&1 | grep -c "error:")
	if [ "$out" != "0" ]; then echo "RESULT|$name|BUILD ERROR"; else
	res=$(build/px4_sitl_test/unit-IndiRateLoop 2>&1 | grep "^\[  FAILED  \] IndiRateLoopTest\.[A-Za-z0-9]*$" | sed 's/.*IndiRateLoopTest\.//' | tr '\n' ' ')
	echo "RESULT|$name|${res:-NOT KILLED}"; fi
	cp /tmp/k22_orig.cpp $F
done

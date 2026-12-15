/****************************************************************************
*
*   Copyright (c) 2026 PX4 Development Team. All rights reserved.
*
* Redistribution and use in source and binary forms, with or without
* modification, are permitted provided that the following conditions
* are met:
*
* 1. Redistributions of source code must retain the above copyright
*    notice, this list of conditions and the following disclaimer.
* 2. Redistributions in binary form must reproduce the above copyright
*    notice, this list of conditions and the following disclaimer in
*    the documentation and/or other materials provided with the
*    distribution.
* 3. Neither the name PX4 nor the names of its contributors may be
*    used to endorse or promote products derived from this software
*    without specific prior written permission.
*
* THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
* "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
* LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
* FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
* COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
* INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
* BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS
* OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED
* AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
* LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
* ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
* POSSIBILITY OF SUCH DAMAGE.
*
****************************************************************************/

/**
 * @file IndiRateLoop.cpp
 */

#include "IndiRateLoop.hpp"

using namespace matrix;

namespace
{

// The actuator model reaches its steady state after this many time constants
constexpr float kSettleTimeConstants = 5.f;
constexpr int kMaxModelCycles = 500;
// Valid measurement cycles until the law uses it, the delay buffer and the filters of its path are settled
constexpr int kMeasurementCycles = IndiRateControl::kMeasValidCycles + IndiRateControl::kMaxDelaySamples + 2;

}

void IndiRateLoop::setConfig(const Config &config)
{
	_attitude_control.setProportionalGain(config.attitude_p_gain, config.yaw_weight);
	_attitude_control.setRateLimit(config.rate_limit_rad_s);
	_attitude_control.setRefModelFrequency(config.ref_model_frequency_rad_s);
	_attitude_control.setFeedForwardGain(config.ref_feedforward_gain);
	_attitude_control.setFeedForwardLimit(config.ref_feedforward_limit_rad_s);

	_rate_control.setGainK(config.rate_bandwidth_rad_s);
	_rate_control.setG1(config.g1);
	_rate_control.setG2Yaw(config.g2_yaw_rad_s);
	_rate_control.setActuatorTimeConstant(config.actuator_time_constant_s);
	_rate_control.setActuatorBlendTimeConstant(config.actuator_blend_time_constant_s);
	_rate_control.setLeadScale(config.lead_scale);
	_rate_control.setDelaySamples(config.delay_samples);
	_rate_control.setMeasurementDelaySamples(config.measurement_delay_samples);
	_rate_control.setMaxIncrement(config.max_increment);
	_rate_control.setYawCutoff(config.yaw_cutoff_hz);
	_rate_control.setFilterCutoffs(config.gyro_cutoff_hz, config.gyro_derivative_cutoff_hz);

	// a non-finite time constant is replaced by the default inside the rate control, keep the same value
	_actuator_time_constant_s = PX4_ISFINITE(config.actuator_time_constant_s) ?
				    math::constrain(config.actuator_time_constant_s, 0.001f, 0.2f) : 0.02f;
}

void IndiRateLoop::adaptAttitudeSetpoint(const Quatf &delta_q)
{
	_attitude_control.adaptAttitudeSetpoint(delta_q);
}

float IndiRateLoop::limitedDt(float dt_s)
{
	return PX4_ISFINITE(dt_s) ? math::constrain(dt_s, kMinDt_s, kMaxDt_s) : kMinDt_s;
}

void IndiRateLoop::reset(const Input &input)
{
	const float dt_s = limitedDt(input.dt_s);

	// a negative dt snaps the reference model to the setpoint
	_attitude_control.setAttitudeSetpoint(input.q, 0.f, -1.f);

	_rate_control.reset();
	settleRateControl(input, dt_s);
	_rate_control.resetSetpointLead();
}

void IndiRateLoop::settleRateControl(const Input &input, float dt_s)
{
	// The filter chains have no setter for their state: run them at rest on the measured torque. The model
	// runs alone until it has reached the torque, so that no blend remains when the measurement takes over.
	const int model_cycles = math::constrain(static_cast<int>(kSettleTimeConstants * _actuator_time_constant_s / dt_s) + 1,
				 0, kMaxModelCycles);
	const Vector3f omega_rad_s = input.omega_rad_s.isAllFinite() ? input.omega_rad_s : Vector3f();
	// a measurement flagged invalid is stale: the state starts from the torque of the last motor command
	const bool measurement_usable = input.torque_meas_valid && input.torque_meas.isAllFinite();
	Vector3f torque;

	if (measurement_usable) {
		torque = input.torque_meas;

	} else if (input.torque_allocated_prev.isAllFinite()) {
		torque = input.torque_allocated_prev;
	}

	for (int i = 0; i < model_cycles + kMeasurementCycles; i++) {
		const bool use_measurement = (i >= model_cycles) && measurement_usable;
		_rate_control.setMeasuredTorque(torque, use_measurement);
		_rate_control.setMotorState(input.motor_state);
		_rate_control.update(omega_rad_s, omega_rad_s, Vector3f(), torque, dt_s, false);
	}
}

IndiRateLoop::Output IndiRateLoop::update(const Input &input)
{
	const float dt_s = limitedDt(input.dt_s);

	_attitude_control.setAttitudeSetpoint(input.q_d, input.yawspeed_setpoint_rad_s, dt_s);
	Vector3f rate_setpoint = _attitude_control.update(input.q) + input.rate_feedforward_rad_s;

	for (int i = 0; i < 3; i++) {
		if (!PX4_ISFINITE(rate_setpoint(i))) {
			// zero rate error, or no rate setpoint at all when the angular rate is not finite either
			rate_setpoint(i) = PX4_ISFINITE(input.omega_rad_s(i)) ? input.omega_rad_s(i) : 0.f;
		}
	}

	_rate_control.setMeasuredTorque(input.torque_meas, input.torque_meas_valid);
	_rate_control.setMotorState(input.motor_state);

	Output output;
	output.torque_cmd = _rate_control.update(input.omega_rad_s, rate_setpoint, input.omega_dot_rad_s2,
			    input.torque_allocated_prev, dt_s, input.landed, input.maybe_landed);
	output.rate_setpoint_rad_s = rate_setpoint;
	output.torque_increment = _rate_control.getTorqueIncrement();
	output.torque_filtered = _rate_control.getFilteredTorque();
	output.motor_state_filtered = _rate_control.getFilteredMotorState();
	output.omega_dot_filtered_rad_s2 = _rate_control.getFilteredAngularAccel();
	output.measurement_in_use = _rate_control.measurementInUse();
	output.fault = _rate_control.getFault();
	return output;
}

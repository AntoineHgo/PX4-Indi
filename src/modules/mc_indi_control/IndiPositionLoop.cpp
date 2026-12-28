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
 * @file IndiPositionLoop.cpp
 */

#include "IndiPositionLoop.hpp"

using namespace matrix;

namespace
{

constexpr float kMinHoverThrust = 0.05f;

// Time constant of the average that seeds the entry; about the delay of the acceleration filter of the INDI law
constexpr float kSeedTimeConstant_s = 0.03f;
// A longer gap between samples restarts the average
constexpr float kSeedMaxSampleGap_s = 0.1f;

// A tilt or collective thrust this close to its limit (fraction) counts as limited
constexpr float kLimitMargin = 1e-3f;

}

IndiPositionLoop::IndiPositionLoop()
{
	setConfig(Config());
}

void IndiPositionLoop::setConfig(const Config &config)
{
	_position_control.setPositionGains(config.position_p_gain);
	// The velocity integral of the stock controller is not used: the loop below adds its own horizontal integral, and the
	// collective blend of the acceleration loop removes vertical offsets
	_position_control.setVelocityGains(config.velocity_p_gain, Vector3f(), Vector3f());
	_position_control.setVelocityLimits(config.velocity_xy_max_m_s, config.velocity_up_max_m_s,
					    config.velocity_down_max_m_s);
	// only the velocity and acceleration setpoints of the stock controller are used; its thrust vector is not

	_hover_thrust = config.hover_thrust;
	_tilt_max_rad = config.tilt_max_rad;
	_thrust_min = config.thrust_min;
	_thrust_max = config.thrust_max;
	_thrust_xy_margin = config.thrust_xy_margin;
	updateThrustModel();
	_accel_control.setFilter(config.sample_rate_hz, config.measurement_cutoff_hz);
	_measurement_cutoff_hz = config.measurement_cutoff_hz;
	_designed_sample_rate_hz = config.sample_rate_hz;
	_accel_control.setMeasurementDelay(config.measurement_delay_samples);
	_accel_control.setBlendTimeConstant(config.blend_time_constant_s);
	_accel_control.setFeedforward(config.jerk_feedforward);
	_entry_jerk_limit_m_s3 = config.entry_jerk_limit_m_s3;
	_velocity_xy_integral_gain = config.velocity_xy_integral_gain;
}

bool IndiPositionLoop::setSampleRate(float sample_rate_hz)
{
	constexpr float kRedesignRelativeChange = 0.1f;

	if (!PX4_ISFINITE(sample_rate_hz) || (sample_rate_hz <= 0.f)
	    || (fabsf(sample_rate_hz - _designed_sample_rate_hz) <= kRedesignRelativeChange * _designed_sample_rate_hz)) {
		return false;
	}

	// setFilter() keeps the filter outputs, so the acceleration loop sees no step
	_accel_control.setFilter(sample_rate_hz, _measurement_cutoff_hz);
	_designed_sample_rate_hz = sample_rate_hz;
	return true;
}

void IndiPositionLoop::setVelocityIntegral(const Vector2f &integral_m_s2)
{
	if (!integral_m_s2.isAllFinite()) {
		return;
	}

	_velocity_integral_m_s2 = integral_m_s2;
	const float norm_m_s2 = _velocity_integral_m_s2.norm();

	if (norm_m_s2 > kVelocityIntegralLimit_m_s2) {
		_velocity_integral_m_s2 *= kVelocityIntegralLimit_m_s2 / norm_m_s2;
	}
}

void IndiPositionLoop::sampleSpecificForce(const Vector3f &specific_force_body_m_s2, float dt_s)
{
	if (!specific_force_body_m_s2.isAllFinite()) {
		return;
	}

	// the low pass runs at the sample rate, before the decimation to the position rate
	_accel_control.sampleSpecificForce(specific_force_body_m_s2, dt_s);

	if (!_seed_force_valid || !(dt_s > 0.f && dt_s <= kSeedMaxSampleGap_s)) {
		_seed_force_body_m_s2 = specific_force_body_m_s2;
		_seed_force_valid = true;
		return;
	}

	_seed_force_body_m_s2 += (specific_force_body_m_s2 - _seed_force_body_m_s2) * (dt_s / (kSeedTimeConstant_s + dt_s));
}

void IndiPositionLoop::updateThrustModel()
{
	// Specific force per unit of delivered normalised thrust, the thrust that holds the hover is 1 g
	const float hover_delivered = math::max(_hover_thrust * _motor_gain, kMinHoverThrust);
	_accel_control.setThrustModel(IndiAccelControl::kGravity / hover_delivered, 1.f);
	// the limits are on the motor command, the acceleration loop works on the delivered thrust
	_accel_control.setLimits(_tilt_max_rad, thrustMinDelivered(), thrustMaxDelivered(), _thrust_xy_margin);
}

IndiPositionLoop::Output IndiPositionLoop::reset(const MeasuredState &state)
{
	const float collective_thrust = PX4_ISFINITE(state.collective_thrust) ? math::max(state.collective_thrust, 0.f)
					: 0.f;

	// the average of the recent samples, a single sample carries the full vibration
	const Vector3f specific_force_body_m_s2 = _seed_force_valid ? _seed_force_body_m_s2
			: state.specific_force_body_m_s2;

	_accel_control.reset(specific_force_body_m_s2, collective_thrust, state.mean_u);
	_accel_control.resetBlend();

	_output = Output();
	_velocity_integral_m_s2.zero();
	_output.q_d = (state.q.isAllFinite() && state.q.norm() > 0.5f) ? state.q.normalized() : Quatf();

	// accelerometer: specific force = acceleration - gravity
	_demand_m_s2 = Dcmf(_output.q_d) * specific_force_body_m_s2 + Vector3f(0.f, 0.f, IndiAccelControl::kGravity);
	_entry_limit_active = _demand_m_s2.isAllFinite();
	_output.thrust = collective_thrust;
	return _output;
}

IndiPositionLoop::Output IndiPositionLoop::holdOutput()
{
	Output output = _output;
	output.held = true;
	// the jerk and the yaw rate of the last demand do not apply to a held setpoint
	output.rate_feedforward_rad_s.zero();
	output.yawspeed_rad_s = 0.f;
	return output;
}

bool IndiPositionLoop::limitDemand(Vector3f &demand_m_s2, Vector3f &jerk_m_s3, float dt_s) const
{
	const Vector3f step_m_s2 = demand_m_s2 - _demand_m_s2;
	const float max_step_m_s2 = _entry_jerk_limit_m_s3 * dt_s;
	const float step_m_s2_norm = step_m_s2.norm();
	const bool caught_up = !(step_m_s2_norm > max_step_m_s2);

	if (!caught_up) {
		demand_m_s2 = _demand_m_s2 + step_m_s2 * (max_step_m_s2 / step_m_s2_norm);
		jerk_m_s3 = (demand_m_s2 - _demand_m_s2) / dt_s;
	}

	return !caught_up;
}

IndiPositionLoop::Output IndiPositionLoop::update(const Input &input)
{
	// a NaN cycle time would stay in the integral state of the stock controller, whatever its gain
	if (!(input.dt_s >= IndiAccelControl::kMinDt && input.dt_s <= IndiAccelControl::kMaxDt)) {
		return holdOutput();
	}

	// reject before normalising: a tiny or non-finite quaternion is not an attitude
	if (!(input.q.norm() > 0.5f)) {
		return holdOutput();
	}

	const Quatf q = input.q.normalized();

	PositionControlStates states;
	states.position = input.position_m;
	states.velocity = input.velocity_m_s;
	// the velocity derivative gain is zero, the value only has to be finite
	states.acceleration = Vector3f();
	states.yaw = Eulerf(q).psi();
	_position_control.setState(states);

	trajectory_setpoint_s setpoint = PositionControl::empty_trajectory_setpoint;
	input.setpoint.position_m.copyTo(setpoint.position);
	input.setpoint.velocity_m_s.copyTo(setpoint.velocity);
	input.setpoint.acceleration_m_s2.copyTo(setpoint.acceleration);
	setpoint.yaw = input.setpoint.yaw_rad;
	setpoint.yawspeed = input.setpoint.yawspeed_rad_s;
	_position_control.setInputSetpoint(setpoint);

	if (!_position_control.update(input.dt_s)) {
		return holdOutput();
	}

	vehicle_local_position_setpoint_s local_setpoint{};
	_position_control.getLocalPositionSetpoint(local_setpoint);

	if (input.landed) {
		_velocity_integral_m_s2.zero();
	}

	Vector3f demand_m_s2(local_setpoint.acceleration);
	demand_m_s2(0) += _velocity_integral_m_s2(0);
	demand_m_s2(1) += _velocity_integral_m_s2(1);
	Vector3f jerk_m_s3 = input.setpoint.jerk_m_s3;
	bool still_limited = false;

	if (_entry_limit_active) {
		// the feedforward follows the demand that is actually commanded
		still_limited = limitDemand(demand_m_s2, jerk_m_s3, input.dt_s);
	}

	IndiAccelControl::Input accel_input;
	accel_input.q = q;
	accel_input.f_b = input.specific_force_body_m_s2;
	accel_input.specific_force_valid = input.specific_force_valid;
	accel_input.mean_u = input.mean_u;
	accel_input.mean_u_valid = input.mean_u_valid;
	accel_input.alloc_saturated = input.allocator_saturated;
	accel_input.a_ref = demand_m_s2;
	// the jerk is derived from the feedforward alone, the feedback part of the acceleration must not enter it
	accel_input.a_ff = input.setpoint.acceleration_m_s2;
	accel_input.a_ff_timestamp_us = input.setpoint.timestamp_us;
	accel_input.j_ref = jerk_m_s3;
	accel_input.yaw_ref = local_setpoint.yaw;
	accel_input.yawspeed_ref = local_setpoint.yawspeed;
	accel_input.dt = input.dt_s;

	IndiAccelControl::Output accel_output;

	if (!_accel_control.update(accel_input, accel_output)) {
		return holdOutput();
	}

	_demand_m_s2 = demand_m_s2;
	_entry_limit_active = still_limited;

	// Hold the integral while the tilt or the collective thrust is at its limit, or the allocator is saturated
	const Vector2f tilt_horizontal_m_s2(accel_output.t_c(0), accel_output.t_c(1));
	const bool tilt_limited = tilt_horizontal_m_s2.norm()
				  >= -accel_output.t_c(2) * tanf(_tilt_max_rad) * (1.f - kLimitMargin);
	const bool thrust_limited = accel_output.thrust_limited
				    || (accel_output.thrust <= thrustMinDelivered() * (1.f + kLimitMargin))
				    || (accel_output.thrust >= thrustMaxDelivered() * (1.f - kLimitMargin));
	const bool limited = still_limited || input.allocator_saturated || tilt_limited || thrust_limited;

	const Vector2f velocity_error_m_s(local_setpoint.vx - input.velocity_m_s(0),
					  local_setpoint.vy - input.velocity_m_s(1));

	if (!limited && !input.landed && !input.hold_velocity_integral && velocity_error_m_s.isAllFinite()) {
		setVelocityIntegral(_velocity_integral_m_s2 + velocity_error_m_s * (_velocity_xy_integral_gain * input.dt_s));
	}

	_output.q_d = accel_output.q_d;
	_output.yawspeed_rad_s = accel_output.yawspeed_ff;
	_output.thrust = accel_output.thrust;
	_output.rate_feedforward_rad_s = accel_output.omega_ff;
	_output.acceleration_setpoint_m_s2 = accel_output.a_c;
	_output.velocity_setpoint_down_m_s = local_setpoint.vz;
	_output.acceleration_measured_m_s2 = accel_output.a_f;
	_output.blend = accel_output.blend;
	_output.blend_frozen = accel_output.blend_frozen;
	return _output;
}

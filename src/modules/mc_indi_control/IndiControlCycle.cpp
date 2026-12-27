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


#include "IndiControlCycle.hpp"

static_assert(IndiAllocator::kMaxDelaySamples == IndiRateControl::kMaxDelaySamples,
	      "the allocator model delays as many samples as the rate controller");

using matrix::Eulerf;
using matrix::Quatf;
using matrix::Vector3f;

bool isValidPositionConfig(const IndiPositionLoop::Config &config)
{
	const bool finite = config.position_p_gain.isAllFinite() && config.velocity_p_gain.isAllFinite()
			    && PX4_ISFINITE(config.velocity_xy_max_m_s) && PX4_ISFINITE(config.velocity_up_max_m_s)
			    && PX4_ISFINITE(config.velocity_down_max_m_s) && PX4_ISFINITE(config.tilt_max_rad)
			    && PX4_ISFINITE(config.thrust_min) && PX4_ISFINITE(config.thrust_max)
			    && PX4_ISFINITE(config.thrust_xy_margin)
			    && PX4_ISFINITE(config.hover_thrust) && PX4_ISFINITE(config.sample_rate_hz)
			    && PX4_ISFINITE(config.measurement_cutoff_hz) && PX4_ISFINITE(config.blend_time_constant_s)
			    && PX4_ISFINITE(config.entry_jerk_limit_m_s3) && PX4_ISFINITE(config.velocity_xy_integral_gain);

	if (!finite) {
		return false;
	}

	return (config.position_p_gain.min() >= 0.f) && (config.velocity_p_gain.min() >= 0.f)
	       && (config.velocity_xy_integral_gain >= 0.f)
	       && (config.velocity_xy_max_m_s > 0.f) && (config.velocity_up_max_m_s > 0.f)
	       && (config.velocity_down_max_m_s > 0.f)
	       && (config.tilt_max_rad > 0.f) && (config.tilt_max_rad < M_PI_2_F)
	       && (config.thrust_min >= 0.f) && (config.thrust_min < config.hover_thrust)
	       && (config.hover_thrust < config.thrust_max) && (config.thrust_max <= 1.f)
	       && (config.thrust_xy_margin >= 0.f)
	       && (config.sample_rate_hz > 0.f) && (config.measurement_cutoff_hz >= 0.f)
	       && (config.blend_time_constant_s >= 0.f) && (config.entry_jerk_limit_m_s3 > 0.f);
}

bool isValidRateConfig(const IndiRateLoop::Config &config)
{
	const Vector3f positive_gains[] = {config.rate_bandwidth_rad_s, config.g1};

	for (const Vector3f &gains : positive_gains) {
		if (!gains.isAllFinite() || !(gains.min() > 0.f)) {
			return false;
		}
	}

	const Vector3f non_negative_gains[] = {config.attitude_p_gain, config.rate_limit_rad_s};

	for (const Vector3f &gains : non_negative_gains) {
		if (!gains.isAllFinite() || !(gains.min() >= 0.f)) {
			return false;
		}
	}

	return PX4_ISFINITE(config.yaw_weight) && config.yaw_weight >= 0.f && config.yaw_weight <= 1.f
	       && PX4_ISFINITE(config.g2_yaw_rad_s) && config.g2_yaw_rad_s >= 0.f
	       && PX4_ISFINITE(config.actuator_time_constant_s) && config.actuator_time_constant_s > 0.f
	       && PX4_ISFINITE(config.actuator_blend_time_constant_s) && config.actuator_blend_time_constant_s >= 0.f
	       && PX4_ISFINITE(config.lead_scale) && config.lead_scale >= 0.f && config.lead_scale <= 1.f
	       && config.delay_samples >= 0 && config.measurement_delay_samples >= 0
	       && PX4_ISFINITE(config.yaw_cutoff_hz) && config.yaw_cutoff_hz >= 0.f
	       && PX4_ISFINITE(config.gyro_cutoff_hz) && config.gyro_cutoff_hz >= 0.f
	       && PX4_ISFINITE(config.gyro_derivative_cutoff_hz) && config.gyro_derivative_cutoff_hz >= 0.f
	       && PX4_ISFINITE(config.ref_model_frequency_rad_s) && config.ref_model_frequency_rad_s > 0.f
	       && PX4_ISFINITE(config.ref_feedforward_gain) && PX4_ISFINITE(config.ref_feedforward_limit_rad_s);
}

bool entryEstimatesUsable(const EntryEstimates &estimates)
{
	constexpr uint64_t kMaxAge_us = 100000;
	const auto recent = [&](uint64_t timestamp_us) {
		// a sample newer than now has age 0
		const uint64_t age_us = (estimates.now_us > timestamp_us) ? (estimates.now_us - timestamp_us) : 0;
		return (timestamp_us != 0) && (age_us < kMaxAge_us);
	};

	return estimates.rotor_valid && estimates.geometry_valid && estimates.omega_rad_s.isAllFinite()
	       && recent(estimates.acceleration_timestamp_us) && estimates.specific_force_body_m_s2.isAllFinite()
	       && recent(estimates.attitude_timestamp_us) && estimates.q.isAllFinite() && (estimates.q.norm() > 0.5f)
	       && estimates.xy_valid && estimates.z_valid && estimates.v_xy_valid && estimates.v_z_valid;
}

bool entryPermitted(const EntryEstimates &estimates, bool landed)
{
	return !landed && entryEstimatesUsable(estimates)
	       && entryAllowedAtAttitudeAndRate(false, estimates.q, estimates.omega_rad_s);
}

bool entryAllowedAtAttitudeAndRate(bool mode_active, const Quatf &q, const Vector3f &omega_rad_s)
{
	if (mode_active) {
		return true;
	}

	if (!q.isAllFinite() || !(q.norm() > 0.5f) || !omega_rad_s.isAllFinite()) {
		return false;
	}

	// cosine of the angle between the body z axis and the vertical
	const Quatf q_unit = q.normalized();
	const float cos_tilt = 1.f - 2.f * (q_unit(1) * q_unit(1) + q_unit(2) * q_unit(2));

	return (cos_tilt >= cosf(kMaxEntryTilt_rad)) && (omega_rad_s.norm() <= kMaxEntryRate_rad_s);
}

bool IndiControlCycle::setPositionConfig(const IndiPositionLoop::Config &config)
{
	if (!isValidPositionConfig(config)) {
		return false;
	}

	_position_loop.setConfig(config);
	_hover_thrust = config.hover_thrust;
	return true;
}

bool IndiControlCycle::setRateConfig(const IndiRateLoop::Config &config)
{
	if (!isValidRateConfig(config)) {
		return false;
	}

	_rate_loop.setConfig(config);
	return true;
}

bool IndiControlCycle::positionLost(uint64_t now_us) const
{
	return (now_us > _position_accepted_us) && ((now_us - _position_accepted_us) > kPositionLossMax_us);
}

Vector3f IndiControlCycle::torqueOf(const IndiAllocator::Vector4f &u) const
{
	const IndiAllocator::Vector4f control = _allocator.effectiveness() * u;
	return Vector3f(control(0), control(1), control(2));
}

float IndiControlCycle::meanGain() const
{
	const IndiAllocator::Vector4f &gain = _allocator.gain();
	return (gain(0) + gain(1) + gain(2) + gain(3)) * 0.25f;
}

void IndiControlCycle::retainLearned(uint64_t now_us)
{
	_retained_gain = _allocator.gain();
	_retained_actuator_blend = _rate_loop.actuatorBlend();
	_retained_velocity_integral_m_s2 = _position_loop.velocityIntegral();
	_retained_time_us = now_us;
	_retained_valid = true;
}

void IndiControlCycle::enter(const EntryState &state)
{
	const bool keep_learned = _retained_valid && (state.now_us >= _retained_time_us)
				  && (state.now_us - _retained_time_us < kReentryKeepWindow_us);
	_retained_valid = false;

	IndiAllocator::Vector4f gain;
	gain.setAll(1.f);

	if (keep_learned) {
		gain = _retained_gain;
	}

	_allocator.setHoverThrust(_hover_thrust);
	_allocator.resetGain(state.u_meas, gain);

	// the command that makes the motor deliver the measured state
	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		_u_prev(i) = math::min(state.u_meas(i) / _allocator.gain()(i), 1.f);
	}

	_u_state_prev = state.u_meas;
	_allocator_saturated = false;
	_position_loop.setMotorGain(meanGain());

	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		_usable_time_s[i] = kRecoveryHold_s;
		_measured_weight[i] = 1.f;
	}

	_mean_u = (state.u_meas(0) + state.u_meas(1) + state.u_meas(2) + state.u_meas(3)) * 0.25f;
	_mean_u_valid = true;

	const Vector3f torque = torqueOf(state.u_meas);

	IndiRateLoop::Input rate_input;
	rate_input.q = state.q;
	rate_input.q_d = state.q;
	rate_input.omega_rad_s = state.omega_rad_s;
	rate_input.torque_meas = torque;
	rate_input.torque_meas_valid = true;
	rate_input.motor_state = state.u_meas;
	rate_input.torque_allocated_prev = torque;
	rate_input.dt_s = state.dt_s;
	_rate_loop.reset(rate_input);

	if (keep_learned) {
		_rate_loop.setActuatorBlend(_retained_actuator_blend);
	}

	IndiPositionLoop::MeasuredState measured;
	measured.q = state.q;
	measured.specific_force_body_m_s2 = state.specific_force_body_m_s2;
	// thrust z is negative up
	const IndiAllocator::Vector4f control_meas = _allocator.effectiveness() * state.u_meas;
	measured.collective_thrust = -control_meas(3);
	measured.mean_u = _mean_u;
	_position_output = _position_loop.reset(measured);

	if (keep_learned) {
		_position_loop.setVelocityIntegral(_retained_velocity_integral_m_s2);
	}

	_position_output_time_us = state.now_us;
	_position_accepted = false;
	_position_accepted_us = state.now_us;
	_touchdown.reset();

	_setpoint_hold.reset(state.position_m, Eulerf(state.q).psi(), state.now_us);
}

IndiPositionLoop::Output IndiControlCycle::updatePosition(const PositionInput &input)
{
	IndiPositionLoop::Input loop_input;
	loop_input.position_m = input.position_m;
	loop_input.velocity_m_s = input.velocity_m_s;
	loop_input.q = input.q;
	loop_input.specific_force_body_m_s2 = input.specific_force_body_m_s2;
	loop_input.specific_force_valid = input.specific_force_valid;
	loop_input.mean_u = _mean_u;
	loop_input.mean_u_valid = _mean_u_valid;
	loop_input.allocator_saturated = _allocator_saturated;
	// the touchdown of the previous cycle: the setpoint of this one is not known yet
	loop_input.landed = input.landed || _touchdown.landed();
	loop_input.hold_velocity_integral = _touchdown.active();
	loop_input.setpoint = _setpoint_hold.select(input.now_us, input.trajectory, input.position_m,
			      Eulerf(input.q).psi());
	loop_input.dt_s = input.dt_s;

	_position_loop.setMotorGain(meanGain());
	_position_output = _position_loop.update(loop_input);
	_position_output_time_us = input.now_us;
	_contact_thrust = input.landing_contact_thrust;

	TouchdownState::Input touchdown_input;
	touchdown_input.ground_contact = input.ground_contact;
	touchdown_input.maybe_landed = input.maybe_landed;
	touchdown_input.landed = input.landed;
	touchdown_input.velocity_setpoint_down_m_s = _position_output.velocity_setpoint_down_m_s;
	touchdown_input.descent_speed_m_s = input.landing_descent_speed_m_s;
	touchdown_input.output_held = _position_output.held;
	touchdown_input.dt_s = input.dt_s;
	_touchdown.update(touchdown_input);
	_position_accepted = _position_accepted || !_position_output.held;

	if (!_position_output.held) {
		_position_accepted_us = input.now_us;
	}

	return _position_output;
}

Vector3f IndiControlCycle::accelerationSetpoint() const
{
	return _position_accepted ? _position_output.acceleration_setpoint_m_s2 : Vector3f(NAN, NAN, NAN);
}

IndiControlCycle::RateOutput IndiControlCycle::updateRate(const RateInput &input)
{
	RateOutput output;

	const float dt_s = (input.dt_s > 0.f && PX4_ISFINITE(input.dt_s)) ? input.dt_s : 0.f;
	IndiAllocator::Vector4f u_state;
	bool measured_any = false;
	bool blend_complete[IndiAllocator::kNumMotors] {};
	float weight[IndiAllocator::kNumMotors] {};

	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		if (input.rpm_usable[i] && PX4_ISFINITE(input.u_meas(i))) {
			_usable_time_s[i] += dt_s;

			if (_usable_time_s[i] >= kRecoveryHold_s) {
				_measured_weight[i] = math::min(_measured_weight[i] + dt_s / kRecoveryBlend_s, 1.f);
			}

		} else {
			_usable_time_s[i] = 0.f;
			_measured_weight[i] = 0.f;
		}

		weight[i] = _measured_weight[i];
		measured_any = measured_any || (weight[i] > 0.f);
		blend_complete[i] = (weight[i] >= 1.f);
	}

	IndiAllocator::GainInput gain_input;
	gain_input.u_meas = input.u_meas;
	gain_input.u_sent = _u_prev;
	gain_input.saturated = _allocator_saturated;
	gain_input.dt_s = input.dt_s;

	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		gain_input.rpm_usable[i] = blend_complete[i];
	}

	_allocator.updateGain(gain_input);

	// a motor without usable rpm takes the allocator's actuator model, which has just been advanced by the
	// command sent last cycle; the model is in command units, the state is gain times the command
	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		const float u_model_state = _allocator.gain()(i) * _allocator.actuatorModelState()(i);

		if (weight[i] >= 1.f) {
			u_state(i) = input.u_meas(i);

		} else if (weight[i] > 0.f) {
			u_state(i) = u_model_state + weight[i] * (input.u_meas(i) - u_model_state);

		} else {
			u_state(i) = u_model_state;
		}
	}

	// the increments are formed against the same clamped state the allocator adds them to
	IndiAllocator::Vector4f u_state_clamped;

	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		u_state_clamped(i) = math::constrain(u_state(i), 0.f, _allocator.gain()(i));
	}

	const Vector3f torque_meas = torqueOf(u_state_clamped);
	const IndiAllocator::Vector4f control_meas = _allocator.effectiveness() * u_state;

	_mean_u = (u_state(0) + u_state(1) + u_state(2) + u_state(3)) * 0.25f;
	_mean_u_valid = measured_any;

	// the position loop stops with the position estimate, the flags must still end a touchdown
	_touchdown.updateLandDetector(input.ground_contact, input.maybe_landed, input.landed);
	const bool position_stale = input.now_us > _position_output_time_us + kPositionStale_us;

	// a lost position estimate is not held for ever: level at the current heading, hover thrust
	const bool position_lost = positionLost(input.now_us);

	// the thrust returns if the contact was false, but not on a landed vehicle
	if (position_lost && !input.landed) {
		_touchdown.reset();
	}

	IndiRateLoop::Input rate_input;
	rate_input.q = input.q;

	if (position_lost) {
		rate_input.q_d = Quatf(Eulerf(0.f, 0.f, Eulerf(input.q).psi()));

	} else {
		rate_input.q_d = _position_output.q_d;
	}

	// the feedforward of an old demand does not apply any more
	if (!position_lost && !position_stale) {
		rate_input.yawspeed_setpoint_rad_s = _position_output.yawspeed_rad_s;
		rate_input.rate_feedforward_rad_s = _position_output.rate_feedforward_rad_s;
	}

	rate_input.omega_rad_s = input.omega_rad_s;
	rate_input.omega_dot_rad_s2 = input.omega_dot_rad_s2;
	rate_input.torque_meas = torque_meas;
	rate_input.torque_meas_valid = measured_any;
	rate_input.motor_state = u_state_clamped;
	rate_input.torque_allocated_prev = torqueOf(_u_state_prev);
	rate_input.dt_s = input.dt_s;
	rate_input.landed = input.landed || _touchdown.landed();
	rate_input.maybe_landed = input.maybe_landed;
	output.rate = _rate_loop.update(rate_input);

	// the allocator gets the absolute torque and thrust requests from a zero base, so that a saturated yaw does not
	// keep priority over roll and pitch; an unsaturated command is the request whatever the base
	IndiAllocator::Input allocator_input;
	allocator_input.u_meas.zero();
	allocator_input.u_meas_valid = measured_any;

	for (int i = 0; i < 3; i++) {
		allocator_input.torque_increment[i] = output.rate.torque_cmd(i);
	}

	// the thrust of the position loop is a magnitude, thrust z is negative up
	// and lowered during a touchdown
	const float thrust = position_lost ? _hover_thrust * meanGain() : _position_output.thrust;
	const float thrust_z_target = -_touchdown.collective(thrust, _contact_thrust * meanGain(), input.dt_s);
	allocator_input.thrust_z_increment = thrust_z_target;

	// reported against the filtered motor state
	IndiAllocator::Vector4f u_filtered = output.rate.motor_state_filtered;

	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		u_filtered(i) = math::constrain(u_filtered(i), 0.f, _allocator.gain()(i));
	}

	const IndiAllocator::Vector4f control_filtered = _allocator.effectiveness() * u_filtered;
	output.thrust_z_increment = thrust_z_target - control_filtered(3);
	output.allocation = _allocator.allocate(allocator_input);

	// an allocation that cannot be used must not reach the motors: repeat the last command
	if (!output.allocation.command_usable) {
		output.allocation.u_cmd = _u_prev;
		output.allocation.u_state = _u_state_prev;
	}

	// report the measured state, not the filtered base
	for (int i = 0; i < 3; i++) {
		output.allocation.torque_meas[i] = control_meas(i);
	}

	output.allocation.thrust_z_meas = control_meas(3);

	// collective of the motor command, not of what the motors deliver: the consumers of the thrust setpoint
	// (land detector, hover thrust estimator) expect it in the units of the stock rate controller
	const IndiAllocator::Vector4f control_commanded = _allocator.effectiveness() * output.allocation.u_cmd;
	const float thrust_z_commanded = control_commanded(3);
	const float collective = PX4_ISFINITE(thrust_z_commanded) ? math::constrain(-thrust_z_commanded, 0.f, 1.f) : 0.f;
	output.thrust_setpoint = Vector3f(0.f, 0.f, -collective);

	_allocator_saturated = output.allocation.saturated;
	_u_prev = output.allocation.u_cmd;
	_u_state_prev = output.allocation.u_state;
	return output;
}

void IndiControlCycle::onAttitudeReset(const Quatf &delta_q, uint64_t attitude_timestamp_us)
{
	// the reference model of the attitude loop keeps its own state: it follows the new frame in any case
	_rate_loop.adaptAttitudeSetpoint(delta_q);

	// a position output computed after the reset is in the new frame already
	if (attitude_timestamp_us > _position_output_time_us) {
		_position_output.q_d = (delta_q * _position_output.q_d).normalized();
	}
}

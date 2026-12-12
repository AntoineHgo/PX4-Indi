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
 * @file IndiAllocator.cpp
 */

#include "IndiAllocator.hpp"

#include <float.h>
#include <math.h>

#include <mathlib/math/Functions.hpp>
#include <px4_platform_common/defines.h>

namespace
{

constexpr float kMaxMagnitudeRatio = 2.f; ///< largest/smallest effectiveness of a column across the motors
constexpr float kNonZeroMix = 1e-3f;      ///< as the stock normalisation

int sign(float x)
{
	return (x > 0.f) ? 1 : ((x < 0.f) ? -1 : 0);
}

} // namespace

bool IndiAllocator::configure(ActuatorEffectiveness &effectiveness, uint32_t reversible_mask)
{
	ActuatorEffectiveness::Configuration configuration{};

	if (!effectiveness.getEffectivenessMatrix(configuration, EffectivenessUpdateReason::CONFIGURATION_UPDATE)) {
		_status = GeometryStatus::NoEffectiveness;
		return false;
	}

	return setEffectiveness(configuration.effectiveness_matrices[0], configuration.num_actuators[(int)ActuatorType::MOTORS],
				configuration.num_actuators_matrix[0], reversible_mask);
}

bool IndiAllocator::isQuadXPattern(const Matrix4f &e)
{
	float mean_abs[4] {};
	int sum_sign[4] {};

	for (int axis = 0; axis < 4; axis++) {
		for (int i = 0; i < kNumMotors; i++) {
			mean_abs[axis] += fabsf(e(axis, i)) / kNumMotors;
			sum_sign[axis] += sign(e(axis, i));
		}

		for (int i = 0; i < kNumMotors; i++) {
			const float magnitude = fabsf(e(axis, i));

			if (!(magnitude * kMaxMagnitudeRatio > mean_abs[axis]) || !(magnitude < mean_abs[axis] * kMaxMagnitudeRatio)) {
				return false;
			}
		}
	}

	// roll and pitch signs: two positive and two negative, on different diagonals
	int sum_roll_pitch = 0;
	const int diagonal = sign(e(2, 0)) * sign(e(0, 0)) * sign(e(1, 0));

	for (int i = 0; i < kNumMotors; i++) {
		sum_roll_pitch += sign(e(0, i)) * sign(e(1, i));

		// yaw: motors on the same diagonal turn the same way, the other diagonal the opposite way
		if (sign(e(2, i)) * sign(e(0, i)) * sign(e(1, i)) != diagonal) {
			return false;
		}
	}

	// thrust z: all motors push up (negative z)
	return (sum_sign[0] == 0) && (sum_sign[1] == 0) && (sum_sign[2] == 0) && (sum_roll_pitch == 0)
	       && (sum_sign[3] == -kNumMotors);
}

bool IndiAllocator::setEffectiveness(const ActuatorEffectiveness::EffectivenessMatrix &effectiveness, int num_motors,
				     int num_actuators, uint32_t reversible_mask)
{
	_status = GeometryStatus::NotFourMotors;

	if (num_motors != kNumMotors || num_actuators != kNumMotors) {
		return false;
	}

	if (reversible_mask & ((1u << kNumMotors) - 1u)) {
		_status = GeometryStatus::ReversibleMotor;
		return false;
	}

	// rows roll, pitch, yaw, thrust z
	static constexpr int kAxis[4] = {ActuatorEffectiveness::ROLL, ActuatorEffectiveness::PITCH, ActuatorEffectiveness::YAW,
					 ActuatorEffectiveness::THRUST_Z
					};
	Matrix4f e;

	for (int row = 0; row < 4; row++) {
		for (int i = 0; i < kNumMotors; i++) {
			e(row, i) = effectiveness(kAxis[row], i);
		}
	}

	if (!e.isAllFinite() || !isQuadXPattern(e)) {
		_status = GeometryStatus::NotQuadX;
		return false;
	}

	_status = GeometryStatus::Singular;
	Matrix4f mix; // motors x axes, before normalisation

	if (!matrix::inv(e, mix)) {
		return false;
	}

	// normalisation scale of ControlAllocationPseudoInverse
	int num_roll = 0;
	int num_pitch = 0;

	for (int i = 0; i < kNumMotors; i++) {
		num_roll += (fabsf(mix(i, 0)) > kNonZeroMix);
		num_pitch += (fabsf(mix(i, 1)) > kNonZeroMix);
	}

	float scale[4];
	const float roll_scale = (num_roll > 0) ? sqrtf(mix.col(0).norm_squared() / (num_roll / 2.f)) : 1.f;
	const float pitch_scale = (num_pitch > 0) ? sqrtf(mix.col(1).norm_squared() / (num_pitch / 2.f)) : 1.f;
	scale[0] = fmaxf(roll_scale, pitch_scale);
	scale[1] = scale[0];
	scale[2] = mix.col(2).max();

	int num_thrust = 0;
	float thrust_sum = 0.f;

	for (int i = 0; i < kNumMotors; i++) {
		thrust_sum += fabsf(mix(i, 3));
		num_thrust += (fabsf(mix(i, 3)) > FLT_EPSILON);
	}

	scale[3] = (num_thrust > 0) ? thrust_sum / num_thrust : 0.f;

	Matrix4f b;

	for (int row = 0; row < 4; row++) {
		if (!PX4_ISFINITE(scale[row]) || scale[row] <= FLT_EPSILON) {
			return false;
		}

		for (int i = 0; i < kNumMotors; i++) {
			b(row, i) = scale[row] * e(row, i);
		}
	}

	Matrix4f b_inv;

	if (!matrix::inv(b, b_inv) || !b_inv.isAllFinite()) {
		return false;
	}

	_B = b;
	_B_inv = b_inv;
	_status = GeometryStatus::Ok;
	return true;
}

bool IndiAllocator::inLimits(const Vector4f &state) const
{
	for (int i = 0; i < kNumMotors; i++) {
		if (!(state(i) >= -kLimitTolerance) || !(state(i) <= _gain(i) + kLimitTolerance)) {
			return false;
		}
	}

	return true;
}

void IndiAllocator::setGainTimeConstant(float tau_s)
{
	_gain_time_constant_s = PX4_ISFINITE(tau_s) ? math::max(tau_s, 0.f) : 0.5f;
}

void IndiAllocator::setActuatorModel(float time_constant_s, int delay_samples)
{
	_actuator_time_constant_s = PX4_ISFINITE(time_constant_s) ? math::max(time_constant_s, 0.f) : 0.05f;
	_delay_samples = math::constrain(delay_samples, 0, kMaxDelaySamples - 1);
}

void IndiAllocator::resetGain(const Vector4f &u_meas)
{
	Vector4f gain;
	gain.setAll(1.f);
	resetGain(u_meas, gain);
}

void IndiAllocator::resetGain(const Vector4f &u_meas, const Vector4f &gain)
{
	Vector4f driven;

	for (int i = 0; i < kNumMotors; i++) {
		_gain(i) = PX4_ISFINITE(gain(i)) ? math::constrain(gain(i), kGainMin, kGainMax) : 1.f;
		driven(i) = u_meas(i) / _gain(i);
	}

	_measured_filtered = u_meas;
	_model_filtered = driven;
	_model_state = driven;
	_saturation_hold_s = 0.f;

	for (int i = 0; i < kMaxDelaySamples; i++) {
		_delay_line[i] = driven;
	}

	for (GainSample &sample : _gain_history) {
		sample.gain = _gain;
		sample.measured_filtered = _measured_filtered;
		sample.model_filtered = _model_filtered;
	}

	_gain_history_timer_s = 0.f;

	for (bool &usable : _was_usable) {
		usable = true;
	}
}

void IndiAllocator::restoreOnUnusable(const bool usable[kNumMotors])
{
	// the entry of the ring that was written kGainRestoreSteps periods ago
	const int oldest = (_gain_history_index + kGainHistorySize - kGainRestoreSteps) % kGainHistorySize;

	for (int i = 0; i < kNumMotors; i++) {
		if (_was_usable[i] && !usable[i]) {
			const GainSample &past = _gain_history[oldest];
			_gain(i) = past.gain(i);
			_measured_filtered(i) = past.measured_filtered(i);
			_model_filtered(i) = past.model_filtered(i);

			// a second onset right after this one must not find the values that were just discarded
			for (GainSample &sample : _gain_history) {
				sample.gain(i) = _gain(i);
				sample.measured_filtered(i) = _measured_filtered(i);
				sample.model_filtered(i) = _model_filtered(i);
			}
		}

		_was_usable[i] = usable[i];
	}
}

void IndiAllocator::recordHistory(float dt_s)
{
	_gain_history_timer_s += dt_s;

	if (_gain_history_timer_s >= kGainHistoryPeriod_s) {
		_gain_history_timer_s -= kGainHistoryPeriod_s;
		_gain_history[_gain_history_index] = GainSample{_gain, _measured_filtered, _model_filtered};
		_gain_history_index = (_gain_history_index + 1) % kGainHistorySize;
	}
}

void IndiAllocator::updateGain(const GainInput &input)
{
	if (!(input.dt_s > 0.f) || !PX4_ISFINITE(input.dt_s)) {
		return;
	}

	restoreOnUnusable(input.rpm_usable);
	recordHistory(input.dt_s);

	// sent command through the delay, then the lag
	_delay_line[_delay_index] = input.u_sent;
	const int delayed = (_delay_index + kMaxDelaySamples - _delay_samples) % kMaxDelaySamples;
	_delay_index = (_delay_index + 1) % kMaxDelaySamples;

	const float a_model = input.dt_s / (_actuator_time_constant_s + input.dt_s);
	_model_state += (_delay_line[delayed] - _model_state) * a_model;

	_saturation_hold_s = input.saturated ? kGainSaturationHold_s : math::max(_saturation_hold_s - input.dt_s, 0.f);

	if (_saturation_hold_s > 0.f) {
		return;
	}

	const float a = input.dt_s / (_gain_time_constant_s + input.dt_s);

	for (int i = 0; i < kNumMotors; i++) {
		if (!input.rpm_usable[i] || !PX4_ISFINITE(input.u_meas(i)) || !(_model_state(i) > kGainMinModelState)) {
			continue;
		}

		_measured_filtered(i) += (input.u_meas(i) - _measured_filtered(i)) * a;
		_model_filtered(i) += (_model_state(i) - _model_filtered(i)) * a;

		if (_model_filtered(i) > kGainMinModelState) {
			_gain(i) = math::constrain(_measured_filtered(i) / _model_filtered(i), kGainMin, kGainMax);
		}
	}
}

IndiAllocator::Vector4f IndiAllocator::command(const Input &input, float scale_thrust, float scale_yaw,
		float scale_roll_pitch) const
{
	Vector4f request;
	request(0) = scale_roll_pitch * input.torque_increment[0];
	request(1) = scale_roll_pitch * input.torque_increment[1];
	request(2) = scale_yaw * input.torque_increment[2];
	request(3) = scale_thrust * input.thrust_z_increment;
	return input.u_meas + _B_inv * request;
}

float IndiAllocator::largestFeasibleScale(const Input &input, int group) const
{
	// feasible set along each line is an interval that contains the lower end, which the caller has checked
	float low = 0.f;
	float high = 1.f;

	for (int step = 0; step < kNumBisectionSteps; step++) {
		const float mid = 0.5f * (low + high);
		const Vector4f u = (group == 0) ? command(input, mid, 1.f, 1.f)
				   : (group == 1) ? command(input, 0.f, mid, 1.f)
				   : command(input, 0.f, 0.f, mid);

		if (inLimits(u)) {
			low = mid;

		} else {
			high = mid;
		}
	}

	return low;
}

IndiAllocator::Output IndiAllocator::allocate(const Input &request) const
{
	Output output{};

	if (!geometryValid()) {
		return output;
	}

	// a non finite input is dropped: the state counts as 0, an increment as 0
	Input input = request;
	bool finite = true;

	for (int i = 0; i < kNumMotors; i++) {
		if (!PX4_ISFINITE(input.u_meas(i))) {
			input.u_meas(i) = 0.f;
			finite = false;
		}
	}

	for (float &increment : input.torque_increment) {
		if (!PX4_ISFINITE(increment)) {
			increment = 0.f;
			finite = false;
		}
	}

	if (!PX4_ISFINITE(input.thrust_z_increment)) {
		input.thrust_z_increment = 0.f;
		finite = false;
	}

	output.valid = finite && input.u_meas_valid;

	const Vector4f control_meas = _B * input.u_meas;

	for (int i = 0; i < 3; i++) {
		output.torque_meas[i] = control_meas(i);
	}

	output.thrust_z_meas = control_meas(3);

	float scale_thrust = 1.f;
	float scale_yaw = 1.f;
	float scale_roll_pitch = 1.f;

	if (!inLimits(command(input, 1.f, 1.f, 1.f))) {
		if (inLimits(command(input, 0.f, 1.f, 1.f))) {
			scale_thrust = largestFeasibleScale(input, 0);

		} else if (inLimits(command(input, 0.f, 0.f, 1.f))) {
			scale_thrust = 0.f;
			scale_yaw = largestFeasibleScale(input, 1);

		} else {
			scale_thrust = 0.f;
			scale_yaw = 0.f;
			scale_roll_pitch = inLimits(command(input, 0.f, 0.f, 0.f)) ? largestFeasibleScale(input, 2) : 0.f;
		}
	}

	const Vector4f u_unclipped = command(input, scale_thrust, scale_yaw, scale_roll_pitch);
	bool clipped = false;

	for (int i = 0; i < kNumMotors; i++) {
		output.u_state(i) = math::constrain(u_unclipped(i), 0.f, _gain(i));
		output.u_cmd(i) = output.u_state(i) / _gain(i);
		clipped = clipped || (fabsf(output.u_state(i) - u_unclipped(i)) > kLimitTolerance);
	}

	output.scale_thrust = scale_thrust;
	output.scale_yaw = scale_yaw;
	output.scale_roll_pitch = scale_roll_pitch;
	output.thrust_unachieved = scale_thrust < 1.f;
	output.saturated = clipped || (scale_thrust < 1.f) || (scale_yaw < 1.f) || (scale_roll_pitch < 1.f);
	return output;
}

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
 * @file MeasuredRotorControl.cpp
 */

#include "MeasuredRotorControl.hpp"

#include <math.h>
#include <string.h>

#include <mathlib/math/Functions.hpp>
#include <px4_platform_common/defines.h>

using matrix::Vector;

static bool sameBits(float a, float b)
{
	return memcmp(&a, &b, sizeof(float)) == 0;
}

void
MeasuredRotorControl::setMotorOffline(int motor)
{
	if (motor < 0 || motor >= MAX_MOTORS) {
		return;
	}

	_samples[motor].online = false;
	_samples[motor].has_value = false;
	_samples[motor].frozen = false;
}

void
MeasuredRotorControl::restartWindow(Sample &sample, const uint64_t now)
{
	sample.window_start = now;
	sample.cmd_in_window = false;
	sample.frozen = false;
}

void
MeasuredRotorControl::setArmed(const bool armed)
{
	if (armed != _armed) {
		_armed = armed;

		for (int i = 0; i < MAX_MOTORS; i++) {
			restartWindow(_samples[i], 0);
		}
	}
}

void
MeasuredRotorControl::evaluateWindow(Sample &sample, const uint64_t now)
{
	// the rpm has been bit-identical since window_start (an rpm change restarts the window)
	if (!_armed || sample.frozen || !sample.has_value || (now < sample.window_start)
	    || ((now - sample.window_start) < _frozen_window_us)) {
		return;
	}

	if (sample.cmd_in_window && ((sample.cmd_max - sample.cmd_min) > FROZEN_CMD_VARIATION)) {
		sample.frozen = true;

	} else {
		restartWindow(sample, now); // constant command: a constant rpm is legitimate, look at the next window
	}
}

void
MeasuredRotorControl::setMotorCommand(int motor, float command, uint64_t timestamp)
{
	if (motor < 0 || motor >= MAX_MOTORS || !PX4_ISFINITE(command)) {
		return;
	}

	Sample &sample = _samples[motor];

	if (!sample.cmd_in_window) {
		sample.cmd_min = command;
		sample.cmd_max = command;
		sample.cmd_in_window = true;

	} else {
		sample.cmd_min = math::min(sample.cmd_min, command);
		sample.cmd_max = math::max(sample.cmd_max, command);
	}

	evaluateWindow(sample, timestamp);
}

void
MeasuredRotorControl::setMotorSample(int motor, float rpm, uint32_t error_count, uint64_t timestamp)
{
	if (motor < 0 || motor >= MAX_MOTORS) {
		return;
	}

	Sample &sample = _samples[motor];
	sample.online = true;

	const bool dropped = sample.has_value && (error_count != sample.error_count);
	sample.error_count = error_count;

	if (dropped) {
		return;
	}

	// omega = rpm * 2 pi / 60, then u = (omega / omega_max)^2 clamped to [0, 1]
	const float omega = rpm * (2.f * M_PI_F / 60.f);
	const float ratio = omega / _omega_max_rad_s;

	sample.u_valid = PX4_ISFINITE(ratio) && (omega >= 0.f) && (ratio <= MAX_OMEGA_RATIO);
	sample.thrust_normalized = sample.u_valid ? math::constrain(ratio * ratio, 0.f, 1.f) : 0.f;
	sample.timestamp_good = timestamp;

	// any change of the reported rpm (bit-identical compare) restarts the detection and clears a frozen latch
	if (!sample.has_value || !sameBits(rpm, sample.last_rpm)) {
		restartWindow(sample, timestamp);
	}

	sample.last_rpm = rpm;
	sample.has_value = true;
	evaluateWindow(sample, timestamp);
}

MeasuredRotorControl::Result
MeasuredRotorControl::compute(uint64_t now, const EffectivenessMatrix &effectiveness, const ActuatorVector &trim,
			      const ControlVector &scale, int num_rotors, uint16_t ignored_mask) const
{
	Result result{};

	if (!enabled()) {
		return result;
	}

	num_rotors = math::constrain(num_rotors, 0, math::min((int)ControlAllocation::NUM_ACTUATORS, MAX_MOTORS));

	ActuatorVector actuator = trim;
	bool valid = (num_rotors > 0);
	uint64_t oldest = 0;

	for (int motor = 0; motor < num_rotors; motor++) {
		if (ignored_mask & (1u << motor)) {
			continue;
		}

		const Sample &sample = _samples[motor];
		const bool frozen = sample.frozen && _armed;

		if (frozen && (motor < 8)) {
			result.motor_frozen_mask |= (uint8_t)(1u << motor);
		}

		const bool fresh = !frozen && sample.online && sample.has_value && sample.u_valid
				   && (sample.timestamp_good <= now) && ((now - sample.timestamp_good) < SAMPLE_MAX_AGE_US);

		if (fresh) {
			actuator(motor) = sample.thrust_normalized;

			if (motor < 8) {
				result.motor_valid_mask |= (uint8_t)(1u << motor);
			}

			if (oldest == 0 || sample.timestamp_good < oldest) {
				oldest = sample.timestamp_good;
			}

		} else {
			valid = false;
		}
	}

	const ControlVector control = (effectiveness * (actuator - trim)).emult(scale);

	for (int i = 0; i < 3; i++) {
		result.torque[i] = control(i);
		result.thrust[i] = control(3 + i);
	}

	result.timestamp_sample = oldest;
	result.valid = valid && control.isAllFinite();
	return result;
}

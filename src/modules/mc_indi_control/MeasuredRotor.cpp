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
 * @file MeasuredRotor.cpp
 */

#include "MeasuredRotor.hpp"

#include <math.h>
#include <string.h>

#include <indi_rate_control.hpp>
#include <mathlib/math/Functions.hpp>
#include <px4_platform_common/defines.h>

static bool sameBits(float a, float b)
{
	return memcmp(&a, &b, sizeof(float)) == 0;
}

void MeasuredRotor::restartWindow(MotorState &motor, uint64_t now_us) const
{
	motor.window_start_us = now_us;
	motor.command_in_window = false;
	motor.frozen = false;
}

void MeasuredRotor::evaluateWindow(MotorState &motor, uint64_t now_us) const
{
	// the rpm has been bit-identical since window_start_us
	if (!_armed || motor.frozen || !motor.has_sample || (now_us < motor.window_start_us)
	    || ((now_us - motor.window_start_us) < _frozen_window_us)) {
		return;
	}

	if (motor.command_in_window && ((motor.command_max - motor.command_min) > kFrozenCommandVariation)) {
		motor.frozen = true;

	} else {
		// constant command: a constant rpm is legitimate, look at the next window
		restartWindow(motor, now_us);
	}
}

void MeasuredRotor::ingest(MotorState &motor, const Input &input, int index) const
{
	const uint64_t report_time_us = input.sample_time_us[index];

	if (report_time_us == 0 || report_time_us == motor.last_report_time_us) {
		return;
	}

	motor.last_report_time_us = report_time_us;

	// A rise of the error count is a failed frame unless more frames arrived than failed since the last look:
	// then the newest report is a good one
	const uint32_t error_delta = input.error_count[index] - motor.error_count;
	const uint16_t counter_delta = input.esc_counter - motor.esc_counter;
	const bool failed_frame = input.dshot && motor.has_sample && (error_delta != 0) && (counter_delta <= error_delta);
	motor.error_count = input.error_count[index];
	motor.esc_counter = input.esc_counter;

	if (failed_frame) {
		return;
	}

	const float rpm = input.rpm[index];
	const float omega_rad_s = fabsf(rpm) * (2.f * M_PI_F / 60.f);
	// a motor measured slightly above full thrust is taken as full thrust
	float u = 0.f;
	motor.plausible = IndiRateControl::normalisedThrustFromRotorSpeed(omega_rad_s, _omega_max_rad_s, u);
	motor.u = motor.plausible ? u : 0.f;
	motor.sample_time_us = report_time_us;

	// any change of the reported rpm restarts the detection and clears the frozen state
	if (!motor.has_sample || !sameBits(rpm, motor.last_rpm)) {
		restartWindow(motor, report_time_us);
	}

	motor.last_rpm = rpm;
	motor.has_sample = true;
}

MeasuredRotor::Result MeasuredRotor::update(const Input &input)
{
	Result result{};

	if (input.armed != _armed) {
		_armed = input.armed;

		for (MotorState &motor : _motors) {
			restartWindow(motor, 0);
		}
	}

	if (!enabled()) {
		for (int i = 0; i < kNumMotors; i++) {
			result.stale[i] = true;
		}

		return result;
	}

	bool valid = true;

	for (int i = 0; i < kNumMotors; i++) {
		MotorState &motor = _motors[i];

		if (!input.online[i]) {
			motor.has_sample = false;
			motor.frozen = false;

		} else {
			ingest(motor, input, i);
		}

		if (PX4_ISFINITE(input.command[i])) {
			if (!motor.command_in_window) {
				motor.command_min = input.command[i];
				motor.command_max = input.command[i];
				motor.command_in_window = true;

			} else {
				motor.command_min = math::min(motor.command_min, input.command[i]);
				motor.command_max = math::max(motor.command_max, input.command[i]);
			}
		}

		evaluateWindow(motor, input.now_us);

		const bool has_fresh_time = motor.has_sample && (motor.sample_time_us <= input.now_us)
					    && ((input.now_us - motor.sample_time_us) < kSampleMaxAge_us);

		result.stale[i] = !input.online[i] || !has_fresh_time;
		result.frozen[i] = motor.frozen && _armed;
		result.implausible[i] = motor.has_sample && !motor.plausible;

		result.usable[i] = !result.stale[i] && !result.frozen[i] && !result.implausible[i];

		if (result.usable[i]) {
			result.u_meas[i] = motor.u;

			if (result.oldest_sample_time_us == 0 || motor.sample_time_us < result.oldest_sample_time_us) {
				result.oldest_sample_time_us = motor.sample_time_us;
			}

		} else {
			valid = false;
		}
	}

	result.valid = valid;
	return result;
}

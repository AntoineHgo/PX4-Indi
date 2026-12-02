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
 * @file IndiErpmArmingCheck.cpp
 */

#include "IndiErpmArmingCheck.hpp"

#include "IndiMeasuredTorqueGate.hpp"

IndiErpmArmingCheck::Verdict
IndiErpmArmingCheck::evaluate(float rotor_speed_max_rad_s, const actuator_torque_measured_s *measured, uint64_t now_us,
			      float timeout_s, bool armed)
{
	Verdict verdict{};

	if (armed) {
		return verdict;
	}

	if (!(rotor_speed_max_rad_s > 0.f)) {
		verdict.can_arm = false;
		verdict.not_configured = true;
		return verdict;
	}

	if (measured == nullptr || measured->num_rotors == 0
	    || !IndiMeasuredTorqueGate::isSampleFresh(now_us, measured->timestamp_sample, timeout_s)) {
		verdict.can_arm = false;
		return verdict;
	}

	// the valid mask has one bit for each of the first 8 motors
	const unsigned num_masked = (measured->num_rotors < 8) ? measured->num_rotors : 8;
	const uint8_t required_mask = (uint8_t)((1u << num_masked) - 1u);
	const uint8_t missing_mask = required_mask & (uint8_t)~measured->motor_valid_mask;

	if (!measured->valid || missing_mask != 0) {
		verdict.can_arm = false;
		verdict.motor_mask = missing_mask;
	}

	return verdict;
}

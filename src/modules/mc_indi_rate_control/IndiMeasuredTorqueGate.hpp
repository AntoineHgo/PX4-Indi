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
 * @file IndiMeasuredTorqueGate.hpp
 *
 * Decides whether a measured torque of the control allocator may be used by the rate law.
 * The allocator publishes only while it receives ESC telemetry, so a message stays valid in the topic after the
 * telemetry stops: the age of its oldest ESC sample decides.
 */

#pragma once

#include <stdint.h>

#include <px4_platform_common/defines.h>
#include <uORB/topics/actuator_torque_measured.h>

class IndiMeasuredTorqueGate
{
public:
	/**
	 * @return true if the sample is not from the future and younger than the timeout
	 *         (false for a timeout of zero, negative or NaN)
	 */
	static bool isSampleFresh(uint64_t now_us, uint64_t timestamp_sample_us, float timeout_s)
	{
		return (now_us >= timestamp_sample_us) && (((now_us - timestamp_sample_us) * 1e-6f) < timeout_s);
	}

	/**
	 * @param timeout_s maximum age of the oldest ESC sample behind the message
	 * @return true if all rotors are valid, the oldest ESC sample is fresh and the torque is finite
	 */
	static bool isUsable(const actuator_torque_measured_s &measured, uint64_t now_us, float timeout_s)
	{
		return measured.valid
		       && isSampleFresh(now_us, measured.timestamp_sample, timeout_s)
		       && PX4_ISFINITE(measured.torque[0]) && PX4_ISFINITE(measured.torque[1]) && PX4_ISFINITE(measured.torque[2]);
	}
};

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
 * @file EstimatorResets.hpp
 *
 * Detects resets of the attitude and local position estimates from the reset counters the estimators publish.
 *
 * No uORB: the caller passes plain values.
 */

#pragma once

#include <stdint.h>

#include <matrix/matrix/math.hpp>

#include "SetpointHold.hpp"

class EstimatorResets
{
public:
	struct Attitude {
		uint8_t reset_counter{0};
		matrix::Quatf delta_q;              ///< world frame rotation of the last reset
	};

	struct LocalPosition {
		uint8_t xy_reset_counter{0};
		uint8_t z_reset_counter{0};
		uint8_t heading_reset_counter{0};
		matrix::Vector2f delta_xy_m;
		float delta_z_m{0.f};
		float delta_heading_rad{0.f};
		uint64_t timestamp_us{0};
	};

	/// Take the current counters as seen, resets before this call are not reported
	void sync(const Attitude &attitude, const LocalPosition &position)
	{
		_attitude_counter = attitude.reset_counter;
		_xy_counter = position.xy_reset_counter;
		_z_counter = position.z_reset_counter;
		_heading_counter = position.heading_reset_counter;
	}

	/// @return true once per attitude reset, delta_q set
	bool attitudeReset(const Attitude &attitude, matrix::Quatf &delta_q)
	{
		if (attitude.reset_counter == _attitude_counter) {
			return false;
		}

		_attitude_counter = attitude.reset_counter;
		delta_q = attitude.delta_q;
		return true;
	}

	/// @return true once per change of any counter, reset set for the axes that changed
	bool localPositionReset(const LocalPosition &position, SetpointHold::Reset &reset)
	{
		reset = SetpointHold::Reset();
		reset.xy_changed = position.xy_reset_counter != _xy_counter;
		reset.z_changed = position.z_reset_counter != _z_counter;
		reset.heading_changed = position.heading_reset_counter != _heading_counter;

		if (!reset.xy_changed && !reset.z_changed && !reset.heading_changed) {
			return false;
		}

		reset.delta_xy_m = position.delta_xy_m;
		reset.delta_z_m = position.delta_z_m;
		reset.delta_heading_rad = position.delta_heading_rad;
		reset.local_position_timestamp_us = position.timestamp_us;
		_xy_counter = position.xy_reset_counter;
		_z_counter = position.z_reset_counter;
		_heading_counter = position.heading_reset_counter;
		return true;
	}

private:
	uint8_t _attitude_counter{0};
	uint8_t _xy_counter{0};
	uint8_t _z_counter{0};
	uint8_t _heading_counter{0};
};

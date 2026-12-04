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
 * @file SetpointHold.hpp
 *
 * Selects the setpoint of the INDI control mode: the trajectory setpoint while it is fresh and usable, otherwise a
 * hold of the position and yaw where the setpoint went stale or unusable.
 *
 * No uORB: the caller passes plain structs.
 */

#pragma once

#include <stdint.h>

#include <matrix/matrix/math.hpp>

#include "IndiPositionLoop.hpp"

class SetpointHold
{
public:
	/// A trajectory setpoint is older than this when it is not followed any more
	static constexpr uint64_t kSetpointMaxAge_us = 200000;

	struct Trajectory {
		uint64_t timestamp_us{0};                   ///< 0 if no setpoint was received
		matrix::Vector3f position_m;
		matrix::Vector3f velocity_m_s;
		matrix::Vector3f acceleration_m_s2;
		float yaw_rad{NAN};
		float yawspeed_rad_s{NAN};
	};

	/// Reset of the local position estimate, as published in vehicle_local_position
	struct Reset {
		matrix::Vector2f delta_xy_m;
		float delta_z_m{0.f};
		float delta_heading_rad{0.f};
		bool xy_changed{false};
		bool z_changed{false};
		bool heading_changed{false};
		uint64_t local_position_timestamp_us{0};
	};

	/**
	 * Start holding the given position and yaw, until a fresh setpoint arrives.
	 * A setpoint stamped before entry_time_us is never followed: it was published before the mode was entered.
	 */
	void reset(const matrix::Vector3f &position_m, float yaw_rad, uint64_t entry_time_us = 0);

	/**
	 * Setpoint for this cycle. On the cycle in which a followed setpoint turns stale or unusable, the measured
	 * position and yaw are captured, and held until a fresh usable setpoint arrives. Each position axis and the yaw
	 * are captured on their own: one that is not finite stays NAN and is captured on the first cycle in which the
	 * estimate provides it. The velocity and acceleration feedforward are
	 * zero in the hold.
	 */
	IndiPositionLoop::Setpoint select(uint64_t now_us, const Trajectory &trajectory, const matrix::Vector3f &position_m,
					  float yaw_rad);

	/// Move the held position and yaw into the frame of the reset estimate
	void rebase(const Reset &reset);

	/// Move a setpoint that is older than the reset estimate into its frame
	static void rebase(const Reset &reset, Trajectory &trajectory);

	bool holding() const { return _holding; }

	static bool isFresh(uint64_t now_us, uint64_t timestamp_us);

	/// Whether the position loop can use the setpoint: every axis has a position, velocity or acceleration, xy in pairs
	static bool isUsable(const Trajectory &trajectory);

private:
	matrix::Vector3f _hold_position_m;
	float _hold_yaw_rad{0.f};
	bool _holding{true};
	uint64_t _entry_time_us{0};
};

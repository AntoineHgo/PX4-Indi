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


#include "SetpointHold.hpp"

using matrix::Vector3f;

bool SetpointHold::isFresh(uint64_t now_us, uint64_t timestamp_us)
{
	return (timestamp_us != 0) && (now_us >= timestamp_us) && ((now_us - timestamp_us) <= kSetpointMaxAge_us);
}

bool SetpointHold::isUsable(const Trajectory &trajectory)
{
	for (int i = 0; i < 3; i++) {
		if (!PX4_ISFINITE(trajectory.position_m(i)) && !PX4_ISFINITE(trajectory.velocity_m_s(i))
		    && !PX4_ISFINITE(trajectory.acceleration_m_s2(i))) {
			return false;
		}
	}

	return (PX4_ISFINITE(trajectory.position_m(0)) == PX4_ISFINITE(trajectory.position_m(1)))
	       && (PX4_ISFINITE(trajectory.velocity_m_s(0)) == PX4_ISFINITE(trajectory.velocity_m_s(1)))
	       && (PX4_ISFINITE(trajectory.acceleration_m_s2(0)) == PX4_ISFINITE(trajectory.acceleration_m_s2(1)));
}

void SetpointHold::rebase(const Reset &reset)
{
	if (reset.xy_changed) {
		_hold_position_m(0) += reset.delta_xy_m(0);
		_hold_position_m(1) += reset.delta_xy_m(1);
	}

	if (reset.z_changed) {
		_hold_position_m(2) += reset.delta_z_m;
	}

	if (reset.heading_changed) {
		_hold_yaw_rad = matrix::wrap_pi(_hold_yaw_rad + reset.delta_heading_rad);
	}
}

void SetpointHold::rebase(const Reset &reset, Trajectory &trajectory)
{
	if ((trajectory.timestamp_us == 0) || (trajectory.timestamp_us >= reset.local_position_timestamp_us)) {
		return;
	}

	if (reset.xy_changed) {
		trajectory.position_m(0) += reset.delta_xy_m(0);
		trajectory.position_m(1) += reset.delta_xy_m(1);
	}

	if (reset.z_changed) {
		trajectory.position_m(2) += reset.delta_z_m;
	}

	if (reset.heading_changed && PX4_ISFINITE(trajectory.yaw_rad)) {
		trajectory.yaw_rad = matrix::wrap_pi(trajectory.yaw_rad + reset.delta_heading_rad);
	}
}

void SetpointHold::reset(const Vector3f &position_m, float yaw_rad, uint64_t entry_time_us)
{
	_entry_time_us = entry_time_us;
	_hold_position_m = position_m;
	_hold_yaw_rad = yaw_rad;
	_holding = true;
}

IndiPositionLoop::Setpoint SetpointHold::select(uint64_t now_us, const Trajectory &trajectory,
		const Vector3f &position_m, float yaw_rad)
{
	IndiPositionLoop::Setpoint setpoint;

	if (isFresh(now_us, trajectory.timestamp_us) && (trajectory.timestamp_us >= _entry_time_us)
	    && isUsable(trajectory)) {
		_holding = false;
		setpoint.timestamp_us = trajectory.timestamp_us;
		setpoint.position_m = trajectory.position_m;
		setpoint.velocity_m_s = trajectory.velocity_m_s;
		setpoint.acceleration_m_s2 = trajectory.acceleration_m_s2;
		setpoint.yaw_rad = trajectory.yaw_rad;
		setpoint.yawspeed_rad_s = trajectory.yawspeed_rad_s;
		return setpoint;
	}

	if (!_holding) {
		// a non-finite axis stays NAN, which the position loop ignores, until the estimate provides it
		_hold_position_m = Vector3f(NAN, NAN, NAN);
		_hold_yaw_rad = NAN;
		_holding = true;
	}

	for (int i = 0; i < 3; i++) {
		if (!PX4_ISFINITE(_hold_position_m(i)) && PX4_ISFINITE(position_m(i))) {
			_hold_position_m(i) = position_m(i);
		}
	}

	if (!PX4_ISFINITE(_hold_yaw_rad) && PX4_ISFINITE(yaw_rad)) {
		_hold_yaw_rad = yaw_rad;
	}

	setpoint.position_m = _hold_position_m;
	setpoint.velocity_m_s = Vector3f();
	setpoint.acceleration_m_s2 = Vector3f();
	setpoint.yaw_rad = _hold_yaw_rad;
	setpoint.yawspeed_rad_s = 0.f;
	return setpoint;
}

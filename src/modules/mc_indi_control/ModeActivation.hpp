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
 * @file ModeActivation.hpp
 *
 * Decides when the control cycle of the mode runs: the mode is selected, the vehicle is armed and the actuators are
 * neither killed nor locked down. Reports the edges, and whether a leaving edge came from a kill, lockdown or
 * disarm (the cycle then stops and logs one status sample) rather than from another mode being selected.
 *
 * No uORB: the caller passes plain values.
 */

#pragma once

#include <stdint.h>

class ModeActivation
{
public:
	struct Input {
		bool armed{false};
		bool mode_selected{false};     ///< nav_state is the mode of this module
		bool actuators_killed{false};  ///< kill or lockdown of the actuators
	};

	struct Result {
		bool active{false};
		bool entered{false};
		bool left{false};
		bool left_by_kill_or_disarm{false};
	};

	Result update(const Input &input)
	{
		Result result;
		result.active = input.mode_selected && input.armed && !input.actuators_killed;
		result.entered = result.active && !_active;
		result.left = !result.active && _active;
		result.left_by_kill_or_disarm = result.left && (input.actuators_killed || !input.armed);
		_active = result.active;
		return result;
	}

private:
	bool _active{false};
};

/**
 * Tells when the direct actuator setpoint is requested from the commander and when the stock setpoint type is given
 * back. The direct type is requested once for each time the cycle was entered, the stock type when the mode is
 * left or the actuators are killed, so a mode that stays selected through a kill and release always has an
 * allocator output: the stock one until the cycle has been entered again.
 */
class SetpointOwnership
{
public:
	/// True when the direct actuator setpoint is to be requested: the first call after the cycle was entered
	bool entered()
	{
		const bool request = !_direct;
		_direct = true;
		return request;
	}

	/// True when the stock setpoint type is to be requested: the direct one was requested and not given back yet
	bool left()
	{
		const bool request = _direct;
		_direct = false;
		return request;
	}

private:
	bool _direct{false};
};

/**
 * Parameter changes reach the cycle only at its entry: an update that arrives while the cycle runs is kept and
 * applied once it has stopped, so that geometry and gains do not change in flight.
 */
class ConfigLatch
{
public:
	/// A parameter update arrived
	void changed() { _pending = true; }

	/// True once per update: when the configuration is to be applied now, the cycle is not running
	bool apply(bool cycle_running)
	{
		const bool now = _pending && !cycle_running;
		_pending = _pending && cycle_running;
		return now;
	}

private:
	bool _pending{false};
};

/// Whether the module may be stopped: not while armed with the mode active, the commander would lose its outputs
inline bool stopAllowed(bool armed, bool mode_active)
{
	return !(armed && mode_active);
}

/**
 * Rate of the gyro callback that runs the module. While the mode is not active only the commander requests need an
 * answer, so the callback is limited, and the full rate is back before the first entry attempt.
 */
class GyroCallbackRate
{
public:
	static constexpr uint32_t kInactiveInterval_us = 10000;
	/// Delay of the fallback run that answers the commander when no gyro sample arrives
	static constexpr uint64_t kFallbackDelay_us = 30000;
	/// Time the commander waits for a reply to an arming check request (ExternalChecks::REQUEST_TIMEOUT)
	static constexpr uint64_t kReplyTimeout_us = 50000;

	struct Result {
		bool changed{false};         ///< the interval of the callback is to be set to interval_us
		uint32_t interval_us{0};     ///< minimum time between callbacks, 0 for every sample
		bool entry_allowed{false};   ///< the full rate has been in place for one run
	};

	Result update(bool mode_active)
	{
		Result result;
		result.interval_us = mode_active ? 0 : kInactiveInterval_us;
		result.changed = (result.interval_us != _interval_us);
		_interval_us = result.interval_us;

		// the run that restores the rate has a sample period of the limited rate, the next one the real one
		result.entry_allowed = mode_active && !result.changed;
		return result;
	}

private:
	uint32_t _interval_us{0};
};

/// Request id of the mode registration, a hash of entropy (for example the time of the start) to one byte
inline uint8_t modeRequestId(uint64_t entropy)
{
	uint32_t hash = 2166136261u;

	for (int i = 0; i < 8; i++) {
		hash = (hash ^ (uint32_t)((entropy >> (8 * i)) & 0xff)) * 16777619u;
	}

	return (uint8_t)(hash ^ (hash >> 8) ^ (hash >> 16) ^ (hash >> 24));
}

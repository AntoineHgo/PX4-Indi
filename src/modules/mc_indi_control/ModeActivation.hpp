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

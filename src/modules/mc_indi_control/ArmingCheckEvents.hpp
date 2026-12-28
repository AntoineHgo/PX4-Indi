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
 * @file ArmingCheckEvents.hpp
 *
 * Queues the events of an arming check reply. The commander adds the events of an external mode to its own arming
 * check report, tagged with the navigation modes of the registration, so they are shown for that mode only.
 */

#pragma once

#include <px4_platform_common/events.h>
#include <uORB/topics/arming_check_reply.h>

/// The requirements of the mode. Arming in the mode is refused: it can only be entered in flight.
inline void setModeRequirements(arming_check_reply_s &reply)
{
	reply.mode_req_angular_velocity = true;
	reply.mode_req_attitude = true;
	reply.mode_req_local_position = true;
	reply.mode_req_local_alt = true;
	reply.mode_req_home_position = false;
	reply.mode_req_mission = false;
	reply.mode_req_global_position = false;
	reply.mode_req_prevent_arming = true;
	reply.mode_req_manual_control = false;
}

class ArmingCheckEvents
{
public:
	explicit ArmingCheckEvents(arming_check_reply_s &reply) : _reply(reply) {}

	/**
	 * Queue an arming check failure. The arguments of the event are the navigation modes (set by the commander),
	 * the health component index and args. Returns false when the reply cannot hold another event.
	 */
	template<typename... Args>
	bool armingCheckFailureExt(uint32_t event_id, const events::LogLevels &log_levels, const char *message,
				   Args... args)
	{
		static_assert(events::util::sizeofArguments(uint32_t{}, uint8_t{}, args...) <= sizeof(event_s::arguments),
			      "Too many arguments");

		if (_reply.num_events >= sizeof(_reply.events) / sizeof(_reply.events[0])) {
			return false;
		}

		event_s &event = _reply.events[_reply.num_events++];
		event = event_s{};
		event.timestamp = _reply.timestamp;
		event.id = event_id;
		event.log_levels = ((uint8_t)log_levels.internal << 4) | (uint8_t)log_levels.external;
		events::util::fillEventArguments((uint8_t *)event.arguments, uint32_t{}, _reply.health_component_index,
						 args...);
		return true;
	}

private:
	arming_check_reply_s &_reply;
};

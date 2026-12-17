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
 * @file ArmingCheckEventsTest.cpp
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-ArmingCheckEvents
 */

#include <gtest/gtest.h>

#include "ArmingCheckEvents.hpp"

namespace
{
using Reason = events::px4::enums::mc_indi_not_ready_reason_t;
constexpr uint32_t kEventId = 0x01abcdef;
}

TEST(ArmingCheckEventsTest, QueuesTheEventInTheReplyWithTheReasonAsArgument)
{
	arming_check_reply_s reply{};
	reply.timestamp = 1234;
	reply.health_component_index = 7;
	ArmingCheckEvents reporter{reply};

	EXPECT_TRUE(reporter.armingCheckFailureExt<Reason>(kEventId, events::Log::Warning, "text", Reason::landed));

	ASSERT_EQ(reply.num_events, 1);
	EXPECT_EQ(reply.events[0].id, kEventId);
	EXPECT_EQ(reply.events[0].timestamp, 1234u);
	EXPECT_EQ(reply.events[0].log_levels & 0x0f, (uint8_t)events::Log::Warning);

	// navigation modes (the commander fills them in), health component index, reason
	uint32_t modes = 1;
	memcpy(&modes, reply.events[0].arguments, sizeof(modes));
	EXPECT_EQ(modes, 0u);
	EXPECT_EQ(reply.events[0].arguments[4], 7);
	EXPECT_EQ(reply.events[0].arguments[5], (uint8_t)Reason::landed);
	EXPECT_EQ(reply.events[0].arguments[6], 0);
}

TEST(ArmingCheckEventsTest, StopsWhenTheReplyIsFull)
{
	arming_check_reply_s reply{};
	ArmingCheckEvents reporter{reply};
	const unsigned capacity = sizeof(reply.events) / sizeof(reply.events[0]);

	for (unsigned i = 0; i < capacity; i++) {
		EXPECT_TRUE(reporter.armingCheckFailureExt<Reason>(kEventId, events::Log::Warning, "text", Reason::landed));
	}

	EXPECT_FALSE(reporter.armingCheckFailureExt<Reason>(kEventId, events::Log::Warning, "text", Reason::landed));
	EXPECT_EQ(reply.num_events, capacity);
}

TEST(ArmingCheckEventsTest, ReasonsKeepTheValuesOfTheDocumentation)
{
	EXPECT_EQ((uint8_t)Reason::parameters_invalid, 1);
	EXPECT_EQ((uint8_t)Reason::geometry_unsupported, 2);
	EXPECT_EQ((uint8_t)Reason::rotor_speed_missing, 3);
	EXPECT_EQ((uint8_t)Reason::landed, 4);
	EXPECT_EQ((uint8_t)Reason::angular_velocity_stale, 5);
	EXPECT_EQ((uint8_t)Reason::tilt_or_rate_too_high, 6);
	EXPECT_EQ((uint8_t)Reason::estimates_unusable, 7);
	EXPECT_EQ((uint8_t)Reason::not_running, 8);
}

TEST(ArmingCheckEventsTest, TheModeRefusesArmingAndNeedsAttitudeAndLocalPosition)
{
	arming_check_reply_s reply{};
	setModeRequirements(reply);
	EXPECT_TRUE(reply.mode_req_prevent_arming);
	EXPECT_TRUE(reply.mode_req_angular_velocity);
	EXPECT_TRUE(reply.mode_req_attitude);
	EXPECT_TRUE(reply.mode_req_local_position);
	EXPECT_TRUE(reply.mode_req_local_alt);
	EXPECT_FALSE(reply.mode_req_global_position);
	EXPECT_FALSE(reply.mode_req_home_position);
	EXPECT_FALSE(reply.mode_req_mission);
	EXPECT_FALSE(reply.mode_req_manual_control);
}

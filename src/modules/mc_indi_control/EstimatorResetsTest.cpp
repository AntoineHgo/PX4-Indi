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
 * @file EstimatorResetsTest.cpp
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-EstimatorResets
 */

#include <gtest/gtest.h>

#include "EstimatorResets.hpp"

using namespace matrix;

namespace
{

EstimatorResets::LocalPosition position(uint8_t xy, uint8_t z, uint8_t heading)
{
	EstimatorResets::LocalPosition state;
	state.xy_reset_counter = xy;
	state.z_reset_counter = z;
	state.heading_reset_counter = heading;
	state.delta_xy_m = Vector2f(1.5f, -2.5f);
	state.delta_z_m = 0.75f;
	state.delta_heading_rad = 0.3f;
	state.timestamp_us = 123456;
	return state;
}

} // namespace

TEST(EstimatorResetsTest, UnchangedCountersReportNothing)
{
	EstimatorResets resets;
	resets.sync(EstimatorResets::Attitude(), position(3, 4, 5));

	SetpointHold::Reset reset;
	Quatf delta_q;
	EXPECT_FALSE(resets.localPositionReset(position(3, 4, 5), reset));
	EXPECT_FALSE(resets.attitudeReset(EstimatorResets::Attitude(), delta_q));
}

TEST(EstimatorResetsTest, EachLocalPositionCounterSetsOnlyItsFlagAndIsReportedOnce)
{
	for (int axis = 0; axis < 3; axis++) {
		EstimatorResets resets;
		resets.sync(EstimatorResets::Attitude(), position(3, 4, 5));
		const EstimatorResets::LocalPosition changed = position(3 + (axis == 0), 4 + (axis == 1), 5 + (axis == 2));

		SetpointHold::Reset reset;
		ASSERT_TRUE(resets.localPositionReset(changed, reset)) << axis;
		EXPECT_EQ(reset.xy_changed, axis == 0) << axis;
		EXPECT_EQ(reset.z_changed, axis == 1) << axis;
		EXPECT_EQ(reset.heading_changed, axis == 2) << axis;
		EXPECT_FLOAT_EQ(reset.delta_xy_m(0), 1.5f);
		EXPECT_FLOAT_EQ(reset.delta_xy_m(1), -2.5f);
		EXPECT_FLOAT_EQ(reset.delta_z_m, 0.75f);
		EXPECT_FLOAT_EQ(reset.delta_heading_rad, 0.3f);
		EXPECT_EQ(reset.local_position_timestamp_us, 123456u);

		EXPECT_FALSE(resets.localPositionReset(changed, reset)) << axis;
	}
}

TEST(EstimatorResetsTest, CounterWrapAroundIsAReset)
{
	EstimatorResets resets;
	resets.sync(EstimatorResets::Attitude{255, Quatf()}, position(255, 255, 255));

	SetpointHold::Reset reset;
	EXPECT_TRUE(resets.localPositionReset(position(0, 255, 255), reset));
	EXPECT_TRUE(reset.xy_changed);

	Quatf delta_q;
	EXPECT_TRUE(resets.attitudeReset(EstimatorResets::Attitude{0, Quatf()}, delta_q));
}

TEST(EstimatorResetsTest, AttitudeResetIsReportedOnceWithItsRotation)
{
	EstimatorResets resets;
	resets.sync(EstimatorResets::Attitude{7, Quatf()}, position(0, 0, 0));

	const Quatf rotation(Eulerf(0.f, 0.f, 0.4f));
	Quatf delta_q;
	EXPECT_TRUE(resets.attitudeReset(EstimatorResets::Attitude{8, rotation}, delta_q));
	EXPECT_NEAR(Eulerf(delta_q).psi(), 0.4f, 1e-5f);
	EXPECT_FALSE(resets.attitudeReset(EstimatorResets::Attitude{8, rotation}, delta_q));
}

TEST(EstimatorResetsTest, ResetsBeforeSyncAreNotReported)
{
	EstimatorResets resets;
	// counters moved while the mode was not active; the entry takes them as the baseline
	resets.sync(EstimatorResets::Attitude{9, Quatf()}, position(5, 6, 7));

	SetpointHold::Reset reset;
	Quatf delta_q;
	EXPECT_FALSE(resets.localPositionReset(position(5, 6, 7), reset));
	EXPECT_FALSE(resets.attitudeReset(EstimatorResets::Attitude{9, Quatf()}, delta_q));
}

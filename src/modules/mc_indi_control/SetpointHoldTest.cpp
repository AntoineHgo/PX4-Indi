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
 * @file SetpointHoldTest.cpp
 *
 * Unit tests for the setpoint selection: fresh trajectory, capture on the fresh to stale edge, hold until a
 * fresh setpoint, entry capture.
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-SetpointHold
 */

#include <gtest/gtest.h>

#include "SetpointHold.hpp"

using namespace matrix;

namespace
{

constexpr uint64_t kSecond_us = 1000000;

SetpointHold::Trajectory trajectoryAt(uint64_t timestamp_us)
{
	SetpointHold::Trajectory trajectory;
	trajectory.timestamp_us = timestamp_us;
	trajectory.position_m = Vector3f(10.f, 20.f, -30.f);
	trajectory.velocity_m_s = Vector3f(1.f, 2.f, 3.f);
	trajectory.acceleration_m_s2 = Vector3f(0.1f, 0.2f, 0.3f);
	trajectory.yaw_rad = 0.7f;
	trajectory.yawspeed_rad_s = 0.2f;
	return trajectory;
}

} // namespace

TEST(SetpointHoldTest, SetpointPublishedBeforeEntryIsNotFollowed)
{
	SetpointHold hold;
	hold.reset(Vector3f(1.f, 2.f, -3.f), 0.5f, kSecond_us);

	// 50 ms old, so fresh by age, but published before the entry
	IndiPositionLoop::Setpoint setpoint = hold.select(kSecond_us + 50000, trajectoryAt(kSecond_us - 50000), Vector3f(9.f, 9.f, -9.f), 0.1f);
	EXPECT_TRUE(hold.holding());
	// the entry point, not the setpoint and not the estimate of this cycle
	EXPECT_FLOAT_EQ(setpoint.position_m(0), 1.f);
	EXPECT_EQ(setpoint.velocity_m_s, Vector3f());

	// published after the entry
	hold.reset(Vector3f(1.f, 2.f, -3.f), 0.5f, kSecond_us);
	setpoint = hold.select(kSecond_us + 50000, trajectoryAt(kSecond_us + 20000), Vector3f(9.f, 9.f, -9.f), 0.1f);
	EXPECT_FALSE(hold.holding());
}

TEST(SetpointHoldTest, FreshSetpointIsFollowedWithItsFeedforward)
{
	SetpointHold hold;
	hold.reset(Vector3f(), 0.f);

	const IndiPositionLoop::Setpoint setpoint = hold.select(kSecond_us, trajectoryAt(kSecond_us - 50000), Vector3f(1.f, 1.f, -1.f), 0.1f);

	EXPECT_FALSE(hold.holding());
	EXPECT_EQ(setpoint.position_m, Vector3f(10.f, 20.f, -30.f));
	EXPECT_EQ(setpoint.velocity_m_s, Vector3f(1.f, 2.f, 3.f));
	EXPECT_EQ(setpoint.acceleration_m_s2, Vector3f(0.1f, 0.2f, 0.3f));
	EXPECT_EQ(setpoint.timestamp_us, kSecond_us - 50000);
	EXPECT_FLOAT_EQ(setpoint.yaw_rad, 0.7f);
	EXPECT_FLOAT_EQ(setpoint.yawspeed_rad_s, 0.2f);
}

TEST(SetpointHoldTest, FreshnessLimitIs200Milliseconds)
{
	const uint64_t now_us = 5 * kSecond_us;
	EXPECT_TRUE(SetpointHold::isFresh(now_us, now_us - 200000));
	EXPECT_FALSE(SetpointHold::isFresh(now_us, now_us - 200001));
	// no setpoint, or one from the future
	EXPECT_FALSE(SetpointHold::isFresh(now_us, 0));
	EXPECT_FALSE(SetpointHold::isFresh(now_us, now_us + 1));
}

TEST(SetpointHoldTest, StaleSetpointCapturesTheMeasuredPositionOnceAndZeroesTheFeedforward)
{
	SetpointHold hold;
	hold.reset(Vector3f(), 0.f);

	// followed until 1 s, stale from 1.2 s + 1 us on
	const SetpointHold::Trajectory trajectory = trajectoryAt(kSecond_us);
	hold.select(kSecond_us + 100000, trajectory, Vector3f(), 0.f);

	const IndiPositionLoop::Setpoint first = hold.select(kSecond_us + 300000, trajectory, Vector3f(4.f, 5.f, -6.f), 0.4f);
	EXPECT_TRUE(hold.holding());
	EXPECT_EQ(first.position_m, Vector3f(4.f, 5.f, -6.f));
	EXPECT_FLOAT_EQ(first.yaw_rad, 0.4f);
	EXPECT_EQ(first.velocity_m_s, Vector3f());
	EXPECT_EQ(first.acceleration_m_s2, Vector3f());
	EXPECT_FLOAT_EQ(first.yawspeed_rad_s, 0.f);

	// the vehicle drifts, the captured point stays
	const IndiPositionLoop::Setpoint later = hold.select(kSecond_us + 400000, trajectory, Vector3f(7.f, 8.f, -9.f), 1.f);
	EXPECT_EQ(later.position_m, Vector3f(4.f, 5.f, -6.f));
	EXPECT_FLOAT_EQ(later.yaw_rad, 0.4f);
}

TEST(SetpointHoldTest, HoldPersistsUntilAFreshSetpointAndIsCapturedAgainOnTheNextEdge)
{
	SetpointHold hold;
	hold.reset(Vector3f(), 0.f);
	SetpointHold::Trajectory trajectory = trajectoryAt(kSecond_us);
	hold.select(kSecond_us, trajectory, Vector3f(), 0.f);
	hold.select(2 * kSecond_us, trajectory, Vector3f(1.f, 1.f, -1.f), 0.1f);

	// a long time without a setpoint
	const IndiPositionLoop::Setpoint after_minute = hold.select(60 * kSecond_us, trajectory, Vector3f(9.f, 9.f, -9.f), 0.9f);
	EXPECT_TRUE(hold.holding());
	EXPECT_EQ(after_minute.position_m, Vector3f(1.f, 1.f, -1.f));

	// the publisher is back
	trajectory.timestamp_us = 61 * kSecond_us;
	const IndiPositionLoop::Setpoint resumed = hold.select(61 * kSecond_us + 10000, trajectory, Vector3f(9.f, 9.f, -9.f), 0.9f);
	EXPECT_FALSE(hold.holding());
	EXPECT_EQ(resumed.position_m, Vector3f(10.f, 20.f, -30.f));

	// and gone again: a new capture
	const IndiPositionLoop::Setpoint second = hold.select(62 * kSecond_us, trajectory, Vector3f(2.f, 3.f, -4.f), 0.2f);
	EXPECT_EQ(second.position_m, Vector3f(2.f, 3.f, -4.f));
}

TEST(SetpointHoldTest, WithoutASetpointSinceEntryTheEntryPointIsHeld)
{
	SetpointHold hold;
	hold.reset(Vector3f(1.f, 2.f, -3.f), 0.5f);

	const SetpointHold::Trajectory none;
	const IndiPositionLoop::Setpoint setpoint = hold.select(10 * kSecond_us, none, Vector3f(8.f, 8.f, -8.f), 2.f);

	EXPECT_TRUE(hold.holding());
	EXPECT_EQ(setpoint.position_m, Vector3f(1.f, 2.f, -3.f));
	EXPECT_FLOAT_EQ(setpoint.yaw_rad, 0.5f);
}

TEST(SetpointHoldTest, ResetMovesTheHeldPointAndWrapsTheYaw)
{
	SetpointHold hold;
	hold.reset(Vector3f(1.f, 2.f, -3.f), 3.f);

	SetpointHold::Reset reset;
	reset.xy_changed = true;
	reset.delta_xy_m = matrix::Vector2f(5.f, -4.f);
	hold.rebase(reset);
	EXPECT_EQ(hold.select(kSecond_us, SetpointHold::Trajectory(), Vector3f(), 0.f).position_m, Vector3f(6.f, -2.f, -3.f));

	reset = SetpointHold::Reset();
	reset.z_changed = true;
	reset.delta_z_m = -2.f;
	hold.rebase(reset);
	EXPECT_EQ(hold.select(kSecond_us, SetpointHold::Trajectory(), Vector3f(), 0.f).position_m, Vector3f(6.f, -2.f, -5.f));

	reset = SetpointHold::Reset();
	reset.heading_changed = true;
	reset.delta_heading_rad = 0.5f;
	hold.rebase(reset);
	EXPECT_NEAR(hold.select(kSecond_us, SetpointHold::Trajectory(), Vector3f(), 0.f).yaw_rad, 3.5f - 2.f * M_PI_F, 1e-5f);

	// a counter that did not change leaves the point alone
	reset = SetpointHold::Reset();
	reset.delta_xy_m = matrix::Vector2f(9.f, 9.f);
	reset.delta_z_m = 9.f;
	reset.delta_heading_rad = 9.f;
	hold.rebase(reset);
	EXPECT_EQ(hold.select(kSecond_us, SetpointHold::Trajectory(), Vector3f(), 0.f).position_m, Vector3f(6.f, -2.f, -5.f));
}

TEST(SetpointHoldTest, ResetMovesOnlyASetpointOlderThanTheEstimate)
{
	SetpointHold::Reset reset;
	reset.xy_changed = true;
	reset.z_changed = true;
	reset.heading_changed = true;
	reset.delta_xy_m = matrix::Vector2f(5.f, -4.f);
	reset.delta_z_m = -2.f;
	reset.delta_heading_rad = 0.1f;
	reset.local_position_timestamp_us = kSecond_us;

	SetpointHold::Trajectory older = trajectoryAt(kSecond_us - 1);
	SetpointHold::rebase(reset, older);
	EXPECT_EQ(older.position_m, Vector3f(15.f, 16.f, -32.f));
	EXPECT_FLOAT_EQ(older.yaw_rad, 0.8f);
	EXPECT_EQ(older.velocity_m_s, Vector3f(1.f, 2.f, 3.f));

	SetpointHold::Trajectory newer = trajectoryAt(kSecond_us);
	SetpointHold::rebase(reset, newer);
	EXPECT_EQ(newer.position_m, Vector3f(10.f, 20.f, -30.f));
	EXPECT_FLOAT_EQ(newer.yaw_rad, 0.7f);

	// no yaw in the setpoint stays none
	SetpointHold::Trajectory no_yaw = trajectoryAt(kSecond_us - 1);
	no_yaw.yaw_rad = NAN;
	SetpointHold::rebase(reset, no_yaw);
	EXPECT_FALSE(PX4_ISFINITE(no_yaw.yaw_rad));
}

TEST(SetpointHoldTest, UsableSetpointNeedsEveryAxisAndXyPairs)
{
	const float nan = NAN;
	SetpointHold::Trajectory trajectory = trajectoryAt(kSecond_us);
	EXPECT_TRUE(SetpointHold::isUsable(trajectory));

	// position only, velocity only, acceleration only on all axes
	trajectory.velocity_m_s = Vector3f(nan, nan, nan);
	trajectory.acceleration_m_s2 = Vector3f(nan, nan, nan);
	EXPECT_TRUE(SetpointHold::isUsable(trajectory));

	trajectory = trajectoryAt(kSecond_us);
	trajectory.position_m = Vector3f(nan, nan, nan);
	trajectory.acceleration_m_s2 = Vector3f(nan, nan, nan);
	EXPECT_TRUE(SetpointHold::isUsable(trajectory));

	// all NaN, one axis without anything, xy not in pairs
	trajectory.velocity_m_s = Vector3f(nan, nan, nan);
	EXPECT_FALSE(SetpointHold::isUsable(trajectory));

	trajectory = trajectoryAt(kSecond_us);
	trajectory.position_m(2) = nan;
	trajectory.velocity_m_s(2) = nan;
	trajectory.acceleration_m_s2(2) = nan;
	EXPECT_FALSE(SetpointHold::isUsable(trajectory));

	trajectory = trajectoryAt(kSecond_us);
	trajectory.position_m(1) = nan;
	EXPECT_FALSE(SetpointHold::isUsable(trajectory));
}

TEST(SetpointHoldTest, FreshSetpointThatCannotBeUsedHoldsAtTheEstimate)
{
	SetpointHold hold;
	hold.reset(Vector3f(), 0.f);
	hold.select(kSecond_us, trajectoryAt(kSecond_us), Vector3f(), 0.f);
	EXPECT_FALSE(hold.holding());

	// fresh, but nothing in it: captured at the estimate of that cycle, once
	SetpointHold::Trajectory unusable = trajectoryAt(kSecond_us + 100000);
	unusable.position_m = Vector3f(NAN, NAN, NAN);
	unusable.velocity_m_s = Vector3f(NAN, NAN, NAN);
	unusable.acceleration_m_s2 = Vector3f(NAN, NAN, NAN);
	const IndiPositionLoop::Setpoint first = hold.select(kSecond_us + 110000, unusable, Vector3f(4.f, 5.f, -6.f), 0.4f);
	EXPECT_TRUE(hold.holding());
	EXPECT_EQ(first.position_m, Vector3f(4.f, 5.f, -6.f));
	EXPECT_EQ(first.velocity_m_s, Vector3f());
	EXPECT_FLOAT_EQ(first.yaw_rad, 0.4f);

	unusable.timestamp_us = kSecond_us + 200000;
	const IndiPositionLoop::Setpoint later = hold.select(kSecond_us + 210000, unusable, Vector3f(8.f, 8.f, -8.f), 1.f);
	EXPECT_EQ(later.position_m, Vector3f(4.f, 5.f, -6.f));

	// a usable setpoint is followed again
	const IndiPositionLoop::Setpoint resumed = hold.select(kSecond_us + 310000, trajectoryAt(kSecond_us + 300000),
			Vector3f(8.f, 8.f, -8.f), 1.f);
	EXPECT_FALSE(hold.holding());
	EXPECT_EQ(resumed.position_m, Vector3f(10.f, 20.f, -30.f));
}

namespace
{

SetpointHold::Trajectory unusableTrajectoryAt(uint64_t timestamp_us)
{
	SetpointHold::Trajectory trajectory = trajectoryAt(timestamp_us);
	trajectory.position_m = Vector3f(NAN, NAN, NAN);
	trajectory.velocity_m_s = Vector3f(NAN, NAN, NAN);
	trajectory.acceleration_m_s2 = Vector3f(NAN, NAN, NAN);
	return trajectory;
}

} // namespace

TEST(SetpointHoldTest, AxesWithoutEstimateAtTheEdgeAreNotCapturedAndTheOthersAre)
{
	SetpointHold hold;
	hold.reset(Vector3f(1.f, 2.f, -3.f), 0.5f);
	hold.select(kSecond_us, trajectoryAt(kSecond_us), Vector3f(), 0.f);

	const IndiPositionLoop::Setpoint edge = hold.select(kSecond_us + 110000, unusableTrajectoryAt(kSecond_us + 100000),
						Vector3f(NAN, NAN, -6.f), 0.4f);
	EXPECT_TRUE(hold.holding());
	EXPECT_TRUE(std::isnan(edge.position_m(0)));
	EXPECT_TRUE(std::isnan(edge.position_m(1)));
	EXPECT_FLOAT_EQ(edge.position_m(2), -6.f);
	EXPECT_FLOAT_EQ(edge.yaw_rad, 0.4f);
}

TEST(SetpointHoldTest, MissingAxisIsCapturedOnceWhenTheEstimateReturns)
{
	SetpointHold hold;
	hold.reset(Vector3f(1.f, 2.f, -3.f), 0.5f);
	hold.select(kSecond_us, trajectoryAt(kSecond_us), Vector3f(), 0.f);
	const SetpointHold::Trajectory unusable = unusableTrajectoryAt(kSecond_us + 100000);
	hold.select(kSecond_us + 110000, unusable, Vector3f(NAN, NAN, -6.f), 0.4f);

	const IndiPositionLoop::Setpoint back = hold.select(kSecond_us + 120000, unusable, Vector3f(4.f, 5.f, -9.f), 0.9f);
	EXPECT_EQ(back.position_m, Vector3f(4.f, 5.f, -6.f));
	EXPECT_FLOAT_EQ(back.yaw_rad, 0.4f);

	const IndiPositionLoop::Setpoint later = hold.select(kSecond_us + 130000, unusable, Vector3f(7.f, 8.f, -9.f), 0.9f);
	EXPECT_EQ(later.position_m, Vector3f(4.f, 5.f, -6.f));
}

TEST(SetpointHoldTest, MissingYawIsCapturedOnceWhenTheEstimateReturns)
{
	SetpointHold hold;
	hold.reset(Vector3f(1.f, 2.f, -3.f), 0.5f);
	hold.select(kSecond_us, trajectoryAt(kSecond_us), Vector3f(), 0.f);
	const SetpointHold::Trajectory unusable = unusableTrajectoryAt(kSecond_us + 100000);

	const IndiPositionLoop::Setpoint edge = hold.select(kSecond_us + 110000, unusable, Vector3f(4.f, 5.f, -6.f), NAN);
	EXPECT_TRUE(hold.holding());
	EXPECT_TRUE(std::isnan(edge.yaw_rad));
	EXPECT_EQ(edge.position_m, Vector3f(4.f, 5.f, -6.f));

	const IndiPositionLoop::Setpoint back = hold.select(kSecond_us + 120000, unusable, Vector3f(4.f, 5.f, -6.f), 0.4f);
	EXPECT_FLOAT_EQ(back.yaw_rad, 0.4f);

	const IndiPositionLoop::Setpoint later = hold.select(kSecond_us + 130000, unusable, Vector3f(4.f, 5.f, -6.f), 1.f);
	EXPECT_FLOAT_EQ(later.yaw_rad, 0.4f);
}

TEST(SetpointHoldTest, ResetKeepsAMissingAxisMissing)
{
	SetpointHold hold;
	hold.reset(Vector3f(1.f, 2.f, -3.f), 0.5f);
	hold.select(kSecond_us, trajectoryAt(kSecond_us), Vector3f(), 0.f);
	hold.select(kSecond_us + 110000, unusableTrajectoryAt(kSecond_us + 100000), Vector3f(NAN, NAN, -6.f), NAN);

	SetpointHold::Reset reset;
	reset.delta_xy_m = Vector2f(1.f, 1.f);
	reset.delta_z_m = 2.f;
	reset.delta_heading_rad = 0.1f;
	reset.xy_changed = reset.z_changed = reset.heading_changed = true;
	hold.rebase(reset);

	const IndiPositionLoop::Setpoint held = hold.select(kSecond_us + 120000, unusableTrajectoryAt(kSecond_us + 100000),
						Vector3f(NAN, NAN, NAN), NAN);
	EXPECT_TRUE(std::isnan(held.position_m(0)));
	EXPECT_FLOAT_EQ(held.position_m(2), -4.f);
	EXPECT_TRUE(std::isnan(held.yaw_rad));
}

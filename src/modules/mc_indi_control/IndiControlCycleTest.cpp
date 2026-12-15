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
 * @file IndiControlCycleTest.cpp
 *
 * Unit tests for the control chain of the mode: entry without a step, hold of the entry point, attitude reset,
 * a missing rotor speed measurement of one or of every motor, and the check of the position loop configuration.
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-IndiControlCycle
 */

#include <gtest/gtest.h>

#include <math.h>

#include "IndiControlCycle.hpp"

using namespace matrix;

namespace
{

constexpr float kGravity = 9.81f;
constexpr float kRateDt_s = 0.002f;
constexpr float kPositionDt_s = 0.01f;
constexpr uint64_t kStart_us = 10000000;

// quadrotor X, columns as the stock effectiveness of rotors: moment = ct * position x axis - ct * km * axis
class QuadEffectiveness : public ActuatorEffectiveness
{
public:
	bool getEffectivenessMatrix(Configuration &configuration, EffectivenessUpdateReason) override
	{
		const float px[4] {0.174f, -0.174f, 0.174f, -0.174f};
		const float py[4] {0.174f, -0.174f, -0.174f, 0.174f};
		const float km[4] {0.05f, 0.05f, -0.05f, -0.05f};
		const float ct = 6.5f;

		for (int i = 0; i < 4; i++) {
			const Vector3f axis(0.f, 0.f, -1.f);
			const Vector3f moment = ct * Vector3f(px[i], py[i], 0.f).cross(axis) - ct * km[i] * axis;

			for (int j = 0; j < 3; j++) {
				configuration.effectiveness_matrices[0](j, i) = moment(j);
			}

			configuration.effectiveness_matrices[0](5, i) = -ct;
		}

		configuration.num_actuators[(int)ActuatorType::MOTORS] = 4;
		configuration.num_actuators_matrix[0] = 4;
		return true;
	}

	const char *name() const override { return "Quad"; }
};

float maxAbs(const IndiAllocator::Vector4f &v)
{
	return fmaxf(fmaxf(fabsf(v(0)), fabsf(v(1))), fmaxf(fabsf(v(2)), fabsf(v(3))));
}

class IndiControlCycleTest : public ::testing::Test
{
public:
	void SetUp() override
	{
		QuadEffectiveness effectiveness;
		ASSERT_TRUE(cycle.allocator().configure(effectiveness, 0));
		// the entry jerk limit is out of reach, the position loop is tested on its own
		IndiPositionLoop::Config position_config;
		position_config.entry_jerk_limit_m_s3 = 1e6f;
		ASSERT_TRUE(cycle.setPositionConfig(position_config));
		cycle.setRateConfig(IndiRateLoop::Config());

		// motor state at which the collective thrust is the hover thrust of the default configuration
		IndiAllocator::Vector4f probe;
		probe.setAll(0.5f);
		const IndiAllocator::Vector4f control_at_probe = cycle.allocator().effectiveness() * probe;
		const float collective_at_probe = -control_at_probe(3);
		hover_u = probe * (0.5f / collective_at_probe);
	}

	IndiControlCycle::EntryState entryState(const Quatf &q) const
	{
		IndiControlCycle::EntryState state;
		state.now_us = kStart_us;
		state.q = q;
		state.position_m = Vector3f(1.f, 2.f, -3.f);
		state.specific_force_body_m_s2 = q.rotateVectorInverse(Vector3f(0.f, 0.f, -kGravity));
		state.u_meas = hover_u;
		state.dt_s = kRateDt_s;
		return state;
	}

	IndiControlCycle::RateInput rateInput(const Quatf &q) const
	{
		IndiControlCycle::RateInput input;
		input.q = q;
		input.u_meas = hover_u;

		for (bool &usable : input.rpm_usable) {
			usable = true;
		}

		input.dt_s = kRateDt_s;
		return input;
	}

	IndiControlCycle::PositionInput positionInput(uint64_t now_us, const Quatf &q,
			const Vector3f &position_m = Vector3f(1.f, 2.f, -3.f)) const
	{
		IndiControlCycle::PositionInput input;
		input.now_us = now_us;
		input.position_m = position_m;
		input.velocity_m_s = Vector3f();
		input.q = q;
		input.specific_force_body_m_s2 = q.rotateVectorInverse(Vector3f(0.f, 0.f, -kGravity));
		input.dt_s = kPositionDt_s;
		return input;
	}

	// 0.5 s of cycles at rest: gyro cycles with a position update every fifth one
	float maxCommandStep(const Quatf &q, int cycles = 250)
	{
		float max_step = 0.f;

		for (int i = 0; i < cycles; i++) {
			const uint64_t now_us = kStart_us + (uint64_t)((i + 1) * kRateDt_s * 1e6f);

			if (i % 5 == 0) {
				cycle.updatePosition(positionInput(now_us, q));
			}

			const IndiControlCycle::RateOutput output = cycle.updateRate(rateInput(q));
			max_step = fmaxf(max_step, maxAbs(output.allocation.u_cmd - hover_u));
		}

		return max_step;
	}

	struct Settled {
		float max_acceleration_setpoint_m_s2{0.f};
		float max_rate_setpoint_rad_s{0.f};
	};

	// position cycles at rest at the given estimate, with the rate loop in between
	Settled positionCycles(const Quatf &q, const Vector3f &position_m, int cycles = 50)
	{
		Settled settled;

		for (int i = 0; i < cycles; i++) {
			const uint64_t now_us = kStart_us + (uint64_t)((i + 1) * kRateDt_s * 1e6f);

			if (i % 5 == 0) {
				const IndiPositionLoop::Output output = cycle.updatePosition(positionInput(now_us, q, position_m));
				settled.max_acceleration_setpoint_m_s2 = fmaxf(settled.max_acceleration_setpoint_m_s2,
						output.acceleration_setpoint_m_s2.norm());
			}

			settled.max_rate_setpoint_rad_s = fmaxf(settled.max_rate_setpoint_rad_s,
								cycle.updateRate(rateInput(q)).rate.rate_setpoint_rad_s.norm());
		}

		return settled;
	}

	// motor 1 delivers 70 % of the command it was sent at the hover state
	IndiAllocator::Vector4f flyWithWeakMotor(const Quatf &q, int cycles = 1500)
	{
		cycle.enter(entryState(q));
		IndiAllocator::Vector4f u_meas = hover_u;
		u_meas(1) *= 0.7f;

		for (int k = 0; k < cycles; k++) {
			if (k % 5 == 0) {
				cycle.updatePosition(positionInput(kStart_us + (uint64_t)((k + 1) * kRateDt_s * 1e6f), q));
			}

			IndiControlCycle::RateInput input = rateInput(q);
			input.u_meas = u_meas;
			input.omega_rad_s = Vector3f(1.5f, -1.2f, 0.f);
			cycle.updateRate(input);
		}

		return u_meas;
	}

	IndiControlCycle cycle;
	IndiAllocator::Vector4f hover_u;
};

} // namespace

TEST(EntryEstimatesTest, OnlyRecentFiniteEstimatesAreUsable)
{
	EntryEstimates good;
	good.now_us = 5000000;
	good.acceleration_timestamp_us = 4990000;
	good.specific_force_body_m_s2 = Vector3f(0.f, 0.f, -9.8f);
	good.attitude_timestamp_us = 4995000;
	good.rotor_valid = good.geometry_valid = true;
	good.xy_valid = good.z_valid = good.v_xy_valid = good.v_z_valid = true;
	ASSERT_TRUE(entryEstimatesUsable(good));

	EntryEstimates bad = good;
	bad.acceleration_timestamp_us = 0; // never published: a zero force would seed the filters at free fall
	EXPECT_FALSE(entryEstimatesUsable(bad));

	bad = good;
	bad.acceleration_timestamp_us = 4800000; // 200 ms old
	EXPECT_FALSE(entryEstimatesUsable(bad));

	bad = good;
	bad.attitude_timestamp_us = 4800000;
	EXPECT_FALSE(entryEstimatesUsable(bad));

	bad = good;
	bad.attitude_timestamp_us = 0;
	EXPECT_FALSE(entryEstimatesUsable(bad));

	bad = good;
	bad.specific_force_body_m_s2(2) = NAN; // only the first component was checked before
	EXPECT_FALSE(entryEstimatesUsable(bad));

	bad = good;
	bad.q = Quatf(0.f, 0.f, 0.f, 0.f);
	EXPECT_FALSE(entryEstimatesUsable(bad));

	for (int field = 0; field < 4; field++) {
		bad = good;
		(field == 0 ? bad.xy_valid : field == 1 ? bad.z_valid : field == 2 ? bad.v_xy_valid : bad.v_z_valid) = false;
		EXPECT_FALSE(entryEstimatesUsable(bad)) << field;
	}
}

TEST(EntryEstimatesTest, SampleNewerThanNowIsAsFreshAsOneTakenNow)
{
	EntryEstimates good;
	good.now_us = 5000000;
	good.acceleration_timestamp_us = 5000300;
	good.attitude_timestamp_us = 5000100;
	good.rotor_valid = good.geometry_valid = true;
	good.xy_valid = good.z_valid = good.v_xy_valid = good.v_z_valid = true;
	EXPECT_TRUE(entryEstimatesUsable(good));
}

TEST(EntryEstimatesTest, RotorSpeedGeometryAndRateMustBeValid)
{
	EntryEstimates good;
	good.now_us = 5000000;
	good.acceleration_timestamp_us = 4990000;
	good.attitude_timestamp_us = 4995000;
	good.rotor_valid = good.geometry_valid = true;
	good.xy_valid = good.z_valid = good.v_xy_valid = good.v_z_valid = true;
	ASSERT_TRUE(entryEstimatesUsable(good));

	EntryEstimates bad = good;
	bad.rotor_valid = false;
	EXPECT_FALSE(entryEstimatesUsable(bad));

	bad = good;
	bad.geometry_valid = false;
	EXPECT_FALSE(entryEstimatesUsable(bad));

	for (int axis = 0; axis < 3; axis++) {
		bad = good;
		bad.omega_rad_s(axis) = NAN;
		EXPECT_FALSE(entryEstimatesUsable(bad)) << axis;
	}

	// a fast or tilted vehicle is the business of the entry bound, not of the estimates
	bad = good;
	bad.omega_rad_s = Vector3f(5.f, 0.f, 0.f);
	EXPECT_TRUE(entryEstimatesUsable(bad));
}

TEST(WaitTimeoutTest, ExpiresOnlyAfterTheWindowOfAnUnbrokenWait)
{
	constexpr uint64_t kWindow_us = 100000;
	WaitTimeout wait;

	EXPECT_FALSE(wait.expired(false, 1000000, kWindow_us));
	EXPECT_FALSE(wait.expired(true, 2000000, kWindow_us)) << "the wait starts here";
	EXPECT_FALSE(wait.expired(true, 2000000 + kWindow_us, kWindow_us)) << "exactly the window";
	EXPECT_TRUE(wait.expired(true, 2000000 + kWindow_us + 1, kWindow_us));
	EXPECT_TRUE(wait.expired(true, 3000000, kWindow_us)) << "stays expired while the wait goes on";

	EXPECT_FALSE(wait.expired(false, 3010000, kWindow_us)) << "the end of the wait clears it";
	EXPECT_FALSE(wait.expired(true, 3020000, kWindow_us)) << "a new wait starts from zero";
	EXPECT_FALSE(wait.expired(true, 3020000 + kWindow_us, kWindow_us));
	EXPECT_TRUE(wait.expired(true, 3020000 + kWindow_us + 1, kWindow_us));
}

namespace
{

EntryEstimates flyingEstimates()
{
	EntryEstimates estimates;
	estimates.now_us = 5000000;
	estimates.acceleration_timestamp_us = 4990000;
	estimates.specific_force_body_m_s2 = Vector3f(0.f, 0.f, -9.8f);
	estimates.attitude_timestamp_us = 4995000;
	estimates.rotor_valid = estimates.geometry_valid = true;
	estimates.xy_valid = estimates.z_valid = estimates.v_xy_valid = estimates.v_z_valid = true;
	return estimates;
}

} // namespace

TEST(EntryPermittedTest, RefusesAVehicleOutsideTheTiltAndRateBoundOrOnTheGround)
{
	EntryEstimates estimates = flyingEstimates();
	EXPECT_TRUE(entryPermitted(estimates, false));
	EXPECT_FALSE(entryPermitted(estimates, true)) << "landed";

	EntryEstimates tilted = estimates;
	tilted.q = Quatf(AxisAnglef(Vector3f(1.f, 0.f, 0.f), math::radians(90.f)));
	EXPECT_FALSE(entryPermitted(tilted, false)) << "90 deg of tilt";

	EntryEstimates fast = estimates;
	fast.omega_rad_s = Vector3f(0.f, 2.f, 0.f);
	EXPECT_FALSE(entryPermitted(fast, false)) << "2 rad/s";

	EntryEstimates stale = estimates;
	stale.attitude_timestamp_us = 4700000;
	EXPECT_FALSE(entryPermitted(stale, false)) << "300 ms old attitude";
}

TEST(EntryPermittedTest, AcceptsTheSameEntryAgainAfterTheActuatorsWereKilledInTheAir)
{
	// nothing in the decision depends on an earlier entry: a vehicle in the air within the bound is accepted again
	EntryEstimates estimates = flyingEstimates();
	estimates.q = Quatf(AxisAnglef(Vector3f(0.f, 1.f, 0.f), math::radians(15.f)));
	estimates.omega_rad_s = Vector3f(0.3f, -0.2f, 0.4f);
	EXPECT_TRUE(entryPermitted(estimates, false));
	EXPECT_TRUE(entryPermitted(estimates, false));
}

TEST(SamplePeriodTest, IsTheTimeBetweenSamplesAlsoWhenNothingUsedTheEarlierOnes)
{
	SamplePeriod period;
	EXPECT_FLOAT_EQ(period.update(1000000, 0.0001f, 0.02f), 0.02f) << "first sample";

	// 1 kHz gyro samples taken while the mode was inactive
	for (uint64_t t = 1001000; t < 1100000; t += 1000) {
		period.update(t, 0.0001f, 0.02f);
	}

	EXPECT_NEAR(period.update(1100000, 0.0001f, 0.02f), 0.001f, 1e-6f) << "first sample the mode uses";
	EXPECT_FLOAT_EQ(period.update(1100010, 0.0001f, 0.02f), 0.0001f) << "limited below";
	EXPECT_FLOAT_EQ(period.update(1200000, 0.0001f, 0.02f), 0.02f) << "limited above";
}

TEST(EntryBoundTest, InactiveModeIsOfferedOnlyWithinTheTiltAndRateBound)
{
	const Quatf level;
	const Vector3f at_rest;
	EXPECT_TRUE(entryAllowedAtAttitudeAndRate(false, level, at_rest));

	const Vector3f tilt_axes[3] {Vector3f(1.f, 0.f, 0.f), Vector3f(0.f, 1.f, 0.f), Vector3f(1.f, 1.f, 0.f).normalized()};

	for (const Vector3f &axis : tilt_axes) {
		EXPECT_TRUE(entryAllowedAtAttitudeAndRate(false, Quatf(AxisAnglef(axis, math::radians(19.5f))), at_rest))
				<< "just below the tilt bound";
		EXPECT_FALSE(entryAllowedAtAttitudeAndRate(false, Quatf(AxisAnglef(axis, math::radians(20.5f))), at_rest))
				<< "just above the tilt bound";
		EXPECT_FALSE(entryAllowedAtAttitudeAndRate(false, Quatf(AxisAnglef(axis, math::radians(170.f))), at_rest))
				<< "upside down";
	}

	// heading does not count as tilt
	EXPECT_TRUE(entryAllowedAtAttitudeAndRate(false, Quatf(AxisAnglef(Vector3f(0.f, 0.f, 1.f), math::radians(120.f))), at_rest));

	EXPECT_TRUE(entryAllowedAtAttitudeAndRate(false, level, Vector3f(0.f, 0.f, 0.99f))) << "just below the rate bound";
	EXPECT_FALSE(entryAllowedAtAttitudeAndRate(false, level, Vector3f(0.f, 0.f, 1.01f))) << "just above the rate bound";

	// the bound is on the norm: each axis is below it
	EXPECT_FALSE(entryAllowedAtAttitudeAndRate(false, level, Vector3f(0.6f, 0.6f, 0.6f)));

	EXPECT_FALSE(entryAllowedAtAttitudeAndRate(false, level, Vector3f(0.f, NAN, 0.f)));
	EXPECT_FALSE(entryAllowedAtAttitudeAndRate(false, Quatf(0.f, 0.f, 0.f, 0.f), at_rest));
}

TEST(EntryBoundTest, ActiveModeIsNeverRefusedForTiltOrRate)
{
	const Quatf tilted(AxisAnglef(Vector3f(1.f, 0.f, 0.f), math::radians(60.f)));
	EXPECT_TRUE(entryAllowedAtAttitudeAndRate(true, tilted, Vector3f(3.f, 0.f, 0.f)));
	EXPECT_TRUE(entryAllowedAtAttitudeAndRate(true, Quatf(AxisAnglef(Vector3f(1.f, 0.f, 0.f), math::radians(170.f))), Vector3f()));
}

TEST_F(IndiControlCycleTest, SetpointPublishedBeforeEntryIsNotFollowed)
{
	const Quatf q;
	cycle.enter(entryState(q));

	IndiControlCycle::PositionInput input = positionInput(kStart_us + 10000, q);
	input.trajectory.timestamp_us = kStart_us - 5000; // published by the previous mode
	input.trajectory.position_m = Vector3f(11.f, 2.f, -3.f);
	cycle.updatePosition(input);
	EXPECT_TRUE(cycle.holdingSetpoint());

	input = positionInput(kStart_us + 20000, q);
	input.trajectory.timestamp_us = kStart_us + 15000;
	input.trajectory.position_m = Vector3f(11.f, 2.f, -3.f);
	cycle.updatePosition(input);
	EXPECT_FALSE(cycle.holdingSetpoint());
}

TEST_F(IndiControlCycleTest, EntryInHoverDoesNotStepTheMotorCommand)
{
	// yawed and slightly tilted, so that an attitude setpoint left at its default shows
	const Quatf q(Eulerf(0.05f, -0.04f, 0.9f));
	cycle.enter(entryState(q));

	// the first cycle, before the first position update
	const IndiControlCycle::RateOutput first = cycle.updateRate(rateInput(q));
	EXPECT_LT(maxAbs(first.allocation.u_cmd - hover_u), 1e-3f);
	EXPECT_LT(first.rate.rate_setpoint_rad_s.norm(), 1e-3f);
	EXPECT_NEAR(first.thrust_z_increment, 0.f, 1e-3f);

	// the holding position loop then keeps the command within the noise of the filters
	EXPECT_TRUE(cycle.holdingSetpoint());
	EXPECT_LT(maxCommandStep(q), 0.02f);
}

TEST_F(IndiControlCycleTest, AttitudeResetMovesTheHeldSetpointWithTheEstimate)
{
	const Quatf q(Eulerf(0.f, 0.f, 0.3f));
	cycle.enter(entryState(q));
	maxCommandStep(q, 50);

	// the estimate jumps by 30 degrees of yaw, the setpoint is older than the new estimate
	const Quatf delta_q(Eulerf(0.f, 0.f, math::radians(30.f)));
	const Quatf q_reset = delta_q * q;
	cycle.onAttitudeReset(delta_q, kStart_us + 10000000);

	float max_rate_setpoint = 0.f;

	for (int i = 0; i < 20; i++) {
		max_rate_setpoint = fmaxf(max_rate_setpoint, cycle.updateRate(rateInput(q_reset)).rate.rate_setpoint_rad_s.norm());
	}

	EXPECT_LT(max_rate_setpoint, 0.05f);
}

TEST_F(IndiControlCycleTest, HeadingResetDoesNotMoveTheHoldAtTheNextPositionCycle)
{
	const Quatf q(Eulerf(0.f, 0.f, 0.3f));
	cycle.enter(entryState(q));
	positionCycles(q, Vector3f(1.f, 2.f, -3.f), 50);

	// attitude and heading of the estimate jump together
	const Quatf delta_q(Eulerf(0.f, 0.f, math::radians(30.f)));
	const Quatf q_reset = delta_q * q;
	SetpointHold::Reset reset;
	reset.heading_changed = true;
	reset.delta_heading_rad = math::radians(30.f);
	reset.local_position_timestamp_us = kStart_us + 10000000;
	cycle.onAttitudeReset(delta_q, kStart_us + 10000000);
	cycle.onLocalPositionReset(reset);

	const Settled settled = positionCycles(q_reset, Vector3f(1.f, 2.f, -3.f));
	EXPECT_LT(settled.max_rate_setpoint_rad_s, 0.05f);
	EXPECT_LT(settled.max_acceleration_setpoint_m_s2, 0.05f);
}

TEST_F(IndiControlCycleTest, XyResetDoesNotMoveTheHoldAtTheNextPositionCycle)
{
	const Quatf q(Eulerf(0.f, 0.f, 0.3f));
	cycle.enter(entryState(q));
	positionCycles(q, Vector3f(1.f, 2.f, -3.f), 50);

	SetpointHold::Reset reset;
	reset.xy_changed = true;
	reset.delta_xy_m = matrix::Vector2f(5.f, -4.f);
	reset.local_position_timestamp_us = kStart_us + 10000000;
	cycle.onLocalPositionReset(reset);

	const Settled settled = positionCycles(q, Vector3f(6.f, -2.f, -3.f));
	EXPECT_LT(settled.max_rate_setpoint_rad_s, 0.05f);
	EXPECT_LT(settled.max_acceleration_setpoint_m_s2, 0.05f);
}

TEST_F(IndiControlCycleTest, ZResetDoesNotMoveTheHoldAtTheNextPositionCycle)
{
	const Quatf q(Eulerf(0.f, 0.f, 0.3f));
	cycle.enter(entryState(q));
	positionCycles(q, Vector3f(1.f, 2.f, -3.f), 50);

	SetpointHold::Reset reset;
	reset.z_changed = true;
	reset.delta_z_m = -2.f;
	reset.local_position_timestamp_us = kStart_us + 10000000;
	cycle.onLocalPositionReset(reset);

	const Settled settled = positionCycles(q, Vector3f(1.f, 2.f, -5.f));
	EXPECT_LT(settled.max_rate_setpoint_rad_s, 0.05f);
	EXPECT_LT(settled.max_acceleration_setpoint_m_s2, 0.05f);
}

TEST_F(IndiControlCycleTest, AttitudeResetOlderThanTheSetpointIsNotApplied)
{
	const Quatf q(Eulerf(0.f, 0.f, 0.3f));
	cycle.enter(entryState(q));
	cycle.updatePosition(positionInput(kStart_us + 100000, q));

	// the setpoint was generated after the estimate that carries the reset: it is already in the new frame
	const Quatf delta_q(Eulerf(0.f, 0.f, math::radians(30.f)));
	cycle.onAttitudeReset(delta_q, kStart_us + 50000);

	float max_rate_setpoint = 0.f;

	for (int i = 0; i < 20; i++) {
		max_rate_setpoint = fmaxf(max_rate_setpoint, cycle.updateRate(rateInput(q)).rate.rate_setpoint_rad_s.norm());
	}

	EXPECT_LT(max_rate_setpoint, 0.05f);
}

TEST_F(IndiControlCycleTest, MissingRotorMeasurementKeepsTheLastCommand)
{
	// a command with roll and pitch torque, so that a state taken as zero shows
	const Quatf q;
	IndiControlCycle::EntryState state = entryState(q);
	const float offset[4] {0.05f, -0.05f, 0.05f, -0.05f};
	state.u_meas = hover_u;

	for (int i = 0; i < 4; i++) {
		state.u_meas(i) += offset[i];
	}

	cycle.enter(state);
	IndiControlCycle::RateInput input = rateInput(q);
	input.u_meas = state.u_meas;
	cycle.updateRate(input);

	input.u_meas = IndiAllocator::Vector4f();

	for (bool &usable : input.rpm_usable) {
		usable = false;
	}

	const IndiControlCycle::RateOutput output = cycle.updateRate(input);

	EXPECT_FALSE(output.allocation.valid);
	EXPECT_LT(maxAbs(output.allocation.u_cmd - state.u_meas), 0.02f);
}

TEST_F(IndiControlCycleTest, FreshSetpointIsFollowedAndAStaleOneHolds)
{
	const Quatf q;
	cycle.enter(entryState(q));

	IndiControlCycle::PositionInput input = positionInput(kStart_us + 100000, q);
	input.trajectory.timestamp_us = kStart_us + 90000;
	input.trajectory.position_m = Vector3f(1.f, 2.f, -3.f);
	cycle.updatePosition(input);
	EXPECT_FALSE(cycle.holdingSetpoint());

	input.now_us = kStart_us + 600000;
	cycle.updatePosition(input);
	EXPECT_TRUE(cycle.holdingSetpoint());
}

TEST_F(IndiControlCycleTest, AccelerationSetpointIsNaNUntilThePositionLoopHasRun)
{
	const Quatf q;
	cycle.enter(entryState(q));
	EXPECT_FALSE(cycle.accelerationSetpoint().isAllFinite());

	IndiControlCycle::PositionInput input = positionInput(kStart_us + 100000, q);
	input.trajectory.timestamp_us = kStart_us + 90000;
	input.trajectory.position_m = Vector3f(31.f, 2.f, -3.f);
	const IndiPositionLoop::Output output = cycle.updatePosition(input);
	EXPECT_TRUE(cycle.accelerationSetpoint().isAllFinite());
	EXPECT_NEAR((cycle.accelerationSetpoint() - output.acceleration_setpoint_m_s2).norm(), 0.f, 1e-6f);

	cycle.enter(entryState(q));
	EXPECT_FALSE(cycle.accelerationSetpoint().isAllFinite());
}

TEST_F(IndiControlCycleTest, ResetClearsTheCommandAndTheAccelerationSetpoint)
{
	const Quatf q;
	cycle.enter(entryState(q));
	positionCycles(q, Vector3f(4.f, 2.f, -3.f));
	ASSERT_GT(maxAbs(cycle.lastCommand()), 0.1f);

	cycle.reset();
	EXPECT_EQ(maxAbs(cycle.lastCommand()), 0.f);
	EXPECT_FALSE(cycle.accelerationSetpoint().isAllFinite());
	EXPECT_TRUE(cycle.holdingSetpoint());
}

TEST_F(IndiControlCycleTest, FreshSetpointWithoutUsableValuesHoldsAtTheEstimate)
{
	const Quatf q;
	cycle.enter(entryState(q));

	// a valid setpoint 30 m away is followed
	IndiControlCycle::PositionInput input = positionInput(kStart_us + 100000, q);
	input.trajectory.timestamp_us = kStart_us + 90000;
	input.trajectory.position_m = Vector3f(31.f, 2.f, -3.f);
	const IndiPositionLoop::Output following = cycle.updatePosition(input);
	EXPECT_FALSE(cycle.holdingSetpoint());
	EXPECT_GT(following.acceleration_setpoint_m_s2(0), 1.f);

	// the publisher keeps sending, but without position, velocity or acceleration; the vehicle is 18 m closer
	input.now_us = kStart_us + 200000;
	input.position_m = Vector3f(19.f, 2.f, -3.f);
	input.trajectory.timestamp_us = kStart_us + 190000;
	input.trajectory.position_m = Vector3f(NAN, NAN, NAN);
	input.trajectory.velocity_m_s = Vector3f(NAN, NAN, NAN);
	input.trajectory.acceleration_m_s2 = Vector3f(NAN, NAN, NAN);
	const IndiPositionLoop::Output holding = cycle.updatePosition(input);

	EXPECT_TRUE(cycle.holdingSetpoint());
	EXPECT_FALSE(holding.held);
	EXPECT_LT(holding.acceleration_setpoint_m_s2.norm(), 0.05f);
}

TEST_F(IndiControlCycleTest, InvalidPositionConfigurationIsRefusedAndThePreviousOneKept)
{
	IndiPositionLoop::Config good;
	good.thrust_max = 0.9f;
	ASSERT_TRUE(cycle.setPositionConfig(good));

	IndiPositionLoop::Config bad = good;
	bad.thrust_min = 0.9f;
	bad.thrust_max = 0.4f;
	EXPECT_FALSE(isValidPositionConfig(bad));
	EXPECT_FALSE(cycle.setPositionConfig(bad));

	// a climb that needs more than the thrust limit: the limit of the first configuration applies
	const Quatf q;
	cycle.enter(entryState(q));
	IndiControlCycle::PositionInput input = positionInput(kStart_us + 10000, q);
	input.trajectory.timestamp_us = kStart_us + 10000;
	input.trajectory.position_m = Vector3f(1.f, 2.f, -50.f);
	IndiPositionLoop::Output output;

	for (int i = 0; i < 50; i++) {
		input.now_us = kStart_us + 10000 + i * 10000;
		input.trajectory.timestamp_us = input.now_us;
		output = cycle.updatePosition(input);
	}

	EXPECT_GT(output.thrust, 0.6f);
	EXPECT_LE(output.thrust, 0.9f + 1e-4f);
}

TEST(IndiControlCycleConfigTest, DefaultsAreValidAndBadValuesAreNot)
{
	EXPECT_TRUE(isValidPositionConfig(IndiPositionLoop::Config()));

	IndiPositionLoop::Config config;
	config.thrust_max = NAN;
	EXPECT_FALSE(isValidPositionConfig(config));

	// hover thrust is 0.5: the minimum has to be below it and the maximum above it
	config = IndiPositionLoop::Config();
	config.thrust_min = 0.6f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.thrust_max = 0.4f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.thrust_max = 1.2f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.thrust_xy_margin = -0.1f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.thrust_xy_margin = NAN;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.velocity_xy_max_m_s = 0.f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.tilt_max_rad = -0.1f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.position_p_gain(1) = -1.f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.entry_jerk_limit_m_s3 = 0.f;
	EXPECT_FALSE(isValidPositionConfig(config));

	config = IndiPositionLoop::Config();
	config.entry_jerk_limit_m_s3 = NAN;
	EXPECT_FALSE(isValidPositionConfig(config));
}

IndiAllocator::Vector4f ones()
{
	IndiAllocator::Vector4f v;
	v.setAll(1.f);
	return v;
}

TEST_F(IndiControlCycleTest, WeakMotorGainIsEstimatedAndRestartedAtTheEntry)
{
	const Quatf q;
	cycle.enter(entryState(q));
	IndiAllocator::Vector4f u_meas = hover_u;
	u_meas(1) *= 0.7f;

	// motor 1 delivers 70 % of the command it was sent at the hover state
	for (int k = 0; k < 1500; k++) {
		if (k % 5 == 0) {
			cycle.updatePosition(positionInput(kStart_us + (uint64_t)((k + 1) * kRateDt_s * 1e6f), q));
		}

		IndiControlCycle::RateInput input = rateInput(q);
		input.u_meas = u_meas;

		for (bool &usable : input.rpm_usable) {
			usable = true;
		}

		cycle.updateRate(input);
	}

	EXPECT_LT(cycle.gain()(1), 0.95f);
	EXPECT_GT(cycle.gain()(1), 0.55f);

	cycle.enter(entryState(q));
	EXPECT_FLOAT_EQ(maxAbs(cycle.gain() - ones()), 0.f);
}

TEST_F(IndiControlCycleTest, GainIsHeldWithoutUsableRpm)
{
	const Quatf q;
	cycle.enter(entryState(q));
	IndiAllocator::Vector4f u_meas = hover_u;
	u_meas(1) *= 0.7f;

	// the rpm of every motor is not usable: the weak motor is not seen
	for (int k = 0; k < 1500; k++) {
		IndiControlCycle::RateInput input = rateInput(q);
		input.u_meas = u_meas;

		for (bool &usable : input.rpm_usable) {
			usable = false;
		}

		cycle.updateRate(input);
	}

	EXPECT_FLOAT_EQ(maxAbs(cycle.gain() - ones()), 0.f);
}

TEST_F(IndiControlCycleTest, ReentryWithinTheKeepWindowKeepsGainsAndOffset)
{
	const Quatf q;
	const IndiAllocator::Vector4f u_meas = flyWithWeakMotor(q);
	const IndiAllocator::Vector4f gain = cycle.gain();
	const Vector3f blend = cycle.actuatorBlend();
	ASSERT_GT(fabsf(gain(1) - 1.f), 0.05f);
	ASSERT_GT(blend.norm(), 5e-3f);

	const uint64_t exit_us = kStart_us + 5000000;
	cycle.retainLearned(exit_us);

	IndiControlCycle::EntryState state = entryState(q);
	state.now_us = exit_us + 2200000;
	state.u_meas = u_meas;
	cycle.enter(state);

	EXPECT_FLOAT_EQ(maxAbs(cycle.gain() - gain), 0.f);
	EXPECT_LT((cycle.actuatorBlend() - blend).norm(), 1e-6f);

	// the weak motor is commanded above the state it has to deliver
	const IndiControlCycle::RateOutput output = cycle.updateRate(rateInput(q));
	EXPECT_NEAR(output.allocation.u_cmd(1) * cycle.gain()(1), output.allocation.u_state(1), 1e-5f);

	// the retained values are used by one entry only
	cycle.enter(state);
	EXPECT_FLOAT_EQ(maxAbs(cycle.gain() - ones()), 0.f);
	EXPECT_LT(cycle.actuatorBlend().norm(), 1e-3f);
}

TEST_F(IndiControlCycleTest, ReentryWithinTheKeepWindowKeepsTheVelocityIntegral)
{
	const Quatf q;
	cycle.enter(entryState(q));
	IndiControlCycle::PositionInput input = positionInput(kStart_us + 10000, q);
	// 0.2 m/s north of the held position, 0.1 m/s east
	input.velocity_m_s = Vector3f(-0.2f, -0.1f, 0.f);

	for (int k = 0; k < 300; k++) {
		input.now_us = kStart_us + 10000 * (k + 1);
		cycle.updatePosition(input);
	}

	const Vector2f integral = cycle.velocityIntegral();
	ASSERT_GT(integral(0), 0.2f);
	ASSERT_GT(integral(1), 0.1f);

	const uint64_t exit_us = kStart_us + 5000000;
	cycle.retainLearned(exit_us);

	IndiControlCycle::EntryState state = entryState(q);
	state.now_us = exit_us + 2200000;
	cycle.enter(state);
	EXPECT_LT((cycle.velocityIntegral() - integral).norm(), 1e-6f);

	// used by one entry only
	cycle.enter(state);
	EXPECT_NEAR(cycle.velocityIntegral().norm(), 0.f, 1e-6f);
}

TEST_F(IndiControlCycleTest, ReentryAfterTheKeepWindowOrADiscardStartsWithoutVelocityIntegral)
{
	const Quatf q;
	cycle.enter(entryState(q));
	IndiControlCycle::PositionInput input = positionInput(kStart_us + 10000, q);
	input.velocity_m_s = Vector3f(-0.2f, -0.1f, 0.f);

	for (int k = 0; k < 300; k++) {
		input.now_us = kStart_us + 10000 * (k + 1);
		cycle.updatePosition(input);
	}

	ASSERT_GT(cycle.velocityIntegral().norm(), 0.2f);
	cycle.retainLearned(kStart_us);

	IndiControlCycle::EntryState state = entryState(q);
	state.now_us = kStart_us + 10100000;
	cycle.enter(state);
	EXPECT_NEAR(cycle.velocityIntegral().norm(), 0.f, 1e-6f);

	for (int k = 0; k < 300; k++) {
		input.now_us = kStart_us + 10000 * (k + 1);
		cycle.updatePosition(input);
	}

	ASSERT_GT(cycle.velocityIntegral().norm(), 0.2f);
	cycle.retainLearned(kStart_us);
	cycle.discardLearned();
	state.now_us = kStart_us + 1000000;
	cycle.enter(state);
	EXPECT_NEAR(cycle.velocityIntegral().norm(), 0.f, 1e-6f);
}

TEST_F(IndiControlCycleTest, LandedClearsTheVelocityIntegral)
{
	const Quatf q;
	cycle.enter(entryState(q));
	IndiControlCycle::PositionInput input = positionInput(kStart_us + 10000, q);
	input.velocity_m_s = Vector3f(-0.2f, -0.1f, 0.f);

	for (int k = 0; k < 300; k++) {
		input.now_us = kStart_us + 10000 * (k + 1);
		cycle.updatePosition(input);
	}

	ASSERT_GT(cycle.velocityIntegral().norm(), 0.2f);

	input.landed = true;
	input.now_us += 10000;
	cycle.updatePosition(input);
	EXPECT_NEAR(cycle.velocityIntegral().norm(), 0.f, 1e-6f);
}

TEST_F(IndiControlCycleTest, NegativeVelocityIntegralGainIsNotAUsableConfiguration)
{
	IndiPositionLoop::Config config;
	EXPECT_TRUE(isValidPositionConfig(config));
	config.velocity_xy_integral_gain = -0.1f;
	EXPECT_FALSE(isValidPositionConfig(config));
	config.velocity_xy_integral_gain = NAN;
	EXPECT_FALSE(isValidPositionConfig(config));
	config.velocity_xy_integral_gain = INFINITY;
	EXPECT_FALSE(isValidPositionConfig(config));
}

TEST_F(IndiControlCycleTest, ReentryJustInsideTheKeepWindowKeepsTheGains)
{
	const Quatf q;
	flyWithWeakMotor(q);
	const IndiAllocator::Vector4f gain = cycle.gain();
	cycle.retainLearned(kStart_us);

	IndiControlCycle::EntryState state = entryState(q);
	state.now_us = kStart_us + 9900000;
	cycle.enter(state);
	EXPECT_FLOAT_EQ(maxAbs(cycle.gain() - gain), 0.f);
}

TEST_F(IndiControlCycleTest, ReentryAfterTheKeepWindowStartsFromUnitGainsAndZeroOffset)
{
	const Quatf q;
	flyWithWeakMotor(q);
	ASSERT_GT(fabsf(cycle.gain()(1) - 1.f), 0.05f);
	cycle.retainLearned(kStart_us);

	IndiControlCycle::EntryState state = entryState(q);
	state.now_us = kStart_us + 10100000;
	cycle.enter(state);
	EXPECT_FLOAT_EQ(maxAbs(cycle.gain() - ones()), 0.f);
	EXPECT_LT(cycle.actuatorBlend().norm(), 1e-3f);
}

TEST_F(IndiControlCycleTest, DiscardedGainsAreNotKeptAtTheReentry)
{
	const Quatf q;
	flyWithWeakMotor(q);
	ASSERT_GT(fabsf(cycle.gain()(1) - 1.f), 0.05f);
	cycle.retainLearned(kStart_us);
	cycle.discardLearned();

	IndiControlCycle::EntryState state = entryState(q);
	state.now_us = kStart_us + 1000000;
	cycle.enter(state);
	EXPECT_FLOAT_EQ(maxAbs(cycle.gain() - ones()), 0.f);
	EXPECT_LT(cycle.actuatorBlend().norm(), 1e-3f);
}

namespace
{

// the part of the state the allocator received that is visible in the control effectiveness
IndiAllocator::Vector4f controlOf(const IndiControlCycle &cycle, const IndiAllocator::Vector4f &u)
{
	return cycle.allocator().effectiveness() * u;
}

}

class IndiControlCycleRotorTest : public IndiControlCycleTest
{
protected:
	// hover with a command pattern that leaves a different state on every motor
	void SetUp() override
	{
		IndiControlCycleTest::SetUp();
		const float offset[4] {0.05f, -0.03f, 0.04f, -0.06f};
		measured = hover_u;

		for (int i = 0; i < 4; i++) {
			measured(i) += offset[i];
		}

		cycle.allocator().setActuatorModel(kModelTimeConstant_s, 0);
		IndiControlCycle::EntryState state = entryState(q);
		state.u_meas = measured;
		cycle.enter(state);
		resetModel();
	}

	// the actuator model of a motor with unit gain, started at the measured state
	void resetModel()
	{
		model_state = measured;
		command_prev = measured;
	}

	// model_state is the state of the cycle that was stepped last: the command sent in the cycle before drives it
	IndiControlCycle::RateOutput step(const IndiAllocator::Vector4f &u_meas, const bool usable[4])
	{
		IndiControlCycle::RateInput input = rateInput(q);
		input.u_meas = u_meas;

		for (int i = 0; i < 4; i++) {
			input.rpm_usable[i] = usable[i];
		}

		model_state += (command_prev - model_state) * (1.f - expf(-kRateDt_s / kModelTimeConstant_s));
		const IndiControlCycle::RateOutput output = cycle.updateRate(input);
		command_prev = output.allocation.u_cmd;
		return output;
	}

	void expectControl(const IndiControlCycle::RateOutput &output, const IndiAllocator::Vector4f &u, float tolerance)
	{
		const IndiAllocator::Vector4f control = controlOf(cycle, u);

		for (int i = 0; i < 3; i++) {
			EXPECT_NEAR(output.allocation.torque_meas[i], control(i), tolerance) << "axis " << i;
		}

		EXPECT_NEAR(output.allocation.thrust_z_meas, control(3), tolerance);
	}

	static constexpr float kModelTimeConstant_s = 0.05f;

	const Quatf q;
	IndiAllocator::Vector4f measured;
	IndiAllocator::Vector4f model_state;
	IndiAllocator::Vector4f command_prev;
};

TEST_F(IndiControlCycleRotorTest, MotorWithoutUsableRpmTakesTheModelledStateOthersStayMeasured)
{
	const bool all[4] {true, true, true, true};
	step(measured, all);

	// motor 1 reports an rpm that is far off and flagged stale; the other motors report a new state
	IndiAllocator::Vector4f u_meas = measured;
	u_meas(0) += 0.02f;
	u_meas(2) -= 0.02f;
	u_meas(3) += 0.01f;
	u_meas(1) = 0.f;
	const bool one_stale[4] {true, false, true, true};

	const IndiControlCycle::RateOutput output = step(u_meas, one_stale);

	IndiAllocator::Vector4f expected = u_meas;
	expected(1) = model_state(1);
	expectControl(output, expected, 1e-5f);
	EXPECT_TRUE(output.allocation.valid);
}

TEST_F(IndiControlCycleRotorTest, StaleMotorStaysModelledForTheWholeLoss)
{
	const bool all[4] {true, true, true, true};
	step(measured, all);
	const bool one_stale[4] {true, true, false, true};

	// the telemetry of motor 2 is lost for 0.5 s and reads zero: the other motors are measured throughout
	for (int k = 0; k < 250; k++) {
		IndiAllocator::Vector4f u_meas = measured;
		u_meas(2) = 0.f;
		const IndiControlCycle::RateOutput output = step(u_meas, one_stale);

		IndiAllocator::Vector4f expected = u_meas;
		expected(2) = model_state(2);
		expectControl(output, expected, 1e-5f);
		EXPECT_TRUE(output.allocation.valid);
	}
}

TEST_F(IndiControlCycleRotorTest, StaleMotorStateFollowsACommandStepWithTheModelTimeConstant)
{
	const bool all[4] {true, true, true, true};
	const bool one_stale[4] {true, true, false, true};
	IndiAllocator::Vector4f u_meas = measured;
	int cycle_count = 0;

	auto positionStep = [&](const Vector3f & position_m) {
		const uint64_t now_us = kStart_us + (uint64_t)((cycle_count + 1) * kRateDt_s * 1e6f);
		cycle.updatePosition(positionInput(now_us, q, position_m));
	};

	for (; cycle_count < 100; cycle_count++) {
		if (cycle_count % 5 == 0) {
			positionStep(Vector3f(1.f, 2.f, -3.f));
		}

		step(measured, all);
	}

	const float command_before = command_prev(2);

	// the vehicle is 1 m below the held position: the collective command rises while the rpm of motor 2 is lost
	u_meas(2) = 0.f;
	positionStep(Vector3f(1.f, 2.f, -2.f));
	const IndiControlCycle::RateOutput first = step(u_meas, one_stale);
	const float command_step = first.allocation.u_cmd(2) - command_before;
	ASSERT_GT(fabsf(command_step), 0.02f);

	// the cycle of the step still sees the old command, the model has not moved yet
	EXPECT_NEAR(first.u_state_feedback(2), command_before, 1e-4f);
	float state_at_one_time_constant = NAN;

	for (int k = 1; k <= 50; k++) {
		cycle_count++;

		if (cycle_count % 5 == 0) {
			positionStep(Vector3f(1.f, 2.f, -2.f));
		}

		const IndiControlCycle::RateOutput output = step(u_meas, one_stale);
		EXPECT_NEAR(output.u_state_feedback(2), model_state(2), 1e-5f) << "cycle " << k;

		if (k == 1) {
			// one cycle after the step the state has moved by a small part of it
			EXPECT_LT(fabsf(output.u_state_feedback(2) - command_before), 0.1f * fabsf(command_step));
			EXPECT_GT(fabsf(output.u_state_feedback(2) - command_before), 0.f);
		}

		if (k == 25) {
			state_at_one_time_constant = output.u_state_feedback(2);
		}
	}

	// after one time constant the state has covered about 63 % of the step
	EXPECT_GT(fabsf(state_at_one_time_constant - command_before), 0.4f * fabsf(command_step));
	EXPECT_LT(fabsf(state_at_one_time_constant - command_before), 0.8f * fabsf(command_step));
}

TEST_F(IndiControlCycleRotorTest, StaleMotorStateIsTheModelTimesTheGainOfThatMotor)
{
	// motor 1 delivers 70 % of its state at the hover command, so its gain settles away from 1
	flyWithWeakMotor(q);

	IndiAllocator::Vector4f u_meas = hover_u;
	u_meas(1) = 0.f;
	const bool one_stale[4] {true, false, true, true};
	IndiControlCycle::RateInput input = rateInput(q);
	input.u_meas = u_meas;

	for (int i = 0; i < 4; i++) {
		input.rpm_usable[i] = one_stale[i];
	}

	input.omega_rad_s = Vector3f(1.5f, -1.2f, 0.f);

	// the command is settled: the model is at the command sent in the cycle before, the state is gain times it
	const IndiAllocator::Vector4f command_sent = cycle.updateRate(input).allocation.u_cmd;
	const IndiControlCycle::RateOutput output = cycle.updateRate(input);
	const float gain = cycle.gain()(1);
	ASSERT_GT(fabsf(gain - 1.f), 0.1f);
	EXPECT_NEAR(output.u_state_feedback(1), gain * command_sent(1), 2e-3f);
	EXPECT_GT(fabsf(output.u_state_feedback(1) - command_sent(1)), 0.05f * command_sent(1));
}

TEST_F(IndiControlCycleRotorTest, EveryMotorWithoutUsableRpmIsModelledAndFlaggedInvalid)
{
	const bool all[4] {true, true, true, true};
	const IndiControlCycle::RateOutput previous = step(measured, all);
	const bool none[4] {false, false, false, false};

	const IndiControlCycle::RateOutput output = step(IndiAllocator::Vector4f(), none);

	expectControl(output, model_state, 1e-5f);
	EXPECT_FALSE(output.allocation.valid);
	EXPECT_LT(maxAbs(output.allocation.u_cmd - previous.allocation.u_cmd), 0.02f);
}

TEST_F(IndiControlCycleRotorTest, RecoveredRpmIsHeldBackThenBlendedInWithoutAStep)
{
	const bool all[4] {true, true, true, true};
	step(measured, all);
	const bool one_stale[4] {true, true, true, false};

	for (int k = 0; k < 100; k++) {
		step(measured, one_stale);
	}

	// motor 3 is back and reads a state that differs from the model
	IndiAllocator::Vector4f u_meas = measured;
	u_meas(3) += 0.08f;
	float largest_step = 0.f;
	float state_3 = model_state(3);

	const int hold_cycles = (int)(IndiControlCycle::kRecoveryHold_s / kRateDt_s);
	const int blend_cycles = (int)(IndiControlCycle::kRecoveryBlend_s / kRateDt_s);

	for (int k = 0; k < hold_cycles - 2; k++) {
		const IndiControlCycle::RateOutput output = step(u_meas, all);
		IndiAllocator::Vector4f expected = u_meas;
		expected(3) = model_state(3);
		expectControl(output, expected, 1e-5f);
	}

	// the measured share rises, the state of motor 3 moves by its share per cycle
	for (int k = 0; k < blend_cycles + 10; k++) {
		const IndiControlCycle::RateOutput output = step(u_meas, all);
		const float u_used = output.u_state_feedback(3);
		largest_step = fmaxf(largest_step, fabsf(u_used - state_3));
		state_3 = u_used;
	}

	// the difference is 0.08 and the loop moves the state as well: a cycle moves it by a small part of the difference
	EXPECT_LT(largest_step, 0.08f / 10.f);
	EXPECT_NEAR(state_3, u_meas(3), 1e-4f);
}

TEST_F(IndiControlCycleRotorTest, ABreakInTheRecoveryRestartsTheHold)
{
	const bool all[4] {true, true, true, true};
	step(measured, all);
	const bool one_stale[4] {true, true, true, false};

	for (int k = 0; k < 50; k++) {
		step(measured, one_stale);
	}

	IndiAllocator::Vector4f u_meas = measured;
	u_meas(3) += 0.08f;
	const int hold_cycles = (int)(IndiControlCycle::kRecoveryHold_s / kRateDt_s);

	// almost the whole hold, then the rpm is lost again for one cycle
	for (int k = 0; k < hold_cycles - 3; k++) {
		step(u_meas, all);
	}

	step(u_meas, one_stale);

	// the hold starts again: the motor is still modelled for the full hold time
	for (int k = 0; k < hold_cycles - 2; k++) {
		const IndiControlCycle::RateOutput output = step(u_meas, all);
		IndiAllocator::Vector4f expected = u_meas;
		expected(3) = model_state(3);
		expectControl(output, expected, 1e-5f);
	}
}

TEST_F(IndiControlCycleRotorTest, GainOfAMotorWithoutUsableRpmIsNotLearned)
{
	// motor 1 delivers 70 % of its command but its rpm is not usable: the gain stays at 1
	const bool one_stale[4] {true, false, true, true};
	IndiAllocator::Vector4f u_meas = hover_u;
	u_meas(1) *= 0.7f;
	cycle.enter(entryState(q));

	for (int k = 0; k < 1500; k++) {
		step(u_meas, one_stale);
	}

	EXPECT_FLOAT_EQ(cycle.gain()(1), 1.f);
}

TEST_F(IndiControlCycleRotorTest, RecoveredRpmIsBlendedInOnALinearRampAndEndsBitEqualToTheMeasurement)
{
	const bool all[4] {true, true, true, true};
	const bool one_stale[4] {true, true, true, false};
	const int blend_cycles = (int)(IndiControlCycle::kRecoveryBlend_s / kRateDt_s);

	// several differences, so that a state that is only close to the measurement at the end is seen
	for (const float difference : {0.08f, 0.0371f, -0.0613f, 0.1117f, -0.0293f}) {
		IndiControlCycle::EntryState state = entryState(q);
		state.u_meas = measured;
		cycle.enter(state);
		resetModel();

		step(measured, all);

		for (int k = 0; k < 100; k++) {
			step(measured, one_stale);
		}

		IndiAllocator::Vector4f u_meas = measured;
		u_meas(3) += difference;

		// the blend starts with the first cycle that moves the state of motor 3 off the model
		int blend_start = -1;
		float start = NAN;
		float largest_deviation = 0.f;
		float last_used = NAN;

		for (int k = 0; k < 200; k++) {
			const IndiControlCycle::RateOutput output = step(u_meas, all);
			const float model = model_state(3);
			last_used = output.u_state_feedback(3);

			if (blend_start < 0 && fabsf(last_used - model) > 1e-6f) {
				blend_start = k;
				start = model;
			}

			if (blend_start >= 0 && k - blend_start < blend_cycles) {
				const float expected_fraction = (k - blend_start + 1) * kRateDt_s / IndiControlCycle::kRecoveryBlend_s;
				const float fraction = (last_used - start) / (u_meas(3) - start);
				largest_deviation = fmaxf(largest_deviation, fabsf(fraction - expected_fraction));
			}
		}

		ASSERT_GE(blend_start, 0) << difference;
		EXPECT_LT(largest_deviation, 0.01f) << difference;
		EXPECT_EQ(last_used, u_meas(3)) << difference;
	}
}

TEST_F(IndiControlCycleRotorTest, GainIsNotLearnedWhileTheRecoveredRpmIsHeldAndBlendedButAfterwards)
{
	const bool all[4] {true, true, true, true};
	const bool motor_1_stale[4] {true, false, true, true};
	IndiAllocator::Vector4f weak = measured;
	weak(1) *= 0.7f;
	step(measured, all);

	for (int k = 0; k < 100; k++) {
		step(weak, motor_1_stale);
	}

	const int recovery_cycles = (int)((IndiControlCycle::kRecoveryHold_s + IndiControlCycle::kRecoveryBlend_s) / kRateDt_s);

	for (int k = 0; k < recovery_cycles - 3; k++) {
		step(weak, all);
		EXPECT_FLOAT_EQ(cycle.gain()(1), 1.f) << "cycle " << k;
	}

	for (int k = 0; k < 1500; k++) {
		step(weak, all);
	}

	EXPECT_LT(cycle.gain()(1), 0.95f);
}

TEST_F(IndiControlCycleRotorTest, MotorsWithUsableRpmKeepLearningWhileAnotherOneIsStale)
{
	const bool motor_3_stale[4] {true, true, true, false};
	IndiAllocator::Vector4f weak = measured;
	weak(1) *= 0.7f;

	for (int k = 0; k < 1500; k++) {
		step(weak, motor_3_stale);
	}

	EXPECT_LT(cycle.gain()(1), 0.95f);
	EXPECT_FLOAT_EQ(cycle.gain()(3), 1.f);
}

// a motor state step at the hover state, the rate loop on the measured torque alone
class IndiControlCycleBaseTest : public IndiControlCycleTest
{
protected:
	void SetUp() override
	{
		IndiControlCycleTest::SetUp();
		IndiRateLoop::Config config;
		config.actuator_blend_time_constant_s = 0.f;
		cycle.setRateConfig(config);
		cycle.enter(entryState(q));

		u_step = hover_u;
		u_step(0) += 0.08f;
		u_step(1) -= 0.08f;
		u_step(2) += 0.05f;
		u_step(3) -= 0.05f;
	}

	// one gyro cycle, with the position loop every fifth one
	IndiControlCycle::RateOutput cycleAt(int k, const IndiAllocator::Vector4f &u_meas, const Vector3f &omega_rad_s)
	{
		if (k % 5 == 0) {
			position = cycle.updatePosition(positionInput(kStart_us + (uint64_t)((k + 1) * kRateDt_s * 1e6f), q));
		}

		IndiControlCycle::RateInput input = rateInput(q);
		input.u_meas = u_meas;
		input.omega_rad_s = omega_rad_s;
		return cycle.updateRate(input);
	}

	const Quatf q;
	IndiAllocator::Vector4f u_step;
	IndiPositionLoop::Output position;
};

TEST_F(IndiControlCycleBaseTest, AllocatorBaseLagsLikeTheFilteredTorque)
{
	float max_lag = 0.f;

	for (int k = 0; k < 300; k++) {
		const IndiControlCycle::RateOutput output = cycleAt(k, (k < 150) ? hover_u : u_step, Vector3f());

		if (k < 40) {
			continue;
		}

		ASSERT_TRUE(output.rate.measurement_in_use);
		const IndiAllocator::Vector4f base = output.rate.motor_state_filtered;
		const IndiAllocator::Vector4f control_base = controlOf(cycle, base);

		for (int i = 0; i < 3; i++) {
			EXPECT_NEAR(control_base(i), output.rate.torque_filtered(i), 1e-5f) << "cycle " << k << " axis " << i;
		}

		max_lag = fmaxf(max_lag, maxAbs(base - ((k < 150) ? hover_u : u_step)));
	}

	// the step has not reached the base in its first cycles
	EXPECT_GT(max_lag, 0.04f);
}

TEST_F(IndiControlCycleBaseTest, UnsaturatedCommandDeliversTheTorqueOfTheRateLawWhateverTheBase)
{
	float max_base_offset = 0.f;

	for (int k = 0; k < 300; k++) {
		const IndiAllocator::Vector4f u_meas = (k < 150) ? hover_u : u_step;
		const IndiControlCycle::RateOutput output = cycleAt(k, u_meas, Vector3f(0.05f, -0.04f, 0.02f));

		if (k < 40) {
			continue;
		}

		ASSERT_FALSE(output.allocation.saturated);
		const IndiAllocator::Vector4f control = controlOf(cycle, output.allocation.u_state);

		for (int i = 0; i < 3; i++) {
			EXPECT_NEAR(control(i), output.rate.torque_cmd(i), 1e-4f) << "cycle " << k << " axis " << i;
		}

		EXPECT_NEAR(control(3), -position.thrust, 1e-4f) << "cycle " << k;
		const IndiAllocator::Vector4f offset = controlOf(cycle, u_meas - output.rate.motor_state_filtered);
		max_base_offset = fmaxf(max_base_offset, maxAbs(offset));
	}

	// the base differed from the raw motor state while it was settling
	EXPECT_GT(max_base_offset, 0.05f);
}

TEST_F(IndiControlCycleBaseTest, MeasuredStateAboveTheMotorGainDoesNotMissTheTargetTorque)
{
	// motor 1 delivers 70 % of its command, so its gain is learned below one
	IndiAllocator::Vector4f weak = hover_u;
	weak(1) *= 0.7f;

	for (int k = 0; k < 1500; k++) {
		cycleAt(k, weak, Vector3f());
	}

	const float gain = cycle.gain()(1);
	ASSERT_LT(gain, 0.9f);

	// the gain is kept at the re-entry, where the measured state of motor 1 is above it
	cycle.retainLearned(kStart_us);
	IndiAllocator::Vector4f above = hover_u;
	above(1) = gain + 0.15f;
	IndiControlCycle::EntryState state = entryState(q);
	state.now_us = kStart_us + 1000;
	state.u_meas = above;
	cycle.enter(state);
	ASSERT_FLOAT_EQ(cycle.gain()(1), gain);

	for (int k = 0; k < 30; k++) {
		const IndiControlCycle::RateOutput output = cycleAt(k, above, Vector3f(0.05f, -0.04f, 0.02f));

		// the torque is delivered in full, the collective may give way to the motor limit
		ASSERT_FLOAT_EQ(output.allocation.scale_roll_pitch, 1.f);
		ASSERT_FLOAT_EQ(output.allocation.scale_yaw, 1.f);
		const IndiAllocator::Vector4f control = controlOf(cycle, output.allocation.u_state);

		for (int i = 0; i < 3; i++) {
			EXPECT_NEAR(control(i), output.rate.torque_cmd(i), 1e-4f) << "cycle " << k << " axis " << i;
		}
	}
}

TEST_F(IndiControlCycleBaseTest, MeasuredStateAboveTheMotorGainGivesTheCommandOfTheStateAtTheGain)
{
	// torque command after the re-entry with motor 1 measured at the learned gain plus an offset
	const auto commandWithOffset = [this](float offset) {
		cycle = IndiControlCycle();
		SetUp();

		IndiAllocator::Vector4f weak = hover_u;
		weak(1) *= 0.7f;

		for (int k = 0; k < 1500; k++) {
			cycleAt(k, weak, Vector3f());
		}

		const float gain = cycle.gain()(1);
		EXPECT_LT(gain, 0.9f);

		cycle.retainLearned(kStart_us);
		IndiAllocator::Vector4f measured = hover_u;
		measured(1) = gain + offset;
		IndiControlCycle::EntryState state = entryState(q);
		state.now_us = kStart_us + 1000;
		state.u_meas = measured;
		cycle.enter(state);

		Vector3f command;

		for (int k = 0; k < 30; k++) {
			command = cycleAt(k, measured, Vector3f(0.05f, -0.04f, 0.02f)).rate.torque_cmd;
		}

		return command;
	};

	const Vector3f at_gain = commandWithOffset(0.f);
	const Vector3f above_gain = commandWithOffset(0.15f);

	for (int i = 0; i < 3; i++) {
		EXPECT_NEAR(above_gain(i), at_gain(i), 1e-3f) << "axis " << i;
	}
}

TEST_F(IndiControlCycleBaseTest, HeldRateOutputHasNoIncrementAndIsDeliveredAsHeld)
{
	IndiControlCycle::RateOutput output;

	for (int k = 0; k < 100; k++) {
		output = cycleAt(k, u_step, Vector3f(3.f, -2.f, 1.f));
	}

	ASSERT_GT(output.rate.torque_increment.abs().max(), 0.005f);
	const Vector3f held = output.rate.torque_cmd;

	output = cycleAt(100, u_step, Vector3f(NAN, 0.f, 0.f));
	ASSERT_TRUE(output.rate.fault);
	EXPECT_EQ(output.rate.torque_increment, Vector3f());
	EXPECT_EQ(output.rate.torque_cmd, held);

	ASSERT_FALSE(output.allocation.saturated);
	const IndiAllocator::Vector4f control = controlOf(cycle, output.allocation.u_state);

	for (int i = 0; i < 3; i++) {
		EXPECT_NEAR(control(i), held(i), 1e-4f) << "axis " << i;
	}
}


TEST_F(IndiControlCycleBaseTest, ThrustSetpointIsTheAllocatedCollectiveAlongMinusZ)
{
	IndiAllocator::Vector4f full_throttle;
	full_throttle.setAll(1.f);
	EXPECT_NEAR(controlOf(cycle, full_throttle)(3), -1.f, 1e-5f);

	for (int k = 0; k < 300; k++) {
		const IndiControlCycle::RateOutput output = cycleAt(k, hover_u, Vector3f(0.05f, -0.04f, 0.02f));

		if (k < 40) {
			continue;
		}

		const float collective = -controlOf(cycle, output.allocation.u_state)(3);
		EXPECT_EQ(output.thrust_setpoint(0), 0.f);
		EXPECT_EQ(output.thrust_setpoint(1), 0.f);
		EXPECT_NEAR(output.thrust_setpoint(2), -collective, 1e-6f) << "cycle " << k;
		EXPECT_NEAR(collective, position.thrust, 1e-4f) << "cycle " << k;
	}
}

TEST_F(IndiControlCycleBaseTest, ThrustSetpointFollowsTheAllocatedCollectiveWhenItIsReduced)
{
	bool reduced = false;

	for (int k = 0; k < 300; k++) {
		// a large yaw rate error saturates the allocation and the collective gives way
		const IndiControlCycle::RateOutput output = cycleAt(k, hover_u, Vector3f(0.f, 0.f, 40.f));

		if (output.allocation.thrust_unachieved) {
			reduced = true;
			EXPECT_NEAR(output.thrust_setpoint(2), controlOf(cycle, output.allocation.u_state)(3), 1e-6f) << "cycle " << k;
			EXPECT_GT(output.thrust_setpoint(2), -position.thrust + 1e-3f) << "cycle " << k;
		}

		EXPECT_GE(output.thrust_setpoint(2), -1.f);
		EXPECT_LE(output.thrust_setpoint(2), 0.f);
	}

	ASSERT_TRUE(reduced);
}

TEST_F(IndiControlCycleBaseTest, LandedHasNoTorqueIncrementAndTheCollectiveStillFollowsTheThrustCommand)
{
	for (int k = 0; k < 300; k++) {
		if (k % 5 == 0) {
			position = cycle.updatePosition(positionInput(kStart_us + (uint64_t)((k + 1) * kRateDt_s * 1e6f), q));
		}

		IndiControlCycle::RateInput input = rateInput(q);
		input.u_meas = hover_u;
		input.omega_rad_s = Vector3f(3.f, -2.f, 1.f);
		input.landed = (k >= 150);
		const IndiControlCycle::RateOutput output = cycle.updateRate(input);

		if (k < 40) {
			continue;
		}

		if (k >= 150) {
			EXPECT_EQ(output.rate.torque_increment, Vector3f()) << "cycle " << k;

		} else {
			EXPECT_GT(output.rate.torque_increment.abs().max(), 0.005f) << "cycle " << k;
		}

		EXPECT_NEAR(-output.thrust_setpoint(2), position.thrust, 1e-4f) << "cycle " << k;
	}
}

namespace
{

class NoEffectiveness : public ActuatorEffectiveness
{
public:
	bool getEffectivenessMatrix(Configuration &, EffectivenessUpdateReason) override { return false; }
	const char *name() const override { return "None"; }
};

} // namespace

TEST(RateConfigTest, DefaultsAreValidAndNonFiniteOrNonPositiveGainsAreNot)
{
	EXPECT_TRUE(isValidRateConfig(IndiRateLoop::Config()));

	IndiRateLoop::Config config;
	config.g1(1) = NAN;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.g1(2) = 0.f;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.g1(0) = -1.f;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.rate_bandwidth_rad_s(0) = INFINITY;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.rate_bandwidth_rad_s(1) = 0.f;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.g2_yaw_rad_s = NAN;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.attitude_p_gain(2) = NAN;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.actuator_time_constant_s = 0.f;
	EXPECT_FALSE(isValidRateConfig(config));

	config = IndiRateLoop::Config();
	config.max_increment = NAN;
	EXPECT_FALSE(isValidRateConfig(config));

	// a yaw spin-up term of zero is a vehicle without one
	config = IndiRateLoop::Config();
	config.g2_yaw_rad_s = 0.f;
	EXPECT_TRUE(isValidRateConfig(config));
}

TEST_F(IndiControlCycleTest, InvalidRateConfigIsRefusedAndThePreviousOneKept)
{
	IndiRateLoop::Config config;
	config.rate_bandwidth_rad_s = Vector3f(30.f, 30.f, 30.f);
	ASSERT_TRUE(cycle.setRateConfig(config));

	IndiControlCycle reference;
	QuadEffectiveness effectiveness;
	ASSERT_TRUE(reference.allocator().configure(effectiveness, 0));
	ASSERT_TRUE(reference.setPositionConfig(IndiPositionLoop::Config()));
	ASSERT_TRUE(reference.setRateConfig(config));

	const Quatf q;
	cycle.enter(entryState(q));
	reference.enter(entryState(q));

	IndiRateLoop::Config bad = config;
	bad.g1(0) = NAN;
	bad.rate_bandwidth_rad_s(1) = -5.f;
	EXPECT_FALSE(cycle.setRateConfig(bad));

	for (int k = 0; k < 50; k++) {
		IndiControlCycle::RateInput input = rateInput(q);
		input.omega_rad_s = Vector3f(1.f, -0.5f, 0.3f);
		const IndiControlCycle::RateOutput output = cycle.updateRate(input);
		const IndiControlCycle::RateOutput expected = reference.updateRate(input);
		ASSERT_TRUE(output.allocation.u_cmd.isAllFinite()) << "cycle " << k;
		EXPECT_EQ(output.allocation.u_cmd, expected.allocation.u_cmd) << "cycle " << k;
	}
}

TEST_F(IndiControlCycleTest, AnAllocationThatCannotBeUsedRepeatsTheLastCommand)
{
	const Quatf q;
	cycle.enter(entryState(q));
	IndiControlCycle::RateOutput last;

	for (int k = 0; k < 100; k++) {
		if (k % 5 == 0) {
			cycle.updatePosition(positionInput(kStart_us + (uint64_t)((k + 1) * kRateDt_s * 1e6f), q));
		}

		last = cycle.updateRate(rateInput(q));
	}

	ASSERT_TRUE(last.allocation.command_usable);
	ASSERT_GT(last.allocation.u_cmd.min(), 0.1f);

	// the geometry became invalid, as a changed rotor count would do
	NoEffectiveness none;
	ASSERT_FALSE(cycle.allocator().configure(none, 0));

	for (int k = 0; k < 50; k++) {
		IndiControlCycle::RateInput input = rateInput(q);
		input.omega_rad_s = Vector3f(0.5f, 0.f, 0.f);
		const IndiControlCycle::RateOutput output = cycle.updateRate(input);
		EXPECT_FALSE(output.allocation.command_usable) << "cycle " << k;
		EXPECT_EQ(output.allocation.u_cmd, last.allocation.u_cmd) << "cycle " << k;
		EXPECT_EQ(output.allocation.u_state, last.allocation.u_state) << "cycle " << k;
		EXPECT_NEAR(output.thrust_setpoint(2), last.thrust_setpoint(2), 1e-6f) << "cycle " << k;
	}

	// a valid geometry again: the allocation follows the loops
	QuadEffectiveness effectiveness;
	ASSERT_TRUE(cycle.allocator().configure(effectiveness, 0));
	EXPECT_TRUE(cycle.updateRate(rateInput(q)).allocation.command_usable);
}

class PositionLossTest : public IndiControlCycleTest
{
public:
	// gyro cycles from the end of the previous call, a position cycle every fifth one at the given estimate
	IndiControlCycle::RateOutput fly(float seconds, const Vector3f &position_m, bool accept_position)
	{
		IndiControlCycle::RateOutput output;
		const int cycles = (int)(seconds / kRateDt_s + 0.5f);

		for (int k = 0; k < cycles; k++) {
			time_us += (uint64_t)(kRateDt_s * 1e6f);

			if (k % 5 == 0) {
				const Vector3f used = accept_position ? position_m : Vector3f(NAN, NAN, NAN);
				cycle.updatePosition(positionInput(time_us, q, used));
			}

			IndiControlCycle::RateInput input = rateInput(q);
			input.now_us = time_us;
			output = cycle.updateRate(input);
		}

		return output;
	}

	const Quatf q;
	// the vehicle is 6 m from the held position and 2 m below it: a tilted attitude setpoint and more than hover thrust
	const Vector3f offset_position_m{7.f, 2.f, -1.f};
	uint64_t time_us{kStart_us};
};

TEST_F(PositionLossTest, TheLastSetpointIsHeldForAtMostTheBoundThenLevelAtHoverThrust)
{
	cycle.enter(entryState(q));

	const IndiControlCycle::RateOutput following = fly(0.5, offset_position_m, true);
	ASSERT_GT(following.rate.rate_setpoint_rad_s.norm(), 0.05f);
	const float hover_thrust = IndiPositionLoop::Config().hover_thrust;
	ASSERT_GT(-following.thrust_setpoint(2), hover_thrust + 0.01f);
	EXPECT_FALSE(cycle.positionLost(time_us));

	// invalid position: the last output is held
	const IndiControlCycle::RateOutput held = fly(0.9, offset_position_m, false);
	EXPECT_FALSE(cycle.positionLost(time_us));
	EXPECT_GT(held.rate.rate_setpoint_rad_s.norm(), 0.05f);
	EXPECT_NEAR(-held.thrust_setpoint(2), -following.thrust_setpoint(2), 0.02f);

	// past the bound
	const IndiControlCycle::RateOutput level = fly(0.6, offset_position_m, false);
	EXPECT_TRUE(cycle.positionLost(time_us));
	EXPECT_LT(level.rate.rate_setpoint_rad_s.norm(), 1e-3f);
	EXPECT_NEAR(-level.thrust_setpoint(2), hover_thrust, 1e-3f);
	EXPECT_TRUE(level.allocation.command_usable);
}

TEST_F(PositionLossTest, AcceptedPositionCycleEndsTheLossAndTheLoopFollowsAgain)
{
	cycle.enter(entryState(q));
	fly(0.5, offset_position_m, true);
	fly(1.5, offset_position_m, false);
	ASSERT_TRUE(cycle.positionLost(time_us));

	const IndiControlCycle::RateOutput back = fly(0.1, offset_position_m, true);
	EXPECT_FALSE(cycle.positionLost(time_us));
	EXPECT_GT(back.rate.rate_setpoint_rad_s.norm(), 0.05f);
}

TEST_F(PositionLossTest, NoPositionCycleAtAllIsLostOneBoundAfterTheEntry)
{
	cycle.enter(entryState(q));
	EXPECT_FALSE(cycle.positionLost(kStart_us));
	EXPECT_FALSE(cycle.positionLost(kStart_us + IndiControlCycle::kPositionLossMax_us));
	EXPECT_TRUE(cycle.positionLost(kStart_us + IndiControlCycle::kPositionLossMax_us + 1));

	// a new entry starts the bound again
	IndiControlCycle::EntryState later = entryState(q);
	later.now_us = kStart_us + 5000000;
	cycle.enter(later);
	EXPECT_FALSE(cycle.positionLost(kStart_us + 5000000 + IndiControlCycle::kPositionLossMax_us));
}

TEST_F(PositionLossTest, LevelKeepsTheHeadingOfTheVehicle)
{
	const Quatf yawed(Eulerf(0.f, 0.f, 1.f));
	IndiControlCycle::EntryState state = entryState(yawed);
	cycle.enter(state);

	IndiControlCycle::RateOutput output;

	for (int k = 0; k < 700; k++) {
		time_us += (uint64_t)(kRateDt_s * 1e6f);

		if (k % 5 == 0) {
			cycle.updatePosition(positionInput(time_us, yawed, Vector3f(NAN, NAN, NAN)));
		}

		IndiControlCycle::RateInput input = rateInput(yawed);
		input.now_us = time_us;
		output = cycle.updateRate(input);
	}

	ASSERT_TRUE(cycle.positionLost(time_us));
	// no heading error and no tilt error: the attitude loop asks for no rate
	EXPECT_LT(output.rate.rate_setpoint_rad_s.norm(), 1e-3f);
}

// delays and the increment limit are given in s and converted with the period of the loop

TEST(MeanPeriodTest, OneOutlierBeforeEntryDoesNotChangeTheDelaySamples)
{
	constexpr float kPeriod_s = 1.f / 800.f;
	constexpr float kDelay_s = 0.0015f; // one sample from 1.0 to 3.0 ms
	MeanPeriod mean(0.01f);
	EXPECT_FLOAT_EQ(mean.value(), 0.01f) << "initial value until the first sample";

	for (int i = 0; i < 200; i++) {
		mean.update(kPeriod_s);
	}

	EXPECT_NEAR(mean.value(), kPeriod_s, 1e-7f);
	EXPECT_EQ(delaySamples(kDelay_s, mean.value(), 4), 1);

	for (const float outlier_s : {0.005f, 0.0003f}) {
		MeanPeriod before_entry = mean;
		before_entry.update(outlier_s);
		EXPECT_EQ(delaySamples(kDelay_s, before_entry.value(), 4), 1) << outlier_s;
		EXPECT_NE(delaySamples(kDelay_s, outlier_s, 4), 1) << "the single period would change it";
	}
}

TEST(DelayConversionTest, SamplesAreTheDelayOverThePeriodRounded)
{
	constexpr float kDt800_s = 1.f / 800.f;
	constexpr float kDt400_s = 1.f / 400.f;

	EXPECT_EQ(delaySamples(0.f, kDt800_s, 4), 0);
	EXPECT_EQ(delaySamples(0.00125f, kDt800_s, 4), 1);
	EXPECT_EQ(delaySamples(0.0025f, kDt800_s, 4), 2);
	EXPECT_EQ(delaySamples(0.005f, kDt800_s, 4), 4);

	// the same delay at half the rate takes half the samples
	EXPECT_EQ(delaySamples(0.0025f, kDt400_s, 4), 1);
	EXPECT_EQ(delaySamples(0.005f, kDt400_s, 4), 2);

	// to the nearest sample, not truncated
	EXPECT_EQ(delaySamples(0.0018f, kDt800_s, 4), 1); // 1.44
	EXPECT_EQ(delaySamples(0.0020f, kDt800_s, 4), 2); // 1.6
	EXPECT_EQ(delaySamples(0.0006f, kDt800_s, 4), 0); // 0.48
	EXPECT_EQ(delaySamples(0.0007f, kDt800_s, 4), 1); // 0.56
}

TEST(DelayConversionTest, SamplesAreLimitedToTheMaximum)
{
	EXPECT_EQ(delaySamples(0.02f, 1.f / 800.f, 4), 4);
	EXPECT_EQ(delaySamples(0.005f, 1.f / 2000.f, 4), 4);
	EXPECT_EQ(delaySamples(1e30f, 1.f / 800.f, 4), 4);
	EXPECT_EQ(delaySamples(-0.01f, 1.f / 800.f, 4), 0);
	EXPECT_EQ(delaySamples(0.01f, 1.f / 800.f, 0), 0);
}

TEST(DelayConversionTest, NotUsableInputsGiveNoDelay)
{
	EXPECT_EQ(delaySamples(NAN, 1.f / 800.f, 4), 0);
	EXPECT_EQ(delaySamples(0.005f, NAN, 4), 0);
	EXPECT_EQ(delaySamples(0.005f, 0.f, 4), 0);
	EXPECT_EQ(delaySamples(0.005f, -0.001f, 4), 0);
}

TEST(DelayConversionTest, DefaultsGiveTheCyclesOfTheirOldDefaults)
{
	constexpr float kDelay_s = 0.f;
	constexpr float kMeasurementDelay_s = 0.0015f;
	constexpr float kPositionDelay_s = 0.01f;

	// actuator model 0, measured torque 1, at 800 Hz and at 400 Hz
	for (const float dt_s : {1.f / 800.f, 1.f / 400.f}) {
		EXPECT_EQ(delaySamples(kDelay_s, dt_s, IndiRateControl::kMaxDelaySamples), 0);
		EXPECT_EQ(delaySamples(kMeasurementDelay_s, dt_s, IndiRateControl::kMaxDelaySamples), 1);
	}

	// no delay of the measured torque at 250 Hz, the delay is shorter than half a cycle
	EXPECT_EQ(delaySamples(kMeasurementDelay_s, 1.f / 250.f, IndiRateControl::kMaxDelaySamples), 0);

	// measured thrust of the position loop: 1 cycle at 100 Hz
	EXPECT_EQ(delaySamples(kPositionDelay_s, 0.01f, IndiAccelControl::kMaxDelaySamples), 1);
}

TEST(DelayConversionTest, RangeOfTheParametersFitsTheLibraries)
{
	// delay up to 0.005 s is 4 samples at 800 Hz, the position delay up to 0.04 s 4 samples at 100 Hz
	EXPECT_EQ(delaySamples(0.005f, 1.f / 800.f, IndiRateControl::kMaxDelaySamples), IndiRateControl::kMaxDelaySamples);
	EXPECT_EQ(delaySamples(0.04f, 0.01f, IndiAccelControl::kMaxDelaySamples), IndiAccelControl::kMaxDelaySamples);
	EXPECT_EQ(IndiAllocator::kMaxDelaySamples, IndiRateControl::kMaxDelaySamples);
}

TEST(DelayConversionTest, IncrementLimitIsTheRateOverTheLoopRate)
{
	// the default rate is the old limit of 1 per cycle at 800 Hz
	EXPECT_NEAR(limitPerSample(800.f, 1.f / 800.f), 1.f, 1e-6f);
	EXPECT_NEAR(limitPerSample(800.f, 1.f / 400.f), 2.f, 1e-6f);
	// the lower end of the range is the old 0.01 per cycle at 800 Hz
	EXPECT_NEAR(limitPerSample(8.f, 1.f / 800.f), 0.01f, 1e-7f);
}

TEST(DelayConversionTest, IncrementLimitThatTheCycleAccepts)
{
	IndiRateLoop::Config config;
	config.max_increment = limitPerSample(800.f, 1.f / 800.f);
	IndiControlCycle cycle;
	EXPECT_TRUE(cycle.setRateConfig(config));
	config.max_increment = limitPerSample(0.f, 1.f / 800.f);
	EXPECT_FALSE(cycle.setRateConfig(config));
}

// limits and hover thrust come from the vehicle parameters

TEST(VehicleLimitsTest, TiltLimitIsInRadiansAndNotAboveTheLibraryMaximum)
{
	EXPECT_NEAR(tiltLimit(45.f), math::radians(45.f), 1e-6f);
	EXPECT_NEAR(tiltLimit(30.f), math::radians(30.f), 1e-6f);

	// the stock parameter goes up to 89 deg, the acceleration loop stops at 85.9 deg
	EXPECT_FLOAT_EQ(tiltLimit(89.f), IndiAccelControl::kMaxTiltLimit);
	EXPECT_FLOAT_EQ(tiltLimit(180.f), IndiAccelControl::kMaxTiltLimit);
	EXPECT_NEAR(tiltLimit(85.f), math::radians(85.f), 1e-6f);

	// the limited value is a valid configuration, the unlimited 89 deg and 180 deg are not
	IndiPositionLoop::Config config;
	config.tilt_max_rad = tiltLimit(180.f);
	EXPECT_TRUE(isValidPositionConfig(config));
	config.tilt_max_rad = math::radians(180.f);
	EXPECT_FALSE(isValidPositionConfig(config));

	EXPECT_FALSE(PX4_ISFINITE(tiltLimit(NAN)));
}

TEST(VehicleLimitsTest, TheStockDefaultsAreTheLimitsOfThePositionLoopConfiguration)
{
	// stock defaults of MPC_TILTMAX_AIR, MPC_XY_VEL_MAX, MPC_Z_VEL_MAX_UP, MPC_Z_VEL_MAX_DN
	const IndiPositionLoop::Config config;
	EXPECT_NEAR(tiltLimit(45.f), config.tilt_max_rad, 1e-6f);
	EXPECT_FLOAT_EQ(config.velocity_xy_max_m_s, 12.f);
	EXPECT_FLOAT_EQ(config.velocity_up_max_m_s, 3.f);
	EXPECT_FLOAT_EQ(config.velocity_down_max_m_s, 1.5f);
}

TEST(VehicleLimitsTest, RateLimitsAreTheRollPitchYawLimitsInRadiansPerSecond)
{
	const matrix::Vector3f limit = rateLimit(220.f, 180.f, 90.f);
	EXPECT_NEAR(limit(0), math::radians(220.f), 1e-6f);
	EXPECT_NEAR(limit(1), math::radians(180.f), 1e-6f);
	EXPECT_NEAR(limit(2), math::radians(90.f), 1e-6f);

	// the stock defaults are the limits the rate loop started with
	const matrix::Vector3f defaults = rateLimit(220.f, 220.f, 200.f);
	const IndiRateLoop::Config rate_config;
	EXPECT_NEAR((defaults - rate_config.rate_limit_rad_s).norm(), 0.f, 1e-6f);

	IndiControlCycle cycle;
	IndiRateLoop::Config config;
	config.rate_limit_rad_s = limit;
	EXPECT_TRUE(cycle.setRateConfig(config));
}

TEST(HoverThrustTest, ValidEstimateInsideTheThrustLimitsIsUsed)
{
	HoverThrustLatch latch;
	EXPECT_FLOAT_EQ(latch.latch(true, 0.31f, 0.5f, 0.12f, 1.f), 0.31f);
	EXPECT_FLOAT_EQ(latch.value(), 0.31f);
}

TEST(HoverThrustTest, InvalidEstimateGivesTheParameter)
{
	HoverThrustLatch latch;
	EXPECT_FLOAT_EQ(latch.latch(false, 0.31f, 0.5f, 0.12f, 1.f), 0.5f);
	EXPECT_FLOAT_EQ(latch.latch(true, NAN, 0.5f, 0.12f, 1.f), 0.5f);
	EXPECT_FLOAT_EQ(latch.value(), 0.5f);
}

TEST(HoverThrustTest, EstimateOutsideTheThrustLimitsGivesTheParameter)
{
	HoverThrustLatch latch;
	EXPECT_FLOAT_EQ(latch.latch(true, 0.05f, 0.4f, 0.12f, 0.9f), 0.4f);
	EXPECT_FLOAT_EQ(latch.latch(true, 0.95f, 0.4f, 0.12f, 0.9f), 0.4f);
	// the limits themselves are not inside: the thrust limits have to be strictly around the hover thrust
	EXPECT_FLOAT_EQ(latch.latch(true, 0.12f, 0.4f, 0.12f, 0.9f), 0.4f);
	EXPECT_FLOAT_EQ(latch.latch(true, 0.9f, 0.4f, 0.12f, 0.9f), 0.4f);
}

TEST(HoverThrustTest, NothingIsLatchedBeforeTheFirstLatch)
{
	const HoverThrustLatch latch;
	IndiPositionLoop::Config config;
	config.hover_thrust = latch.value();
	EXPECT_FALSE(isValidPositionConfig(config));
}

TEST(HoverThrustTest, ValueStaysWhenTheEstimateMovesUntilTheNextLatch)
{
	HoverThrustLatch latch;
	latch.latch(true, 0.30f, 0.5f, 0.12f, 1.f);

	// the estimate converges while the mode is active: nobody latches, the value does not follow
	for (float estimate = 0.30f; estimate < 0.45f; estimate += 0.01f) {
		EXPECT_FLOAT_EQ(latch.value(), 0.30f);
	}

	EXPECT_FLOAT_EQ(latch.latch(true, 0.44f, 0.5f, 0.12f, 1.f), 0.44f);
	EXPECT_FLOAT_EQ(latch.value(), 0.44f);
}

TEST_F(PositionLossTest, LevelHoldUsesTheHoverThrustOfTheConfiguration)
{
	for (const float hover_thrust : {0.3f, 0.7f}) {
		IndiPositionLoop::Config position_config;
		position_config.entry_jerk_limit_m_s3 = 1e6f;
		position_config.hover_thrust = hover_thrust;
		ASSERT_TRUE(cycle.setPositionConfig(position_config));
		cycle.enter(entryState(q));
		time_us = kStart_us;

		const IndiControlCycle::RateOutput level = fly(2.0, offset_position_m, false);
		ASSERT_TRUE(cycle.positionLost(time_us));
		EXPECT_NEAR(-level.thrust_setpoint(2), hover_thrust, 3e-3f);
	}
}

TEST_F(PositionLossTest, ConfigurationWithHoverThrustOutsideTheThrustLimitsIsRefused)
{
	IndiPositionLoop::Config position_config;
	position_config.hover_thrust = position_config.thrust_min;
	EXPECT_FALSE(cycle.setPositionConfig(position_config));
	position_config.hover_thrust = position_config.thrust_max;
	EXPECT_FALSE(cycle.setPositionConfig(position_config));
}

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
 * @file IndiAccelStageTest.cpp
 *
 * The stage is driven with published uORB samples, one call of update() per control cycle.
 */

#include <gtest/gtest.h>

#include "IndiAccelStage.hpp"

#include <drivers/drv_hrt.h>
#include <geo/geo.h>
#include <matrix/math.hpp>
#include <uORB/Publication.hpp>
#include <uORB/Subscription.hpp>
#include <uORB/topics/arming_check_reply.h>
#include <uORB/topics/arming_check_request.h>
#include <uORB/topics/register_ext_component_reply.h>

using namespace matrix;
using namespace time_literals;

class IndiAccelStageTest : public ::testing::Test
{
public:
	static constexpr float kHoverThrust = 0.5f;
	static constexpr float kInterval = 0.01f;

	IndiAccelStageTest() : _stage(nullptr, nullptr) {}

	void SetUp() override
	{
		_cycle = IndiAccelStage::Cycle{};
		_cycle.armed = true;
		_cycle.position_control_enabled = true;
		_cycle.velocity_control_enabled = true;
		_cycle.climb_rate_control_enabled = true;
		_cycle.tilt_limit_rad = 0.7f;
		_cycle.hover_thrust = kHoverThrust;
		_cycle.accel_feedforward_mps2 = Vector3f(0.f, 0.f, 0.f);
		_force = Vector3f(0.f, 0.f, -CONSTANTS_ONE_G);
		_feedforward_sub.update(&_feedforward);
		_stage.onArmedChange(); // the loop starts from the commanded collective and the measured force
	}

	/** One cycle of the position controller: new samples, then the stage on the PID output. */
	void runCycle(const Vector3f &accel_sp = Vector3f(0.f, 0.f, 0.f))
	{
		const hrt_abstime now = hrt_absolute_time();

		vehicle_attitude_s attitude{};
		attitude.timestamp = now;
		Quatf(1.f, 0.f, 0.f, 0.f).copyTo(attitude.q);
		_attitude_pub.publish(attitude);

		vehicle_acceleration_s acceleration{};
		acceleration.timestamp = now;
		acceleration.timestamp_sample = now;
		_force.copyTo(acceleration.xyz);
		_acceleration_pub.publish(acceleration);

		vehicle_thrust_setpoint_s thrust_setpoint{};
		thrust_setpoint.timestamp = now;
		thrust_setpoint.xyz[2] = -kHoverThrust;
		_thrust_setpoint_pub.publish(thrust_setpoint);

		_stage.pollAcceleration();
		step(accel_sp, now);
	}

	/** The stage call alone, with the samples of the previous cycles. */
	void step(const Vector3f &accel_sp, hrt_abstime now)
	{
		_cycle.now = now;
		_cycle.interval_s = kInterval;

		_local_pos_sp = vehicle_local_position_setpoint_s{};
		accel_sp.copyTo(_local_pos_sp.acceleration);
		Vector3f(0.f, 0.f, -0.9f).copyTo(_local_pos_sp.thrust); // PID thrust, not the INDI one
		_att_sp = vehicle_attitude_setpoint_s{};
		Quatf(1.f, 0.f, 0.f, 0.f).copyTo(_att_sp.q_d);
		Vector3f(0.f, 0.f, -0.9f).copyTo(_att_sp.thrust_body);

		_stage.update(_cycle, _local_pos_sp, _att_sp);
		_stage.publishRateFeedforward(now);
		_feedforward_sub.update(&_feedforward);
	}

	void setFlight()
	{
		_cycle.flying = true;
		_cycle.landed = false;
		_cycle.maybe_landed = false;
		_cycle.ground_contact = false;
	}

	void setGroundRamp()
	{
		_cycle.flying = false;
		_cycle.landed = true;
		_cycle.maybe_landed = true;
		_cycle.ground_contact = true;
	}

	float collective() const { return -_att_sp.thrust_body[2]; }

	IndiAccelStage _stage;
	IndiAccelStage::Cycle _cycle{};
	Vector3f _force{};
	vehicle_local_position_setpoint_s _local_pos_sp{};
	vehicle_attitude_setpoint_s _att_sp{};
	indi_rate_feedforward_s _feedforward{};

	uORB::Publication<vehicle_attitude_s> _attitude_pub{ORB_ID(vehicle_attitude)};
	uORB::Publication<vehicle_acceleration_s> _acceleration_pub{ORB_ID(vehicle_acceleration)};
	uORB::Publication<vehicle_thrust_setpoint_s> _thrust_setpoint_pub{ORB_ID(vehicle_thrust_setpoint)};
	uORB::Subscription _feedforward_sub{ORB_ID(indi_rate_feedforward)};
};

TEST_F(IndiAccelStageTest, FlightReplacesPidThrustAndPublishesFeedforward)
{
	setFlight();

	for (int i = 0; i < 20; i++) {
		runCycle();
	}

	EXPECT_EQ(_stage.lastMode(), StageMode::Indi);
	// the INDI thrust, not the PID one, goes to the attitude setpoint and to the local position setpoint
	EXPECT_NEAR(collective(), kHoverThrust, 0.05f);
	EXPECT_NEAR(Vector3f(_local_pos_sp.thrust).norm(), collective(), 1e-4f);
	EXPECT_TRUE(_feedforward.valid);
}

TEST_F(IndiAccelStageTest, GroundAndRampUseTheModelledForce)
{
	// the measured force of a vehicle on the ground holds the ground reaction: a different reading changes nothing
	setGroundRamp();
	_force = Vector3f(0.f, 0.f, -CONSTANTS_ONE_G);

	for (int i = 0; i < 30; i++) {
		runCycle();
	}

	const float collective_reference = collective();
	EXPECT_EQ(_stage.lastMode(), StageMode::IndiModelAccel);
	EXPECT_FALSE(_feedforward.valid);

	IndiAccelStage other(nullptr, nullptr);
	_force = Vector3f(6.f, -4.f, -25.f);
	setGroundRamp();

	for (int i = 0; i < 30; i++) {
		const hrt_abstime now = hrt_absolute_time();
		vehicle_attitude_s attitude{};
		attitude.timestamp = now;
		Quatf(1.f, 0.f, 0.f, 0.f).copyTo(attitude.q);
		_attitude_pub.publish(attitude);
		vehicle_acceleration_s acceleration{};
		acceleration.timestamp = now;
		acceleration.timestamp_sample = now;
		_force.copyTo(acceleration.xyz);
		_acceleration_pub.publish(acceleration);
		other.pollAcceleration();
		_cycle.now = now;
		_cycle.interval_s = kInterval;
		_local_pos_sp = vehicle_local_position_setpoint_s{};
		_att_sp = vehicle_attitude_setpoint_s{};
		Quatf(1.f, 0.f, 0.f, 0.f).copyTo(_att_sp.q_d);
		other.update(_cycle, _local_pos_sp, _att_sp);
	}

	EXPECT_EQ(other.lastMode(), StageMode::IndiModelAccel);
	EXPECT_NEAR(collective(), collective_reference, 0.02f);
}

TEST_F(IndiAccelStageTest, EstimatorResetClearsTheJerkDifference)
{
	setFlight();
	EkfResetCounters counters;
	_stage.onEstimatorCounters(counters); // latches the counters

	for (int i = 0; i < 10; i++) {
		runCycle();
	}

	// a step of the feed-forward acceleration is differentiated into a rate feed-forward
	_cycle.accel_feedforward_mps2 = Vector3f(3.f, 0.f, 0.f);
	runCycle(Vector3f(3.f, 0.f, 0.f));
	ASSERT_TRUE(_feedforward.valid);
	const float rate_feedforward_step = Vector3f(_feedforward.omega_ff).norm();
	EXPECT_GT(rate_feedforward_step, 1e-3f);

	for (int i = 0; i < 5; i++) {
		runCycle(Vector3f(3.f, 0.f, 0.f));
	}

	// the same step after an estimator reset: the history is gone, the step is not differentiated
	counters.xy++;
	_stage.onEstimatorCounters(counters);
	_cycle.accel_feedforward_mps2 = Vector3f(6.f, 0.f, 0.f);
	runCycle(Vector3f(6.f, 0.f, 0.f));
	ASSERT_TRUE(_feedforward.valid);
	EXPECT_LT(Vector3f(_feedforward.omega_ff).norm(), 0.1f * rate_feedforward_step);
}

TEST_F(IndiAccelStageTest, StaleAttitudeHoldsTheLastSetpoint)
{
	setFlight();

	for (int i = 0; i < 20; i++) {
		runCycle(Vector3f(1.f, 0.f, 0.f));
	}

	ASSERT_EQ(_stage.lastMode(), StageMode::Indi);
	const float held_collective = collective();
	const Quatf held_attitude(_att_sp.q_d);

	// no new samples for 100 ms: the PID setpoint is not published, the last INDI one is
	step(Vector3f(-2.f, 0.f, 0.f), hrt_absolute_time() + 100_ms);

	EXPECT_EQ(_stage.lastMode(), StageMode::Hold);
	EXPECT_FLOAT_EQ(collective(), held_collective);

	for (int i = 0; i < 4; i++) {
		EXPECT_FLOAT_EQ(_att_sp.q_d[i], held_attitude(i));
	}

	EXPECT_FALSE(_feedforward.valid);
}

TEST_F(IndiAccelStageTest, DisarmedIsBypass)
{
	_cycle.armed = false;
	setGroundRamp();
	runCycle();

	EXPECT_EQ(_stage.lastMode(), StageMode::Bypass);
	EXPECT_FLOAT_EQ(collective(), 0.9f);
	EXPECT_FLOAT_EQ(_local_pos_sp.thrust[2], -0.9f);
}

TEST_F(IndiAccelStageTest, ArmingNeedsTheRateController)
{
	uORB::Subscription reply_sub{ORB_ID(arming_check_reply)};
	uORB::Publication<register_ext_component_reply_s> registration_pub{ORB_ID(register_ext_component_reply)};
	uORB::Publication<arming_check_request_s> request_pub{ORB_ID(arming_check_request)};
	uORB::Publication<indi_rate_status_s> rate_status_pub{ORB_ID(indi_rate_status)};
	arming_check_reply_s reply{};
	reply_sub.update(&reply);

	// the commander registers the stage on request
	register_ext_component_reply_s registration{};
	registration.timestamp = hrt_absolute_time();
	registration.request_id = 0x494E444941535447ull;
	registration.success = true;
	registration.arming_check_id = 3;
	registration_pub.publish(registration);

	// no INDI rate controller: arming is refused
	arming_check_request_s request{};
	request.timestamp = hrt_absolute_time();
	request.request_id = 1;
	request_pub.publish(request);
	_stage.updateArmingCheck(false);
	ASSERT_TRUE(reply_sub.update(&reply));
	EXPECT_EQ(reply.registration_id, 3);
	EXPECT_FALSE(reply.can_arm_and_run);

	// the rate controller runs
	indi_rate_status_s rate_status{};
	rate_status.timestamp = hrt_absolute_time();
	rate_status_pub.publish(rate_status);
	request.request_id = 2;
	request_pub.publish(request);
	_stage.updateArmingCheck(false);
	ASSERT_TRUE(reply_sub.update(&reply));
	EXPECT_TRUE(reply.can_arm_and_run);
}

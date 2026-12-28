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
 * @file IndiPositionLoopTest.cpp
 *
 * Unit tests for the INDI position loop: entry from the measured state, position and velocity loop signs and
 * units, the acceleration increment, attitude and thrust limits, configuration, rejected inputs, and a closed
 * loop on a point mass.
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-IndiPositionLoop
 */

#include <gtest/gtest.h>

#include <math.h>

#include <vector>

#include <mathlib/math/filter/LowPassFilter2p.hpp>

#include "IndiPositionLoop.hpp"

using namespace matrix;

namespace
{

constexpr float kG = IndiAccelControl::kGravity;
constexpr float kDt_s = 0.01f;
constexpr float kHoverThrust = 0.5f;
constexpr float kNaN = NAN;

// Measurement filter, delay and blend off, so that the acceleration setpoint and the measurement act directly.
// The entry jerk limit is out of reach, so that the loop acts on the first cycle.
// Different gains per axis, so that a swapped axis shows.
IndiPositionLoop::Config plainConfig()
{
	IndiPositionLoop::Config config;
	config.position_p_gain = Vector3f(1.2f, 1.5f, 1.f);
	config.velocity_p_gain = Vector3f(2.4f, 3.f, 4.f);
	config.velocity_xy_integral_gain = 0.f;
	config.hover_thrust = kHoverThrust;
	config.measurement_cutoff_hz = 0.f;
	config.measurement_delay_samples = 0;
	config.blend_time_constant_s = 0.f;
	config.entry_jerk_limit_m_s3 = 1e6f;
	return config;
}

const Vector3f kPosition(1.f, 2.f, -3.f);

// Hover at kPosition with the setpoint on the position
IndiPositionLoop::Input hoverInput()
{
	IndiPositionLoop::Input input;
	input.position_m = kPosition;
	input.velocity_m_s = Vector3f();
	input.q = Quatf();
	input.specific_force_body_m_s2 = Vector3f(0.f, 0.f, -kG);
	input.mean_u = kHoverThrust;
	input.mean_u_valid = true;
	input.setpoint.position_m = kPosition;
	input.setpoint.yaw_rad = 0.f;
	input.setpoint.yawspeed_rad_s = 0.f;
	input.dt_s = kDt_s;
	return input;
}

IndiPositionLoop::MeasuredState hoverState()
{
	IndiPositionLoop::MeasuredState state;
	state.q = Quatf();
	state.specific_force_body_m_s2 = Vector3f(0.f, 0.f, -kG);
	state.collective_thrust = kHoverThrust;
	state.mean_u = kHoverThrust;
	return state;
}

// Hover at the commanded thrust while the rotors report reported_u: the specific force is that of the thrust the
// blended measurement stands for, so the thrust command stays at the hover and the gap to the report is steady
IndiPositionLoop::Input offsetHoverInput(float reported_u, float blend)
{
	IndiPositionLoop::Input input = hoverInput();
	input.mean_u = reported_u;
	input.specific_force_body_m_s2 = Vector3f(0.f, 0.f, -kG / kHoverThrust * (reported_u + blend));
	return input;
}

IndiPositionLoop::Output run(IndiPositionLoop &loop, const IndiPositionLoop::Input &input, int cycles)
{
	IndiPositionLoop::Output output;

	for (int i = 0; i < cycles; i++) {
		output = loop.update(input);
	}

	return output;
}

// Loop reset on the hover state
void startAtHover(IndiPositionLoop &loop, const IndiPositionLoop::Config &config)
{
	loop.setConfig(config);
	loop.reset(hoverState());
}

Vector3f bodyZ(const Quatf &q)
{
	return Dcmf(q).col(2);
}

// Angle between the body z axis and down, rad
float tilt(const Quatf &q)
{
	return acosf(math::constrain(bodyZ(q)(2), -1.f, 1.f));
}

bool finite(const IndiPositionLoop::Output &output)
{
	return output.q_d.isAllFinite() && PX4_ISFINITE(output.thrust) && PX4_ISFINITE(output.yawspeed_rad_s)
	       && output.rate_feedforward_rad_s.isAllFinite() && output.acceleration_setpoint_m_s2.isAllFinite()
	       && output.acceleration_measured_m_s2.isAllFinite();
}

bool sameCommand(const IndiPositionLoop::Output &a, const IndiPositionLoop::Output &b)
{
	constexpr float kTolerance = 1e-9f;
	return (fabsf(a.thrust - b.thrust) < kTolerance) && ((a.q_d - b.q_d).norm() < kTolerance)
	       && (fabsf(a.yawspeed_rad_s - b.yawspeed_rad_s) < kTolerance)
	       && ((a.rate_feedforward_rad_s - b.rate_feedforward_rad_s).norm() < kTolerance);
}

// Point mass with the attitude of the setpoint and the thrust of the command, the acceleration measured without delay
struct PointMass {
	Vector3f position{kPosition};
	Vector3f velocity{};
	Quatf q{};
	float thrust{kHoverThrust};
	float report_offset{0.f};   // reported collective thrust minus the thrust that acts

	IndiPositionLoop::Input input(const IndiPositionLoop::Setpoint &setpoint) const
	{
		IndiPositionLoop::Input in;
		in.position_m = position;
		in.velocity_m_s = velocity;
		in.q = q;
		in.specific_force_body_m_s2 = Vector3f(0.f, 0.f, -kG / kHoverThrust * thrust);
		in.mean_u = thrust + report_offset;
		in.mean_u_valid = true;
		in.setpoint = setpoint;
		in.dt_s = kDt_s;
		return in;
	}

	void step(const IndiPositionLoop::Output &output)
	{
		q = output.q_d;
		thrust = output.thrust;
		const Vector3f acceleration = Dcmf(q) * Vector3f(0.f, 0.f, -kG / kHoverThrust * thrust) + Vector3f(0.f, 0.f, kG);
		position += velocity * kDt_s + acceleration * (0.5f * kDt_s * kDt_s);
		velocity += acceleration * kDt_s;
	}
};

} // namespace

TEST(IndiPositionLoopTest, ResetOutputIsTheMeasuredAttitudeAndThrust)
{
	IndiPositionLoop loop;
	loop.setConfig(plainConfig());
	IndiPositionLoop::MeasuredState state = hoverState();
	state.q = Quatf(Eulerf(0.2f, -0.1f, 1.f));
	state.collective_thrust = 0.43f;

	const IndiPositionLoop::Output output = loop.reset(state);

	EXPECT_NEAR(fabsf(output.q_d.dot(state.q)), 1.f, 1e-6f);
	EXPECT_NEAR(output.thrust, 0.43f, 1e-6f);
	EXPECT_EQ(output.rate_feedforward_rad_s, Vector3f());
	EXPECT_FLOAT_EQ(output.yawspeed_rad_s, 0.f);

	// until the first accepted cycle the reset output is what a rejected cycle repeats
	IndiPositionLoop::Input input = hoverInput();
	input.dt_s = 0.f;
	const IndiPositionLoop::Output held = loop.update(input);
	EXPECT_TRUE(held.held);
	EXPECT_TRUE(sameCommand(held, output));
}

TEST(IndiPositionLoopTest, ResetWithNonFiniteStateGivesALevelAttitudeAndZeroThrust)
{
	IndiPositionLoop loop;
	loop.setConfig(plainConfig());
	IndiPositionLoop::MeasuredState state;
	state.q = Quatf(kNaN, kNaN, kNaN, kNaN);
	state.specific_force_body_m_s2 = Vector3f(kNaN, kNaN, kNaN);
	state.collective_thrust = kNaN;

	const IndiPositionLoop::Output output = loop.reset(state);

	EXPECT_TRUE(finite(output));
	EXPECT_NEAR(tilt(output.q_d), 0.f, 1e-6f);
	EXPECT_FLOAT_EQ(output.thrust, 0.f);
}

TEST(IndiPositionLoopTest, ResetWithNegativeCollectiveThrustGivesZeroThrust)
{
	IndiPositionLoop loop;
	loop.setConfig(plainConfig());
	IndiPositionLoop::MeasuredState state = hoverState();
	state.collective_thrust = -0.2f;

	const IndiPositionLoop::Output output = loop.reset(state);

	EXPECT_FLOAT_EQ(output.thrust, 0.f);
}

TEST(IndiPositionLoopTest, ResetMeasuredThrustFeedsTheDelayedMeasurementOfTheFirstCycles)
{
	// the rotors report 0.6 while the collective thrust is 0.5 and the accelerometer reads the hover: the command is
	// the thrust of the delayed measurement, which in the first cycles is the value the reset stored
	IndiPositionLoop loop;
	IndiPositionLoop::Config config = plainConfig();
	config.measurement_delay_samples = 3;
	loop.setConfig(config);
	IndiPositionLoop::MeasuredState state = hoverState();
	state.collective_thrust = 0.5f;
	state.mean_u = 0.6f;
	loop.reset(state);

	IndiPositionLoop::Input input = hoverInput();
	input.mean_u = 0.6f;
	const IndiPositionLoop::Output output = run(loop, input, 1);

	EXPECT_NEAR(output.thrust, 0.6f, 1e-4f);
}

TEST(IndiPositionLoopTest, FirstCycleAfterResetAtAHoverWithAThrustOffsetHasNoStep)
{
	// the rotors report more thrust than the hover needs (idle offset): the first command is the measured thrust
	IndiPositionLoop loop;
	loop.setConfig(plainConfig());
	IndiPositionLoop::MeasuredState state = hoverState();
	state.q = Quatf(Eulerf(0.f, 0.f, 1.5f));
	state.collective_thrust = 0.55f;
	state.mean_u = 0.55f;
	loop.reset(state);

	IndiPositionLoop::Input input = hoverInput();
	input.q = state.q;
	input.mean_u = 0.55f;
	input.setpoint.yaw_rad = 1.5f;
	const IndiPositionLoop::Output output = loop.update(input);

	EXPECT_FALSE(output.held);
	EXPECT_NEAR(output.thrust, 0.55f, 1e-4f);
	EXPECT_NEAR(tilt(output.q_d), 0.f, 1e-4f);
	EXPECT_NEAR(Eulerf(output.q_d).psi(), 1.5f, 1e-4f);
}

TEST(IndiPositionLoopTest, FirstCycleAfterResetInSteadyAccelerationHasNoStep)
{
	// accelerating north at 2 m/s^2 with the attitude and thrust that produce it, the setpoint is that acceleration
	const Vector3f acceleration(2.f, 0.f, 0.f);
	const Vector3f thrust_vector = acceleration - Vector3f(0.f, 0.f, kG); // specific force in the world frame
	const float accel_per_thrust = kG / kHoverThrust;
	const Quatf q = Quatf(Eulerf(0.f, -atan2f(acceleration(0), kG), 0.3f));
	const Vector3f f_b = Dcmf(q).transpose() * thrust_vector;
	const float collective = thrust_vector.norm() / accel_per_thrust;

	IndiPositionLoop loop;
	loop.setConfig(plainConfig());
	IndiPositionLoop::MeasuredState state;
	state.q = q;
	state.specific_force_body_m_s2 = f_b;
	state.collective_thrust = collective;
	state.mean_u = collective;
	loop.reset(state);

	IndiPositionLoop::Input input = hoverInput();
	input.q = q;
	input.specific_force_body_m_s2 = f_b;
	input.mean_u = collective;
	input.setpoint = IndiPositionLoop::Setpoint();
	input.setpoint.acceleration_m_s2 = acceleration;
	input.setpoint.yaw_rad = 0.3f;
	const IndiPositionLoop::Output output = loop.update(input);

	EXPECT_FALSE(output.held);
	EXPECT_NEAR(output.thrust, collective, 1e-4f);
	EXPECT_NEAR(fabsf(output.q_d.dot(q)), 1.f, 1e-5f);
	EXPECT_NEAR(output.acceleration_measured_m_s2(0), 2.f, 1e-4f);
}

TEST(IndiPositionLoopTest, PositionErrorGivesAnAccelerationOfTheGainsProduct)
{
	const IndiPositionLoop::Config config = plainConfig();
	const float error_m = 0.7f;

	for (int axis = 0; axis < 3; axis++) {
		for (float sign : {1.f, -1.f}) {
			IndiPositionLoop loop;
			startAtHover(loop, config);
			IndiPositionLoop::Input input = hoverInput();
			input.setpoint.position_m(axis) += sign * error_m;
			const IndiPositionLoop::Output output = loop.update(input);

			for (int i = 0; i < 3; i++) {
				const float expected = (i == axis) ?
						       sign * error_m * config.position_p_gain(i) * config.velocity_p_gain(i) : 0.f;
				EXPECT_NEAR(output.acceleration_setpoint_m_s2(i), expected, 1e-4f)
						<< "axis " << axis << " sign " << sign << " component " << i;
			}
		}
	}
}

TEST(IndiPositionLoopTest, VelocityErrorGivesAnAccelerationAgainstTheVelocity)
{
	const IndiPositionLoop::Config config = plainConfig();

	for (int axis = 0; axis < 3; axis++) {
		IndiPositionLoop loop;
		startAtHover(loop, config);
		IndiPositionLoop::Input input = hoverInput();
		input.velocity_m_s(axis) = 0.5f;
		const IndiPositionLoop::Output output = loop.update(input);

		for (int i = 0; i < 3; i++) {
			const float expected = (i == axis) ? -0.5f * config.velocity_p_gain(i) : 0.f;
			EXPECT_NEAR(output.acceleration_setpoint_m_s2(i), expected, 1e-4f) << "axis " << axis << " component " << i;
		}
	}
}

TEST(IndiPositionLoopTest, VelocityAndAccelerationFeedforwardAddToTheLoop)
{
	const IndiPositionLoop::Config config = plainConfig();
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = hoverInput();
	input.velocity_m_s = Vector3f(0.5f, -0.5f, 0.2f);
	input.setpoint = IndiPositionLoop::Setpoint();
	input.setpoint.velocity_m_s = Vector3f(1.f, 0.5f, -0.4f);
	input.setpoint.acceleration_m_s2 = Vector3f(0.3f, -0.2f, 0.1f);
	const IndiPositionLoop::Output output = loop.update(input);

	for (int i = 0; i < 3; i++) {
		const float expected = config.velocity_p_gain(i) * (input.setpoint.velocity_m_s(i) - input.velocity_m_s(i))
				       + input.setpoint.acceleration_m_s2(i);
		EXPECT_NEAR(output.acceleration_setpoint_m_s2(i), expected, 1e-4f) << "component " << i;
	}
}

TEST(IndiPositionLoopTest, VelocityIntegralIsNotAccumulatedWithZeroIntegralGain)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	input.velocity_m_s = Vector3f(0.3f, -0.3f, 0.2f);

	const IndiPositionLoop::Output first = loop.update(input);
	const IndiPositionLoop::Output last = run(loop, input, 500);

	EXPECT_NEAR((last.acceleration_setpoint_m_s2 - first.acceleration_setpoint_m_s2).norm(), 0.f, 1e-5f);
}

TEST(IndiPositionLoopTest, AccelerationSetpointTiltsTheThrustVectorTowardsIt)
{
	const float accel_m_s2 = 2.f;
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());

	for (int axis = 0; axis < 2; axis++) {
		IndiPositionLoop::Input input = hoverInput();
		input.setpoint = IndiPositionLoop::Setpoint();
		input.setpoint.acceleration_m_s2 = Vector3f();
		input.setpoint.acceleration_m_s2(axis) = accel_m_s2;
		input.setpoint.yaw_rad = 0.f;
		const IndiPositionLoop::Output output = loop.update(input);
		const Vector3f z_body = bodyZ(output.q_d);

		// the thrust vector is -z_body: it has the sign of the acceleration, so z_body has the opposite sign
		EXPECT_LT(z_body(axis), 0.f) << "axis " << axis;
		EXPECT_NEAR(tilt(output.q_d), atan2f(accel_m_s2, kG), 1e-3f) << "axis " << axis;
		EXPECT_NEAR(z_body(1 - axis), 0.f, 1e-4f) << "axis " << axis;
	}
}

TEST(IndiPositionLoopTest, MeasuredAccelerationExcessReducesTheCommandedAcceleration)
{
	const float excess_m_s2 = 0.5f;
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());

	// the vehicle accelerates north and east by more than commanded, with the setpoint on the position
	IndiPositionLoop::Input input = hoverInput();
	input.specific_force_body_m_s2 = Vector3f(excess_m_s2, excess_m_s2, -kG);
	const IndiPositionLoop::Output output = loop.update(input);
	const Vector3f z_body = bodyZ(output.q_d);

	// the thrust vector points back, z_body points forward
	EXPECT_GT(z_body(0), 0.f);
	EXPECT_GT(z_body(1), 0.f);
	EXPECT_NEAR(z_body(0) / z_body(2), excess_m_s2 / kG, 1e-3f);
	EXPECT_NEAR(z_body(1) / z_body(2), excess_m_s2 / kG, 1e-3f);
	EXPECT_NEAR(output.acceleration_measured_m_s2(0), excess_m_s2, 1e-4f);
}

TEST(IndiPositionLoopTest, MeasuredVerticalAccelerationExcessReducesTheThrust)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());

	// 20 percent more thrust than the hover, measured as a climb acceleration of 0.2 g, no vertical command
	IndiPositionLoop::Input input = hoverInput();
	input.specific_force_body_m_s2 = Vector3f(0.f, 0.f, -1.2f * kG);
	input.mean_u = 0.6f;
	const IndiPositionLoop::Output output = loop.update(input);

	EXPECT_NEAR(output.thrust, kHoverThrust, 1e-4f);
}

TEST(IndiPositionLoopTest, ThrustFollowsTheHoverThrustOfTheThrustModel)
{
	for (float hover_thrust : {0.4f, 0.6f}) {
		IndiPositionLoop::Config config = plainConfig();
		config.hover_thrust = hover_thrust;
		IndiPositionLoop loop;
		loop.setConfig(config);
		IndiPositionLoop::MeasuredState state = hoverState();
		state.collective_thrust = hover_thrust;
		state.mean_u = hover_thrust;
		loop.reset(state);

		// climb acceleration of 2 m/s^2 from the hover
		IndiPositionLoop::Input input = hoverInput();
		input.mean_u = hover_thrust;
		input.setpoint = IndiPositionLoop::Setpoint();
		input.setpoint.acceleration_m_s2 = Vector3f(0.f, 0.f, -2.f);
		const IndiPositionLoop::Output output = loop.update(input);

		EXPECT_NEAR(output.thrust, hover_thrust * (kG + 2.f) / kG, 1e-4f) << "hover thrust " << hover_thrust;
	}
}

TEST(IndiPositionLoopTest, AccelerationSetpointIsPositionAndVelocityErrorThroughTheGains)
{
	const IndiPositionLoop::Config config = plainConfig();
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = hoverInput();
	const Vector3f position_error(0.5f, -0.25f, 0.2f);
	input.setpoint.position_m += position_error;
	input.velocity_m_s = Vector3f(0.1f, -0.2f, 0.3f);
	const IndiPositionLoop::Output output = loop.update(input);

	for (int i = 0; i < 3; i++) {
		const float expected = config.velocity_p_gain(i) *
				       (config.position_p_gain(i) * position_error(i) - input.velocity_m_s(i));
		EXPECT_NEAR(output.acceleration_setpoint_m_s2(i), expected, 1e-5f) << "axis " << i;
	}
}

TEST(IndiPositionLoopTest, HorizontalVelocityLimitBoundsTheAccelerationOfALargeError)
{
	IndiPositionLoop::Config config = plainConfig();
	config.velocity_xy_max_m_s = 2.f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.position_m += Vector3f(300.f, 400.f, 0.f);
	const IndiPositionLoop::Output output = loop.update(input);

	// velocity setpoint of 2 m/s along the position error scaled by the gains
	const Vector2f direction = Vector2f(300.f * config.position_p_gain(0), 400.f * config.position_p_gain(1)).normalized();
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(0), direction(0) * 2.f * config.velocity_p_gain(0), 1e-3f);
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(1), direction(1) * 2.f * config.velocity_p_gain(1), 1e-3f);
}

TEST(IndiPositionLoopTest, VerticalVelocityLimitsBoundTheAccelerationOfALargeError)
{
	IndiPositionLoop::Config config = plainConfig();
	config.velocity_up_max_m_s = 2.f;
	config.velocity_down_max_m_s = 1.f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.position_m(2) -= 100.f; // 100 m above
	EXPECT_NEAR(loop.update(input).acceleration_setpoint_m_s2(2), -2.f * config.velocity_p_gain(2), 1e-3f);

	input.setpoint.position_m(2) = kPosition(2) + 100.f; // 100 m below
	EXPECT_NEAR(loop.update(input).acceleration_setpoint_m_s2(2), 1.f * config.velocity_p_gain(2), 1e-3f);
}

TEST(IndiPositionLoopTest, TiltLimitBoundsTheAttitudeSetpoint)
{
	IndiPositionLoop::Config config = plainConfig();
	config.tilt_max_rad = math::radians(30.f);
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.position_m += Vector3f(-20.f, 20.f, 0.f);
	const IndiPositionLoop::Output output = loop.update(input);

	EXPECT_NEAR(tilt(output.q_d), math::radians(30.f), 1e-3f);
	// the direction is kept: north-west acceleration setpoint, equal and opposite horizontal parts
	EXPECT_GT(bodyZ(output.q_d)(0), 0.f);
	EXPECT_LT(bodyZ(output.q_d)(1), 0.f);

	// below the limit the setpoint is not changed
	input = hoverInput();
	input.setpoint.position_m += Vector3f(0.1f, 0.f, 0.f);
	const float expected_tilt = atan2f(0.1f * config.position_p_gain(0) * config.velocity_p_gain(0), kG);
	EXPECT_NEAR(tilt(loop.update(input).q_d), expected_tilt, 1e-3f);
}

TEST(IndiPositionLoopTest, ThrustLimitsBoundTheCollectiveThrust)
{
	IndiPositionLoop::Config config = plainConfig();
	config.thrust_min = 0.3f;
	config.thrust_max = 0.8f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.position_m(2) -= 100.f; // climb at the velocity limit: 12 m/s^2, 1.1 hover thrust
	IndiPositionLoop::Output output = loop.update(input);
	EXPECT_NEAR(output.thrust, 0.8f, 1e-5f);

	input.setpoint.position_m(2) = kPosition(2) + 100.f; // descent at the velocity limit: 6 m/s^2, 0.2 thrust
	output = loop.update(input);
	EXPECT_NEAR(output.thrust, 0.3f, 1e-5f);
}

TEST(IndiPositionLoopTest, ThrustVectorStaysUnderTheCeilingAndKeepsTheHorizontalMargin)
{
	IndiPositionLoop::Config config = plainConfig();
	config.thrust_max = 0.8f;
	config.thrust_xy_margin = 0.3f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	// climb at the velocity limit together with a large horizontal step: both demands are above the ceiling
	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.position_m += Vector3f(20.f, 0.f, -100.f);
	IndiPositionLoop::Output output = loop.update(input);

	// the horizontal part of the thrust is the margin, the vertical part what is left of the ceiling
	EXPECT_NEAR(sinf(tilt(output.q_d)), 0.3f / 0.8f, 1e-3f);
	EXPECT_NEAR(output.thrust, 0.8f * cosf(tilt(output.q_d)), 1e-3f);

	// without a margin the vertical demand takes the whole ceiling
	config.thrust_xy_margin = 0.f;
	startAtHover(loop, config);
	output = loop.update(input);
	EXPECT_NEAR(tilt(output.q_d), 0.f, 1e-3f);
	EXPECT_NEAR(output.thrust, 0.8f, 1e-4f);
}

TEST(IndiPositionLoopTest, HorizontalDemandBelowTheMarginIsNotLimitedByIt)
{
	IndiPositionLoop::Config config = plainConfig();
	config.thrust_max = 0.8f;
	config.thrust_xy_margin = 0.3f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.position_m += Vector3f(0.5f, 0.f, -100.f);
	const IndiPositionLoop::Output output = loop.update(input);

	// horizontal acceleration 0.5 * 1.2 * 2.4 m/s^2 at the thrust scale of the hover
	const float horizontal_thrust = 0.5f * 1.2f * 2.4f / (kG / kHoverThrust);
	ASSERT_LT(horizontal_thrust, 0.3f);
	EXPECT_NEAR(tanf(tilt(output.q_d)), horizontal_thrust / sqrtf(0.64f - horizontal_thrust * horizontal_thrust), 2e-3f);
}

TEST(IndiPositionLoopTest, YawSetpointAndYawRateAreOutputs)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.yaw_rad = 1.f;
	input.setpoint.yawspeed_rad_s = -0.4f;
	IndiPositionLoop::Output output = loop.update(input);

	EXPECT_NEAR(Eulerf(output.q_d).psi(), 1.f, 1e-4f);
	EXPECT_FLOAT_EQ(output.yawspeed_rad_s, -0.4f);

	// no yaw setpoint: the yaw of the estimate is kept, no yaw rate
	input.q = Quatf(Eulerf(0.f, 0.f, 0.7f));
	input.setpoint.yaw_rad = kNaN;
	input.setpoint.yawspeed_rad_s = kNaN;
	output = loop.update(input);

	EXPECT_NEAR(Eulerf(output.q_d).psi(), 0.7f, 1e-4f);
	EXPECT_FLOAT_EQ(output.yawspeed_rad_s, 0.f);
}

TEST(IndiPositionLoopTest, JerkSetpointGivesABodyRateFeedforward)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.jerk_m_s3 = Vector3f(0.f, 5.f, 0.f);
	IndiPositionLoop::Output output = loop.update(input);

	// jerk to the east rolls right (positive), jerk to the north pitches down (negative), thrust is 1 g
	EXPECT_NEAR(output.rate_feedforward_rad_s(0), 5.f / kG, 1e-3f);
	EXPECT_NEAR(output.rate_feedforward_rad_s(1), 0.f, 1e-4f);
	EXPECT_FLOAT_EQ(output.rate_feedforward_rad_s(2), 0.f);

	input.setpoint.jerk_m_s3 = Vector3f(5.f, 0.f, 0.f);
	output = loop.update(input);
	EXPECT_NEAR(output.rate_feedforward_rad_s(0), 0.f, 1e-4f);
	EXPECT_NEAR(output.rate_feedforward_rad_s(1), -5.f / kG, 1e-3f);
}

TEST(IndiPositionLoopTest, JerkFeedforwardIsInTheBodyFrameAtAHeadingAwayFromNorth)
{
	// heading east: the body x axis points east and the body y axis south
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	input.q = Quatf(Eulerf(0.f, 0.f, math::radians(90.f)));
	input.setpoint.yaw_rad = math::radians(90.f);
	input.setpoint.yawspeed_rad_s = -0.4f;

	// jerk to the north is along the negative body y axis: a negative roll rate
	input.setpoint.jerk_m_s3 = Vector3f(5.f, 0.f, 0.f);
	IndiPositionLoop::Output output = loop.update(input);
	EXPECT_NEAR(output.rate_feedforward_rad_s(0), -5.f / kG, 1e-3f);
	EXPECT_NEAR(output.rate_feedforward_rad_s(1), 0.f, 1e-3f);
	EXPECT_FLOAT_EQ(output.yawspeed_rad_s, -0.4f);

	// jerk to the east is along the body x axis: a negative pitch rate
	input.setpoint.jerk_m_s3 = Vector3f(0.f, 5.f, 0.f);
	output = loop.update(input);
	EXPECT_NEAR(output.rate_feedforward_rad_s(0), 0.f, 1e-3f);
	EXPECT_NEAR(output.rate_feedforward_rad_s(1), -5.f / kG, 1e-3f);
}

TEST(IndiPositionLoopTest, JerkFeedforwardUsesTheTiltOfTheAttitudeSetpoint)
{
	// an acceleration setpoint to the north tilts the setpoint attitude, the jerk maps through that attitude
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	const float a_north = 2.f;
	input.setpoint.acceleration_m_s2 = Vector3f(a_north, 0.f, 0.f);
	input.setpoint.jerk_m_s3 = Vector3f(5.f, 0.f, 0.f);
	const IndiPositionLoop::Output output = loop.update(input);

	// pitch rate = -(jerk . x_b) / c with x_b tilted by atan(a / g) and c = sqrt(g^2 + a^2)
	const float c = sqrtf(kG * kG + a_north * a_north);
	EXPECT_NEAR(output.rate_feedforward_rad_s(1), -5.f * (kG / c) / c, 1e-3f);
	// not the level attitude result
	EXPECT_GT(fabsf(output.rate_feedforward_rad_s(1) - (-5.f / kG)), 0.01f);
}

TEST(IndiPositionLoopTest, JerkFeedforwardCanBeSwitchedOff)
{
	IndiPositionLoop::Config config = plainConfig();
	config.jerk_feedforward = false;
	IndiPositionLoop loop;
	startAtHover(loop, config);
	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.jerk_m_s3 = Vector3f(0.f, 5.f, 0.f);

	EXPECT_EQ(loop.update(input).rate_feedforward_rad_s, Vector3f());
}

TEST(IndiPositionLoopTest, MissingJerkIsDerivedFromTheAccelerationFeedforward)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	input.setpoint = IndiPositionLoop::Setpoint();
	IndiPositionLoop::Output output;

	// acceleration feedforward to the east that ramps by 4 m/s^3
	for (int i = 0; i < 30; i++) {
		input.setpoint.acceleration_m_s2 = Vector3f(0.f, 4.f * kDt_s * static_cast<float>(i), 0.f);
		input.setpoint.timestamp_us += static_cast<uint64_t>(kDt_s * 1e6f);
		output = loop.update(input);
	}

	EXPECT_GT(output.rate_feedforward_rad_s(0), 0.2f);
	EXPECT_LT(output.rate_feedforward_rad_s(0), 4.f / kG * 1.2f);
}

TEST(IndiPositionLoopTest, FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	run(loop, input, 20);

	// a ramp of the position setpoint changes the feedback acceleration, the setpoint has no feedforward
	IndiPositionLoop::Output output;

	for (int i = 0; i < 30; i++) {
		input.setpoint.position_m(1) += 0.02f;
		output = loop.update(input);
		EXPECT_NEAR(output.rate_feedforward_rad_s.norm(), 0.f, 1e-4f) << "cycle " << i;
	}

	EXPECT_GT(output.acceleration_setpoint_m_s2(1), 1.f);
}

TEST(IndiPositionLoopTest, MeasurementFilterFollowsTheConfiguredCutoffAndRate)
{
	IndiPositionLoop::Config config = plainConfig();
	config.sample_rate_hz = 200.f;
	config.measurement_cutoff_hz = 15.f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	// the same filter as the reference, started at the hover force, fed with a step of the north specific force
	math::LowPassFilter2p<Vector3f> reference(config.sample_rate_hz, config.measurement_cutoff_hz);
	reference.reset(Vector3f(0.f, 0.f, -kG));
	IndiPositionLoop::Input input = hoverInput();
	input.specific_force_body_m_s2 = Vector3f(1.f, 0.f, -kG);

	for (int i = 0; i < 6; i++) {
		const IndiPositionLoop::Output output = loop.update(input);
		const Vector3f filtered = reference.apply(input.specific_force_body_m_s2);
		EXPECT_NEAR(output.acceleration_measured_m_s2(0), filtered(0), 1e-4f) << "cycle " << i;
	}
}

TEST(IndiPositionLoopTest, MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples)
{
	for (int delay : {0, 2}) {
		IndiPositionLoop::Config config = plainConfig();
		config.measurement_delay_samples = delay;
		IndiPositionLoop loop;
		startAtHover(loop, config);

		// the measured thrust steps up while the measured acceleration does not
		IndiPositionLoop::Input input = hoverInput();
		input.mean_u = 0.6f;

		for (int i = 0; i < 4; i++) {
			const IndiPositionLoop::Output output = loop.update(input);
			const float expected = (i < delay) ? kHoverThrust : 0.6f;
			EXPECT_NEAR(output.thrust, expected, 1e-4f) << "delay " << delay << " cycle " << i;
		}
	}
}

TEST(IndiPositionLoopTest, CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant)
{
	IndiPositionLoop::Config config = plainConfig();
	config.blend_time_constant_s = 0.5f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	// the rotors report 0.05 more thrust than commanded
	IndiPositionLoop::Output output;
	const int cycles_in_one_time_constant = static_cast<int>(config.blend_time_constant_s / kDt_s);

	for (int i = 0; i < cycles_in_one_time_constant; i++) {
		output = loop.update(offsetHoverInput(0.55f, output.blend));
	}

	// first order response towards the gap of -0.05
	EXPECT_NEAR(output.blend, -0.05f * (1.f - expf(-1.f)), 0.004f);

	for (int i = 0; i < 1000; i++) {
		output = loop.update(offsetHoverInput(0.55f, output.blend));
	}

	EXPECT_NEAR(output.blend, -0.05f, 1e-3f);
	EXPECT_NEAR(output.thrust, kHoverThrust, 2e-3f);
}

TEST(IndiPositionLoopTest, AllocatorSaturationHoldsTheBlend)
{
	IndiPositionLoop::Config config = plainConfig();
	config.blend_time_constant_s = 0.2f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Input input = offsetHoverInput(0.55f, 0.f);
	input.allocator_saturated = true;
	IndiPositionLoop::Output output = run(loop, input, 200);

	EXPECT_FLOAT_EQ(output.blend, 0.f);
	EXPECT_TRUE(output.blend_frozen);

	for (int i = 0; i < 200; i++) {
		input = offsetHoverInput(0.55f, output.blend);
		output = loop.update(input);
	}

	EXPECT_LT(output.blend, -0.04f);
	EXPECT_FALSE(output.blend_frozen);
}

TEST(IndiPositionLoopTest, BlendRemovesTheSteadyErrorOfAThrustReportOffset)
{
	// the rotors report 0.05 less thrust than they produce: without the blend the vehicle sinks until the
	// position loop makes up the difference
	for (bool blend_on : {false, true}) {
		IndiPositionLoop::Config config = plainConfig();
		config.blend_time_constant_s = blend_on ? 0.3f : 0.f;
		IndiPositionLoop loop;
		loop.setConfig(config);
		loop.reset(hoverState());
		PointMass mass;
		mass.report_offset = -0.05f;

		IndiPositionLoop::Setpoint setpoint;
		setpoint.position_m = kPosition;
		setpoint.yaw_rad = 0.f;
		IndiPositionLoop::Output output;

		for (int i = 0; i < 3000; i++) {
			output = loop.update(mass.input(setpoint));
			mass.step(output);
		}

		const float sink_m = mass.position(2) - kPosition(2);

		if (blend_on) {
			EXPECT_LT(fabsf(sink_m), 0.01f);
			EXPECT_NEAR(output.blend, 0.05f, 2e-3f);

		} else {
			// a_c - a_f = 0.05 g_t at rest, a_c = Kp Kv sink
			EXPECT_NEAR(sink_m, 0.05f * kG / kHoverThrust / (config.position_p_gain(2) * config.velocity_p_gain(2)), 0.01f);
		}
	}
}

TEST(IndiPositionLoopTest, ResetClearsTheBlendAndTheJerkHistory)
{
	IndiPositionLoop::Config config = plainConfig();
	config.blend_time_constant_s = 0.2f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	IndiPositionLoop::Output output;

	for (int i = 0; i < 300; i++) {
		IndiPositionLoop::Input input = offsetHoverInput(0.55f, output.blend);
		input.setpoint = IndiPositionLoop::Setpoint();
		input.setpoint.position_m = kPosition;
		input.setpoint.acceleration_m_s2 = Vector3f(0.f, 0.f, 0.f);
		output = loop.update(input);
	}

	ASSERT_LT(output.blend, -0.04f);

	// a step of the acceleration feedforward right after the reset is not differentiated
	loop.reset(hoverState());
	IndiPositionLoop::Input input = hoverInput();
	input.setpoint.acceleration_m_s2 = Vector3f(0.f, 3.f, 0.f);
	output = loop.update(input);

	EXPECT_FLOAT_EQ(output.blend, 0.f);
	EXPECT_NEAR(output.rate_feedforward_rad_s.norm(), 0.f, 1e-4f);
}

TEST(IndiPositionLoopTest, InvalidSpecificForceRunsOnTheThrustModel)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	input.specific_force_body_m_s2 = Vector3f(kNaN, kNaN, kNaN);
	input.specific_force_valid = false;
	const IndiPositionLoop::Output output = run(loop, input, 10);

	EXPECT_FALSE(output.held);
	EXPECT_TRUE(finite(output));
	EXPECT_NEAR(output.thrust, kHoverThrust, 1e-4f);
	EXPECT_NEAR(tilt(output.q_d), 0.f, 1e-4f);
}

TEST(IndiPositionLoopTest, InvalidCollectiveThrustMeasurementIsAcceptedWithoutValue)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());
	IndiPositionLoop::Input input = hoverInput();
	input.mean_u = kNaN;
	input.mean_u_valid = false;
	const IndiPositionLoop::Output output = run(loop, input, 10);

	EXPECT_FALSE(output.held);
	EXPECT_TRUE(finite(output));
	EXPECT_NEAR(output.thrust, kHoverThrust, 1e-4f);
}

TEST(IndiPositionLoopTest, RejectedInputsRepeatThePreviousOutputAndRecover)
{
	IndiPositionLoop loop;
	startAtHover(loop, plainConfig());

	IndiPositionLoop::Input good = hoverInput();
	good.setpoint.position_m += Vector3f(1.f, 0.f, 0.f);
	const IndiPositionLoop::Output reference = loop.update(good);
	ASSERT_FALSE(reference.held);

	struct Case {
		const char *name;
		IndiPositionLoop::Input input;
	};
	std::vector<Case> cases;
	auto add = [&](const char *name, const IndiPositionLoop::Input & input) { cases.push_back(Case{name, input}); };

	IndiPositionLoop::Input in = good;
	in.position_m(0) = kNaN;
	add("position not finite with a position setpoint", in);

	in = good;
	in.velocity_m_s = Vector3f(kNaN, kNaN, kNaN);
	in.setpoint = IndiPositionLoop::Setpoint();
	in.setpoint.velocity_m_s = Vector3f(1.f, 0.f, 0.f);
	add("velocity not finite with a velocity setpoint", in);

	in = good;
	in.setpoint = IndiPositionLoop::Setpoint();
	add("no setpoint", in);

	in = good;
	in.setpoint.position_m(1) = kNaN;
	add("position setpoint of one horizontal axis only", in);

	in = good;
	in.q = Quatf(kNaN, 0.f, 0.f, 0.f);
	add("attitude not finite", in);

	in = good;
	in.q = Quatf(0.f, 0.f, 0.f, 0.f);
	add("attitude of zero norm", in);

	in = good;
	in.q = Quatf(0.01f, 0.f, 0.f, 0.f);
	add("attitude of tiny norm", in);

	in = good;
	in.specific_force_body_m_s2 = Vector3f(kNaN, 0.f, -kG);
	add("specific force not finite but flagged valid", in);

	in = good;
	in.mean_u = kNaN;
	add("collective thrust not finite but flagged valid", in);

	in = good;
	in.dt_s = 0.f;
	add("cycle time zero", in);

	in = good;
	in.dt_s = kNaN;
	add("cycle time not finite", in);

	in = good;
	in.dt_s = 2.f;
	add("cycle time too long", in);

	in = good;
	in.dt_s = -kDt_s;
	add("cycle time negative", in);

	for (const Case &c : cases) {
		const IndiPositionLoop::Output output = loop.update(c.input);
		EXPECT_TRUE(output.held) << c.name;
		EXPECT_TRUE(finite(output)) << c.name;
		EXPECT_TRUE(sameCommand(output, reference)) << c.name;
	}

	const IndiPositionLoop::Output recovered = loop.update(good);
	EXPECT_FALSE(recovered.held);
	EXPECT_NEAR(recovered.acceleration_setpoint_m_s2(0), reference.acceleration_setpoint_m_s2(0), 1e-4f);
}

TEST(IndiPositionLoopTest, DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits)
{
	IndiPositionLoop::Config config = plainConfig();
	config.velocity_xy_max_m_s = 5.f;
	config.velocity_up_max_m_s = 2.f;
	config.velocity_down_max_m_s = 1.f;
	config.tilt_max_rad = math::radians(35.f);
	config.thrust_min = 0.2f;
	config.thrust_max = 0.9f;
	IndiPositionLoop loop;
	startAtHover(loop, config);

	// hold at the entry point, then a setpoint far away in every direction
	IndiPositionLoop::Input input = hoverInput();
	run(loop, input, 100);

	for (float direction : {1.f, -1.f}) {
		input.setpoint.position_m = kPosition + direction * Vector3f(5000.f, -3000.f, 800.f);

		for (int i = 0; i < 20; i++) {
			const IndiPositionLoop::Output output = loop.update(input);
			ASSERT_TRUE(finite(output));
			EXPECT_LE(tilt(output.q_d), config.tilt_max_rad + 1e-3f);
			EXPECT_GE(output.thrust, config.thrust_min - 1e-5f);
			EXPECT_LE(output.thrust, config.thrust_max + 1e-5f);
			EXPECT_LE(Vector2f(output.acceleration_setpoint_m_s2).norm(),
				  config.velocity_xy_max_m_s * config.velocity_p_gain(1) + 1e-3f);
			EXPECT_LE(fabsf(output.acceleration_setpoint_m_s2(2)),
				  config.velocity_up_max_m_s * config.velocity_p_gain(2) + 1e-3f);
		}
	}
}

TEST(IndiPositionLoopTest, ClosedLoopOnAPointMassReachesTheSetpoint)
{
	for (bool measurement_dynamics : {false, true}) {
		IndiPositionLoop::Config config = plainConfig();

		if (measurement_dynamics) {
			// default filter, delay and blend
			config = IndiPositionLoop::Config();
		}

		IndiPositionLoop loop;
		loop.setConfig(config);
		PointMass mass;
		IndiPositionLoop::MeasuredState state = hoverState();
		loop.reset(state);

		IndiPositionLoop::Setpoint setpoint;
		setpoint.position_m = kPosition + Vector3f(3.f, -2.f, -1.5f);
		setpoint.yaw_rad = 0.f;

		for (int i = 0; i < 2000; i++) {
			const IndiPositionLoop::Output output = loop.update(mass.input(setpoint));
			ASSERT_FALSE(output.held);
			mass.step(output);
		}

		EXPECT_NEAR((mass.position - setpoint.position_m).norm(), 0.f, 0.03f) << "dynamics " << measurement_dynamics;
		EXPECT_NEAR(mass.velocity.norm(), 0.f, 0.02f);
		EXPECT_NEAR(mass.thrust, kHoverThrust, 0.01f);
	}
}

namespace
{

// Velocity error of 0.2 m/s north and 0.1 m/s east at a held position
IndiPositionLoop::Input velocityErrorInput()
{
	IndiPositionLoop::Input input = hoverInput();
	input.velocity_m_s = Vector3f(-0.2f, -0.1f, 0.f);
	return input;
}

IndiPositionLoop::Config integralConfig()
{
	IndiPositionLoop::Config config = plainConfig();
	config.velocity_xy_integral_gain = 0.48f;
	return config;
}

}

TEST(IndiPositionLoopTest, VelocityIntegralAddsToTheHorizontalAccelerationOnly)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());
	const IndiPositionLoop::Input input = velocityErrorInput();

	const IndiPositionLoop::Output first = loop.update(input);
	const IndiPositionLoop::Output last = run(loop, input, 400);

	// 4 s at 0.48 1/s^2 on 0.2 m/s north and 0.1 m/s east
	EXPECT_NEAR(loop.velocityIntegral()(0), 0.384f, 0.01f);
	EXPECT_NEAR(loop.velocityIntegral()(1), 0.192f, 0.01f);
	EXPECT_NEAR(last.acceleration_setpoint_m_s2(0) - first.acceleration_setpoint_m_s2(0), 0.384f, 0.01f);
	EXPECT_NEAR(last.acceleration_setpoint_m_s2(1) - first.acceleration_setpoint_m_s2(1), 0.192f, 0.01f);
	EXPECT_NEAR(last.acceleration_setpoint_m_s2(2), first.acceleration_setpoint_m_s2(2), 1e-5f);
}

TEST(IndiPositionLoopTest, VelocityIntegralRemovesTheOffsetOfAnAccelerationThePositionLoopDoesNotSee)
{
	// The disturbance acts on the mass but not in the measured specific force, like a gap behind the acceleration law
	const Vector3f disturbance_m_s2(0.5f, -0.4f, 0.f);

	for (float integral_gain : {0.f, IndiPositionLoop::Config().velocity_xy_integral_gain}) {
		IndiPositionLoop::Config config = IndiPositionLoop::Config();
		config.velocity_xy_integral_gain = integral_gain;
		IndiPositionLoop loop;
		loop.setConfig(config);
		PointMass mass;
		loop.reset(hoverState());

		IndiPositionLoop::Setpoint setpoint;
		setpoint.position_m = kPosition;
		setpoint.yaw_rad = 0.f;

		for (int i = 0; i < 6000; i++) {
			const IndiPositionLoop::Output output = loop.update(mass.input(setpoint));
			ASSERT_FALSE(output.held);
			mass.step(output);
			mass.position += disturbance_m_s2 * (0.5f * kDt_s * kDt_s);
			mass.velocity += disturbance_m_s2 * kDt_s;
		}

		const float offset_m = (mass.position - kPosition).xy().norm();

		if (integral_gain > 0.f) {
			EXPECT_LT(offset_m, 0.01f);
			// the integral carries the disturbance
			EXPECT_NEAR(loop.velocityIntegral()(0), -disturbance_m_s2(0), 0.02f);
			EXPECT_NEAR(loop.velocityIntegral()(1), -disturbance_m_s2(1), 0.02f);

		} else {
			// P gains only: disturbance over the product of the gains, 0.64 / 2.88 m
			EXPECT_GT(offset_m, 0.15f);
		}
	}
}

TEST(IndiPositionLoopTest, VelocityIntegralIsLimitedInMagnitude)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());
	const IndiPositionLoop::Input input = velocityErrorInput();

	// the unlimited integral would reach 4 m/s^2 in this time
	run(loop, input, 4000);

	const Vector2f integral = loop.velocityIntegral();
	EXPECT_NEAR(integral.norm(), 2.f, 1e-4f);
	// the direction of the error is kept
	EXPECT_NEAR(integral(0) / integral(1), 2.f, 0.01f);

	const IndiPositionLoop::Output output = loop.update(input);
	// 2.4 and 3 1/s on the velocity error of 0.2 and 0.1 m/s, plus the limited integral
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(0), 2.4f * 0.2f + integral(0), 1e-3f);
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(1), 3.f * 0.1f + integral(1), 1e-3f);
}

TEST(IndiPositionLoopTest, VelocityIntegralIsHeldWhileTheTiltIsLimited)
{
	IndiPositionLoop::Config config = integralConfig();
	config.tilt_max_rad = math::radians(5.f);
	IndiPositionLoop loop;
	startAtHover(loop, config);

	// 2.4 * 0.5 m/s^2 is above the 0.86 m/s^2 of 5 degrees
	IndiPositionLoop::Input input = hoverInput();
	input.velocity_m_s = Vector3f(-0.5f, 0.f, 0.f);
	run(loop, input, 500);
	EXPECT_NEAR(loop.velocityIntegral().norm(), 0.f, 1e-6f);

	// the same loop integrates with a tilt it is not at
	config.tilt_max_rad = math::radians(45.f);
	startAtHover(loop, config);
	run(loop, input, 500);
	EXPECT_GT(loop.velocityIntegral()(0), 0.1f);
}

TEST(IndiPositionLoopTest, VelocityIntegralIsHeldWhileTheCollectiveThrustIsAtALimit)
{
	IndiPositionLoop::Config config = integralConfig();
	// the hover thrust is the maximum
	config.thrust_max = kHoverThrust + 1e-4f;
	IndiPositionLoop loop;
	startAtHover(loop, config);
	run(loop, velocityErrorInput(), 500);
	EXPECT_NEAR(loop.velocityIntegral().norm(), 0.f, 1e-6f);

	config = integralConfig();
	config.thrust_min = kHoverThrust - 1e-4f;
	startAtHover(loop, config);
	run(loop, velocityErrorInput(), 500);
	EXPECT_NEAR(loop.velocityIntegral().norm(), 0.f, 1e-6f);
}

TEST(IndiPositionLoopTest, VelocityIntegralIsHeldWhileTheAllocatorIsSaturated)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());
	run(loop, velocityErrorInput(), 200);
	const Vector2f before = loop.velocityIntegral();
	ASSERT_GT(before.norm(), 0.1f);

	IndiPositionLoop::Input saturated = velocityErrorInput();
	saturated.allocator_saturated = true;
	run(loop, saturated, 300);
	EXPECT_NEAR((loop.velocityIntegral() - before).norm(), 0.f, 1e-6f);

	// it integrates again once the allocator is not saturated
	run(loop, velocityErrorInput(), 100);
	EXPECT_GT((loop.velocityIntegral() - before).norm(), 0.05f);
}

TEST(IndiPositionLoopTest, VelocityIntegralIsHeldWhileTheEntryJerkLimitIsActive)
{
	IndiPositionLoop::Config config = integralConfig();
	// 1 m/s^3 on a demand that is 1.5 m/s^2 away
	config.entry_jerk_limit_m_s3 = 1.f;
	IndiPositionLoop loop;
	startAtHover(loop, config);
	IndiPositionLoop::Input input = hoverInput();
	input.velocity_m_s = Vector3f(-1.f, 0.f, 0.f);

	run(loop, input, 100);
	EXPECT_NEAR(loop.velocityIntegral().norm(), 0.f, 1e-6f);
}

TEST(IndiPositionLoopTest, VelocityIntegralIsClearedWhileLanded)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());
	run(loop, velocityErrorInput(), 500);
	ASSERT_GT(loop.velocityIntegral().norm(), 0.2f);

	IndiPositionLoop::Input landed = velocityErrorInput();
	landed.landed = true;
	const IndiPositionLoop::Output output = run(loop, landed, 1);
	EXPECT_NEAR(loop.velocityIntegral().norm(), 0.f, 1e-6f);
	// the acceleration setpoint is the proportional part alone
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(0), 2.4f * 0.2f, 1e-4f);
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(1), 3.f * 0.1f, 1e-4f);

	// and stays clear while the vehicle is landed
	run(loop, landed, 300);
	EXPECT_NEAR(loop.velocityIntegral().norm(), 0.f, 1e-6f);
}

TEST(IndiPositionLoopTest, ResetClearsTheVelocityIntegral)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());
	run(loop, velocityErrorInput(), 500);
	ASSERT_GT(loop.velocityIntegral().norm(), 0.2f);

	loop.reset(hoverState());
	EXPECT_NEAR(loop.velocityIntegral().norm(), 0.f, 1e-6f);
}

TEST(IndiPositionLoopTest, VelocityIntegralBetweenOneAndTwoIsKept)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());

	// a horizontal acceleration of 1.5 m/s^2 is within the limit of 2 m/s^2
	loop.setVelocityIntegral(Vector2f(0.9f, -1.2f));
	EXPECT_NEAR(loop.velocityIntegral()(0), 0.9f, 1e-6f);
	EXPECT_NEAR(loop.velocityIntegral()(1), -1.2f, 1e-6f);

	// and it grows from there under a sustained error, up to the limit and not beyond
	run(loop, velocityErrorInput(), 4000);
	EXPECT_NEAR(loop.velocityIntegral().norm(), 2.f, 1e-4f);
}

TEST(IndiPositionLoopTest, SetVelocityIntegralIsLimitedAndIgnoresNonFiniteValues)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());

	loop.setVelocityIntegral(Vector2f(0.3f, -0.4f));
	EXPECT_NEAR(loop.velocityIntegral()(0), 0.3f, 1e-6f);
	EXPECT_NEAR(loop.velocityIntegral()(1), -0.4f, 1e-6f);

	loop.setVelocityIntegral(Vector2f(30.f, -40.f));
	EXPECT_NEAR(loop.velocityIntegral().norm(), 2.f, 1e-5f);
	EXPECT_NEAR(loop.velocityIntegral()(0) / loop.velocityIntegral()(1), -0.75f, 1e-4f);

	const Vector2f before = loop.velocityIntegral();
	loop.setVelocityIntegral(Vector2f(NAN, 0.1f));
	EXPECT_NEAR((loop.velocityIntegral() - before).norm(), 0.f, 1e-6f);
}

TEST(IndiPositionLoopTest, RejectedCyclesDoNotIntegrate)
{
	IndiPositionLoop loop;
	startAtHover(loop, integralConfig());
	run(loop, velocityErrorInput(), 100);
	const Vector2f before = loop.velocityIntegral();

	IndiPositionLoop::Input bad = velocityErrorInput();
	bad.dt_s = NAN;
	EXPECT_TRUE(run(loop, bad, 100).held);
	bad.dt_s = kDt_s;
	bad.q = Quatf(0.f, 0.f, 0.f, 0.f);
	EXPECT_TRUE(run(loop, bad, 100).held);
	EXPECT_NEAR((loop.velocityIntegral() - before).norm(), 0.f, 1e-6f);
}

namespace
{

constexpr float kEntryJerk_m_s3 = 30.f;
constexpr float kEntrySpeed_m_s = 3.f;
constexpr float kEntryAccel_m_s2 = 1.5f;   // measured at entry, along x
constexpr float kFloatTolerance = 1e-4f;

IndiPositionLoop::Config entryConfig()
{
	IndiPositionLoop::Config config = plainConfig();
	config.entry_jerk_limit_m_s3 = kEntryJerk_m_s3;
	return config;
}

IndiPositionLoop::MeasuredState entryState()
{
	IndiPositionLoop::MeasuredState state = hoverState();
	state.specific_force_body_m_s2 = Vector3f(kEntryAccel_m_s2, 0.f, -kG);
	return state;
}

// Flying at 3 m/s along x with the hold setpoint: the position and velocity loop asks for a braking step
IndiPositionLoop::Input entryInput()
{
	IndiPositionLoop::Input input = hoverInput();
	input.velocity_m_s = Vector3f(kEntrySpeed_m_s, 0.f, 0.f);
	input.specific_force_body_m_s2 = entryState().specific_force_body_m_s2;
	input.setpoint.velocity_m_s = Vector3f();
	return input;
}

// Braking demand of the velocity loop along x
constexpr float kBrakingDemand_m_s2 = -2.4f * kEntrySpeed_m_s;

} // namespace

TEST(IndiPositionLoopTest, EntryDemandStartsAtTheMeasuredAccelerationAndChangesByAtMostTheJerkLimit)
{
	IndiPositionLoop loop;
	loop.setConfig(entryConfig());
	loop.reset(entryState());

	const IndiPositionLoop::Input input = entryInput();
	Vector3f previous(kEntryAccel_m_s2, 0.f, 0.f);

	for (int i = 0; i < 10; i++) {
		const IndiPositionLoop::Output output = loop.update(input);
		ASSERT_FALSE(output.held);
		const Vector3f step = output.acceleration_setpoint_m_s2 - previous;
		EXPECT_LE(step.norm(), kEntryJerk_m_s3 * kDt_s + kFloatTolerance) << "cycle " << i;
		EXPECT_NEAR(step.norm(), kEntryJerk_m_s3 * kDt_s, kFloatTolerance) << "cycle " << i;
		previous = output.acceleration_setpoint_m_s2;
	}

	// ten steps of J dt from the measured acceleration towards the braking demand
	EXPECT_NEAR(previous(0), kEntryAccel_m_s2 - 10.f * kEntryJerk_m_s3 * kDt_s, kFloatTolerance);
	EXPECT_NEAR(previous(1), 0.f, kFloatTolerance);
	EXPECT_NEAR(previous(2), 0.f, kFloatTolerance);
}

TEST(IndiPositionLoopTest, EntryRateFeedforwardFollowsTheLimitedDemandAndEndsWithIt)
{
	IndiPositionLoop loop;
	loop.setConfig(entryConfig());
	loop.reset(entryState());

	const IndiPositionLoop::Input input = entryInput();
	const IndiPositionLoop::Output limited = loop.update(input);

	// braking jerk along -x tilts the thrust vector nose down: positive pitch rate
	EXPECT_GT(limited.rate_feedforward_rad_s(1), 1.f);

	const IndiPositionLoop::Output caught_up = run(loop, input, 40);
	EXPECT_NEAR(caught_up.acceleration_setpoint_m_s2(0), kBrakingDemand_m_s2, kFloatTolerance);
	EXPECT_NEAR(caught_up.rate_feedforward_rad_s.norm(), 0.f, kFloatTolerance);
}

TEST(IndiPositionLoopTest, EntryLimitReleasesOnceCaughtUpAndLaterStepsPassUnlimited)
{
	IndiPositionLoop loop;
	loop.setConfig(entryConfig());
	loop.reset(entryState());

	IndiPositionLoop::Input input = entryInput();
	IndiPositionLoop::Output output = run(loop, input, 40);
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(0), kBrakingDemand_m_s2, kFloatTolerance);

	// a step of the velocity setpoint of 2 m/s asks 4.8 m/s^2 more at once, 16 times the limit per cycle
	input.setpoint.velocity_m_s = Vector3f(2.f, 0.f, 0.f);
	output = loop.update(input);
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(0), kBrakingDemand_m_s2 + 2.4f * 2.f, kFloatTolerance);
}

TEST(IndiPositionLoopTest, NewEntryRearmsTheJerkLimit)
{
	IndiPositionLoop loop;
	loop.setConfig(entryConfig());
	loop.reset(entryState());

	const IndiPositionLoop::Input input = entryInput();
	run(loop, input, 40);

	loop.reset(entryState());
	const IndiPositionLoop::Output output = loop.update(input);
	EXPECT_NEAR(output.acceleration_setpoint_m_s2(0), kEntryAccel_m_s2 - kEntryJerk_m_s3 * kDt_s, kFloatTolerance);
}

TEST(IndiPositionLoopTest, RejectedCyclesDoNotAdvanceTheEntryLimit)
{
	IndiPositionLoop loop;
	loop.setConfig(entryConfig());
	loop.reset(entryState());

	IndiPositionLoop::Input input = entryInput();
	const IndiPositionLoop::Output first = loop.update(input);

	input.dt_s = NAN;
	EXPECT_TRUE(loop.update(input).held);

	input.dt_s = kDt_s;
	const IndiPositionLoop::Output second = loop.update(input);
	EXPECT_NEAR(first.acceleration_setpoint_m_s2(0) - second.acceleration_setpoint_m_s2(0), kEntryJerk_m_s3 * kDt_s,
		    kFloatTolerance);
}

namespace
{

// A step this small per cycle makes the first demand of the loop equal to its start
constexpr float kSlowEntryJerk_m_s3 = 1.f;
constexpr float kSeedTolerance_m_s2 = kSlowEntryJerk_m_s3 * kDt_s + kFloatTolerance;

IndiPositionLoop::Config slowEntryConfig()
{
	IndiPositionLoop::Config config = plainConfig();
	config.entry_jerk_limit_m_s3 = kSlowEntryJerk_m_s3;
	return config;
}

// Specific force of a vehicle with the given attitude and acceleration in the world frame
Vector3f specificForceBody(const Quatf &q, const Vector3f &acceleration_m_s2)
{
	return Dcmf(q).transpose() * (acceleration_m_s2 - Vector3f(0.f, 0.f, kG));
}

// Uniform pseudo random number in [-1, 1], the same sequence on every host
float uniformNoise(uint32_t &state)
{
	state = state * 1664525u + 1013904223u;
	return (float)(state >> 8) / (float)(1u << 23) - 1.f;
}

} // namespace

TEST(IndiPositionLoopTest, EntryDemandStartsAtTheAccelerationOfATiltedAndYawedAttitude)
{
	const Quatf q(Eulerf(0.3f, -0.2f, 1.2f));
	const Vector3f acceleration_m_s2(1.f, -0.5f, 0.3f);

	IndiPositionLoop loop;
	loop.setConfig(slowEntryConfig());

	IndiPositionLoop::MeasuredState state = hoverState();
	state.q = q;
	state.specific_force_body_m_s2 = specificForceBody(q, acceleration_m_s2);
	loop.reset(state);

	IndiPositionLoop::Input input = hoverInput();
	input.q = q;
	input.specific_force_body_m_s2 = state.specific_force_body_m_s2;
	const IndiPositionLoop::Output output = loop.update(input);

	ASSERT_FALSE(output.held);
	EXPECT_NEAR((output.acceleration_setpoint_m_s2 - acceleration_m_s2).norm(), 0.f, kSeedTolerance_m_s2);
}

TEST(IndiPositionLoopTest, EntryDemandChangesAlongTheDirectionOfTheStepNotPerAxis)
{
	IndiPositionLoop loop;
	loop.setConfig(entryConfig());
	loop.reset(hoverState());

	// velocity errors along x and y, demand (-7.2, 6, 0) m/s^2
	IndiPositionLoop::Input input = hoverInput();
	input.velocity_m_s = Vector3f(3.f, -2.f, 0.f);
	const IndiPositionLoop::Output output = loop.update(input);

	const Vector3f demand_m_s2(-2.4f * 3.f, 3.f * 2.f, 0.f);
	const Vector3f expected_m_s2 = demand_m_s2.normalized() * (kEntryJerk_m_s3 * kDt_s);
	EXPECT_NEAR((output.acceleration_setpoint_m_s2 - expected_m_s2).norm(), 0.f, kFloatTolerance);
}

TEST(IndiPositionLoopTest, EntryLimitReleasesWhenTheRemainingStepIsWithinOneCycleOfJerk)
{
	const float max_step_m_s2 = kEntryJerk_m_s3 * kDt_s;

	// remaining step as a multiple of the largest step of a cycle: the demand is reached in the first cycle only
	// when it is within one step, otherwise the first cycle takes one step and the second one the rest
	const float step_ratios[] = {0.9f, 1.1f, 1.5f};

	for (const float ratio : step_ratios) {
		IndiPositionLoop loop;
		loop.setConfig(entryConfig());
		loop.reset(hoverState());

		// demand -ratio * max_step along x from the velocity loop, gain 2.4 1/s
		IndiPositionLoop::Input input = hoverInput();
		input.velocity_m_s = Vector3f(ratio * max_step_m_s2 / 2.4f, 0.f, 0.f);
		const float demand_m_s2 = -ratio * max_step_m_s2;

		const float first_m_s2 = loop.update(input).acceleration_setpoint_m_s2(0);
		const float expected_first_m_s2 = (ratio <= 1.f) ? demand_m_s2 : -max_step_m_s2;
		EXPECT_NEAR(first_m_s2, expected_first_m_s2, kFloatTolerance) << "ratio " << ratio;

		EXPECT_NEAR(loop.update(input).acceleration_setpoint_m_s2(0), demand_m_s2, kFloatTolerance) << "ratio " << ratio;
	}
}

TEST(IndiPositionLoopTest, EntryLimitDoesNotAdvanceWhenTheAccelerationLawRejectsTheCycle)
{
	IndiPositionLoop loop;
	loop.setConfig(entryConfig());
	loop.reset(entryState());

	IndiPositionLoop::Input input = entryInput();
	const IndiPositionLoop::Output first = loop.update(input);

	// a measurement that is flagged valid but is not finite
	input.specific_force_body_m_s2 = Vector3f(NAN, NAN, NAN);
	input.specific_force_valid = true;
	EXPECT_TRUE(loop.update(input).held);

	input = entryInput();
	const IndiPositionLoop::Output second = loop.update(input);
	ASSERT_FALSE(second.held);
	EXPECT_NEAR(first.acceleration_setpoint_m_s2(0) - second.acceleration_setpoint_m_s2(0), kEntryJerk_m_s3 * kDt_s,
		    kFloatTolerance);
}

TEST(IndiPositionLoopTest, EntrySeedIsTheAverageOfTheSamplesBeforeEntryNotTheLastOne)
{
	constexpr float kNoiseAmplitude_m_s2 = 5.f;
	constexpr float kSampleDt_s = 0.001f;
	const Vector3f acceleration_m_s2(kEntryAccel_m_s2, 0.f, 0.f);
	const Vector3f specific_force_m_s2(acceleration_m_s2(0), 0.f, -kG);

	IndiPositionLoop::Config config = slowEntryConfig();
	config.measurement_cutoff_hz = 10.f;

	IndiPositionLoop loop;
	loop.setConfig(config);

	uint32_t random_state = 1u;
	Vector3f last_sample_m_s2;

	for (int i = 0; i < 300; i++) {
		const Vector3f noise(uniformNoise(random_state), uniformNoise(random_state), uniformNoise(random_state));
		last_sample_m_s2 = specific_force_m_s2 + noise * kNoiseAmplitude_m_s2;
		loop.sampleSpecificForce(last_sample_m_s2, kSampleDt_s);
	}

	// the last sample of the vibration is far off, as the sample of the state at entry can be
	last_sample_m_s2 = specific_force_m_s2 + Vector3f(4.5f, -4.5f, 4.5f);
	loop.sampleSpecificForce(last_sample_m_s2, kSampleDt_s);

	IndiPositionLoop::MeasuredState state = hoverState();
	state.specific_force_body_m_s2 = last_sample_m_s2;
	loop.reset(state);

	IndiPositionLoop::Input input = hoverInput();
	input.specific_force_body_m_s2 = specific_force_m_s2;
	const IndiPositionLoop::Output output = loop.update(input);
	ASSERT_FALSE(output.held);

	const float single_sample_error_m_s2 = (last_sample_m_s2 - specific_force_m_s2).norm();
	const float seed_error_m_s2 = (output.acceleration_setpoint_m_s2 - acceleration_m_s2).norm();
	EXPECT_GT(single_sample_error_m_s2, 7.f);
	EXPECT_LT(seed_error_m_s2, 0.2f * single_sample_error_m_s2);

	// bumpless: the filtered acceleration starts at the same value as the demand
	EXPECT_NEAR((output.acceleration_setpoint_m_s2 - output.acceleration_measured_m_s2).norm(), 0.f, 0.1f);
}

TEST(IndiPositionLoopTest, SpecificForceSamplesIgnoreNonFiniteValuesAndRestartAfterAGap)
{
	const Vector3f first_m_s2(kEntryAccel_m_s2, 0.f, -kG);
	const Vector3f second_m_s2(2.f, 0.f, -kG);

	IndiPositionLoop loop;
	loop.setConfig(slowEntryConfig());

	for (int i = 0; i < 300; i++) {
		loop.sampleSpecificForce(first_m_s2, 0.001f);
	}

	loop.sampleSpecificForce(Vector3f(NAN, 0.f, 0.f), 0.001f);
	loop.reset(hoverState());
	EXPECT_NEAR((loop.update(hoverInput()).acceleration_setpoint_m_s2 - Vector3f(kEntryAccel_m_s2, 0.f, 0.f)).norm(), 0.f,
		    kSeedTolerance_m_s2);

	// the next sample after a long gap is the average on its own
	loop.sampleSpecificForce(second_m_s2, 1.f);
	loop.reset(hoverState());
	EXPECT_NEAR(loop.update(hoverInput()).acceleration_setpoint_m_s2(0), 2.f, kSeedTolerance_m_s2);
}

namespace
{

constexpr float kPositionRate_hz = 50.f;
constexpr float kAccelerationSampleRate_hz = 1000.f;

IndiPositionLoop::Config positionRateConfig(float sample_rate_hz)
{
	IndiPositionLoop::Config config = plainConfig();
	config.sample_rate_hz = sample_rate_hz;
	config.measurement_cutoff_hz = 10.f;
	return config;
}

IndiPositionLoop::Input specificForceInput(const Vector3f &specific_force_m_s2, float dt_s)
{
	IndiPositionLoop::Input input = hoverInput();
	input.specific_force_body_m_s2 = specific_force_m_s2;
	input.dt_s = dt_s;
	return input;
}

} // namespace

TEST(IndiPositionLoopTest, ToneAbovePositionNyquistIsRemovedFromTheMeasurementAtTheSampleRate)
{
	// 140 Hz sampled at the position rate folds to 10 Hz, the cut-off of the measurement filter
	constexpr float kToneFrequency_hz = 140.f;
	constexpr float kToneAmplitude_m_s2 = 5.f;
	constexpr int kSamplesPerPositionCycle = (int)(kAccelerationSampleRate_hz / kPositionRate_hz);
	constexpr float kPositionDt_s = 1.f / kPositionRate_hz;
	constexpr float kSampleDt_s = 1.f / kAccelerationSampleRate_hz;

	IndiPositionLoop fed;
	IndiPositionLoop unfed;
	fed.setConfig(positionRateConfig(kPositionRate_hz));
	unfed.setConfig(positionRateConfig(kPositionRate_hz));
	fed.reset(hoverState());
	unfed.reset(hoverState());

	float peak_fed_m_s2 = 0.f;
	float peak_unfed_m_s2 = 0.f;

	for (int i = 1; i <= 2000; i++) {
		const float tone_m_s2 = kToneAmplitude_m_s2 * sinf(2.f * (float)M_PI * kToneFrequency_hz * i * kSampleDt_s);
		const Vector3f specific_force_m_s2(tone_m_s2, 0.f, -kG);
		fed.sampleSpecificForce(specific_force_m_s2, kSampleDt_s);

		if (i % kSamplesPerPositionCycle == 0) {
			const IndiPositionLoop::Input input = specificForceInput(specific_force_m_s2, kPositionDt_s);
			const IndiPositionLoop::Output output_fed = fed.update(input);
			const IndiPositionLoop::Output output_unfed = unfed.update(input);
			ASSERT_FALSE(output_fed.held);
			ASSERT_FALSE(output_unfed.held);

			if (i > 1000) {
				peak_fed_m_s2 = fmaxf(peak_fed_m_s2, fabsf(output_fed.acceleration_measured_m_s2(0)));
				peak_unfed_m_s2 = fmaxf(peak_unfed_m_s2, fabsf(output_unfed.acceleration_measured_m_s2(0)));
			}
		}
	}

	EXPECT_GT(peak_unfed_m_s2, 0.5f * kToneAmplitude_m_s2);
	EXPECT_LT(peak_fed_m_s2, 0.05f * kToneAmplitude_m_s2);
}

TEST(IndiPositionLoopTest, ASampleRateChangeOfMoreThanTenPercentRedesignsTheFilters)
{
	// no sample fed: the measurement is filtered at the update rate, so the design shows in the step response
	constexpr float kStep_m_s2 = 3.f;
	constexpr int kCycles = 5;

	auto stepResponse = [&](IndiPositionLoop & loop) {
		loop.reset(hoverState());
		IndiPositionLoop::Output output;

		for (int i = 0; i < kCycles; i++) {
			output = loop.update(specificForceInput(Vector3f(kStep_m_s2, 0.f, -kG), 0.01f));
		}

		return output.acceleration_measured_m_s2(0);
	};

	IndiPositionLoop designed_at_50;
	IndiPositionLoop designed_at_100;
	IndiPositionLoop changed_to_100;
	IndiPositionLoop changed_by_8_percent;
	designed_at_50.setConfig(positionRateConfig(50.f));
	designed_at_100.setConfig(positionRateConfig(100.f));
	changed_to_100.setConfig(positionRateConfig(50.f));
	changed_by_8_percent.setConfig(positionRateConfig(50.f));

	EXPECT_TRUE(changed_to_100.setSampleRate(100.f));
	EXPECT_FALSE(changed_by_8_percent.setSampleRate(54.f));
	EXPECT_FALSE(changed_by_8_percent.setSampleRate(NAN));
	EXPECT_FALSE(changed_by_8_percent.setSampleRate(0.f));

	const float response_at_50 = stepResponse(designed_at_50);
	const float response_at_100 = stepResponse(designed_at_100);
	ASSERT_GT(fabsf(response_at_50 - response_at_100), 0.15f);

	EXPECT_NEAR(stepResponse(changed_to_100), response_at_100, 1e-4f);
	EXPECT_NEAR(stepResponse(changed_by_8_percent), response_at_50, 1e-4f);

	// the redesigned rate is the reference of the next change
	EXPECT_FALSE(changed_to_100.setSampleRate(104.f));
	EXPECT_TRUE(changed_to_100.setSampleRate(50.f));
}

TEST(IndiPositionLoopTest, RedesigningTheFiltersDoesNotStepTheMeasurement)
{
	constexpr float kAcceleration_m_s2 = 2.f;
	const Vector3f specific_force_m_s2(kAcceleration_m_s2, 0.f, -kG);

	for (const bool fed : {false, true}) {
		IndiPositionLoop loop;
		loop.setConfig(positionRateConfig(50.f));
		IndiPositionLoop::MeasuredState state = hoverState();
		state.specific_force_body_m_s2 = specific_force_m_s2;
		loop.reset(state);

		// settled on a steady measurement
		IndiPositionLoop::Output before;

		for (int i = 0; i < 100; i++) {
			for (int j = 0; fed && j < 20; j++) {
				loop.sampleSpecificForce(specific_force_m_s2, 0.001f);
			}

			before = loop.update(specificForceInput(specific_force_m_s2, 0.02f));
		}

		ASSERT_NEAR(before.acceleration_measured_m_s2(0), kAcceleration_m_s2, 1e-3f) << "fed " << fed;

		ASSERT_TRUE(loop.setSampleRate(80.f));
		const IndiPositionLoop::Output after = loop.update(specificForceInput(specific_force_m_s2, 0.0125f));

		EXPECT_NEAR(after.acceleration_measured_m_s2(0), before.acceleration_measured_m_s2(0), 1e-3f) << "fed " << fed;
		EXPECT_NEAR(after.thrust, before.thrust, 1e-3f) << "fed " << fed;
		EXPECT_NEAR(after.acceleration_setpoint_m_s2(0), before.acceleration_setpoint_m_s2(0), 1e-3f) << "fed " << fed;
	}
}

TEST(IndiPositionLoopTest, RedesigningTheFiltersOnAMovingMeasurementOnlyBendsTheOutput)
{
	// a 2 Hz acceleration of 2 m/s2 near its peak: a filter reset to zero would drop the output by about 2 m/s2
	constexpr float kAmplitude_m_s2 = 2.f;
	constexpr float kTone_rad_s = 2.f * (float)M_PI * 2.f;

	auto specificForceAt = [&](float t_s) {
		return Vector3f(kAmplitude_m_s2 * sinf(kTone_rad_s * t_s), 0.f, -kG);
	};

	IndiPositionLoop redesigned;
	redesigned.setConfig(positionRateConfig(50.f));
	IndiPositionLoop::MeasuredState state = hoverState();
	state.specific_force_body_m_s2 = specificForceAt(0.f);
	redesigned.reset(state);

	float t_s = 0.f;
	IndiPositionLoop::Output last;

	// 1.1 periods of the tone, ending near the positive peak
	for (int i = 0; i < 28; i++) {
		t_s += 0.02f;
		last = redesigned.update(specificForceInput(specificForceAt(t_s), 0.02f));
	}

	ASSERT_GT(fabsf(last.acceleration_measured_m_s2(0)), 0.4f * kAmplitude_m_s2);

	ASSERT_TRUE(redesigned.setSampleRate(80.f));
	t_s += 0.0125f;
	const float with_redesign = redesigned.update(specificForceInput(specificForceAt(t_s), 0.0125f))
				    .acceleration_measured_m_s2(0);

	// a low pass cannot move faster than its input: at most the steepest slope of the tone for one period
	const float largest_step_m_s2 = kAmplitude_m_s2 * kTone_rad_s * 0.0125f;
	EXPECT_NEAR(with_redesign, last.acceleration_measured_m_s2(0), largest_step_m_s2);
}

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
 * @file IndiRateLoopTest.cpp
 *
 * Unit tests for the INDI attitude and rate loop: axes and signs, scaling with G1, the actuator model
 * fallback, the entry state, cycle time and non finite inputs, and a closed loop on a per axis plant.
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-IndiRateLoop
 */

#include <gtest/gtest.h>

#include <math.h>

#include "IndiRateLoop.hpp"

using namespace matrix;

namespace
{

constexpr float kDt_s = 0.001f;

// Filters of the sensors module and the measurement delay off: the feedback torque is then the plain state
IndiRateLoop::Config plainConfig()
{
	IndiRateLoop::Config config;
	config.gyro_cutoff_hz = 0.f;
	config.gyro_derivative_cutoff_hz = 0.f;
	config.measurement_delay_samples = 0;
	config.actuator_blend_time_constant_s = 0.f;
	config.lead_scale = 0.f;
	config.g2_yaw_rad_s = 0.f;
	return config;
}

IndiRateLoop::Input restInput()
{
	IndiRateLoop::Input input;
	input.dt_s = kDt_s;
	return input;
}

IndiRateLoop::Output run(IndiRateLoop &loop, const IndiRateLoop::Input &input, int cycles)
{
	IndiRateLoop::Output output;

	for (int i = 0; i < cycles; i++) {
		output = loop.update(input);
	}

	return output;
}

bool finite(const IndiRateLoop::Output &output)
{
	return output.rate_setpoint_rad_s.isAllFinite() && output.torque_increment.isAllFinite()
	       && output.torque_cmd.isAllFinite() && output.torque_filtered.isAllFinite();
}

} // namespace

TEST(IndiRateLoopTest, AttitudeErrorGivesRateSetpointAboutTheSameAxis)
{
	const float angle_rad = 0.1f;
	const IndiRateLoop::Config config = plainConfig();

	for (int axis = 0; axis < 3; axis++) {
		for (float sign : {1.f, -1.f}) {
			IndiRateLoop loop;
			loop.setConfig(config);
			Vector3f axis_vector;
			axis_vector(axis) = 1.f;

			IndiRateLoop::Input input = restInput();
			input.q_d = Quatf(AxisAnglef(axis_vector, sign * angle_rad));

			const IndiRateLoop::Output output = run(loop, input, 400);

			for (int i = 0; i < 3; i++) {
				const float expected = (i == axis) ? sign * config.attitude_p_gain(i) * angle_rad : 0.f;
				EXPECT_NEAR(output.rate_setpoint_rad_s(i), expected, 0.03f * fabsf(expected) + 1e-3f)
						<< "axis " << axis << " sign " << sign << " component " << i;
			}
		}
	}
}

TEST(IndiRateLoopTest, RateFeedforwardAddsToTheAttitudeLoopOutput)
{
	IndiRateLoop loop;
	loop.setConfig(plainConfig());

	IndiRateLoop::Input input = restInput();
	input.rate_feedforward_rad_s = Vector3f(0.2f, -0.3f, 0.1f);

	const IndiRateLoop::Output output = run(loop, input, 50);

	EXPECT_NEAR(output.rate_setpoint_rad_s(0), 0.2f, 1e-4f);
	EXPECT_NEAR(output.rate_setpoint_rad_s(1), -0.3f, 1e-4f);
	EXPECT_NEAR(output.rate_setpoint_rad_s(2), 0.1f, 1e-4f);
}

TEST(IndiRateLoopTest, TorqueIncrementHasTheSignOfTheRateErrorAndScalesWithG1)
{
	IndiRateLoop::Config config = plainConfig();
	config.rate_bandwidth_rad_s = Vector3f(20.f, 10.f, 5.f);
	config.g1 = Vector3f(1000.f, 500.f, 100.f);

	// rate setpoint through the feedforward, attitude error zero
	IndiRateLoop::Input input = restInput();
	input.rate_feedforward_rad_s = Vector3f(2.f, -1.f, 0.5f);

	IndiRateLoop loop;
	loop.setConfig(config);
	const IndiRateLoop::Output output = loop.update(input);

	// no lead, no acceleration: increment = K * error / G1
	EXPECT_NEAR(output.torque_increment(0), 20.f * 2.f / 1000.f, 1e-5f);
	EXPECT_NEAR(output.torque_increment(1), -10.f * 1.f / 500.f, 1e-5f);
	EXPECT_NEAR(output.torque_increment(2), 5.f * 0.5f / 100.f, 1e-5f);

	// double G1: half the increment
	config.g1 *= 2.f;
	IndiRateLoop loop_g1;
	loop_g1.setConfig(config);
	const IndiRateLoop::Output output_g1 = loop_g1.update(input);

	for (int i = 0; i < 3; i++) {
		EXPECT_NEAR(output_g1.torque_increment(i), 0.5f * output.torque_increment(i), 1e-6f);
	}

	// the measured acceleration counts against the demand: no error, positive acceleration, negative increment
	IndiRateLoop::Input accelerating = restInput();
	accelerating.omega_dot_rad_s2 = Vector3f(100.f, -50.f, 10.f);
	IndiRateLoop loop_accel;
	loop_accel.setConfig(plainConfig());
	const IndiRateLoop::Output output_accel = loop_accel.update(accelerating);

	EXPECT_NEAR(output_accel.torque_increment(0), -100.f / 1757.f, 1e-5f);
	EXPECT_NEAR(output_accel.torque_increment(1), 50.f / 1640.f, 1e-5f);
	EXPECT_NEAR(output_accel.torque_increment(2), -10.f / 205.f, 1e-5f);
}

TEST(IndiRateLoopTest, FallsBackToTheActuatorModelWhenTheMeasuredTorqueIsNotValid)
{
	IndiRateLoop::Config config = plainConfig();
	const float torque_allocated = 0.3f;
	const float torque_measured = 0.1f;

	IndiRateLoop::Input input = restInput();
	input.torque_allocated_prev = Vector3f(torque_allocated, 0.f, 0.f);
	input.torque_meas = Vector3f(torque_measured, 0.f, 0.f);

	// valid: after the validity window the law runs on the measured torque
	IndiRateLoop loop;
	loop.setConfig(config);
	input.torque_meas_valid = true;
	IndiRateLoop::Output output = run(loop, input, 60);
	EXPECT_TRUE(output.measurement_in_use);
	EXPECT_NEAR(output.torque_filtered(0), torque_measured, 1e-5f);

	// the first invalid cycle drops back to the model at once
	input.torque_meas_valid = false;
	output = loop.update(input);
	EXPECT_FALSE(output.measurement_in_use);

	// the model follows the allocated torque with the time constant of the configuration
	const int cycles = 100;
	const float time_constants_s[] = {0.05f, 0.1f};

	for (float tc_s : time_constants_s) {
		config.actuator_time_constant_s = tc_s;
		IndiRateLoop model_loop;
		model_loop.setConfig(config);
		output = run(model_loop, input, cycles);
		EXPECT_FALSE(output.measurement_in_use);
		EXPECT_NEAR(output.torque_filtered(0), torque_allocated * (1.f - expf(-cycles * kDt_s / tc_s)), 2e-3f)
				<< "time constant " << tc_s;
	}
}

TEST(IndiRateLoopTest, ResetStartsFromTheMeasuredState)
{
	IndiRateLoop::Config config = plainConfig();
	config.lead_scale = 1.f;
	config.gyro_cutoff_hz = 40.f;
	config.gyro_derivative_cutoff_hz = 20.f;
	config.measurement_delay_samples = 1;
	config.actuator_blend_time_constant_s = 1.f;

	IndiRateLoop loop;
	loop.setConfig(config);

	// a manoeuvre leaves the states away from the rest state
	IndiRateLoop::Input manoeuvre = restInput();
	manoeuvre.q_d = Quatf(AxisAnglef(Vector3f(1.f, 0.f, 0.f), 0.5f));
	manoeuvre.omega_rad_s = Vector3f(1.f, 0.f, 0.f);
	manoeuvre.omega_dot_rad_s2 = Vector3f(50.f, 0.f, 0.f);
	manoeuvre.torque_allocated_prev = Vector3f(0.3f, 0.f, 0.f);
	const IndiRateLoop::Output before = run(loop, manoeuvre, 100);
	EXPECT_GT(fabsf(before.torque_cmd(0)), 0.1f);

	// entry in steady flight on a measured torque, with the setpoint equal to the attitude
	IndiRateLoop::Input entry = restInput();
	entry.omega_rad_s = Vector3f(0.2f, -0.1f, 0.05f);
	entry.torque_meas = Vector3f(0.05f, -0.03f, 0.02f);
	entry.torque_meas_valid = true;
	entry.torque_allocated_prev = entry.torque_meas;
	entry.rate_feedforward_rad_s = entry.omega_rad_s;

	loop.reset(entry);
	const IndiRateLoop::Output output = loop.update(entry);

	EXPECT_FALSE(output.fault);
	EXPECT_TRUE(output.measurement_in_use);

	for (int i = 0; i < 3; i++) {
		EXPECT_NEAR(output.torque_increment(i), 0.f, 1e-4f) << "axis " << i;
		EXPECT_NEAR(output.torque_cmd(i), entry.torque_meas(i), 2e-3f) << "axis " << i;
	}
}

TEST(IndiRateLoopTest, ActuatorBlendStartedAfterTheResetIsKept)
{
	IndiRateLoop::Config config = plainConfig();
	config.actuator_blend_time_constant_s = 1.f;
	IndiRateLoop loop;
	loop.setConfig(config);

	IndiRateLoop::Input entry = restInput();
	entry.torque_meas = Vector3f(0.05f, -0.03f, 0.02f);
	entry.torque_meas_valid = true;
	entry.torque_allocated_prev = entry.torque_meas;
	loop.reset(entry);
	EXPECT_LT(loop.actuatorBlend().norm(), 1e-3f);

	const Vector3f blend(0.02f, -0.03f, 0.01f);
	loop.setActuatorBlend(blend);
	EXPECT_FLOAT_EQ((loop.actuatorBlend() - blend).norm(), 0.f);

	// the slow offset follows its time constant, the first cycle does not discard it
	const IndiRateLoop::Output output = loop.update(entry);
	EXPECT_TRUE(output.measurement_in_use);
	EXPECT_LT((loop.actuatorBlend() - blend).norm(), 1e-4f);

	loop.setActuatorBlend(Vector3f(10.f, NAN, -10.f));
	EXPECT_FLOAT_EQ(loop.actuatorBlend()(0), 2.f);
	EXPECT_FLOAT_EQ(loop.actuatorBlend()(1), 0.f);
	EXPECT_FLOAT_EQ(loop.actuatorBlend()(2), -2.f);
}

TEST(IndiRateLoopTest, ResetSnapsTheAttitudeReference)
{
	IndiRateLoop loop;
	loop.setConfig(plainConfig());

	// a setpoint away from the attitude is tracked by the reference model
	IndiRateLoop::Input input = restInput();
	input.q_d = Quatf(AxisAnglef(Vector3f(0.f, 1.f, 0.f), 0.5f));
	run(loop, input, 100);

	// reset at the attitude: the next setpoint equal to it commands no rate, with no leftover of the reference
	input.q_d = Quatf();
	loop.reset(input);
	const IndiRateLoop::Output output = loop.update(input);

	EXPECT_NEAR(output.rate_setpoint_rad_s.norm(), 0.f, 1e-5f);
}

TEST(IndiRateLoopTest, CycleTimeOutsideTheRangeIsLimitedAndNeverGivesNaN)
{
	// cycle time given, cycle time the loop must use instead
	const float cases[][2] = {
		{0.f, IndiRateLoop::kMinDt_s},
		{-0.01f, IndiRateLoop::kMinDt_s},
		{1e-9f, IndiRateLoop::kMinDt_s},
		{1.f, IndiRateLoop::kMaxDt_s},
		{1e9f, IndiRateLoop::kMaxDt_s},
		{NAN, IndiRateLoop::kMinDt_s},
		{INFINITY, IndiRateLoop::kMinDt_s},
		{-INFINITY, IndiRateLoop::kMinDt_s},
	};

	IndiRateLoop::Input input = restInput();
	input.q_d = Quatf(AxisAnglef(Vector3f(0.f, 0.f, 1.f), 0.3f));
	input.omega_rad_s = Vector3f(0.1f, 0.f, 0.f);
	input.omega_dot_rad_s2 = Vector3f(5.f, 0.f, 0.f);

	for (const auto &dt_case : cases) {
		IndiRateLoop loop;
		IndiRateLoop reference;
		loop.setConfig(plainConfig());
		reference.setConfig(plainConfig());
		run(loop, input, 20);
		run(reference, input, 20);

		input.dt_s = dt_case[0];
		const IndiRateLoop::Output output = loop.update(input);
		input.dt_s = dt_case[1];
		const IndiRateLoop::Output expected = reference.update(input);
		input.dt_s = kDt_s;

		EXPECT_TRUE(finite(output)) << "dt " << dt_case[0];
		EXPECT_FALSE(output.fault) << "dt " << dt_case[0];

		// the cycle runs with the limited cycle time, it is not skipped
		for (int axis = 0; axis < 3; axis++) {
			EXPECT_NEAR(output.torque_cmd(axis), expected.torque_cmd(axis), 1e-6f) << "dt " << dt_case[0];
		}

		EXPECT_TRUE(finite(loop.update(input))) << "dt " << dt_case[0];
	}
}

TEST(IndiRateLoopTest, NonFiniteInputsGiveFiniteOutput)
{
	const float nan = NAN;

	IndiRateLoop loop;
	loop.setConfig(plainConfig());
	run(loop, restInput(), 20);

	IndiRateLoop::Input input = restInput();
	input.q = Quatf(nan, nan, nan, nan);
	IndiRateLoop::Output output = loop.update(input);
	EXPECT_TRUE(finite(output));

	input = restInput();
	input.q_d = Quatf(nan, 0.f, 0.f, 0.f);
	input.rate_feedforward_rad_s = Vector3f(nan, 0.f, 0.f);
	input.omega_dot_rad_s2 = Vector3f(0.f, nan, 0.f);
	output = loop.update(input);
	EXPECT_TRUE(finite(output));

	// valid input afterwards: the loop recovers
	output = run(loop, restInput(), 10);
	EXPECT_TRUE(finite(output));
	EXPECT_FALSE(output.fault);
}

TEST(IndiRateLoopTest, LandedHoldsTheFeedbackTorqueOut)
{
	IndiRateLoop loop;
	loop.setConfig(plainConfig());

	IndiRateLoop::Input input = restInput();
	input.torque_allocated_prev = Vector3f(0.2f, 0.f, 0.f);
	input.torque_meas = Vector3f(0.2f, 0.f, 0.f);
	input.torque_meas_valid = true;

	IndiRateLoop::Output output = run(loop, input, 100);
	EXPECT_NEAR(output.torque_filtered(0), 0.2f, 1e-4f);

	input.landed = true;
	output = run(loop, input, 200);
	EXPECT_NEAR(output.torque_filtered(0), 0.f, 1e-4f);
	EXPECT_NEAR(output.torque_cmd(0), output.torque_increment(0), 1e-5f);
}

namespace
{

// One axis plant: roll about the body x axis, first order actuator, delay of the command in samples
struct AxisPlant {
	float g1_true{0.f};
	float actuator_tc_s{0.05f};
	int delay_samples{2};

	float angle_rad{0.f};
	float rate_rad_s{0.f};
	float torque{0.f};
	float queue[4] {};

	float accel() const { return g1_true * torque; }

	void step(float command, float dt_s)
	{
		const float delayed = queue[delay_samples - 1];

		for (int i = delay_samples - 1; i > 0; i--) {
			queue[i] = queue[i - 1];
		}

		queue[0] = command;
		torque += (1.f - expf(-dt_s / actuator_tc_s)) * (delayed - torque);
		rate_rad_s += g1_true * torque * dt_s;
		angle_rad += rate_rad_s * dt_s;
	}
};

struct StepResponse {
	float peak_error_after_crossing_rad{0.f};  ///< largest error once the angle has reached the setpoint
	float final_peak_error_rad{0.f};           ///< largest error in the last second
};

StepResponse simulateStep(float g1_scale, bool measured_torque_valid)
{
	IndiRateLoop::Config config = plainConfig();
	config.lead_scale = 1.f;
	config.rate_bandwidth_rad_s = Vector3f(20.f, 20.f, 20.f);
	config.attitude_p_gain = Vector3f(6.f, 6.f, 2.8f);
	config.delay_samples = 2;

	IndiRateLoop loop;
	loop.setConfig(config);

	AxisPlant plant;
	plant.g1_true = config.g1(0) * g1_scale;

	const float step_rad = 0.3f;
	IndiRateLoop::Input input = restInput();
	input.q_d = Quatf(AxisAnglef(Vector3f(1.f, 0.f, 0.f), step_rad));
	input.torque_meas_valid = measured_torque_valid;
	loop.reset(input);

	StepResponse response;
	float torque_cmd_prev = 0.f;
	bool crossed = false;

	const int cycles = 3000;

	for (int k = 0; k < cycles; k++) {
		input.q = Quatf(AxisAnglef(Vector3f(1.f, 0.f, 0.f), plant.angle_rad));
		input.omega_rad_s = Vector3f(plant.rate_rad_s, 0.f, 0.f);
		input.omega_dot_rad_s2 = Vector3f(plant.accel(), 0.f, 0.f);
		input.torque_meas = Vector3f(plant.torque, 0.f, 0.f);
		input.torque_allocated_prev = Vector3f(torque_cmd_prev, 0.f, 0.f);

		const IndiRateLoop::Output output = loop.update(input);
		torque_cmd_prev = output.torque_cmd(0);
		plant.step(output.torque_cmd(0), kDt_s);

		const float error = step_rad - plant.angle_rad;
		crossed = crossed || (error <= 0.f);

		if (crossed) {
			response.peak_error_after_crossing_rad = fmaxf(response.peak_error_after_crossing_rad, fabsf(error));
		}

		if (k >= cycles - 1000) {
			response.final_peak_error_rad = fmaxf(response.final_peak_error_rad, fabsf(error));
		}
	}

	return response;
}

} // namespace

TEST(IndiRateLoopTest, ClosedLoopSettlesAStepWithoutOscillation)
{
	for (bool measured : {true, false}) {
		for (float g1_scale : {0.5f, 1.f, 2.f}) {
			const StepResponse response = simulateStep(g1_scale, measured);
			const float step_rad = 0.3f;

			EXPECT_LT(response.peak_error_after_crossing_rad, 0.05f * step_rad)
					<< "G1 x" << g1_scale << " measured " << measured;
			EXPECT_LT(response.final_peak_error_rad, 0.005f * step_rad) << "G1 x" << g1_scale << " measured " << measured;
		}
	}
}

namespace
{

IndiRateLoop::Output stepAfterReset(const IndiRateLoop::Config &config, const IndiRateLoop::Input &rest,
				    const IndiRateLoop::Input &step, int rest_cycles, int step_cycles)
{
	IndiRateLoop loop;
	loop.setConfig(config);
	loop.reset(rest);
	run(loop, rest, rest_cycles);
	return run(loop, step, step_cycles);
}

IndiRateLoop::Input rollStepInput(float angle_rad)
{
	IndiRateLoop::Input input = restInput();
	input.q_d = Quatf(AxisAnglef(Vector3f(1.f, 0.f, 0.f), angle_rad));
	return input;
}

} // namespace

TEST(IndiRateLoopTest, RateLimitOfEachAxisClampsTheRateSetpoint)
{
	IndiRateLoop::Config config = plainConfig();
	config.rate_limit_rad_s = Vector3f(0.5f, 0.7f, 0.9f);

	for (int axis = 0; axis < 3; axis++) {
		Vector3f axis_vector;
		axis_vector(axis) = 1.f;
		IndiRateLoop::Input input = restInput();
		input.q_d = Quatf(AxisAnglef(axis_vector, 1.f));

		IndiRateLoop loop;
		loop.setConfig(config);
		const IndiRateLoop::Output output = run(loop, input, 400);

		EXPECT_NEAR(output.rate_setpoint_rad_s(axis), config.rate_limit_rad_s(axis), 1e-3f) << "axis " << axis;
	}
}

TEST(IndiRateLoopTest, YawWeightChangesTheYawRateOfALargeYawErrorWithATiltError)
{
	IndiRateLoop::Input input = restInput();
	input.q_d = Quatf(AxisAnglef(Vector3f(0.f, 0.f, 1.f), 2.5f)) * Quatf(AxisAnglef(Vector3f(1.f, 0.f, 0.f), 0.5f));

	IndiRateLoop::Config config = plainConfig();
	config.rate_limit_rad_s = Vector3f(10.f, 10.f, 10.f);

	config.yaw_weight = 1.f;
	IndiRateLoop loop_full;
	loop_full.setConfig(config);
	const float yaw_rate_full = run(loop_full, input, 600).rate_setpoint_rad_s(2);

	config.yaw_weight = 0.1f;
	IndiRateLoop loop_low;
	loop_low.setConfig(config);
	const float yaw_rate_low = run(loop_low, input, 600).rate_setpoint_rad_s(2);

	EXPECT_GT(fabsf(yaw_rate_low - yaw_rate_full), 0.5f);
}

TEST(IndiRateLoopTest, ReferenceModelFrequencyAndFeedforwardShapeTheResponseToAStep)
{
	const IndiRateLoop::Input rest = restInput();
	const IndiRateLoop::Input step = rollStepInput(0.5f);
	IndiRateLoop::Config config = plainConfig();

	auto roll_rate = [&](float frequency_rad_s, float gain, float limit_rad_s) {
		config.ref_model_frequency_rad_s = frequency_rad_s;
		config.ref_feedforward_gain = gain;
		config.ref_feedforward_limit_rad_s = limit_rad_s;
		return stepAfterReset(config, rest, step, 5, 5).rate_setpoint_rad_s(0);
	};

	// a faster reference model has moved closer to the setpoint after the same time
	EXPECT_GT(roll_rate(200.f, 0.f, 10.f), 5.f * roll_rate(5.f, 0.f, 10.f));

	// the feedforward gain adds the anticipation of the reference model, the limit caps it
	const float without = roll_rate(50.f, 0.f, 10.f);
	const float with_gain = roll_rate(50.f, 1.f, 10.f);
	const float with_limit = roll_rate(50.f, 1.f, 0.2f);
	EXPECT_GT(with_gain, without + 0.3f);
	EXPECT_GT(with_limit, without + 0.05f);
	EXPECT_LT(with_limit, without + 0.2f + 1e-3f);
}

TEST(IndiRateLoopTest, YawSpeedSetpointGivesARateAboutTheWorldZAxis)
{
	const float yawspeed_rad_s = 0.5f;

	// level: the rate is about the body z axis
	IndiRateLoop::Input input = restInput();
	input.yawspeed_setpoint_rad_s = yawspeed_rad_s;
	IndiRateLoop loop;
	loop.setConfig(plainConfig());
	Vector3f rate = run(loop, input, 50).rate_setpoint_rad_s;
	EXPECT_NEAR(rate(0), 0.f, 1e-3f);
	EXPECT_NEAR(rate(1), 0.f, 1e-3f);
	EXPECT_NEAR(rate(2), yawspeed_rad_s, 1e-3f);

	// rolled by 90 degrees: the world z axis is the body y axis
	const Quatf rolled(AxisAnglef(Vector3f(1.f, 0.f, 0.f), M_PI_2_F));
	input.q = rolled;
	input.q_d = rolled;
	IndiRateLoop loop_rolled;
	loop_rolled.setConfig(plainConfig());
	rate = run(loop_rolled, input, 50).rate_setpoint_rad_s;
	EXPECT_NEAR(rate(0), 0.f, 1e-3f);
	EXPECT_NEAR(rate(1), yawspeed_rad_s, 1e-3f);
	EXPECT_NEAR(rate(2), 0.f, 1e-3f);
}

TEST(IndiRateLoopTest, MaxIncrementLimitsTheTorqueIncrementOfEveryAxis)
{
	IndiRateLoop::Config config = plainConfig();
	config.max_increment = 0.01f;

	IndiRateLoop::Input input = restInput();
	input.rate_feedforward_rad_s = Vector3f(3.f, -3.f, 3.f);

	IndiRateLoop loop;
	loop.setConfig(config);
	const IndiRateLoop::Output output = loop.update(input);

	EXPECT_NEAR(output.torque_increment(0), 0.01f, 1e-6f);
	EXPECT_NEAR(output.torque_increment(1), -0.01f, 1e-6f);
	EXPECT_NEAR(output.torque_increment(2), 0.01f, 1e-6f);
}

TEST(IndiRateLoopTest, YawSpinUpTermReducesTheFirstYawIncrementOnly)
{
	IndiRateLoop::Config config = plainConfig();
	config.g2_yaw_rad_s = 20.f;

	IndiRateLoop::Input input = restInput();
	input.rate_feedforward_rad_s = Vector3f(1.f, 1.f, 1.f);

	IndiRateLoop loop;
	loop.setConfig(config);
	const IndiRateLoop::Output output = loop.update(input);

	// no lead: increment = K * error / (G1 + G2 / dt), G2 / dt only on yaw
	EXPECT_NEAR(output.torque_increment(0), 10.f / 1757.f, 1e-5f);
	EXPECT_NEAR(output.torque_increment(1), 10.f / 1640.f, 1e-5f);
	EXPECT_NEAR(output.torque_increment(2), 10.f / (205.f + 20.f / kDt_s), 1e-6f);
}

TEST(IndiRateLoopTest, YawCutoffDelaysTheYawIncrementAfterAStepOfTheYawRate)
{
	IndiRateLoop::Input rest = restInput();
	IndiRateLoop::Input step = restInput();
	step.rate_feedforward_rad_s = Vector3f(0.f, 0.f, 1.f);

	auto yaw_increment = [&](float cutoff_hz) {
		IndiRateLoop::Config config = plainConfig();
		config.yaw_cutoff_hz = cutoff_hz;
		return stepAfterReset(config, rest, step, 5, 3).torque_increment(2);
	};

	const float unfiltered = yaw_increment(0.f);
	const float high_cutoff = yaw_increment(100.f);
	const float low_cutoff = yaw_increment(5.f);

	EXPECT_NEAR(unfiltered, 10.f / 205.f, 1e-5f);
	EXPECT_LT(high_cutoff, 0.9f * unfiltered);
	EXPECT_GT(high_cutoff, 2.f * low_cutoff);
	EXPECT_GT(low_cutoff, 0.f);
}

TEST(IndiRateLoopTest, MeasurementDelayHoldsBackTheMeasuredTorqueByTheConfiguredSamples)
{
	IndiRateLoop::Input rest = restInput();
	rest.torque_meas_valid = true;
	IndiRateLoop::Input step = rest;
	step.torque_meas = Vector3f(0.2f, 0.2f, 0.2f);

	for (int delay = 0; delay <= 4; delay += 2) {
		IndiRateLoop::Config config = plainConfig();
		config.measurement_delay_samples = delay;

		// the step has reached the output after delay + 1 samples, not before
		const IndiRateLoop::Output before = stepAfterReset(config, rest, step, 5, delay);
		const IndiRateLoop::Output after = stepAfterReset(config, rest, step, 5, delay + 1);
		ASSERT_TRUE(after.measurement_in_use);
		EXPECT_NEAR(before.torque_filtered(0), 0.f, 1e-5f) << "delay " << delay;
		EXPECT_NEAR(after.torque_filtered(0), 0.2f, 1e-5f) << "delay " << delay;
	}
}

TEST(IndiRateLoopTest, ModelDelayHoldsBackTheAllocatedTorqueByTheConfiguredSamples)
{
	IndiRateLoop::Input rest = restInput();
	IndiRateLoop::Input step = rest;
	step.torque_allocated_prev = Vector3f(0.5f, 0.5f, 0.5f);

	IndiRateLoop::Config config = plainConfig();
	const float no_delay = stepAfterReset(config, rest, step, 5, 3).torque_filtered(0);
	config.delay_samples = 6;
	const float delayed = stepAfterReset(config, rest, step, 5, 3).torque_filtered(0);

	EXPECT_GT(no_delay, 0.01f);
	EXPECT_NEAR(delayed, 0.f, 1e-6f);
}

TEST(IndiRateLoopTest, GyroAndGyroDerivativeCutoffsAreAppliedToTheirOwnFilter)
{
	IndiRateLoop::Input rest = restInput();
	rest.torque_meas_valid = true;
	IndiRateLoop::Input step = rest;
	step.torque_meas = Vector3f(0.2f, 0.2f, 0.2f);
	const int cycles = 10;
	const float cutoff_hz = 20.f;

	IndiRateLoop::Config config = plainConfig();
	config.gyro_cutoff_hz = 0.f;
	config.gyro_derivative_cutoff_hz = cutoff_hz;
	const float first_order = stepAfterReset(config, rest, step, 5, cycles).torque_filtered(0);

	config.gyro_cutoff_hz = cutoff_hz;
	config.gyro_derivative_cutoff_hz = 0.f;
	const float second_order = stepAfterReset(config, rest, step, 5, cycles).torque_filtered(0);

	// both filters in series are slower than either alone
	config.gyro_derivative_cutoff_hz = cutoff_hz;
	const float both = stepAfterReset(config, rest, step, 5, cycles).torque_filtered(0);
	EXPECT_LT(both, 0.9f * second_order);

	// derivative cutoff: first order low pass, response 1 - (1 - alpha)^n of the step
	const float tau_s = 1.f / (2.f * M_PI_F * cutoff_hz);
	const float alpha = kDt_s / (kDt_s + tau_s);
	EXPECT_NEAR(first_order, 0.2f * (1.f - powf(1.f - alpha, cycles)), 2e-3f);

	// gyro cutoff: second order low pass, slower at the start of a step
	EXPECT_LT(second_order, 0.8f * first_order);
	EXPECT_GT(second_order, 0.f);
}

TEST(IndiRateLoopTest, MaybeLandedHoldsTheBlendAndLandedZerosTheFeedbackTorque)
{
	IndiRateLoop::Config config = plainConfig();
	config.actuator_blend_time_constant_s = 1.f;

	IndiRateLoop::Input rest = restInput();
	rest.torque_meas_valid = true;
	IndiRateLoop::Input step = rest;
	step.torque_meas = Vector3f(0.1f, 0.1f, 0.1f);
	step.torque_allocated_prev = Vector3f(0.3f, 0.3f, 0.3f);

	// the model and the measurement differ by 0.2 in the end, the blend follows the gap with 1 s
	const IndiRateLoop::Output flying = stepAfterReset(config, rest, step, 5, 300);
	ASSERT_TRUE(flying.measurement_in_use);
	EXPECT_GT(flying.torque_filtered(0), 0.12f);

	step.maybe_landed = true;
	const IndiRateLoop::Output maybe_landed = stepAfterReset(config, rest, step, 5, 300);
	EXPECT_NEAR(maybe_landed.torque_filtered(0), 0.1f, 2e-3f);

	step.maybe_landed = false;
	step.landed = true;
	const IndiRateLoop::Output landed = stepAfterReset(config, rest, step, 5, 3000);
	EXPECT_NEAR(landed.torque_filtered(0), 0.f, 1e-5f);
}

TEST(IndiRateLoopTest, AdaptAttitudeSetpointKeepsTheAttitudeErrorAtZeroAfterAnEstimateReset)
{
	IndiRateLoop loop;
	loop.setConfig(plainConfig());
	loop.reset(restInput());
	run(loop, restInput(), 20);

	// the estimate jumps by 30 deg of heading, the setpoint follows it
	const Quatf delta_q(AxisAnglef(Vector3f(0.f, 0.f, 1.f), math::radians(30.f)));
	IndiRateLoop::Input input = restInput();
	input.q = delta_q;
	input.q_d = delta_q;

	// without the adaptation the held reference is 30 deg away from the estimate
	IndiRateLoop not_adapted = loop;
	EXPECT_GT(not_adapted.update(input).rate_setpoint_rad_s.norm(), 1.f);

	loop.adaptAttitudeSetpoint(delta_q);
	const IndiRateLoop::Output output = loop.update(input);

	EXPECT_NEAR(output.rate_setpoint_rad_s.norm(), 0.f, 1e-3f);
	EXPECT_TRUE(finite(output));
}

TEST(IndiRateLoopTest, ResetWithAnInvalidMeasurementStartsFromTheAllocatedTorque)
{
	const Vector3f torque_allocated(0.1f, -0.05f, 0.02f);
	const Vector3f stale_measurement[] = {Vector3f(0.5f, 0.3f, -0.2f), Vector3f(NAN, NAN, NAN), Vector3f()};

	for (const Vector3f &torque_meas : stale_measurement) {
		IndiRateLoop loop;
		loop.setConfig(plainConfig());

		IndiRateLoop::Input input = restInput();
		input.torque_meas = torque_meas;
		input.torque_meas_valid = false;
		input.torque_allocated_prev = torque_allocated;

		loop.reset(input);
		const IndiRateLoop::Output output = loop.update(input);

		EXPECT_FALSE(output.measurement_in_use);
		EXPECT_FALSE(output.fault);

		for (int i = 0; i < 3; i++) {
			EXPECT_NEAR(output.torque_filtered(i), torque_allocated(i), 2e-3f) << "axis " << i;
		}
	}
}

TEST(IndiRateLoopTest, ResetWithANonFiniteAllocatedTorqueStartsFromZero)
{
	IndiRateLoop loop;
	loop.setConfig(plainConfig());

	IndiRateLoop::Input input = restInput();
	input.torque_allocated_prev = Vector3f(NAN, 0.1f, 0.f);

	loop.reset(input);
	input.torque_allocated_prev = Vector3f();
	const IndiRateLoop::Output output = loop.update(input);

	EXPECT_TRUE(finite(output));
	EXPECT_FALSE(output.fault);
	EXPECT_NEAR(output.torque_filtered.norm(), 0.f, 2e-3f);
}

TEST(IndiRateLoopTest, NonFiniteActuatorTimeConstantSettlesLikeTheDefault)
{
	IndiRateLoop::Config config = plainConfig();
	config.actuator_blend_time_constant_s = 1.f;

	IndiRateLoop::Config nan_config = config;
	nan_config.actuator_time_constant_s = NAN;

	// default of the rate control for a time constant that is not finite
	config.actuator_time_constant_s = 0.02f;

	IndiRateLoop::Input input = restInput();
	input.torque_meas = Vector3f(0.3f, 0.f, 0.f);
	input.torque_meas_valid = true;
	input.torque_allocated_prev = input.torque_meas;

	IndiRateLoop loop;
	IndiRateLoop reference;
	loop.setConfig(nan_config);
	reference.setConfig(config);
	loop.reset(input);
	reference.reset(input);

	const IndiRateLoop::Output output = loop.update(input);
	const IndiRateLoop::Output expected = reference.update(input);

	EXPECT_TRUE(finite(output));

	for (int i = 0; i < 3; i++) {
		EXPECT_NEAR(output.torque_filtered(i), expected.torque_filtered(i), 1e-6f) << "axis " << i;
	}

	EXPECT_NEAR(output.torque_filtered(0), 0.3f, 2e-3f);
}

TEST(IndiRateLoopTest, NonFiniteAngularRateGivesNoNaNInTheOutputStruct)
{
	IndiRateLoop loop;
	loop.setConfig(plainConfig());
	run(loop, restInput(), 20);

	IndiRateLoop::Input input = restInput();
	input.omega_rad_s = Vector3f(NAN, 0.f, INFINITY);
	input.q_d = Quatf(AxisAnglef(Vector3f(0.f, 1.f, 0.f), 0.2f));

	// the attitude loop output is finite here: only the angular rate is not
	IndiRateLoop::Output output = loop.update(input);
	EXPECT_TRUE(finite(output));
	EXPECT_TRUE(output.omega_dot_filtered_rad_s2.isAllFinite());

	// a non-finite attitude loop output together with a non-finite angular rate
	input.q = Quatf(NAN, NAN, NAN, NAN);
	input.omega_rad_s = Vector3f(NAN, NAN, NAN);
	output = loop.update(input);
	EXPECT_TRUE(finite(output));
	EXPECT_TRUE(output.rate_setpoint_rad_s.isAllFinite());

	// valid input afterwards: the loop recovers
	output = run(loop, restInput(), 10);
	EXPECT_TRUE(finite(output));
	EXPECT_FALSE(output.fault);
}

TEST(IndiRateLoopTest, NonFiniteTorqueInputsGiveFiniteOutputAndRecover)
{
	for (bool valid : {true, false}) {
		IndiRateLoop loop;
		loop.setConfig(plainConfig());
		run(loop, restInput(), 20);

		IndiRateLoop::Input input = restInput();
		input.torque_meas = Vector3f(NAN, 0.f, 0.f);
		input.torque_meas_valid = valid;
		EXPECT_TRUE(finite(loop.update(input))) << "valid " << valid;

		// entry on a torque that is not finite: the states start from zero
		loop.reset(input);
		const IndiRateLoop::Output entry = loop.update(input);
		EXPECT_TRUE(finite(entry)) << "valid " << valid;
		EXPECT_FALSE(entry.fault) << "valid " << valid;
		EXPECT_FALSE(entry.measurement_in_use) << "valid " << valid;
		EXPECT_NEAR(entry.torque_filtered.norm(), 0.f, 2e-3f) << "valid " << valid;

		input = restInput();
		input.torque_allocated_prev = Vector3f(0.f, NAN, 0.f);
		EXPECT_TRUE(finite(loop.update(input))) << "valid " << valid;

		const IndiRateLoop::Output output = run(loop, restInput(), 10);
		EXPECT_TRUE(finite(output)) << "valid " << valid;
		EXPECT_FALSE(output.fault) << "valid " << valid;
	}
}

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
 * @file IndiAllocatorTest.cpp
 *
 * Unit tests for the INDI allocator: effectiveness against the stock allocation, saturation priority,
 * clipping, non finite input, geometry check and a closed loop on a plant with a different command map.
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-IndiAllocator
 */

#include <gtest/gtest.h>

#include <math.h>

#include <ControlAllocationPseudoInverse.hpp>

#include "IndiAllocator.hpp"
#include "MeasuredRotor.hpp"

using namespace matrix;

namespace
{

constexpr int kNumMotors = IndiAllocator::kNumMotors;
using Vec4 = IndiAllocator::Vector4f;
using Mat4 = IndiAllocator::Matrix4f;

struct QuadGeometry {
	float px[6] {0.174f, -0.174f, 0.174f, -0.174f, 0.3f, -0.3f};
	float py[6] {0.174f, -0.174f, -0.174f, 0.174f, 0.f, 0.f};
	float km[6] {0.05f, 0.05f, -0.05f, -0.05f, 0.05f, -0.05f};
	float ct[6] {6.5f, 6.5f, 6.5f, 6.5f, 6.5f, 6.5f};
	int num_rotors{4};
};

// same columns as ActuatorEffectivenessRotors: moment = ct * position x axis - ct * km * axis
class FakeEffectiveness : public ActuatorEffectiveness
{
public:
	explicit FakeEffectiveness(const QuadGeometry &geometry) : _geometry(geometry) {}

	bool getEffectivenessMatrix(Configuration &configuration, EffectivenessUpdateReason) override
	{
		for (int i = 0; i < _geometry.num_rotors; i++) {
			const Vector3f axis(0.f, 0.f, -1.f);
			const Vector3f position(_geometry.px[i], _geometry.py[i], 0.f);
			const float ct = _geometry.ct[i];
			const Vector3f moment = ct * position.cross(axis) - ct * _geometry.km[i] * axis;
			const Vector3f thrust = ct * axis;

			for (int j = 0; j < 3; j++) {
				configuration.effectiveness_matrices[0](j, i) = moment(j);
				configuration.effectiveness_matrices[0](3 + j, i) = thrust(j);
			}
		}

		configuration.num_actuators[(int)ActuatorType::MOTORS] = _geometry.num_rotors;
		configuration.num_actuators_matrix[0] = _geometry.num_rotors;
		return true;
	}

	const char *name() const override { return "Fake"; }

private:
	QuadGeometry _geometry;
};

// exposes what the stock allocation computes
class ReadableAllocation : public ControlAllocationPseudoInverse
{
public:
	const matrix::Matrix<float, ControlAllocation::NUM_ACTUATORS, ControlAllocation::NUM_AXES> &mix() const { return _mix; }
};

ActuatorEffectiveness::Configuration configurationOf(const QuadGeometry &geometry)
{
	ActuatorEffectiveness::Configuration configuration{};
	FakeEffectiveness effectiveness(geometry);
	effectiveness.getEffectivenessMatrix(configuration, EffectivenessUpdateReason::CONFIGURATION_UPDATE);
	return configuration;
}

Vec4 makeVec(float a, float b, float c, float d)
{
	Vec4 v;
	v(0) = a;
	v(1) = b;
	v(2) = c;
	v(3) = d;
	return v;
}

Vec4 uniform(float u)
{
	Vec4 v;
	v.setAll(u);
	return v;
}

} // namespace

class IndiAllocatorTest : public ::testing::Test
{
public:
	void SetUp() override
	{
		ASSERT_TRUE(configure(QuadGeometry{}));
		_b_inv = inv(_allocator.effectiveness());
	}

	bool configure(const QuadGeometry &geometry, uint32_t reversible_mask = 0)
	{
		FakeEffectiveness effectiveness(geometry);
		return _allocator.configure(effectiveness, reversible_mask);
	}

	IndiAllocator::Input request(const Vec4 &u_meas, float roll, float pitch, float yaw, float thrust_z) const
	{
		IndiAllocator::Input input{};
		input.u_meas = u_meas;
		input.u_meas_valid = true;
		input.torque_increment[0] = roll;
		input.torque_increment[1] = pitch;
		input.torque_increment[2] = yaw;
		input.thrust_z_increment = thrust_z;
		return input;
	}

	// largest motor change that one unit of the axis causes
	float motorChange(int axis) const
	{
		float max_abs = 0.f;

		for (int i = 0; i < kNumMotors; i++) {
			max_abs = fmaxf(max_abs, fabsf(_b_inv(i, axis)));
		}

		return max_abs;
	}

	Vec4 controlOf(const Vec4 &u) const { return _allocator.effectiveness() * u; }

	IndiAllocator _allocator;
	Mat4 _b_inv;
};

TEST_F(IndiAllocatorTest, EffectivenessIsTheStockNormalisedMatrix)
{
	QuadGeometry rectangular;
	const float arm_x = 0.2f;
	const float arm_y = 0.1f;

	for (int i = 0; i < 4; i++) {
		rectangular.px[i] = (rectangular.px[i] > 0.f) ? arm_x : -arm_x;
		rectangular.py[i] = (rectangular.py[i] > 0.f) ? arm_y : -arm_y;
		rectangular.ct[i] = 4.f;
		rectangular.km[i] = (rectangular.km[i] > 0.f) ? 0.07f : -0.07f;
	}

	const QuadGeometry geometries[] = {QuadGeometry{}, rectangular};

	for (const QuadGeometry &geometry : geometries) {
		ASSERT_TRUE(configure(geometry));

		ActuatorEffectiveness::Configuration configuration = configurationOf(geometry);
		ReadableAllocation stock;
		stock.setNormalizeRPY(true);
		stock.setEffectivenessMatrix(configuration.effectiveness_matrices[0], ControlAllocation::ActuatorVector(),
					     ControlAllocation::ActuatorVector(), 4, true);
		stock.setControlSetpoint(Vector<float, ControlAllocation::NUM_AXES>());
		stock.allocate();

		const int stock_axis[4] = {ControlAllocation::ROLL, ControlAllocation::PITCH, ControlAllocation::YAW, ControlAllocation::THRUST_Z};
		const Mat4 b_inv = inv(_allocator.effectiveness());

		for (int motor = 0; motor < 4; motor++) {
			for (int axis = 0; axis < 4; axis++) {
				EXPECT_NEAR(b_inv(motor, axis), stock.mix()(motor, stock_axis[axis]), 1e-4f) << motor << "," << axis;
			}
		}

		// B * u is the normalised torque and thrust the stock allocation reports for the motor state u
		Vector<float, ControlAllocation::NUM_AXES> control_sp;
		control_sp(ControlAllocation::ROLL) = 0.06f;
		control_sp(ControlAllocation::PITCH) = -0.04f;
		control_sp(ControlAllocation::YAW) = 0.02f;
		control_sp(ControlAllocation::THRUST_Z) = -0.5f;
		stock.setControlSetpoint(control_sp);
		stock.allocate();
		const Vector<float, ControlAllocation::NUM_AXES> stock_control = stock.getAllocatedControl();

		Vec4 u_stock;

		for (int i = 0; i < 4; i++) {
			u_stock(i) = stock.getActuatorSetpoint()(i);
		}

		const Vec4 control = controlOf(u_stock);

		for (int axis = 0; axis < 4; axis++) {
			EXPECT_NEAR(control(axis), stock_control(stock_axis[axis]), 1e-4f) << axis;
			EXPECT_NEAR(control(axis), control_sp(stock_axis[axis]), 1e-4f) << axis;
		}
	}
}

TEST_F(IndiAllocatorTest, UnsaturatedIncrementReproducesRequestedTorqueAndThrust)
{
	const Vec4 u_meas = makeVec(0.4f, 0.5f, 0.6f, 0.45f);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, 0.03f, -0.02f, 0.01f, -0.1f));

	EXPECT_TRUE(out.valid);
	EXPECT_FALSE(out.saturated);
	EXPECT_FALSE(out.thrust_unachieved);
	EXPECT_EQ(out.scale_thrust, 1.f);
	EXPECT_EQ(out.scale_yaw, 1.f);
	EXPECT_EQ(out.scale_roll_pitch, 1.f);

	const Vec4 before = controlOf(u_meas);
	const Vec4 after = controlOf(out.u_cmd);
	EXPECT_NEAR(after(0) - before(0), 0.03f, 1e-5f);
	EXPECT_NEAR(after(1) - before(1), -0.02f, 1e-5f);
	EXPECT_NEAR(after(2) - before(2), 0.01f, 1e-5f);
	EXPECT_NEAR(after(3) - before(3), -0.1f, 1e-5f);

	// measured torque and thrust are B * u_meas
	EXPECT_NEAR(out.torque_meas[0], before(0), 1e-6f);
	EXPECT_NEAR(out.torque_meas[1], before(1), 1e-6f);
	EXPECT_NEAR(out.torque_meas[2], before(2), 1e-6f);
	EXPECT_NEAR(out.thrust_z_meas, before(3), 1e-6f);
}

TEST_F(IndiAllocatorTest, ZeroIncrementKeepsTheMeasuredState)
{
	const Vec4 u_meas = makeVec(0.2f, 0.9f, 0.5f, 0.1f);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, 0.f, 0.f, 0.f, 0.f));

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_NEAR(out.u_cmd(i), u_meas(i), 1e-6f);
	}

	EXPECT_FALSE(out.saturated);
}

TEST_F(IndiAllocatorTest, OnlyTheCollectiveIsReducedWhileRollPitchAndYawFit)
{
	const Vec4 u_meas = uniform(0.9f);
	// more thrust than the motors have left, roll, pitch and yaw well inside
	const float roll = 0.2f * 0.1f / motorChange(0);
	const float yaw = 0.2f * 0.1f / motorChange(2);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, yaw, -0.5f));

	EXPECT_TRUE(out.saturated);
	EXPECT_TRUE(out.thrust_unachieved);
	EXPECT_LT(out.scale_thrust, 1.f);
	EXPECT_GT(out.scale_thrust, 0.f);
	EXPECT_EQ(out.scale_yaw, 1.f);
	EXPECT_EQ(out.scale_roll_pitch, 1.f);

	const Vec4 delta = controlOf(out.u_cmd) - controlOf(u_meas);
	EXPECT_NEAR(delta(0), roll, 1e-5f);
	EXPECT_NEAR(delta(2), yaw, 1e-5f);
	EXPECT_GT(delta(3), -0.5f);
	EXPECT_LT(delta(3), 0.f);

	float highest = 0.f;

	for (int i = 0; i < kNumMotors; i++) {
		highest = fmaxf(highest, out.u_cmd(i));
		EXPECT_LE(out.u_cmd(i), 1.f + 1e-6f);
		EXPECT_GE(out.u_cmd(i), 0.f);
	}

	EXPECT_NEAR(highest, 1.f, 1e-5f);
}

TEST_F(IndiAllocatorTest, CollectiveGivesWayBelowTheBaseForRollPitch)
{
	// every motor at the limit: any roll increment needs room that only a lower collective gives
	const Vec4 u_meas = uniform(1.f);
	const float roll = 0.3f / motorChange(0);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, 0.f, 0.f));

	EXPECT_EQ(out.scale_roll_pitch, 1.f);
	EXPECT_EQ(out.scale_yaw, 1.f);
	EXPECT_TRUE(out.thrust_unachieved);
	EXPECT_TRUE(out.saturated);

	const Vec4 delta = controlOf(out.u_cmd) - controlOf(u_meas);
	EXPECT_NEAR(delta(0), roll, 1e-5f);
	EXPECT_GT(delta(3), 0.25f);  // thrust z is negative up: the collective is lower than the base

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_LE(out.u_cmd(i), 1.f + 1e-6f);
		EXPECT_GE(out.u_cmd(i), 0.f);
	}
}

TEST_F(IndiAllocatorTest, YawStepAtFullCollectiveKeepsRollPitchAndLowersTheCollective)
{
	const Vec4 u_meas = uniform(1.f);
	const float roll = 0.2f / motorChange(0);
	const float pitch = -0.1f / motorChange(1);
	const float yaw = 0.1f / motorChange(2);  // inside the margin above the limit that yaw may use
	const Vec4 without_yaw = _allocator.allocate(request(u_meas, roll, pitch, 0.f, 0.f)).u_cmd;
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, pitch, yaw, 0.f));

	EXPECT_EQ(out.scale_roll_pitch, 1.f);
	EXPECT_EQ(out.scale_yaw, 1.f);

	const Vec4 delta = controlOf(out.u_cmd) - controlOf(u_meas);
	EXPECT_NEAR(delta(0), roll, 1e-5f);
	EXPECT_NEAR(delta(1), pitch, 1e-5f);
	EXPECT_NEAR(delta(2), yaw, 1e-5f);

	// the yaw step costs collective, 0.1 of the motor state of the highest motor, which is the mean of the four
	const Vec4 mean_delta = controlOf(without_yaw) - controlOf(out.u_cmd);
	EXPECT_LT(mean_delta(3), -0.05f);

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_LE(out.u_cmd(i), 1.f + 1e-6f);
		EXPECT_GE(out.u_cmd(i), 0.f);
	}
}

TEST_F(IndiAllocatorTest, YawMayExceedTheLimitByTheMarginWhichTheCollectiveGivesBack)
{
	const Vec4 u_meas = uniform(0.7f);

	// the highest motor would be at 1.1, inside the margin: yaw is kept whole and the collective drops
	const float yaw_inside = 0.4f / motorChange(2);
	IndiAllocator::Output out = _allocator.allocate(request(u_meas, 0.f, 0.f, yaw_inside, 0.f));
	EXPECT_EQ(out.scale_yaw, 1.f);
	EXPECT_TRUE(out.thrust_unachieved);
	EXPECT_NEAR(controlOf(out.u_cmd)(2) - controlOf(u_meas)(2), yaw_inside, 1e-5f);

	float highest = 0.f;

	for (int i = 0; i < kNumMotors; i++) {
		highest = fmaxf(highest, out.u_cmd(i));
	}

	EXPECT_NEAR(highest, 1.f, 1e-5f);

	// the highest motor would be at 1.2, beyond the margin: yaw is scaled to 1.15
	const float yaw_beyond = 0.5f / motorChange(2);
	out = _allocator.allocate(request(u_meas, 0.f, 0.f, yaw_beyond, 0.f));
	EXPECT_NEAR(out.scale_yaw, 0.45f / 0.5f, 1.f / (1 << IndiAllocator::kNumBisectionSteps));
	EXPECT_LE(out.scale_yaw, 0.45f / 0.5f * (1.f + 1e-4f));
}

TEST_F(IndiAllocatorTest, YawIsScaledLastAndRollPitchAreKept)
{
	const Vec4 u_meas = uniform(0.5f);
	const float roll = 0.1f * 0.5f / motorChange(0); // uses a fifth of the margin
	const float yaw = 4.f * 0.5f / motorChange(2);   // alone, four times the margin
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, yaw, 0.f));

	EXPECT_TRUE(out.saturated);
	EXPECT_EQ(out.scale_roll_pitch, 1.f);
	EXPECT_GT(out.scale_yaw, 0.f);
	EXPECT_LT(out.scale_yaw, 1.f);

	const Vec4 delta = controlOf(out.u_cmd) - controlOf(u_meas);
	EXPECT_NEAR(delta(0), roll, 1e-5f);
	EXPECT_NEAR(delta(2), out.scale_yaw * yaw, 1e-5f);

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_GE(out.u_cmd(i), 0.f);
	}
}

TEST_F(IndiAllocatorTest, RollPitchAreScaledBeforeYawWhenTheCollectiveCannotHelp)
{
	const Vec4 u_meas = uniform(0.5f);
	const float roll = 6.f * 0.5f / motorChange(0); // alone, six times the margin
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, 0.02f, 0.f));

	EXPECT_TRUE(out.saturated);
	EXPECT_GT(out.scale_roll_pitch, 0.f);
	EXPECT_LT(out.scale_roll_pitch, 1.f);
	EXPECT_LT(out.scale_yaw, 1.f);

	const Vec4 delta = controlOf(out.u_cmd) - controlOf(u_meas);
	EXPECT_NEAR(delta(0), out.scale_roll_pitch * roll, 1e-5f);
	EXPECT_NEAR(delta(2), out.scale_yaw * 0.02f, 1e-5f);

	// the scale is within the bisection resolution of the largest one
	const float largest = 0.5f / (motorChange(0) * fabsf(roll));
	EXPECT_LE(out.scale_roll_pitch, largest * (1.f + 1e-4f));
	EXPECT_GT(out.scale_roll_pitch, largest - 1.f / (1 << IndiAllocator::kNumBisectionSteps));
}

TEST_F(IndiAllocatorTest, RollPitchKeepTheirIncrementWhileTheCollectiveCanGiveWay)
{
	// the highest motor would exceed the limit by 0.1, the lowest one has room for the collective to go down
	const Vec4 u_meas = uniform(0.9f);
	const float roll = 0.2f / motorChange(0);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, 0.f, 0.f));

	EXPECT_EQ(out.scale_roll_pitch, 1.f);
	EXPECT_TRUE(out.thrust_unachieved);
	EXPECT_NEAR(out.scale_thrust, 1.f - 0.1f / 0.9f, 1e-3f);

	const Vec4 delta = controlOf(out.u_cmd) - controlOf(u_meas);
	EXPECT_NEAR(delta(0), roll, 1e-5f);
}

TEST_F(IndiAllocatorTest, MeasuredStateAboveTheGainDoesNotLatchTheIncrements)
{
	_allocator.resetGain(uniform(0.5f), uniform(0.8f));
	ASSERT_NEAR(_allocator.gain()(0), 0.8f, 1e-6f);

	const Vec4 u_meas = uniform(0.95f);
	const float roll = 0.05f / motorChange(0);
	const float yaw = 0.02f / motorChange(2);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, yaw, 0.f));

	EXPECT_EQ(out.scale_roll_pitch, 1.f);
	EXPECT_EQ(out.scale_yaw, 1.f);

	// the increments are taken from the base limited to the gain
	const Vec4 delta = controlOf(out.u_state) - controlOf(uniform(0.8f));
	EXPECT_NEAR(delta(0), roll, 1e-5f);
	EXPECT_NEAR(delta(2), yaw, 1e-5f);

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_LE(out.u_state(i), 0.8f + 1e-6f);
		EXPECT_LE(out.u_cmd(i), 1.f + 1e-6f);
	}

	// the base is at the limit 0.8, so the highest motor increment is paid by the collective: it falls from 0.8
	// by that much (a base of 0.95 would give 0.8 / 0.95 of the demand instead)
	const Vec4 increment = _b_inv * makeVec(roll, 0.f, yaw, 0.f);
	float largest_increment = 0.f;

	for (int i = 0; i < kNumMotors; i++) {
		largest_increment = fmaxf(largest_increment, increment(i));
	}

	ASSERT_GT(largest_increment, 0.f);
	EXPECT_TRUE(out.thrust_unachieved);
	EXPECT_NEAR(out.scale_thrust, 1.f - largest_increment / 0.8f, 1e-4f);
}

TEST_F(IndiAllocatorTest, NegativeCollectiveIsClippedAtZeroAndTheTorquesGetNoRoom)
{
	// the base is near zero and the thrust increment asks for a negative collective
	const Vec4 u_meas = uniform(0.05f);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, 0.f, 0.f, 0.f, 0.3f));

	EXPECT_TRUE(out.saturated);
	EXPECT_EQ(out.scale_roll_pitch, 0.f);
	EXPECT_EQ(out.scale_yaw, 0.f);
	EXPECT_TRUE(out.valid);

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_TRUE(std::isfinite(out.u_state(i)));
		EXPECT_GE(out.u_state(i), 0.f);
		EXPECT_LE(out.u_state(i), _allocator.gain()(i) + 1e-6f);
		EXPECT_GE(out.u_cmd(i), 0.f);
		EXPECT_LE(out.u_cmd(i), 1.f + 1e-6f);
	}
}

TEST_F(IndiAllocatorTest, OneMotorMeasuredAboveItsGainKeepsTheCollectiveOfTheLimitedBase)
{
	_allocator.resetGain(uniform(0.5f), uniform(0.8f));

	Vec4 u_meas = uniform(0.5f);
	u_meas(0) = 1.f;

	// the roll increment lowers the first motor by 0.1: from the limited base 0.8 it is at 0.7, no room is missing
	const float sign = (_b_inv(0, 0) > 0.f) ? -1.f : 1.f;
	const float roll = sign * 0.1f / fabsf(_b_inv(0, 0));
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, 0.f, 0.f));

	EXPECT_NEAR(out.u_state(0), 0.7f, 1e-5f);
	EXPECT_FALSE(out.thrust_unachieved);
	EXPECT_EQ(out.scale_thrust, 1.f);
	EXPECT_EQ(out.scale_roll_pitch, 1.f);
}

TEST_F(IndiAllocatorTest, MeasuredStateOutsideTheLimitsIsClippedAndFlagged)
{
	const Vec4 u_meas = makeVec(-0.1f, 0.5f, 0.5f, 1.2f);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, 0.01f, 0.f, 0.f, -0.05f));

	EXPECT_TRUE(out.saturated);
	EXPECT_EQ(out.u_cmd(0), 0.f);
	EXPECT_EQ(out.u_cmd(3), 1.f);
	EXPECT_TRUE(out.valid);

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_GE(out.u_cmd(i), 0.f);
		EXPECT_LE(out.u_cmd(i), 1.f);
	}
}

TEST_F(IndiAllocatorTest, MotorMeasuredSlightlyAboveFullThrustStillGetsTheRollIncrement)
{
	constexpr float kOmegaMax_rad_s = 1000.f;
	constexpr float kRpmPerRadS = 60.f / (2.f * (float)M_PI);

	MeasuredRotor rotor;
	rotor.setOmegaMax(kOmegaMax_rad_s);

	// motor 3 at 1.015 of the maximum rotor speed (u = 1.03 unclamped), the others at u = 0.5
	MeasuredRotor::Input in{};
	in.now_us = 1000000;
	in.armed = true;

	for (int i = 0; i < kNumMotors; i++) {
		const float ratio = (i == 3) ? 1.015f : sqrtf(0.5f);
		in.rpm[i] = ratio * kOmegaMax_rad_s * kRpmPerRadS;
		in.sample_time_us[i] = in.now_us;
		in.online[i] = true;
		in.command[i] = 0.5f;
	}

	const MeasuredRotor::Result measured = rotor.update(in);
	ASSERT_TRUE(measured.valid);

	Vec4 u_meas;

	for (int i = 0; i < kNumMotors; i++) {
		u_meas(i) = measured.u_meas[i];
	}

	// roll increment that lowers motor 3
	const float roll = (_b_inv(3, 0) > 0.f) ? -0.01f : 0.01f;
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, roll, 0.f, 0.f, 0.f));

	EXPECT_TRUE(out.valid);
	EXPECT_GT(out.scale_roll_pitch, 0.9f);
	EXPECT_LT(out.u_cmd(3), u_meas(3));

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_GE(out.u_cmd(i), 0.f);
		EXPECT_LE(out.u_cmd(i), 1.f);
	}

	// the torque moves in the requested direction by the applied part of the increment
	const float torque_change = controlOf(out.u_cmd)(0) - out.torque_meas[0];
	EXPECT_NEAR(torque_change, out.scale_roll_pitch * roll, 1e-4f);
	EXPECT_GT(torque_change * roll, 0.f);
}

TEST_F(IndiAllocatorTest, NonFiniteInputGivesNoNonFiniteOutput)
{
	const float bad[] = {NAN, INFINITY, -INFINITY};

	for (const float value : bad) {
		for (int where = 0; where < 8; where++) {
			IndiAllocator::Input input = request(makeVec(0.4f, 0.5f, 0.6f, 0.5f), 0.01f, 0.01f, 0.01f, -0.05f);

			if (where < 4) {
				input.u_meas(where) = value;

			} else if (where < 7) {
				input.torque_increment[where - 4] = value;

			} else {
				input.thrust_z_increment = value;
			}

			const IndiAllocator::Output out = _allocator.allocate(input);
			EXPECT_FALSE(out.valid) << where;
			EXPECT_FALSE(out.command_usable) << where;

			for (int i = 0; i < kNumMotors; i++) {
				EXPECT_TRUE(isfinite(out.u_cmd(i))) << where;
				EXPECT_GE(out.u_cmd(i), 0.f);
				EXPECT_LE(out.u_cmd(i), 1.f);
			}

			EXPECT_TRUE(isfinite(out.torque_meas[0]) && isfinite(out.thrust_z_meas)) << where;
		}
	}
}

TEST_F(IndiAllocatorTest, InvalidMeasuredStateIsReported)
{
	IndiAllocator::Input input = request(uniform(0.5f), 0.f, 0.f, 0.f, 0.f);
	input.u_meas_valid = false;
	const IndiAllocator::Output out = _allocator.allocate(input);
	EXPECT_FALSE(out.valid);
	// the command is built from a modelled state and can still be sent
	EXPECT_TRUE(out.command_usable);
}

TEST_F(IndiAllocatorTest, OutputIsAlwaysInsideTheLimits)
{
	uint32_t state = 12345;
	auto uniform01 = [&state]() {
		state = state * 1664525u + 1013904223u;
		return (float)(state >> 8) / (float)(1u << 24);
	};

	for (int n = 0; n < 20000; n++) {
		Vec4 u_meas;

		for (int i = 0; i < kNumMotors; i++) {
			u_meas(i) = -0.5f + 2.f * uniform01();
		}

		const IndiAllocator::Output out = _allocator.allocate(request(u_meas, 2.f * uniform01() - 1.f, 2.f * uniform01() - 1.f,
						  2.f * uniform01() - 1.f, 4.f * uniform01() - 3.f));

		for (int i = 0; i < kNumMotors; i++) {
			ASSERT_TRUE(isfinite(out.u_cmd(i)));
			ASSERT_GE(out.u_cmd(i), 0.f);
			ASSERT_LE(out.u_cmd(i), 1.f);
		}

		ASSERT_GE(out.scale_thrust, 0.f);
		ASSERT_LE(out.scale_thrust, 1.f);
	}
}

TEST_F(IndiAllocatorTest, GeometryOtherThanQuadXIsRejected)
{
	QuadGeometry hexa;
	hexa.num_rotors = 6;
	EXPECT_FALSE(configure(hexa));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotFourMotors);

	QuadGeometry tri;
	tri.num_rotors = 3;
	EXPECT_FALSE(configure(tri));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotFourMotors);

	QuadGeometry plus; // rotors on the axes: no roll effectiveness on two of them
	plus.px[0] = 0.2f;
	plus.py[0] = 0.f;
	plus.px[1] = -0.2f;
	plus.py[1] = 0.f;
	plus.px[2] = 0.f;
	plus.py[2] = -0.2f;
	plus.px[3] = 0.f;
	plus.py[3] = 0.2f;
	EXPECT_FALSE(configure(plus));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotQuadX);

	QuadGeometry same_yaw;
	same_yaw.km[0] = same_yaw.km[1] = same_yaw.km[2] = same_yaw.km[3] = 0.05f;
	EXPECT_FALSE(configure(same_yaw));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotQuadX);

	QuadGeometry adjacent_yaw; // neighbouring rotors turn the same way
	adjacent_yaw.km[0] = adjacent_yaw.km[2] = 0.05f;
	adjacent_yaw.km[1] = adjacent_yaw.km[3] = -0.05f;
	EXPECT_FALSE(configure(adjacent_yaw));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotQuadX);

	QuadGeometry nan_position;
	nan_position.px[1] = NAN;
	EXPECT_FALSE(configure(nan_position));

	QuadGeometry down;

	for (float &ct : down.ct) {
		ct = -6.5f; // thrust pointing down
	}

	EXPECT_FALSE(configure(down));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotQuadX);

	// a rejected geometry produces no command
	EXPECT_FALSE(_allocator.allocate(request(uniform(0.5f), 0.f, 0.f, 0.f, 0.f)).valid);
}

TEST_F(IndiAllocatorTest, UnevenRotorsAreAcceptedUpToTwiceTheMeanEffectiveness)
{
	QuadGeometry strong = QuadGeometry{};
	strong.ct[0] = 15.f; // 1.8 times the mean thrust effectiveness
	EXPECT_TRUE(configure(strong));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::Ok);

	// the inverse of the stored matrix is consistent with it: a torque increment that stays inside the limits
	// is produced exactly
	const Vec4 u_meas = uniform(0.5f);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, 0.02f, -0.03f, 0.01f, -0.1f));
	ASSERT_TRUE(out.valid);
	ASSERT_FALSE(out.saturated);
	const Vec4 produced = _allocator.effectiveness() * (out.u_cmd - u_meas);
	EXPECT_NEAR(produced(0), 0.02f, 1e-4f);
	EXPECT_NEAR(produced(1), -0.03f, 1e-4f);
	EXPECT_NEAR(produced(2), 0.01f, 1e-4f);
	EXPECT_NEAR(produced(3), -0.1f, 1e-4f);
}

TEST_F(IndiAllocatorTest, RotorMoreThanTwiceTheMeanEffectivenessIsRejected)
{
	QuadGeometry too_strong = QuadGeometry{};
	too_strong.ct[0] = 20.f; // 2.03 times the mean thrust effectiveness
	EXPECT_FALSE(configure(too_strong));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotQuadX);

	QuadGeometry too_weak = QuadGeometry{};
	too_weak.ct[0] = 0.5f;
	EXPECT_FALSE(configure(too_weak));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotQuadX);
}

TEST_F(IndiAllocatorTest, MirroredYawDirectionsAreAccepted)
{
	QuadGeometry mirrored = QuadGeometry{};
	mirrored.km[0] = mirrored.km[1] = -0.05f;
	mirrored.km[2] = mirrored.km[3] = 0.05f;
	EXPECT_TRUE(configure(mirrored));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::Ok);

	// a positive yaw torque lowers the thrust of the two motors that turn the other way
	const Vec4 u_meas = uniform(0.5f);
	const IndiAllocator::Output out = _allocator.allocate(request(u_meas, 0.f, 0.f, 0.02f, 0.f));
	ASSERT_TRUE(out.valid);
	EXPECT_GT(out.u_cmd(2) - u_meas(2), 0.f);
	EXPECT_LT(out.u_cmd(0) - u_meas(0), 0.f);
}

TEST_F(IndiAllocatorTest, ReversibleMotorIsRejected)
{
	EXPECT_TRUE(configure(QuadGeometry{}, 0));
	EXPECT_FALSE(configure(QuadGeometry{}, 1u << 2));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::ReversibleMotor);
	EXPECT_TRUE(configure(QuadGeometry{}, 1u << 7)); // not a motor of this vehicle
}

TEST_F(IndiAllocatorTest, NearlySingularEffectivenessIsRejected)
{
	ASSERT_TRUE(configure(QuadGeometry{}));

	QuadGeometry no_yaw; // the yaw torque of every rotor is negligible: the effectiveness is nearly singular
	no_yaw.km[0] = no_yaw.km[1] = 1e-10f;
	no_yaw.km[2] = no_yaw.km[3] = -1e-10f;
	EXPECT_FALSE(configure(no_yaw));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::Singular);

	QuadGeometry no_thrust;

	for (float &ct : no_thrust.ct) {
		ct = 1e-10f;
	}

	EXPECT_FALSE(configure(no_thrust));
	EXPECT_EQ(_allocator.geometryStatus(), IndiAllocator::GeometryStatus::Singular);

	// the rejected geometry produces no command, all zero
	const IndiAllocator::Output out = _allocator.allocate(request(uniform(0.5f), 0.01f, 0.f, 0.f, 0.f));
	EXPECT_FALSE(out.valid);

	for (int i = 0; i < 4; i++) {
		EXPECT_EQ(out.u_cmd(i), 0.f);
	}
}

TEST(IndiAllocatorGeometryTest, NotConfiguredGivesNoCommand)
{
	IndiAllocator allocator;
	EXPECT_EQ(allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotConfigured);

	IndiAllocator::Input input{};
	input.u_meas_valid = true;
	const IndiAllocator::Output out = allocator.allocate(input);
	EXPECT_FALSE(out.valid);
	EXPECT_FALSE(out.command_usable);
}

// Plant whose command map differs from the allocator's assumption u_act = u_cmd: idle offset 0.05, a thrust
// curve error and a first order lag. The outer loop stand-in is a minimal integrator on the torque error that
// adds to the requested torque; the blend of the INDI control library is not part of this module.
class IndiAllocatorClosedLoopTest : public IndiAllocatorTest
{
public:
	static constexpr float kDt_s = 0.004f;
	static constexpr float kLag_s = 0.03f;

	static float commandMap(float u_cmd)
	{
		const float c = fminf(fmaxf(u_cmd, 0.f), 1.f);
		return 0.05f + 0.95f * (0.75f * c + 0.25f * c * c);
	}

	// returns the largest torque/thrust error at the end
	float run(float integrator_gain, bool &saturated)
	{
		const Vec4 u_ref = makeVec(0.45f, 0.55f, 0.5f, 0.5f);
		const Vec4 target = controlOf(u_ref);

		Vec4 u_act = uniform(0.5f);
		Vec4 integral;
		saturated = false;

		for (int step = 0; step < 2000; step++) { // 8 s
			const Vec4 meas = controlOf(u_act);
			const Vec4 requested = target + integral;

			const IndiAllocator::Output out = _allocator.allocate(request(u_act, requested(0) - meas(0), requested(1) - meas(1),
							  requested(2) - meas(2), requested(3) - meas(3)));
			saturated = saturated || out.saturated;

			integral += (target - meas) * (integrator_gain * kDt_s);

			for (int i = 0; i < kNumMotors; i++) {
				u_act(i) += (commandMap(out.u_cmd(i)) - u_act(i)) * (kDt_s / kLag_s);
			}
		}

		const Vec4 error = target - controlOf(u_act);
		return fmaxf(fmaxf(fabsf(error(0)), fabsf(error(1))), fmaxf(fabsf(error(2)), fabsf(error(3))));
	}
};

TEST_F(IndiAllocatorClosedLoopTest, DifferentCommandMapReachesTheRequestedTorqueWithTheOuterIntegrator)
{
	bool saturated = false;
	EXPECT_LT(run(2.f, saturated), 1e-3f);
	EXPECT_FALSE(saturated);

	// the incremental allocation alone does not remove the command map error
	EXPECT_GT(run(0.f, saturated), 1e-2f);
}

// Plant with a command gain per motor, a delay and a first order lag, in closed loop with the allocator: the
// torque increment drives the command, the measured state feeds the next allocation and the gain estimate.
class IndiAllocatorGainTest : public IndiAllocatorTest
{
public:
	static constexpr float kDt_s = 0.004f;
	static constexpr float kLag_s = 0.05f;
	static constexpr int kDelay = IndiAllocator::kMaxDelaySamples;

	void SetUp() override
	{
		IndiAllocatorTest::SetUp();
		_allocator.setGainTimeConstant(0.3f);
		_allocator.setActuatorModel(kLag_s, kDelay);
		_u_ref = makeVec(0.5f, 0.55f, 0.45f, 0.5f);
		_u_act = _u_ref;
		_allocator.resetGain(_u_act);

		for (int i = 0; i < kDelay + 1; i++) {
			_sent[i] = _u_act;
		}

		for (int i = 0; i < kNumMotors; i++) {
			_usable[i] = true;
		}
	}

	// one cycle; offset moves the target motor state, the increment is the full error of the control
	void step(float offset = 0.f)
	{
		const Vec4 target = controlOf(_u_ref + uniform(offset));
		const Vec4 error = target - controlOf(_u_act);
		const IndiAllocator::Output out = _allocator.allocate(request(_u_act, error(0), error(1), error(2), error(3)));

		IndiAllocator::GainInput gain_input;
		gain_input.u_meas = _u_act;
		gain_input.u_sent = out.u_cmd;
		gain_input.saturated = _saturated;
		gain_input.dt_s = kDt_s;

		for (int i = 0; i < kNumMotors; i++) {
			gain_input.rpm_usable[i] = _usable[i];
		}

		_allocator.updateGain(gain_input);

		// plant: the command reaches the motor after the delay, the weak motor delivers a fraction of it
		for (int i = kDelay; i > 0; i--) {
			_sent[i] = _sent[i - 1];
		}

		_sent[0] = out.u_cmd;

		for (int i = 0; i < kNumMotors; i++) {
			_u_act(i) += (_plant_gain[i] * _sent[kDelay](i) - _u_act(i)) * (kDt_s / kLag_s);
		}
	}

	void run(float seconds)
	{
		// a slow alternating demand keeps the command moving
		const int steps = static_cast<int>(seconds / kDt_s);

		for (int k = 0; k < steps; k++) {
			step(0.05f * sinf(0.5f * 6.2832f * k * kDt_s));
		}
	}

	float maxGainError(const Vec4 &expected) const
	{
		float err = 0.f;

		for (int i = 0; i < kNumMotors; i++) {
			err = fmaxf(err, fabsf(_allocator.gain()(i) - expected(i)));
		}

		return err;
	}

	Vec4 _u_ref;
	Vec4 _u_act;
	Vec4 _sent[kDelay + 1];
	float _plant_gain[kNumMotors] {1.f, 1.f, 1.f, 1.f};
	bool _usable[kNumMotors] {};
	bool _saturated{false};
};

TEST_F(IndiAllocatorGainTest, NominalMotorsKeepTheGainAtOne)
{
	run(6.f);
	EXPECT_LT(maxGainError(uniform(1.f)), 0.02f);
}

TEST_F(IndiAllocatorGainTest, MotorLagAndDelayAreNotReadAsGainLoss)
{
	// a step of the command: the measured state lags it, the model state lags it the same way
	run(1.f);
	float worst = 0.f;

	for (int k = 0; k < 500; k++) {
		step(k < 250 ? 0.15f : -0.15f);
		worst = fmaxf(worst, maxGainError(uniform(1.f)));
	}

	EXPECT_LT(worst, 0.03f);
}

TEST_F(IndiAllocatorGainTest, ActuatorModelFollowsTheExactLagAtALongCycleTime)
{
	// a cycle time of the order of the time constant: only the exponential discretisation matches a plant that
	// is a first order lag in continuous time
	constexpr float kLongDt_s = 0.02f;
	constexpr float kTimeConstant_s = 0.03f;
	_allocator.setActuatorModel(kTimeConstant_s, 0);
	_allocator.resetGain(_u_ref);
	Vec4 u_act = _u_ref;

	for (int k = 0; k < 600; k++) {
		const Vec4 u_sent = uniform(((k / 5) % 2 == 0) ? 0.4f : 0.7f);
		u_act += (u_sent - u_act) * (1.f - expf(-kLongDt_s / kTimeConstant_s));

		IndiAllocator::GainInput gain_input;
		gain_input.u_meas = u_act;
		gain_input.u_sent = u_sent;
		gain_input.dt_s = kLongDt_s;

		for (int i = 0; i < kNumMotors; i++) {
			gain_input.rpm_usable[i] = true;
		}

		_allocator.updateGain(gain_input);
	}

	EXPECT_LT(maxGainError(uniform(1.f)), 1e-3f);
}

// number of updates after a step of the sent command until the actuator model state moves
static int modelDelayInUpdates(IndiAllocator &allocator, int requested_delay)
{
	allocator.setActuatorModel(1e-4f, requested_delay);
	IndiAllocator::Vector4f low;
	low.setAll(0.2f);
	allocator.resetGain(low);

	IndiAllocator::GainInput input;
	input.u_meas = low;
	input.u_sent.setAll(0.8f);
	input.dt_s = 0.004f;

	for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
		input.rpm_usable[i] = true;
	}

	for (int k = 0; k <= IndiAllocator::kMaxDelaySamples + 1; k++) {
		allocator.updateGain(input);

		if (allocator.actuatorModelState()(0) > 0.5f) {
			return k;
		}
	}

	return -1;
}

TEST_F(IndiAllocatorGainTest, ModelDelayIsTheRequestedSamplesUpToTheMaximum)
{
	for (int delay = 0; delay <= IndiAllocator::kMaxDelaySamples; delay++) {
		EXPECT_EQ(modelDelayInUpdates(_allocator, delay), delay);
	}

	EXPECT_EQ(modelDelayInUpdates(_allocator, IndiAllocator::kMaxDelaySamples + 1), IndiAllocator::kMaxDelaySamples);
	EXPECT_EQ(modelDelayInUpdates(_allocator, 100), IndiAllocator::kMaxDelaySamples);
	EXPECT_EQ(modelDelayInUpdates(_allocator, -3), 0);
}

TEST_F(IndiAllocatorGainTest, WeakMotorGainConvergesToItsDeliveredFraction)
{
	_plant_gain[1] = 0.7f;
	run(6.f);
	EXPECT_NEAR(_allocator.gain()(1), 0.7f, 0.03f);
	EXPECT_NEAR(_allocator.gain()(0), 1.f, 0.03f);
	EXPECT_NEAR(_allocator.gain()(2), 1.f, 0.03f);
	EXPECT_NEAR(_allocator.gain()(3), 1.f, 0.03f);
}

TEST_F(IndiAllocatorGainTest, GainIsLimitedToTheRange)
{
	_plant_gain[0] = 0.2f;
	_plant_gain[3] = 1.5f;
	run(8.f);
	EXPECT_FLOAT_EQ(_allocator.gain()(0), IndiAllocator::kGainMin);
	EXPECT_FLOAT_EQ(_allocator.gain()(3), IndiAllocator::kGainMax);
}

TEST_F(IndiAllocatorGainTest, GainIsHeldWhileSaturated)
{
	_plant_gain[1] = 0.7f;
	run(4.f);
	const float held = _allocator.gain()(1);

	_saturated = true;
	_plant_gain[1] = 1.f;
	run(2.f);
	EXPECT_FLOAT_EQ(_allocator.gain()(1), held);

	// released: still held for the hold time, then the estimate follows again
	_saturated = false;
	run(0.5f * IndiAllocator::kGainSaturationHold_s);
	EXPECT_FLOAT_EQ(_allocator.gain()(1), held);
	run(4.f);
	EXPECT_GT(_allocator.gain()(1), held + 0.1f);
}

TEST_F(IndiAllocatorGainTest, GainIsHeldWhileTheMeasuredStateIsNotUsable)
{
	_plant_gain[1] = 0.7f;
	run(4.f);
	const Vec4 held = _allocator.gain();

	_usable[1] = false;
	_plant_gain[1] = 1.f;
	_plant_gain[2] = 0.8f;
	run(2.f);
	EXPECT_NEAR(_allocator.gain()(1), held(1), 1e-3f); // the restore at the onset moves it by the drift of 0.6 s
	EXPECT_LT(_allocator.gain()(2), held(2) - 0.05f); // the other motors keep updating
}

TEST_F(IndiAllocatorGainTest, GainIsHeldWhileTheModelStateIsSmall)
{
	_plant_gain[1] = 0.7f;
	run(4.f);
	const float held = _allocator.gain()(1);

	// motor at idle: command and state near zero, a ratio of them would be noise
	_allocator.resetGain(uniform(0.05f));
	_u_act = uniform(0.05f);
	_u_ref = uniform(0.05f);

	for (int i = 0; i < kDelay + 1; i++) {
		_sent[i] = uniform(0.05f);
	}

	run(2.f);
	EXPECT_FLOAT_EQ(_allocator.gain()(1), 1.f);
	EXPECT_LT(held, 0.8f);
}

TEST_F(IndiAllocatorGainTest, ResetReturnsTheGainToOne)
{
	_plant_gain[1] = 0.7f;
	run(4.f);
	ASSERT_LT(_allocator.gain()(1), 0.8f);

	_allocator.resetGain(_u_act);
	EXPECT_LT(maxGainError(uniform(1.f)), 1e-6f);
}

TEST_F(IndiAllocatorGainTest, ResetWithAGainStartsTheEstimateThere)
{
	_plant_gain[1] = 0.7f;
	run(4.f);
	const Vec4 learned = _allocator.gain();
	ASSERT_LT(learned(1), 0.8f);

	_allocator.resetGain(_u_act, learned);
	EXPECT_FLOAT_EQ(maxGainError(learned), 0.f);

	// the estimate goes on from the kept value, it does not have to be learned again
	run(0.1f);
	EXPECT_NEAR(_allocator.gain()(1), learned(1), 0.02f);

	// the command is the state the motor has to deliver divided by its gain
	const IndiAllocator::Output out = _allocator.allocate(request(_u_act, 0.f, 0.f, 0.f, 0.f));
	EXPECT_NEAR(out.u_cmd(1), out.u_state(1) / _allocator.gain()(1), 1e-5f);
}

TEST_F(IndiAllocatorGainTest, ResetWithAGainBoundsAndSanitisesIt)
{
	Vec4 gain = makeVec(2.f, 0.1f, NAN, 0.9f);
	_allocator.resetGain(_u_act, gain);
	EXPECT_FLOAT_EQ(_allocator.gain()(0), IndiAllocator::kGainMax);
	EXPECT_FLOAT_EQ(_allocator.gain()(1), IndiAllocator::kGainMin);
	EXPECT_FLOAT_EQ(_allocator.gain()(2), 1.f);
	EXPECT_FLOAT_EQ(_allocator.gain()(3), 0.9f);
}

TEST_F(IndiAllocatorGainTest, WeakMotorLeavesNoStandingControlError)
{
	_plant_gain[1] = 0.7f;
	run(8.f);

	// the demand is a constant offset of the reference now: the delivered control follows it
	const Vec4 target = controlOf(_u_ref + uniform(0.05f));

	for (int k = 0; k < 1000; k++) {
		step(0.05f);
	}

	const Vec4 error = target - controlOf(_u_act);

	for (int axis = 0; axis < 4; axis++) {
		EXPECT_NEAR(error(axis), 0.f, 0.01f) << "axis " << axis;
	}
}

TEST_F(IndiAllocatorGainTest, OutputLimitsScaleWithTheGain)
{
	_plant_gain[1] = 0.7f;
	run(8.f);
	const float gain = _allocator.gain()(1);
	ASSERT_NEAR(gain, 0.7f, 0.03f);

	// a thrust demand far above what the motors give: the weak motor is the first to reach its limit
	const IndiAllocator::Output out = _allocator.allocate(request(_u_act, 0.f, 0.f, 0.f, -2.f));

	for (int i = 0; i < kNumMotors; i++) {
		EXPECT_LE(out.u_state(i), _allocator.gain()(i) + 1e-4f) << "motor " << i;
		EXPECT_LE(out.u_cmd(i), 1.f + 1e-4f) << "motor " << i;
		EXPECT_NEAR(out.u_cmd(i) * _allocator.gain()(i), out.u_state(i), 1e-5f) << "motor " << i;
	}

	EXPECT_LT(out.scale_thrust, 1.f);
	EXPECT_NEAR(out.u_state(1), gain, 0.06f);
	EXPECT_NEAR(out.u_cmd(1), 1.f, 0.09f);
}

TEST_F(IndiAllocatorGainTest, FrozenOnsetRestoresTheGainFromBeforeTheWindow)
{
	_plant_gain[1] = 0.7f;
	run(6.f);
	const float before = _allocator.gain()(1);
	ASSERT_NEAR(before, 0.7f, 0.03f);

	// a measurement that sags while it is still counted as usable pulls the estimate down
	_plant_gain[1] = 0.3f;

	for (int k = 0; k < 125; k++) {
		step(0.f);
	}

	ASSERT_LT(_allocator.gain()(1), before - 0.1f);

	// the frozen flag arrives after the window: the estimate goes back
	_usable[1] = false;
	step(0.f);
	EXPECT_NEAR(_allocator.gain()(1), before, 0.02f);

	for (int k = 0; k < 250; k++) {
		step(0.f);
	}

	EXPECT_NEAR(_allocator.gain()(1), before, 0.02f);
}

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
 * @file MeasuredRotorControlTest.cpp
 *
 * The torque and thrust computed from rotor speeds must be the control the allocator attributes to the same
 * normalised thrusts, x500 geometry (ROMFS airframe 4001_gz_x500).
 */

#include <gtest/gtest.h>

#include <math.h>

#include "ActuatorEffectivenessRotors.hpp"
#include "MeasuredRotorControl.hpp"
#include <ControlAllocationPseudoInverse.hpp>

using namespace matrix;

namespace
{

constexpr int kNumRotors = 4;
constexpr float kOmegaMax = 1000.f; // rad/s
constexpr uint64_t kNow = 1000000;

float rpmFromThrust(float u)
{
	return sqrtf(u) * kOmegaMax * 60.f / (2.f * M_PI_F);
}

float rpmFromSpeedRatio(float omega_over_omega_max)
{
	return omega_over_omega_max * kOmegaMax * 60.f / (2.f * M_PI_F);
}

// Exposes what the control allocator reads from its allocation instance
class ReadableAllocation : public ControlAllocationPseudoInverse
{
public:
	const MeasuredRotorControl::EffectivenessMatrix &effectiveness() const { return _effectiveness; }
	const ActuatorVector &trim() const { return _actuator_trim; }
	const MeasuredRotorControl::ControlVector &scale() const { return _control_allocation_scale; }
};

} // namespace

class MeasuredRotorControlTest : public ::testing::Test
{
public:
	void SetUp() override
	{
		// CA_ROTORn_PX, PY, KM of the airframe file, thrust coefficient 6.5 (CA_ROTORn_CT default)
		configure(6.5f, 6.5f);
		_rotor_control.setRotorSpeedMax(kOmegaMax);
	}

	// quad X, the thrust coefficient of rotor 0 and of the others
	void configure(float thrust_coef_rotor0, float thrust_coef_others)
	{
		const float px[kNumRotors] = {0.174f, -0.174f, 0.174f, -0.174f};
		const float py[kNumRotors] = {0.174f, -0.174f, -0.174f, 0.174f};
		const float km[kNumRotors] = {0.05f, 0.05f, -0.05f, -0.05f};

		ActuatorEffectivenessRotors::Geometry geometry{};
		geometry.num_rotors = kNumRotors;

		for (int i = 0; i < kNumRotors; i++) {
			geometry.rotors[i].position = Vector3f(px[i], py[i], 0.f);
			geometry.rotors[i].axis = Vector3f(0.f, 0.f, -1.f);
			geometry.rotors[i].thrust_coef = (i == 0) ? thrust_coef_rotor0 : thrust_coef_others;
			geometry.rotors[i].moment_ratio = km[i];
		}

		ActuatorEffectiveness::EffectivenessMatrix effectiveness;
		ActuatorEffectivenessRotors::computeEffectivenessMatrix(geometry, effectiveness);
		setAllocation(effectiveness);
	}

	void setAllocation(const ActuatorEffectiveness::EffectivenessMatrix &effectiveness)
	{
		_allocation = ReadableAllocation();
		_allocation.setNormalizeRPY(true);
		_allocation.setEffectivenessMatrix(effectiveness, _trim, _linearization_point, kNumRotors, true);

		// the normalisation scale is computed by the first allocation
		_allocation.setControlSetpoint(Vector<float, ControlAllocation::NUM_AXES>());
		_allocation.allocate();
	}

	// allocator output for a control setpoint
	ControlAllocation::ActuatorVector allocate(float roll, float pitch, float yaw, float thrust_z)
	{
		Vector<float, ControlAllocation::NUM_AXES> control_sp;
		control_sp(ControlAllocation::ROLL) = roll;
		control_sp(ControlAllocation::PITCH) = pitch;
		control_sp(ControlAllocation::YAW) = yaw;
		control_sp(ControlAllocation::THRUST_Z) = thrust_z;
		_allocation.setControlSetpoint(control_sp);
		_allocation.allocate();
		_allocation.clipActuatorSetpoint();
		return _allocation.getActuatorSetpoint();
	}

	void feed(const ControlAllocation::ActuatorVector &u, uint64_t timestamp)
	{
		for (int motor = 0; motor < kNumRotors; motor++) {
			_rotor_control.setMotorSample(motor, rpmFromThrust(u(motor)), 0, timestamp);
		}
	}

	MeasuredRotorControl::Result compute(uint64_t now = kNow, uint16_t ignored_mask = 0)
	{
		return _rotor_control.compute(now, _allocation.effectiveness(), _allocation.trim(), _allocation.scale(),
					      kNumRotors, ignored_mask);
	}

	ControlAllocation::ActuatorVector _trim;
	ControlAllocation::ActuatorVector _linearization_point;
	ReadableAllocation _allocation;
	MeasuredRotorControl _rotor_control;
};

TEST_F(MeasuredRotorControlTest, RotorSpeedsGiveAllocatedTorqueAndThrust)
{
	const float setpoints[][4] = {
		{0.f, 0.f, 0.f, -0.5f},
		{0.1f, 0.f, 0.f, -0.5f},
		{0.f, -0.1f, 0.f, -0.6f},
		{0.f, 0.f, 0.05f, -0.4f},
		{0.1f, -0.08f, 0.04f, -0.55f},
	};

	for (const auto &sp : setpoints) {
		const ControlAllocation::ActuatorVector u = allocate(sp[0], sp[1], sp[2], sp[3]);
		feed(u, kNow);

		const MeasuredRotorControl::Result result = compute();
		const Vector<float, ControlAllocation::NUM_AXES> expected = _allocation.getAllocatedControl();

		ASSERT_TRUE(result.valid);

		for (int i = 0; i < 3; i++) {
			EXPECT_NEAR(result.torque[i], expected(i), 1e-4f) << "torque " << i;
			EXPECT_NEAR(result.thrust[i], expected(3 + i), 1e-4f) << "thrust " << i;
		}
	}

	// the allocated control follows the setpoint, so the thrust is the commanded collective
	const ControlAllocation::ActuatorVector u = allocate(0.f, 0.f, 0.f, -0.5f);
	feed(u, kNow);
	EXPECT_NEAR(compute().thrust[2], -0.5f, 1e-4f);
}

TEST_F(MeasuredRotorControlTest, SymmetricQuadThrustIsMeanOfTheNormalisedThrusts)
{
	ControlAllocation::ActuatorVector u;
	u(0) = 0.2f;
	u(1) = 0.4f;
	u(2) = 0.6f;
	u(3) = 0.8f;
	feed(u, kNow);

	const MeasuredRotorControl::Result result = compute();
	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(-result.thrust[2], 0.5f, 1e-5f);
	EXPECT_NEAR(result.thrust[0], 0.f, 1e-5f);
	EXPECT_NEAR(result.thrust[1], 0.f, 1e-5f);
}

TEST_F(MeasuredRotorControlTest, UnequalThrustCoefficientsFollowTheAllocatorNotTheMean)
{
	configure(9.f, 6.5f); // the thrust column of the mix is not uniform

	const ControlAllocation::ActuatorVector u = allocate(0.05f, -0.03f, 0.02f, -0.5f);
	feed(u, kNow);

	const MeasuredRotorControl::Result result = compute();
	const Vector<float, ControlAllocation::NUM_AXES> expected = _allocation.getAllocatedControl();
	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.thrust[2], expected(ControlAllocation::THRUST_Z), 1e-4f);
	EXPECT_NEAR(result.torque[0], expected(ControlAllocation::ROLL), 1e-4f);

	const float mean_u = (u(0) + u(1) + u(2) + u(3)) / 4.f;
	EXPECT_GT(fabsf(-result.thrust[2] - mean_u), 1e-3f);
}

TEST_F(MeasuredRotorControlTest, TorqueAndThrustAreEvaluatedRelativeToTheActuatorTrim)
{
	for (int i = 0; i < kNumRotors; i++) {
		_trim(i) = 0.1f + 0.05f * i;
	}

	configure(6.5f, 6.5f);

	ControlAllocation::ActuatorVector u;
	u(0) = 0.3f;
	u(1) = 0.5f;
	u(2) = 0.45f;
	u(3) = 0.7f;
	feed(u, kNow);

	const MeasuredRotorControl::Result result = compute();
	ASSERT_TRUE(result.valid);

	const Vector<float, ControlAllocation::NUM_AXES> expected =
		(_allocation.effectiveness() * (u - _trim)).emult(_allocation.scale());

	for (int i = 0; i < 3; i++) {
		EXPECT_NEAR(result.torque[i], expected(i), 1e-5f) << "torque " << i;
		EXPECT_NEAR(result.thrust[i], expected(3 + i), 1e-5f) << "thrust " << i;
	}

	// the trim must matter: the untrimmed product differs
	const Vector<float, ControlAllocation::NUM_AXES> untrimmed = (_allocation.effectiveness() * u).emult(_allocation.scale());
	EXPECT_GT(fabsf(untrimmed(ControlAllocation::THRUST_Z) - expected(ControlAllocation::THRUST_Z)), 1e-3f);
}

TEST_F(MeasuredRotorControlTest, HandledMotorFailureNeedsNoSampleFromTheFailedMotor)
{
	// the allocator zeroes the column of a failed motor
	ActuatorEffectiveness::EffectivenessMatrix effectiveness = _allocation.effectiveness();
	effectiveness.setCol(2, 0.f);
	setAllocation(effectiveness);

	ControlAllocation::ActuatorVector u;
	u.setAll(0.4f);
	feed(u, kNow);
	_rotor_control.setMotorOffline(2); // the failed motor reports nothing

	const MeasuredRotorControl::Result without_ignore = compute();
	EXPECT_FALSE(without_ignore.valid);

	const MeasuredRotorControl::Result with_ignore = compute(kNow, 1u << 2);
	EXPECT_TRUE(with_ignore.valid);
	EXPECT_EQ(with_ignore.motor_valid_mask, 0x0B);

	// the torque does not depend on the rpm of the failed motor
	EXPECT_NEAR(with_ignore.torque[0], without_ignore.torque[0], 1e-6f);
	EXPECT_NEAR(with_ignore.thrust[2], without_ignore.thrust[2], 1e-6f);
}

TEST_F(MeasuredRotorControlTest, MissingMotorIsInvalidAndEvaluatedAtTrim)
{
	for (int motor = 0; motor < kNumRotors; motor++) {
		if (motor != 3) {
			_rotor_control.setMotorSample(motor, rpmFromThrust(0.5f), 0, kNow);
		}
	}

	const MeasuredRotorControl::Result result = compute();
	EXPECT_FALSE(result.valid);
	EXPECT_EQ(result.motor_valid_mask, 0x07);

	// motor 3 counts as trim (zero), the other three give a third of the hover thrust less
	ControlAllocation::ActuatorVector u;
	u(0) = u(1) = u(2) = 0.5f;
	u(3) = 0.f;
	feed(u, kNow);
	const MeasuredRotorControl::Result expected = compute();
	EXPECT_NEAR(result.thrust[2], expected.thrust[2], 1e-5f);
	EXPECT_NEAR(result.torque[0], expected.torque[0], 1e-5f);
}

TEST_F(MeasuredRotorControlTest, StaleOfflineAndImplausibleSamplesAreInvalid)
{
	ControlAllocation::ActuatorVector u;
	u.setAll(0.25f);
	feed(u, kNow - 1000);
	ASSERT_TRUE(compute().valid);
	EXPECT_EQ(compute().timestamp_sample, kNow - 1000);

	EXPECT_FALSE(compute(kNow - 1000 + MeasuredRotorControl::SAMPLE_MAX_AGE_US + 1).valid);
	EXPECT_FALSE(compute(kNow - 2000).valid); // sample from the future

	_rotor_control.setMotorOffline(1);
	EXPECT_FALSE(compute().valid);

	feed(u, kNow);
	_rotor_control.setMotorSample(1, -rpmFromThrust(0.25f), 0, kNow); // negative rpm
	EXPECT_FALSE(compute().valid);

	feed(u, kNow);
	_rotor_control.setMotorSample(1, rpmFromThrust(2.5f), 0, kNow); // above 1.5 omega_max
	EXPECT_FALSE(compute().valid);
}

TEST_F(MeasuredRotorControlTest, DroppedFrameKeepsPreviousSampleValueAndTime)
{
	ControlAllocation::ActuatorVector u;
	u.setAll(0.25f);
	feed(u, kNow);
	const MeasuredRotorControl::Result before = compute();
	ASSERT_TRUE(before.valid);

	// the frame carries a very different rpm and a fresh time: neither may be used
	_rotor_control.setMotorSample(0, rpmFromThrust(1.f), 1, kNow + 15000);
	const MeasuredRotorControl::Result after = compute(kNow + 15000);
	EXPECT_TRUE(after.valid);
	EXPECT_EQ(after.timestamp_sample, kNow);
	EXPECT_EQ(after.thrust[2], before.thrust[2]);

	EXPECT_FALSE(compute(kNow + MeasuredRotorControl::SAMPLE_MAX_AGE_US + 1).valid);
}

TEST_F(MeasuredRotorControlTest, WithoutRotorSpeedMaxNothingIsComputed)
{
	ControlAllocation::ActuatorVector u;
	u.setAll(0.5f);
	feed(u, kNow);
	ASSERT_TRUE(compute().valid);

	_rotor_control.setRotorSpeedMax(0.f);
	EXPECT_FALSE(_rotor_control.enabled());

	const MeasuredRotorControl::Result result = compute();
	EXPECT_FALSE(result.valid);
	EXPECT_EQ(result.motor_valid_mask, 0);
	EXPECT_EQ(result.thrust[2], 0.f);
	EXPECT_EQ(result.torque[0], 0.f);
}

// frozen (stuck) rotor speed detection
class MeasuredRotorControlFrozenTest : public MeasuredRotorControlTest
{
public:
	static constexpr uint64_t kStep = 2500; // us

	void SetUp() override
	{
		MeasuredRotorControlTest::SetUp();
		_rotor_control.setFrozenWindow(0.5f);
		_rotor_control.setArmed(true);
	}

	// one cycle: all motors get a command and an rpm sample. Motor 1 uses frozen_rpm if it is not NAN, the others
	// follow the (varying or constant) command with the given rpm noise
	MeasuredRotorControl::Result cycle(bool vary_command, float frozen_rpm, float rpm_noise)
	{
		_t += kStep;
		_k++;
		const float command = 0.5f + (vary_command ? 0.05f * sinf(0.05f * _k) : 0.f);

		for (int motor = 0; motor < kNumRotors; motor++) {
			const float noise = rpm_noise * (((_k * 7 + motor * 3) % 5) - 2) / 2.f; // deterministic, +-rpm_noise
			float rpm = rpmFromThrust(command) + noise;

			if (motor == 1 && PX4_ISFINITE(frozen_rpm)) {
				rpm = frozen_rpm;
			}

			_rotor_control.setMotorCommand(motor, command, _t);
			_rotor_control.setMotorSample(motor, rpm, 0, _t);
		}

		return compute(_t);
	}

	uint64_t _t{kNow};
	int _k{0};
};

TEST_F(MeasuredRotorControlFrozenTest, FrozenRpmIsInvalidAfterTheWindow)
{
	MeasuredRotorControl::Result result{};

	for (int i = 0; i < 100; i++) { // 0.25 s: still valid
		result = cycle(true, 5000.f, 0.f);
	}

	EXPECT_TRUE(result.valid);

	for (int i = 0; i < 140; i++) { // 0.6 s in total
		result = cycle(true, 5000.f, 0.f);
	}

	EXPECT_FALSE(result.valid);
	EXPECT_EQ(result.motor_frozen_mask, 0x02);
	EXPECT_EQ(result.motor_valid_mask, 0x0D);
}

TEST_F(MeasuredRotorControlFrozenTest, ConstantRpmConstantCommandStaysValid)
{
	for (int i = 0; i < 4000; i++) { // 10 s, every rpm bit-identical, command constant
		const MeasuredRotorControl::Result result = cycle(false, NAN, 0.f);
		ASSERT_TRUE(result.valid) << i;
		ASSERT_EQ(result.motor_frozen_mask, 0) << i;
	}

	// disarmed: a frozen pattern with a varying command never trips either
	_rotor_control.setArmed(false);

	for (int i = 0; i < 400; i++) {
		EXPECT_EQ(cycle(true, 5000.f, 0.f).motor_frozen_mask, 0) << i;
	}
}

TEST_F(MeasuredRotorControlFrozenTest, NoisyRpmVaryingCommandStaysValid)
{
	for (int i = 0; i < 4000; i++) {
		const MeasuredRotorControl::Result result = cycle(true, NAN, 3.f);
		ASSERT_TRUE(result.valid) << i;
		ASSERT_EQ(result.motor_frozen_mask, 0) << i;
	}
}

TEST_F(MeasuredRotorControlFrozenTest, FrozenRecoversWhenTheRpmChanges)
{
	MeasuredRotorControl::Result result{};

	for (int i = 0; i < 300; i++) {
		result = cycle(true, 5000.f, 0.f);
	}

	ASSERT_FALSE(result.valid);
	ASSERT_EQ(result.motor_frozen_mask, 0x02);

	result = cycle(true, NAN, 0.f);
	EXPECT_TRUE(result.valid);
	EXPECT_EQ(result.motor_frozen_mask, 0);
}

TEST_F(MeasuredRotorControlFrozenTest, ArmingEdgeStartsANewWindow)
{
	// a constant rpm while disarmed must not count as frozen right after arming
	_rotor_control.setArmed(false);

	for (int i = 0; i < 400; i++) {
		cycle(true, 5000.f, 0.f);
	}

	_rotor_control.setArmed(true);

	for (int i = 0; i < 40; i++) {
		ASSERT_EQ(cycle(true, 5000.f, 0.f).motor_frozen_mask, 0) << i;
	}
}

TEST_F(MeasuredRotorControlFrozenTest, WindowFollowsTheConfiguredTime)
{
	_rotor_control.setFrozenWindow(0.1f);
	MeasuredRotorControl::Result result{};

	for (int i = 0; i < 60; i++) { // 0.15 s
		result = cycle(true, 5000.f, 0.f);
	}

	EXPECT_EQ(result.motor_frozen_mask, 0x02);
}

TEST_F(MeasuredRotorControlFrozenTest, CommandDipFromSaturationWithConstantRpmIsFrozen)
{
	// a constant command gives a legitimate constant rpm, a dip of the command that the rpm does not follow does not
	_rotor_control.setMotorCommand(1, 1.f, _t);
	_rotor_control.setMotorSample(1, rpmFromThrust(1.f), 0, _t);

	for (int i = 0; i < 300; i++) {
		_t += kStep;
		_rotor_control.setMotorCommand(1, (i % 20 == 0) ? 0.9f : 1.f, _t);
		_rotor_control.setMotorSample(1, rpmFromThrust(1.f), 0, _t);
	}

	for (int motor = 0; motor < kNumRotors; motor++) {
		if (motor != 1) {
			_rotor_control.setMotorSample(motor, rpmFromThrust(1.f), 0, _t);
		}
	}

	EXPECT_EQ(compute(_t).motor_frozen_mask, 0x02);
}

TEST_F(MeasuredRotorControlFrozenTest, NegativeWindowDoesNotShortenTheDetection)
{
	// a negative window is clamped to zero: the detection is off, it does not fall back to a working window
	_rotor_control.setFrozenWindow(-1.f);
	MeasuredRotorControl::Result result{};

	for (int i = 0; i < 800; i++) { // 2 s
		result = cycle(true, 5000.f, 0.f);
		ASSERT_EQ(result.motor_frozen_mask, 0) << i;
	}

	EXPECT_TRUE(result.valid);
}

TEST_F(MeasuredRotorControlFrozenTest, SaturatedConstantCommandWithConstantRpmStaysValid)
{
	// by design: without command variation a constant rpm cannot be told from a legitimate one
	for (int i = 0; i < 4000; i++) { // 10 s
		_t += kStep;

		for (int motor = 0; motor < kNumRotors; motor++) {
			_rotor_control.setMotorCommand(motor, 1.f, _t);
			_rotor_control.setMotorSample(motor, rpmFromThrust(1.f), 0, _t);
		}

		const MeasuredRotorControl::Result result = compute(_t);
		ASSERT_TRUE(result.valid) << i;
		ASSERT_EQ(result.motor_frozen_mask, 0) << i;
		ASSERT_EQ(result.motor_valid_mask, 0x0F) << i;
	}
}

// Quad X with fixed expected values: the torque signs must not follow a flipped effectiveness
class MeasuredRotorControlQuadXTest : public MeasuredRotorControlTest
{
public:
	void SetUp() override
	{
		MeasuredRotorControlTest::SetUp();

		const float px[kNumRotors] = {0.2f, -0.2f, 0.2f, -0.2f};
		const float py[kNumRotors] = {0.2f, -0.2f, -0.2f, 0.2f};
		const float km[kNumRotors] = {0.1f, 0.1f, -0.1f, -0.1f};

		ActuatorEffectivenessRotors::Geometry geometry{};
		geometry.num_rotors = kNumRotors;

		for (int i = 0; i < kNumRotors; i++) {
			geometry.rotors[i].position = Vector3f(px[i], py[i], 0.f);
			geometry.rotors[i].axis = Vector3f(0.f, 0.f, -1.f);
			geometry.rotors[i].thrust_coef = 5.f;
			geometry.rotors[i].moment_ratio = km[i];
		}

		ActuatorEffectiveness::EffectivenessMatrix effectiveness;
		ActuatorEffectivenessRotors::computeEffectivenessMatrix(geometry, effectiveness);
		setAllocation(effectiveness);
	}

	// @param speed_ratio omega / omega_max of each motor
	MeasuredRotorControl::Result resultAt(const float speed_ratio[kNumRotors])
	{
		for (int motor = 0; motor < kNumRotors; motor++) {
			_rotor_control.setMotorSample(motor, rpmFromSpeedRatio(speed_ratio[motor]), 0, kNow - 1000);
		}

		return compute();
	}
};

TEST_F(MeasuredRotorControlQuadXTest, HoverGivesNoTorqueAndTheMeanThrust)
{
	const float speed_ratio[kNumRotors] = {0.5f, 0.5f, 0.5f, 0.5f};

	const MeasuredRotorControl::Result result = resultAt(speed_ratio);

	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.torque[0], 0.f, 1e-6f);
	EXPECT_NEAR(result.torque[1], 0.f, 1e-6f);
	EXPECT_NEAR(result.torque[2], 0.f, 1e-6f);
	EXPECT_NEAR(result.thrust[2], -0.25f, 1e-6f); // u = 0.5^2 on every motor
}

TEST_F(MeasuredRotorControlQuadXTest, OneMotorFasterGivesItsRollPitchYawSigns)
{
	// motor at 0.7 (u = 0.49) while the others are at 0.5 (u = 0.25): du = 0.24 on that motor
	// roll/pitch = +-0.24 / (2 sqrt(2)) = +-0.0848528, yaw = +-0.5 * 0.24 * 0.5 = +-0.06
	const float roll_pitch = 0.0848528f;
	const float yaw = 0.06f;
	const struct {
		int motor;
		float roll;
		float pitch;
		float yaw;
	} cases[] = {
		{0, -roll_pitch, +roll_pitch, +yaw},
		{1, +roll_pitch, -roll_pitch, +yaw},
		{2, +roll_pitch, +roll_pitch, -yaw},
		{3, -roll_pitch, -roll_pitch, -yaw},
	};

	for (const auto &c : cases) {
		float speed_ratio[kNumRotors] = {0.5f, 0.5f, 0.5f, 0.5f};
		speed_ratio[c.motor] = 0.7f;

		const MeasuredRotorControl::Result result = resultAt(speed_ratio);

		ASSERT_TRUE(result.valid) << "motor " << c.motor;
		EXPECT_NEAR(result.torque[0], c.roll, 1e-5f) << "motor " << c.motor;
		EXPECT_NEAR(result.torque[1], c.pitch, 1e-5f) << "motor " << c.motor;
		EXPECT_NEAR(result.torque[2], c.yaw, 1e-5f) << "motor " << c.motor;
	}
}

TEST_F(MeasuredRotorControlQuadXTest, DiagonalPairFasterIsPureYawWithTheSignOfItsSpin)
{
	// pair at 0.7 (u = 0.49), the other pair at 0.5 (u = 0.25): yaw = +-0.5 * 0.5 * (2 * 0.24) = +-0.12
	const float counter_clockwise_pair[kNumRotors] = {0.7f, 0.7f, 0.5f, 0.5f};
	const float clockwise_pair[kNumRotors] = {0.5f, 0.5f, 0.7f, 0.7f};

	MeasuredRotorControl::Result result = resultAt(counter_clockwise_pair);
	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.torque[0], 0.f, 1e-6f);
	EXPECT_NEAR(result.torque[1], 0.f, 1e-6f);
	EXPECT_NEAR(result.torque[2], 0.12f, 1e-5f);

	result = resultAt(clockwise_pair);
	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.torque[0], 0.f, 1e-6f);
	EXPECT_NEAR(result.torque[1], 0.f, 1e-6f);
	EXPECT_NEAR(result.torque[2], -0.12f, 1e-5f);
}

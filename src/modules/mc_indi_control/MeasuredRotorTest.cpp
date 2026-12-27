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
 * @file MeasuredRotorTest.cpp
 *
 * Unit tests for the measured rotor state: conversion, stale, failed frame, implausible and frozen rpm.
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-MeasuredRotor
 */

#include <gtest/gtest.h>

#include <cmath>
#include <math.h>

#include "MeasuredRotor.hpp"

namespace
{

constexpr float kOmegaMax_rad_s = 1000.f;
constexpr uint64_t kNow_us = 1000000;

float rpmFromThrust(float u)
{
	return sqrtf(u) * kOmegaMax_rad_s * 60.f / (2.f * (float)M_PI);
}

} // namespace

class MeasuredRotorTest : public ::testing::Test
{
public:
	void SetUp() override
	{
		_rotor.setOmegaMax(kOmegaMax_rad_s);
	}

	// all motors online with a fresh sample of thrust u at time_us
	MeasuredRotor::Input input(float u, uint64_t time_us = kNow_us) const
	{
		MeasuredRotor::Input in{};
		in.now_us = time_us;
		in.armed = true;
		in.dshot = true;

		for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
			in.rpm[i] = rpmFromThrust(u);
			in.sample_time_us[i] = time_us;
			in.online[i] = true;
			in.command[i] = u;
		}

		return in;
	}

	MeasuredRotor::Result secondLook(uint16_t first_counter, uint16_t frames, uint32_t failed);

	MeasuredRotor _rotor;
};

TEST_F(MeasuredRotorTest, RpmGivesNormalisedThrust)
{
	MeasuredRotor::Input in = input(0.25f);
	in.rpm[1] = rpmFromThrust(0.64f);
	in.rpm[2] = rpmFromThrust(0.f);
	const MeasuredRotor::Result result = _rotor.update(in);

	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[0], 0.25f, 1e-5f);
	EXPECT_NEAR(result.u_meas[1], 0.64f, 1e-5f);
	EXPECT_NEAR(result.u_meas[2], 0.f, 1e-6f);
}

TEST_F(MeasuredRotorTest, ReversedRotationUsesTheMagnitude)
{
	MeasuredRotor::Input in = input(0.25f);
	in.rpm[3] = -in.rpm[3];
	const MeasuredRotor::Result result = _rotor.update(in);

	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[3], 0.25f, 1e-5f);
}

TEST_F(MeasuredRotorTest, SampleOlderThan20msIsStale)
{
	MeasuredRotor::Input in = input(0.25f, kNow_us - 1000);
	in.now_us = kNow_us - 1000 + MeasuredRotor::kSampleMaxAge_us - 1;
	EXPECT_TRUE(_rotor.update(in).valid);

	in.now_us = kNow_us - 1000 + MeasuredRotor::kSampleMaxAge_us;
	MeasuredRotor::Result result = _rotor.update(in);
	EXPECT_FALSE(result.valid);

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		EXPECT_TRUE(result.stale[i]);
		EXPECT_EQ(result.u_meas[i], 0.f);
	}

	// one motor stale
	in = input(0.25f);
	EXPECT_TRUE(_rotor.update(in).valid);
	in.now_us = kNow_us + 25000;

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		if (i != 2) {
			in.sample_time_us[i] = in.now_us;
			in.rpm[i] += 1.f;
		}
	}

	result = _rotor.update(in);
	EXPECT_FALSE(result.valid);
	EXPECT_TRUE(result.stale[2]);
	EXPECT_FALSE(result.stale[0]);
	EXPECT_FALSE(result.usable[2]);
	EXPECT_TRUE(result.usable[0]);
}

TEST_F(MeasuredRotorTest, SampleFromTheFutureIsStale)
{
	MeasuredRotor::Input in = input(0.25f);
	in.now_us = kNow_us - 2000;
	EXPECT_FALSE(_rotor.update(in).valid);
}

TEST_F(MeasuredRotorTest, OfflineMotorIsStale)
{
	MeasuredRotor::Input in = input(0.25f);
	in.online[1] = false;
	const MeasuredRotor::Result result = _rotor.update(in);

	EXPECT_FALSE(result.valid);
	EXPECT_TRUE(result.stale[1]);
	EXPECT_FALSE(result.stale[0]);
	EXPECT_EQ(result.u_meas[1], 0.f);
}

TEST_F(MeasuredRotorTest, MissingReportIsStale)
{
	MeasuredRotor::Input in = input(0.25f);
	in.sample_time_us[0] = 0;
	const MeasuredRotor::Result result = _rotor.update(in);

	EXPECT_FALSE(result.valid);
	EXPECT_TRUE(result.stale[0]);
}

TEST_F(MeasuredRotorTest, FailedFrameKeepsPreviousSampleValueAndTime)
{
	MeasuredRotor::Result before = _rotor.update(input(0.25f));
	ASSERT_TRUE(before.valid);

	// the frame carries a very different rpm and a new time: neither may be used
	MeasuredRotor::Input in = input(0.25f, kNow_us + 15000);
	in.rpm[0] = rpmFromThrust(1.f);
	in.error_count[0] = 1;
	const MeasuredRotor::Result after = _rotor.update(in);

	EXPECT_TRUE(after.valid);
	EXPECT_EQ(after.u_meas[0], before.u_meas[0]);

	// a run of failed frames ages the sample out
	in = input(0.25f, kNow_us + MeasuredRotor::kSampleMaxAge_us + 1000);
	in.rpm[0] = rpmFromThrust(1.f);
	in.error_count[0] = 2;
	const MeasuredRotor::Result aged = _rotor.update(in);
	EXPECT_FALSE(aged.valid);
	EXPECT_TRUE(aged.stale[0]);
	EXPECT_FALSE(aged.stale[1]);

	// the next good frame (same error count) is used again
	in = input(0.5f, kNow_us + MeasuredRotor::kSampleMaxAge_us + 3000);
	in.error_count[0] = 2;
	const MeasuredRotor::Result recovered = _rotor.update(in);
	EXPECT_TRUE(recovered.valid);
	EXPECT_NEAR(recovered.u_meas[0], 0.5f, 1e-5f);
}

// First look with 0 errors, second look 10 ms later with the given frames and failed frames since the first
MeasuredRotor::Result MeasuredRotorTest::secondLook(uint16_t first_counter, uint16_t frames, uint32_t failed)
{
	MeasuredRotor::Input in = input(0.25f);
	in.esc_counter = first_counter;
	EXPECT_TRUE(_rotor.update(in).valid);

	in = input(0.5f, kNow_us + 10000);
	in.esc_counter = first_counter + frames;

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		in.error_count[i] = failed;
	}

	return _rotor.update(in);
}

TEST_F(MeasuredRotorTest, GoodFrameAmongFailedOnesIsAccepted)
{
	// 8 frames since the last look, 2 of them failed
	const MeasuredRotor::Result result = secondLook(100, 8, 2);

	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[0], 0.5f, 1e-5f);
}

TEST_F(MeasuredRotorTest, AllFramesFailedKeepsPreviousSample)
{
	const MeasuredRotor::Result result = secondLook(100, 8, 8);

	EXPECT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[0], 0.25f, 1e-5f);
}

TEST_F(MeasuredRotorTest, StaticCounterWithRisingErrorsKeepsPreviousSample)
{
	const MeasuredRotor::Result result = secondLook(100, 0, 2);

	EXPECT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[0], 0.25f, 1e-5f);
}

TEST_F(MeasuredRotorTest, CounterWrapAroundCountsTheFrames)
{
	// 65532 + 8 wraps to 4
	const MeasuredRotor::Result result = secondLook(65532, 8, 2);

	ASSERT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[0], 0.5f, 1e-5f);
}

TEST_F(MeasuredRotorTest, WrappedCounterStepWithEveryFrameFailedKeepsPreviousSample)
{
	// 65532 + 8 wraps to 4, all 8 frames failed
	const MeasuredRotor::Result result = secondLook(65532, 8, 8);

	EXPECT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[0], 0.25f, 1e-5f);
}

TEST_F(MeasuredRotorTest, SlightlyAboveFullThrustIsLimitedToOne)
{
	MeasuredRotor::Input in = input(0.25f);
	in.rpm[2] = rpmFromThrust(1.f) * 1.015f;
	const MeasuredRotor::Result result = _rotor.update(in);
	EXPECT_TRUE(result.valid);
	EXPECT_FALSE(result.implausible[2]);
	EXPECT_EQ(result.u_meas[2], 1.f);
	EXPECT_NEAR(result.u_meas[0], 0.25f, 1e-5f);
}

TEST_F(MeasuredRotorTest, ImplausibleRotorSpeedIsRejected)
{
	MeasuredRotor::Input in = input(0.25f);
	in.rpm[1] = rpmFromThrust(1.f) * 1.49f;
	MeasuredRotor::Result result = _rotor.update(in);
	EXPECT_TRUE(result.valid);
	EXPECT_EQ(result.u_meas[1], 1.f); // plausible but above full thrust: limited to 1

	in = input(0.25f, kNow_us + 2500);
	in.rpm[1] = rpmFromThrust(1.f) * 1.51f;
	result = _rotor.update(in);
	EXPECT_FALSE(result.valid);
	EXPECT_TRUE(result.implausible[1]);
	EXPECT_FALSE(result.stale[1]);
	EXPECT_FALSE(result.usable[1]);
	EXPECT_TRUE(result.usable[0]);
	EXPECT_EQ(result.u_meas[1], 0.f);

	in = input(0.25f, kNow_us + 5000);
	in.rpm[1] = NAN;
	result = _rotor.update(in);
	EXPECT_FALSE(result.valid);
	EXPECT_TRUE(result.implausible[1]);
	EXPECT_FALSE(result.usable[1]);
}

TEST_F(MeasuredRotorTest, WithoutOmegaMaxNothingIsComputed)
{
	ASSERT_TRUE(_rotor.update(input(0.5f)).valid);

	_rotor.setOmegaMax(0.f);
	EXPECT_FALSE(_rotor.enabled());

	const MeasuredRotor::Result result = _rotor.update(input(0.5f, kNow_us + 2500));
	EXPECT_FALSE(result.valid);

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		EXPECT_EQ(result.u_meas[i], 0.f);
	}
}

// frozen (stuck) rotor speed detection
class MeasuredRotorFrozenTest : public MeasuredRotorTest
{
public:
	static constexpr uint64_t kStep_us = 2500;

	void SetUp() override
	{
		MeasuredRotorTest::SetUp();
		_rotor.setFrozenWindow(0.5f);
	}

	// one cycle: all motors get a command and an rpm sample. Motor 1 uses frozen_rpm if it is not NAN, the others
	// follow the (varying or constant) command with the given rpm noise
	MeasuredRotor::Result cycle(bool vary_command, float frozen_rpm, float rpm_noise_rpm, bool armed = true)
	{
		_t += kStep_us;
		_k++;
		const float command = 0.5f + (vary_command ? 0.05f * sinf(0.05f * _k) : 0.f);

		MeasuredRotor::Input in = input(command, _t);
		in.armed = armed;

		for (int motor = 0; motor < MeasuredRotor::kNumMotors; motor++) {
			const float noise = rpm_noise_rpm * (((_k * 7 + motor * 3) % 5) - 2) / 2.f; // deterministic
			in.rpm[motor] += noise;

			if (motor == 1 && std::isfinite(frozen_rpm)) {
				in.rpm[motor] = frozen_rpm;
			}
		}

		return _rotor.update(in);
	}

	uint64_t _t{kNow_us};
	int _k{0};
};

TEST_F(MeasuredRotorFrozenTest, WindowBelowTheMinimumIsRaisedToTheMinimum)
{
	_rotor.setFrozenWindow(0.f);

	// bit-identical rpm on motor 1 and a varying command, for 50 ms: shorter than the minimum, not frozen yet
	MeasuredRotor::Result result{};

	for (int i = 0; i < 20; i++) {
		result = cycle(true, 5000.f, 0.f);
	}

	EXPECT_FALSE(result.frozen[1]);
	EXPECT_TRUE(result.valid);

	// well beyond the minimum window it is frozen
	for (int i = 0; i < 100; i++) {
		result = cycle(true, 5000.f, 0.f);
	}

	EXPECT_TRUE(result.frozen[1]);
	EXPECT_FALSE(result.valid);
}

TEST_F(MeasuredRotorFrozenTest, FrozenRpmIsInvalidAfterTheWindow)
{
	MeasuredRotor::Result result{};

	for (int i = 0; i < 100; i++) { // 0.25 s: still valid
		result = cycle(true, 5000.f, 0.f);
	}

	EXPECT_TRUE(result.valid);

	for (int i = 0; i < 140; i++) { // 0.6 s in total
		result = cycle(true, 5000.f, 0.f);
	}

	EXPECT_FALSE(result.valid);
	EXPECT_TRUE(result.frozen[1]);
	EXPECT_FALSE(result.frozen[0]);
	EXPECT_FALSE(result.usable[1]);
	EXPECT_FALSE(result.stale[1]);
	EXPECT_EQ(result.u_meas[1], 0.f);

	// the rpm moves again: valid again
	result = cycle(true, NAN, 0.f);
	EXPECT_TRUE(result.valid);
	EXPECT_FALSE(result.frozen[1]);
}

TEST_F(MeasuredRotorFrozenTest, ConstantRpmConstantCommandStaysValid)
{
	for (int i = 0; i < 4000; i++) { // 10 s, every rpm bit-identical, command constant
		const MeasuredRotor::Result result = cycle(false, NAN, 0.f);
		ASSERT_TRUE(result.valid) << i;
		ASSERT_FALSE(result.frozen[0] || result.frozen[1] || result.frozen[2] || result.frozen[3]) << i;
	}

	// disarmed: a frozen pattern with a varying command never trips either
	for (int i = 0; i < 400; i++) {
		EXPECT_FALSE(cycle(true, 5000.f, 0.f, false).frozen[1]) << i;
	}
}

TEST_F(MeasuredRotorFrozenTest, NoisyRpmVaryingCommandStaysValid)
{
	for (int i = 0; i < 4000; i++) {
		const MeasuredRotor::Result result = cycle(true, NAN, 3.f);
		ASSERT_TRUE(result.valid) << i;
		ASSERT_FALSE(result.frozen[0] || result.frozen[1] || result.frozen[2] || result.frozen[3]) << i;
	}
}

TEST_F(MeasuredRotorFrozenTest, SmallCommandVariationIsNotProof)
{
	// command moves by 1 % only: a constant rpm is plausible
	for (int i = 0; i < 400; i++) {
		_t += kStep_us;
		MeasuredRotor::Input in = input(0.5f + 0.005f * sinf(0.05f * i), _t);
		in.rpm[1] = 5000.f;
		const MeasuredRotor::Result result = _rotor.update(in);
		ASSERT_FALSE(result.frozen[1]) << i;
	}
}

TEST_F(MeasuredRotorTest, ErrorCountWithoutDshotDoesNotRejectTheSample)
{
	MeasuredRotor::Input in = input(0.25f);
	in.dshot = false;
	ASSERT_TRUE(_rotor.update(in).valid);

	// other telemetry counts errors that say nothing about the report: it is used
	in = input(0.5f, kNow_us + 10000);
	in.dshot = false;
	in.error_count[0] = 5;
	const MeasuredRotor::Result result = _rotor.update(in);
	EXPECT_TRUE(result.valid);
	EXPECT_NEAR(result.u_meas[0], 0.5f, 1e-5f);
}

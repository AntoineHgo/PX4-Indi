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
 * @file IndiErpmArmingCheckTest.cpp
 *
 * Arming is refused unless the control allocator publishes a valid measured torque from fresh rpm samples of
 * every rotor, and the rotor speed at full thrust is configured.
 */

#include <gtest/gtest.h>

#include "IndiErpmArmingCheck.hpp"

namespace
{

constexpr uint8_t kNumRotors = 4;
constexpr uint8_t kAllRotors = 0x0F;
constexpr float kOmegaMax = 1000.f; // rad/s
constexpr uint64_t kNow = 2000000;  // us
constexpr float kTimeout = 0.02f;   // s

actuator_torque_measured_s validMessage(uint64_t timestamp_sample = kNow - 5000)
{
	actuator_torque_measured_s measured{};
	measured.timestamp = kNow - 1000;
	measured.timestamp_sample = timestamp_sample;
	measured.valid = true;
	measured.num_rotors = kNumRotors;
	measured.motor_valid_mask = kAllRotors;
	return measured;
}

} // namespace

TEST(IndiErpmArmingCheckTest, AllRotorsValidCanArm)
{
	const actuator_torque_measured_s measured = validMessage();

	const IndiErpmArmingCheck::Verdict verdict = IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false);
	EXPECT_TRUE(verdict.can_arm);
	EXPECT_FALSE(verdict.not_configured);
	EXPECT_EQ(verdict.motor_mask, 0);
}

TEST(IndiErpmArmingCheckTest, RotorSpeedNotConfiguredRefuses)
{
	const actuator_torque_measured_s measured = validMessage();

	IndiErpmArmingCheck::Verdict verdict = IndiErpmArmingCheck::evaluate(0.f, &measured, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_TRUE(verdict.not_configured);
	EXPECT_EQ(verdict.motor_mask, 0);

	// without telemetry as well
	verdict = IndiErpmArmingCheck::evaluate(0.f, nullptr, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_TRUE(verdict.not_configured);

	// a negative or non finite value is not a rotor speed
	EXPECT_FALSE(IndiErpmArmingCheck::evaluate(-1.f, &measured, kNow, kTimeout, false).can_arm);
	EXPECT_FALSE(IndiErpmArmingCheck::evaluate(NAN, &measured, kNow, kTimeout, false).can_arm);
}

TEST(IndiErpmArmingCheckTest, MissingTopicRefuses)
{
	const IndiErpmArmingCheck::Verdict verdict = IndiErpmArmingCheck::evaluate(kOmegaMax, nullptr, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_FALSE(verdict.not_configured);
	EXPECT_EQ(verdict.motor_mask, 0);
}

TEST(IndiErpmArmingCheckTest, StaleMessageRefuses)
{
	// the allocator stops publishing with the telemetry, the last message keeps valid = true
	actuator_torque_measured_s measured = validMessage(kNow - 50000);

	IndiErpmArmingCheck::Verdict verdict = IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_FALSE(verdict.not_configured);

	// fresh for the default timeout, older than a shorter one
	measured = validMessage(kNow - 5000);
	EXPECT_TRUE(IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false).can_arm);
	EXPECT_FALSE(IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, 0.002f, false).can_arm);

	// never had a sample
	measured = validMessage(0);
	EXPECT_FALSE(IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false).can_arm);
}

TEST(IndiErpmArmingCheckTest, RotorWithoutValidSampleRefuses)
{
	actuator_torque_measured_s measured = validMessage();
	measured.valid = false;
	measured.motor_valid_mask = kAllRotors & ~(1 << 2);

	IndiErpmArmingCheck::Verdict verdict = IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_EQ(verdict.motor_mask, 1 << 2);

	// the mask alone is enough, even if the message claims to be valid
	measured.valid = true;
	verdict = IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_EQ(verdict.motor_mask, 1 << 2);

	// bits of motors that do not exist are not required
	measured.motor_valid_mask = kAllRotors;
	EXPECT_TRUE(IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false).can_arm);
}

TEST(IndiErpmArmingCheckTest, InvalidMessageWithCompleteMaskRefuses)
{
	// e.g. not finite, or an allocation that cannot compute the measured torque
	actuator_torque_measured_s measured = validMessage();
	measured.valid = false;

	const IndiErpmArmingCheck::Verdict verdict = IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_EQ(verdict.motor_mask, 0);
}

TEST(IndiErpmArmingCheckTest, NoRotorsRefuses)
{
	actuator_torque_measured_s measured = validMessage();
	measured.num_rotors = 0;
	EXPECT_FALSE(IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false).can_arm);
}

TEST(IndiErpmArmingCheckTest, MoreThanEightRotorsRequireTheFirstEight)
{
	actuator_torque_measured_s measured = validMessage();
	measured.num_rotors = 10;
	measured.motor_valid_mask = 0xFF;
	EXPECT_TRUE(IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false).can_arm);

	measured.motor_valid_mask = 0x7F;
	const IndiErpmArmingCheck::Verdict verdict = IndiErpmArmingCheck::evaluate(kOmegaMax, &measured, kNow, kTimeout, false);
	EXPECT_FALSE(verdict.can_arm);
	EXPECT_EQ(verdict.motor_mask, 1 << 7);
}

TEST(IndiErpmArmingCheckTest, NeverRefusesWhileArmed)
{
	actuator_torque_measured_s stale = validMessage(kNow - 50000);
	stale.valid = false;
	stale.motor_valid_mask = 0;

	EXPECT_TRUE(IndiErpmArmingCheck::evaluate(kOmegaMax, nullptr, kNow, kTimeout, true).can_arm);
	EXPECT_TRUE(IndiErpmArmingCheck::evaluate(kOmegaMax, &stale, kNow, kTimeout, true).can_arm);
	EXPECT_TRUE(IndiErpmArmingCheck::evaluate(0.f, nullptr, kNow, kTimeout, true).can_arm);
}

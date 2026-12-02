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
 * @file IndiMeasuredTorqueGateTest.cpp
 *
 * The rate law uses the measured torque of the control allocator only while the message is valid, finite and
 * the oldest ESC sample behind it is younger than the timeout.
 */

#include <gtest/gtest.h>

#include "IndiMeasuredTorqueGate.hpp"

namespace
{

constexpr uint64_t kNow = 2000000; // us
constexpr float kTimeout = 0.02f;  // s

actuator_torque_measured_s validMessage(uint64_t timestamp_sample)
{
	actuator_torque_measured_s measured{};
	measured.timestamp = kNow;
	measured.timestamp_sample = timestamp_sample;
	measured.torque[0] = 0.1f;
	measured.torque[1] = -0.2f;
	measured.torque[2] = 0.05f;
	measured.valid = true;
	return measured;
}

} // namespace

TEST(IndiMeasuredTorqueGateTest, FreshValidMessageIsUsable)
{
	EXPECT_TRUE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 5000), kNow, kTimeout));
	EXPECT_TRUE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 19000), kNow, kTimeout));
}

TEST(IndiMeasuredTorqueGateTest, StaleMessageIsNotUsable)
{
	// valid stays true in the topic after the telemetry stopped
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 21000), kNow, kTimeout));
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 1000000), kNow, kTimeout));
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(0), kNow, kTimeout));

	// the bound is the timeout
	EXPECT_TRUE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 5000), kNow, 0.01f));
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 5000), kNow, 0.004f));
}

TEST(IndiMeasuredTorqueGateTest, DefaultTimeoutIsTheTwentyMillisecondBound)
{
	EXPECT_TRUE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 19500), kNow, kTimeout));
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 20500), kNow, kTimeout));
}

TEST(IndiMeasuredTorqueGateTest, SampleFromTheFutureIsNotUsable)
{
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow + 1000), kNow, kTimeout));
}

TEST(IndiMeasuredTorqueGateTest, InvalidMessageIsNotUsable)
{
	actuator_torque_measured_s measured = validMessage(kNow - 5000);
	measured.valid = false;
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(measured, kNow, kTimeout));
}

TEST(IndiMeasuredTorqueGateTest, NonFiniteTorqueIsNotUsable)
{
	for (int axis = 0; axis < 3; axis++) {
		actuator_torque_measured_s measured = validMessage(kNow - 5000);
		measured.torque[axis] = NAN;
		EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(measured, kNow, kTimeout)) << axis;
		measured.torque[axis] = INFINITY;
		EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(measured, kNow, kTimeout)) << axis;
	}
}

TEST(IndiMeasuredTorqueGateTest, MessageNeverReceivedIsNotUsable)
{
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(actuator_torque_measured_s{}, kNow, kTimeout));
}

TEST(IndiMeasuredTorqueGateTest, DegenerateTimeoutIsNotUsable)
{
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow), kNow, 0.f));
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 1000), kNow, -1.f));
	EXPECT_FALSE(IndiMeasuredTorqueGate::isUsable(validMessage(kNow - 1000), kNow, NAN));
}

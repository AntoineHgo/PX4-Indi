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
 * @file ModeActivationTest.cpp
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test unit-ModeActivation
 */

#include <gtest/gtest.h>

#include "ModeActivation.hpp"

namespace
{

ModeActivation::Input input(bool armed, bool mode_selected, bool actuators_killed)
{
	ModeActivation::Input state;
	state.armed = armed;
	state.mode_selected = mode_selected;
	state.actuators_killed = actuators_killed;
	return state;
}

} // namespace

TEST(ModeActivationTest, EntersWhenSelectedAndArmed)
{
	ModeActivation activation;
	EXPECT_FALSE(activation.update(input(true, false, false)).active);
	EXPECT_FALSE(activation.update(input(false, true, false)).active);

	const ModeActivation::Result entry = activation.update(input(true, true, false));
	EXPECT_TRUE(entry.active);
	EXPECT_TRUE(entry.entered);
	EXPECT_FALSE(activation.update(input(true, true, false)).entered);
}

TEST(ModeActivationTest, KillStopsTheCycleAndReportsItOnce)
{
	ModeActivation activation;
	activation.update(input(true, true, false));

	const ModeActivation::Result kill = activation.update(input(true, true, true));
	EXPECT_FALSE(kill.active);
	EXPECT_TRUE(kill.left);
	EXPECT_TRUE(kill.left_by_kill_or_disarm);

	const ModeActivation::Result still_killed = activation.update(input(true, true, true));
	EXPECT_FALSE(still_killed.active);
	EXPECT_FALSE(still_killed.left);
	EXPECT_FALSE(still_killed.left_by_kill_or_disarm);
}

TEST(ModeActivationTest, DisarmStopsTheCycleAndReportsItOnce)
{
	ModeActivation activation;
	activation.update(input(true, true, false));

	const ModeActivation::Result disarm = activation.update(input(false, true, false));
	EXPECT_FALSE(disarm.active);
	EXPECT_TRUE(disarm.left_by_kill_or_disarm);
	EXPECT_FALSE(activation.update(input(false, true, false)).left_by_kill_or_disarm);
}

TEST(ModeActivationTest, KillReleasedWhileSelectedAndArmedEntersAgain)
{
	ModeActivation activation;
	activation.update(input(true, true, false));
	activation.update(input(true, true, true));

	const ModeActivation::Result release = activation.update(input(true, true, false));
	EXPECT_TRUE(release.active);
	EXPECT_TRUE(release.entered);
}

TEST(ModeActivationTest, KillReleasedAfterModeChangeStaysInactive)
{
	ModeActivation activation;
	activation.update(input(true, true, false));
	activation.update(input(true, true, true));
	activation.update(input(true, false, true));

	const ModeActivation::Result release = activation.update(input(true, false, false));
	EXPECT_FALSE(release.active);
	EXPECT_FALSE(release.entered);
}

TEST(ModeActivationTest, OtherModeSelectedIsAnOrdinaryExit)
{
	ModeActivation activation;
	activation.update(input(true, true, false));

	const ModeActivation::Result exit = activation.update(input(true, false, false));
	EXPECT_TRUE(exit.left);
	EXPECT_FALSE(exit.left_by_kill_or_disarm);
}

namespace
{

/// The order in which the module applies the edges of the activation and the entry of the cycle
struct SetpointRequests {
	ModeActivation activation;
	SetpointOwnership ownership;
	bool cycle_running{false};
	int direct_requests{0};
	int stock_requests{0};

	void cycle(bool armed, bool mode_selected, bool actuators_killed, bool entry_possible)
	{
		const ModeActivation::Result result = activation.update(input(armed, mode_selected, actuators_killed));

		if (result.left) {
			cycle_running = false;

			if (ownership.left()) {
				stock_requests++;
			}
		}

		if (result.active && !cycle_running) {
			cycle_running = entry_possible;

			if (cycle_running && ownership.entered()) {
				direct_requests++;
			}
		}
	}
};

} // namespace

TEST(SetpointOwnershipTest, DirectTypeIsRequestedOnlyAfterTheCycleWasEnteredAndOnlyOnce)
{
	SetpointRequests requests;

	for (int i = 0; i < 20; i++) {
		requests.cycle(true, true, false, false);
	}

	EXPECT_EQ(requests.direct_requests, 0) << "selected and armed, but the entry is refused";
	EXPECT_EQ(requests.stock_requests, 0);

	requests.cycle(true, true, false, true);
	EXPECT_EQ(requests.direct_requests, 1);

	for (int i = 0; i < 100; i++) {
		requests.cycle(true, true, false, true);
	}

	EXPECT_EQ(requests.direct_requests, 1) << "once for the entry";
	EXPECT_EQ(requests.stock_requests, 0);
}

TEST(SetpointOwnershipTest, KillGivesTheStockTypeBackAndTheReleaseRequestsTheDirectTypeAfterTheNextEntry)
{
	SetpointRequests requests;
	requests.cycle(true, true, false, true);
	ASSERT_EQ(requests.direct_requests, 1);

	requests.cycle(true, true, true, true);
	EXPECT_EQ(requests.stock_requests, 1) << "the stock type is requested at the kill";

	for (int i = 0; i < 10; i++) {
		requests.cycle(true, true, true, true);
	}

	EXPECT_EQ(requests.stock_requests, 1);
	EXPECT_EQ(requests.direct_requests, 1) << "nothing while the actuators stay killed";

	// released, the entry is refused (out of the bound): the stock type stays, no request of either kind
	for (int i = 0; i < 10; i++) {
		requests.cycle(true, true, false, false);
	}

	EXPECT_EQ(requests.stock_requests, 1);
	EXPECT_EQ(requests.direct_requests, 1);

	requests.cycle(true, true, false, true);
	EXPECT_EQ(requests.direct_requests, 2) << "the entry after the release takes the setpoint again";
	EXPECT_EQ(requests.stock_requests, 1);
}

TEST(SetpointOwnershipTest, LeavingGivesTheStockTypeBackOnlyIfTheDirectTypeWasRequested)
{
	SetpointRequests requests;

	// selected and left again before the entry was ever possible
	requests.cycle(true, true, false, false);
	requests.cycle(true, false, false, false);
	EXPECT_EQ(requests.stock_requests, 0);
	EXPECT_EQ(requests.direct_requests, 0);

	requests.cycle(true, true, false, true);
	requests.cycle(true, false, false, true);
	EXPECT_EQ(requests.direct_requests, 1);
	EXPECT_EQ(requests.stock_requests, 1) << "another mode selected";

	requests.cycle(true, true, false, true);
	requests.cycle(false, true, false, true);
	EXPECT_EQ(requests.direct_requests, 2);
	EXPECT_EQ(requests.stock_requests, 2) << "disarmed";
}

TEST(SetpointOwnershipTest, AskingAgainWithoutAChangeOfOwnerRequestsNothing)
{
	SetpointOwnership ownership;
	EXPECT_FALSE(ownership.left()) << "stock type is the starting point";
	EXPECT_TRUE(ownership.entered());
	EXPECT_FALSE(ownership.entered());
	EXPECT_TRUE(ownership.left());
	EXPECT_FALSE(ownership.left());
	EXPECT_TRUE(ownership.entered());
}

TEST(ConfigLatchTest, AnUpdateWhileTheCycleRunsIsAppliedOnceAfterItStopped)
{
	ConfigLatch latch;
	EXPECT_FALSE(latch.apply(false)) << "nothing changed";

	latch.changed();
	EXPECT_FALSE(latch.apply(true));
	EXPECT_FALSE(latch.apply(true));
	EXPECT_TRUE(latch.apply(false));
	EXPECT_FALSE(latch.apply(false)) << "once per update";
}

TEST(ConfigLatchTest, AnUpdateWhileTheCycleIsNotRunningIsAppliedAtOnce)
{
	ConfigLatch latch;
	latch.changed();
	EXPECT_TRUE(latch.apply(false));
	EXPECT_FALSE(latch.apply(true));
}

TEST(ConfigLatchTest, SeveralUpdatesWhileRunningAreAppliedTogether)
{
	ConfigLatch latch;
	latch.changed();
	EXPECT_FALSE(latch.apply(true));
	latch.changed();
	EXPECT_FALSE(latch.apply(true));
	EXPECT_TRUE(latch.apply(false));
	EXPECT_FALSE(latch.apply(false));
}

TEST(StopAllowedTest, OnlyRefusedWhileArmedWithTheModeActive)
{
	EXPECT_FALSE(stopAllowed(true, true));
	EXPECT_TRUE(stopAllowed(false, false));
	EXPECT_TRUE(stopAllowed(true, false)) << "armed in another mode: the commander has the mode unregistered";
	EXPECT_TRUE(stopAllowed(false, true)) << "active is never true when disarmed, the module can leave";
}

TEST(GyroCallbackRateTest, IsLimitedWhileTheModeIsNotActive)
{
	GyroCallbackRate rate;
	GyroCallbackRate::Result result = rate.update(false);
	EXPECT_TRUE(result.changed);
	EXPECT_EQ(result.interval_us, GyroCallbackRate::kInactiveInterval_us);
	EXPECT_FALSE(result.entry_allowed);

	result = rate.update(false);
	EXPECT_FALSE(result.changed) << "set once";
	EXPECT_EQ(result.interval_us, GyroCallbackRate::kInactiveInterval_us);
}

TEST(GyroCallbackRateTest, TheFullRateIsRestoredBeforeTheFirstEntryAttempt)
{
	GyroCallbackRate rate;
	rate.update(false);

	GyroCallbackRate::Result result = rate.update(true);
	EXPECT_TRUE(result.changed);
	EXPECT_EQ(result.interval_us, 0u);
	EXPECT_FALSE(result.entry_allowed) << "this run measured the sample period of the limited rate";

	result = rate.update(true);
	EXPECT_FALSE(result.changed);
	EXPECT_EQ(result.interval_us, 0u);
	EXPECT_TRUE(result.entry_allowed);
}

TEST(GyroCallbackRateTest, IsLimitedAgainWhenTheModeIsLeftAndRestoredOnTheNextEntry)
{
	GyroCallbackRate rate;
	rate.update(false);
	rate.update(true);
	EXPECT_TRUE(rate.update(true).entry_allowed);

	GyroCallbackRate::Result result = rate.update(false);
	EXPECT_TRUE(result.changed);
	EXPECT_EQ(result.interval_us, GyroCallbackRate::kInactiveInterval_us);

	result = rate.update(true);
	EXPECT_TRUE(result.changed);
	EXPECT_FALSE(result.entry_allowed);
	EXPECT_TRUE(rate.update(true).entry_allowed);
}

TEST(GyroCallbackRateTest, TheCommanderGetsAnAnswerBeforeItGivesUpWaiting)
{
	// a request arrives just after a run, and is answered by the next one: a callback or the fallback run
	EXPECT_LT(GyroCallbackRate::kInactiveInterval_us, GyroCallbackRate::kReplyTimeout_us);
	EXPECT_LT(GyroCallbackRate::kFallbackDelay_us, GyroCallbackRate::kReplyTimeout_us);
	EXPECT_LE(GyroCallbackRate::kFallbackDelay_us + 10000u, GyroCallbackRate::kReplyTimeout_us)
			<< "leaves 10 ms for the run itself";
}

TEST(ModeRequestIdTest, DiffersBetweenStartsAndIsNotTheFormerFixedValue)
{
	bool seen[256] = {};
	int distinct = 0;

	for (uint64_t start_us = 20000000; start_us < 20000000 + 64 * 1237; start_us += 1237) {
		const uint8_t id = modeRequestId(start_us);
		distinct += seen[id] ? 0 : 1;
		seen[id] = true;
	}

	EXPECT_GE(distinct, 40);
	EXPECT_NE(modeRequestId(20000000), modeRequestId(20000001));
	EXPECT_EQ(modeRequestId(20000000), modeRequestId(20000000)) << "a function of the entropy only";
}

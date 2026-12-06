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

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
 * @file IndiAllocatorEffectivenessTest.cpp
 *
 * IndiAllocator::configure() with the real ActuatorEffectivenessMultirotor and CA_ROTOR* parameters of quadrotor X
 * airframes, compared with the normalised effectiveness of the stock ControlAllocationPseudoInverse.
 *
 * to run, on a config that enables the module:
 *   cmake -DCMAKE_TESTING=ON build/px4_sitl_test
 *   ninja -C build/px4_sitl_test functional-IndiAllocatorEffectiveness
 */

#include <gtest/gtest.h>

#include <ControlAllocationPseudoInverse.hpp>
#include <ActuatorEffectivenessMultirotor.hpp>
#include <parameters/param.h>

#include "IndiAllocator.hpp"

using namespace matrix;

namespace
{

struct AirframeParams {
	float px[4];
	float py[4];
	float km[4];
};

// values of the airframe files, rotor order as in the files
constexpr AirframeParams kX500{{0.174f, -0.174f, 0.174f, -0.174f}, {0.174f, -0.174f, -0.174f, 0.174f}, {0.05f, 0.05f, -0.05f, -0.05f}};
constexpr AirframeParams kQuad5in{{0.0795f, -0.0795f, 0.0795f, -0.0795f}, {0.0795f, -0.0795f, -0.0795f, 0.0795f}, {0.01267f, 0.01267f, -0.01267f, -0.01267f}};
constexpr AirframeParams kBeta75x{{1.f, -1.f, 1.f, -1.f}, {1.f, -1.f, -1.f, 1.f}, {-0.05f, -0.05f, 0.05f, 0.05f}};

void setParam(const char *name, float value)
{
	param_t handle = param_find(name);
	ASSERT_NE(handle, PARAM_INVALID) << name;
	ASSERT_EQ(param_set(handle, &value), 0) << name;
}

void setRotorCount(int32_t count)
{
	param_t handle = param_find("CA_ROTOR_COUNT");
	ASSERT_NE(handle, PARAM_INVALID);
	ASSERT_EQ(param_set(handle, &count), 0);
}

void setAirframe(const AirframeParams &airframe, int32_t count = 4)
{
	setRotorCount(count);

	for (int i = 0; i < 4; i++) {
		char name[24];
		snprintf(name, sizeof(name), "CA_ROTOR%d_PX", i);
		setParam(name, airframe.px[i]);
		snprintf(name, sizeof(name), "CA_ROTOR%d_PY", i);
		setParam(name, airframe.py[i]);
		snprintf(name, sizeof(name), "CA_ROTOR%d_KM", i);
		setParam(name, airframe.km[i]);
	}
}

class ReadableAllocation : public ControlAllocationPseudoInverse
{
public:
	const matrix::Matrix<float, ControlAllocation::NUM_ACTUATORS, ControlAllocation::NUM_AXES> &mix() const { return _mix; }
};

} // namespace

class IndiAllocatorEffectivenessTest : public ::testing::Test
{
public:
	void SetUp() override
	{
		// no autosave: param_set() would otherwise trigger a save
		param_control_autosave(false);
	}
};

TEST_F(IndiAllocatorEffectivenessTest, QuadXAirframesAreAcceptedAndMatchTheStockAllocation)
{
	const AirframeParams *airframes[] = {&kX500, &kQuad5in, &kBeta75x};

	for (const AirframeParams *airframe : airframes) {
		setAirframe(*airframe);

		ActuatorEffectivenessMultirotor effectiveness(nullptr);
		IndiAllocator allocator;
		ASSERT_TRUE(allocator.configure(effectiveness, 0)) << (int)allocator.geometryStatus();
		EXPECT_EQ(allocator.geometryStatus(), IndiAllocator::GeometryStatus::Ok);

		// stock allocation of the same effectiveness
		ActuatorEffectiveness::Configuration configuration{};
		ActuatorEffectivenessMultirotor stock_effectiveness(nullptr);
		ASSERT_TRUE(stock_effectiveness.getEffectivenessMatrix(configuration, EffectivenessUpdateReason::CONFIGURATION_UPDATE));
		ASSERT_EQ(configuration.num_actuators[(int)ActuatorType::MOTORS], 4);

		ReadableAllocation stock;
		stock.setNormalizeRPY(true);
		stock.setEffectivenessMatrix(configuration.effectiveness_matrices[0], ControlAllocation::ActuatorVector(),
					     ControlAllocation::ActuatorVector(), configuration.num_actuators_matrix[0], true);
		stock.setControlSetpoint(Vector<float, ControlAllocation::NUM_AXES>());
		stock.allocate();

		// B is the inverse of the stock mixer (motors x axes)
		const int stock_axis[4] = {ControlAllocation::ROLL, ControlAllocation::PITCH, ControlAllocation::YAW, ControlAllocation::THRUST_Z};
		const IndiAllocator::Matrix4f b_inv = inv(allocator.effectiveness());

		for (int motor = 0; motor < 4; motor++) {
			for (int axis = 0; axis < 4; axis++) {
				EXPECT_NEAR(b_inv(motor, axis), stock.mix()(motor, stock_axis[axis]), 1e-4f) << motor << "," << axis;
			}
		}

		// and B * u is the torque and thrust the stock allocation reports for the motor state u
		Vector<float, ControlAllocation::NUM_AXES> control_sp;
		control_sp(ControlAllocation::ROLL) = 0.05f;
		control_sp(ControlAllocation::PITCH) = -0.03f;
		control_sp(ControlAllocation::YAW) = 0.02f;
		control_sp(ControlAllocation::THRUST_Z) = -0.5f;
		stock.setControlSetpoint(control_sp);
		stock.allocate();

		IndiAllocator::Vector4f u;

		for (int i = 0; i < 4; i++) {
			u(i) = stock.getActuatorSetpoint()(i);
		}

		const IndiAllocator::Vector4f control = allocator.effectiveness() * u;

		for (int axis = 0; axis < 4; axis++) {
			EXPECT_NEAR(control(axis), control_sp(stock_axis[axis]), 1e-4f) << axis;
		}
	}
}

TEST_F(IndiAllocatorEffectivenessTest, SixRotorsAreRejected)
{
	setAirframe(kX500, 6);

	ActuatorEffectivenessMultirotor effectiveness(nullptr);
	IndiAllocator allocator;
	EXPECT_FALSE(allocator.configure(effectiveness, 0));
	EXPECT_EQ(allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotFourMotors);
}

TEST_F(IndiAllocatorEffectivenessTest, RotorsWithoutMomentCoefficientAreRejected)
{
	AirframeParams no_yaw = kX500;

	for (float &km : no_yaw.km) {
		km = 0.f;
	}

	setAirframe(no_yaw);

	ActuatorEffectivenessMultirotor effectiveness(nullptr);
	IndiAllocator allocator;
	EXPECT_FALSE(allocator.configure(effectiveness, 0));
	EXPECT_EQ(allocator.geometryStatus(), IndiAllocator::GeometryStatus::NotQuadX);
}

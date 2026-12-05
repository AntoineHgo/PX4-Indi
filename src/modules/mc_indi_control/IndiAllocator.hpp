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
 * @file IndiAllocator.hpp
 *
 * Motor allocation of a quadrotor in X configuration on top of the measured motor state.
 *
 * The command is the measured state plus the increment that produces the requested change of torque
 * and collective thrust. Where the motors saturate, the thrust increment is given up first, then yaw,
 * then roll and pitch.
 *
 * Torque and thrust are in the normalised units of the stock control allocation (thrust z is negative up).
 * No uORB, no dynamic allocation.
 */

#pragma once

#include <stdint.h>

#include <matrix/matrix/math.hpp>
#include <control_allocation/actuator_effectiveness/ActuatorEffectiveness.hpp>

class IndiAllocator
{
public:
	static constexpr int kNumMotors = 4;
	static constexpr int kNumBisectionSteps = 8;
	static constexpr float kLimitTolerance = 1e-6f;

	using Vector4f = matrix::Vector<float, kNumMotors>;
	using Matrix4f = matrix::SquareMatrix<float, kNumMotors>;

	enum class GeometryStatus : uint8_t {
		NotConfigured = 0,
		Ok,
		NoEffectiveness,  ///< the effectiveness could not be built
		NotFourMotors,
		ReversibleMotor,
		NotQuadX,
		Singular,
	};

	struct Input {
		Vector4f u_meas;                ///< measured motor state, normalised thrust
		bool u_meas_valid{false};
		float torque_increment[3] {};   ///< roll, pitch, yaw
		float thrust_z_increment{0.f};
	};

	struct Output {
		Vector4f u_cmd;                 ///< motor command in [0, 1]
		float torque_meas[3] {};        ///< B * u_meas, roll, pitch, yaw
		float thrust_z_meas{0.f};
		float scale_thrust{1.f};        ///< applied fraction of the thrust increment
		float scale_yaw{1.f};           ///< applied fraction of the yaw increment
		float scale_roll_pitch{1.f};    ///< applied fraction of the roll and pitch increment
		bool saturated{false};          ///< any scale below 1, or a motor clipped
		bool thrust_unachieved{false};  ///< scale_thrust below 1
		bool valid{false};              ///< measured state valid and all inputs finite
	};

	/**
	 * Build B from the effectiveness of the vehicle.
	 *
	 * @param reversible_mask motors (bit i = motor i) that can run in both directions
	 * @return true if the geometry is a quadrotor X that this allocator supports
	 */
	bool configure(ActuatorEffectiveness &effectiveness, uint32_t reversible_mask);

	/** Same as configure() for an effectiveness matrix whose first num_motors columns are the motors. */
	bool setEffectiveness(const ActuatorEffectiveness::EffectivenessMatrix &effectiveness, int num_motors,
			      int num_actuators, uint32_t reversible_mask);

	GeometryStatus geometryStatus() const { return _status; }
	bool geometryValid() const { return _status == GeometryStatus::Ok; }

	/** Rows roll, pitch, yaw, thrust z of the motor columns, in the normalised units of the stock allocation. */
	const Matrix4f &effectiveness() const { return _B; }

	Output allocate(const Input &input) const;

private:
	static bool inLimits(const Vector4f &u);
	static bool isQuadXPattern(const Matrix4f &effectiveness);
	Vector4f command(const Input &input, float scale_thrust, float scale_yaw, float scale_roll_pitch) const;

	/** Largest scale of one increment group, 0: thrust, 1: yaw (thrust dropped), 2: roll and pitch (thrust and yaw dropped) */
	float largestFeasibleScale(const Input &input, int group) const;

	Matrix4f _B;
	Matrix4f _B_inv;
	GeometryStatus _status{GeometryStatus::NotConfigured};
};

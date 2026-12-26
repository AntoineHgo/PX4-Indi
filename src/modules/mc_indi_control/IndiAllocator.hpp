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
 * The command is the base motor state plus the increment that produces the requested change of torque
 * and collective thrust. The base is limited to [0, g_i] first; with a zero base the increments are the
 * absolute torque and thrust. The priority is the one of the stock sequential desaturation with airmode off:
 * roll, pitch and thrust are mixed together and only the collective is reduced to fit, which may take it below
 * the collective of the base. If that does not suffice roll and pitch are scaled down. Yaw is mixed last, with a
 * margin above the limit that the collective gives back,
 * and is scaled down if it still does not fit.
 *
 * A per-motor command gain g (measured state over the state the actuator model predicts from the sent command)
 * is estimated for a motor that delivers less than commanded. The allocation is done in the space of the
 * delivered motor state, where motor i is limited to [0, g_i], and the command sent to it is the state over g_i.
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
	static constexpr float kYawMargin = 0.15f;           ///< yaw may exceed the upper limit by this fraction
	static constexpr float kCollectiveMinEffect =
		0.2f;  ///< motors that the collective moves less than this share of the largest are not used to reduce it
	static constexpr float kLimitTolerance = 1e-6f;
	static constexpr int kMaxDelaySamples = 4;  ///< same as IndiRateControl::kMaxDelaySamples
	static constexpr float kGainMin = 0.5f;
	static constexpr float kGainMax = 1.2f;
	/// below this share of the hover thrust in the model state a motor's gain is held
	static constexpr float kGainMinStateHoverShare = 0.3f;
	static constexpr float kGainSaturationHold_s = 0.2f; ///< gain held this long after a saturated allocation
	static constexpr int kGainHistorySize = 16;
	static constexpr float kGainHistoryPeriod_s = 0.05f; ///< spacing of the stored gains
	static constexpr int kGainRestoreSteps = 12;         ///< a restore goes back this many periods, 0.6 s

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
		Vector4f u_cmd;                 ///< motor command in [0, 1], the motor state over the gain
		Vector4f u_state;               ///< motor state the command is expected to deliver, [0, gain]
		float torque_meas[3] {};        ///< B * u_meas, roll, pitch, yaw
		float thrust_z_meas{0.f};
		/// applied over requested collective thrust, 1 if the collective was not reduced
		float scale_thrust{1.f};
		float scale_yaw{1.f};           ///< applied fraction of the yaw increment
		float scale_roll_pitch{1.f};    ///< applied fraction of the roll and pitch increment
		bool saturated{false};          ///< collective reduced, any scale below 1, or a motor clipped
		bool thrust_unachieved{false};  ///< the collective was reduced to fit
		bool valid{false};              ///< measured state valid and all inputs finite
		/// geometry valid and all inputs finite: u_cmd can be sent, also from a modelled state
		bool command_usable{false};
	};

	IndiAllocator() { _gain.setAll(1.f); }

	struct GainInput {
		Vector4f u_meas;                ///< measured motor state, normalised thrust
		Vector4f u_sent;                ///< motor command sent in the previous cycle, in [0, 1]
		bool rpm_usable[kNumMotors] {}; ///< measured state fresh and not frozen, per motor
		bool saturated{false};          ///< the allocation of the previous cycle was limited
		float dt_s{0.f};
	};

	/** Gain filter time constant [s]. */
	void setGainTimeConstant(float tau_s);

	/** First order actuator model that is driven by the sent command, delay in cycles up to kMaxDelaySamples. */
	void setActuatorModel(float time_constant_s, int delay_samples);

	/** Start of the gain estimate: gain 1 and the actuator model at the measured state. */
	void resetGain(const Vector4f &u_meas);

	/** As above, but the estimate starts at a previous gain: the motor is taken to be driven by u_meas / gain. */
	void resetGain(const Vector4f &u_meas, const Vector4f &gain);

	/**
	 * Advance the actuator model and the gain estimate by one cycle.
	 *
	 * The gain of a motor is the ratio of the low-passed measured state to the low-passed model state. It is
	 * held for a motor whose measured state is not usable, while the allocation is saturated and after it,
	 * and while the model state is small. When a motor's measured state turns unusable, its estimate returns to
	 * the value it had 0.6 s earlier, before a frozen or stale measurement could have moved it.
	 */
	void updateGain(const GainInput &input);

	/** Actuator model state per motor, in command units (state = gain * model state). */
	const Vector4f &actuatorModelState() const { return _model_state; }

	/** Scales the model state below which the gain of a motor is held. */
	void setHoverThrust(float hover_thrust) { _gain_min_model_state = kGainMinStateHoverShare * hover_thrust; }

	/** Per-motor gain in [kGainMin, kGainMax]. */
	const Vector4f &gain() const { return _gain; }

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
	bool inLimits(const Vector4f &state) const;
	void restoreOnUnusable(const bool usable[kNumMotors]);
	void recordHistory(float dt_s);
	static bool isQuadXPattern(const Matrix4f &effectiveness);
	/** Motor state that results from the request with the collective as requested. */
	Vector4f mix(const Vector4f &base, const Input &input, float scale_yaw, float scale_roll_pitch) const;

	/**
	 * Smallest reduction of the collective that puts every motor at or below its limit.
	 *
	 * @param decrease motor change of a unit of reduction, positive
	 * @param reduction the smallest reduction, also if it does not fit
	 * @return false if that reduction takes a motor below zero
	 */
	bool fitCollective(const Vector4f &state, const Vector4f &decrease, float &reduction) const;

	Matrix4f _B;
	Matrix4f _B_inv;
	GeometryStatus _status{GeometryStatus::NotConfigured};

	float _gain_time_constant_s{0.2f};
	float _actuator_time_constant_s{0.05f};
	int _delay_samples{0};
	Vector4f _gain;
	Vector4f _measured_filtered;
	Vector4f _model_filtered;
	Vector4f _model_state;
	float _gain_min_model_state{kGainMinStateHoverShare * 0.5f};
	Vector4f _delay_line[kMaxDelaySamples + 1];
	int _delay_index{0};
	float _saturation_hold_s{0.f};

	struct GainSample {
		Vector4f gain;
		Vector4f measured_filtered;
		Vector4f model_filtered;
	};

	GainSample _gain_history[kGainHistorySize];
	int _gain_history_index{0};
	float _gain_history_timer_s{0.f};
	bool _was_usable[kNumMotors] {};
};

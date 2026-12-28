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
 * @file IndiPositionLoop.hpp
 *
 * Position and velocity loop of the INDI control mode.
 *
 * The stock position and velocity controller turns the setpoint into an acceleration setpoint (P on position,
 * P on velocity, velocity and acceleration feedforward, velocity limits). The acceleration INDI law adds the
 * difference between that setpoint and the measured acceleration to the measured thrust vector, and turns the
 * result into an attitude setpoint, a collective thrust and a body rate feedforward.
 *
 * A slow integral of the horizontal velocity error is added to the horizontal acceleration setpoint, as the velocity
 * integral of the stock controller does. It is limited, held while the demand is limited, and cleared when landed.
 * Vertically the collective blend of the acceleration law removes steady offsets.
 *
 * Frames: NED world, FRD body. No uORB, no parameters: the caller passes plain structs.
 */

#pragma once

#include <matrix/matrix/math.hpp>
#include <mathlib/mathlib.h>

#include <PositionControl.hpp>
#include <IndiAccelControl.hpp>

class IndiPositionLoop
{
public:
	struct Config {
		// position and velocity loop, x, y, z
		/// velocity setpoint per position error [1/s]
		matrix::Vector3f position_p_gain{1.2f, 1.2f, 1.f};
		/// acceleration setpoint per velocity error [1/s]
		matrix::Vector3f velocity_p_gain{2.4f, 2.4f, 4.f};
		float velocity_xy_max_m_s{12.f};
		float velocity_up_max_m_s{3.f};
		float velocity_down_max_m_s{1.5f};

		/// Horizontal acceleration setpoint per integral of the horizontal velocity error [1/s^2], 0 = no integral.
		/// The default puts its zero (gain over the P gain) at 0.2 rad/s, a decade below the velocity loop crossover.
		float velocity_xy_integral_gain{0.48f};

		// attitude and thrust limits
		float tilt_max_rad{math::radians(45.f)};                            ///< angle between the thrust vector and up
		float thrust_min{0.12f};                                            ///< normalised collective thrust
		float thrust_max{1.f};
		float thrust_xy_margin{0.3f};                                       ///< horizontal thrust kept at saturation
		/// normalised thrust command that balances gravity at level attitude
		float hover_thrust{0.5f};

		// measured acceleration and thrust paths
		/// rate of update() calls, for the measurement filters
		float sample_rate_hz{100.f};
		float measurement_cutoff_hz{10.f};                                  ///< 0 = no filter
		int measurement_delay_samples{1};                                   ///< delay of the measured collective thrust
		float blend_time_constant_s{0.3f};                                  ///< 0 = measured collective thrust only
		bool jerk_feedforward{true};

		/// After a reset the acceleration demand starts at the measured acceleration and changes by at most this per second
		float entry_jerk_limit_m_s3{30.f};
	};

	/// Setpoint of the stock position controller: NaN in a field means not set
	struct Setpoint {
		uint64_t timestamp_us{0};                                           ///< time of the setpoint, 0: held setpoint
		matrix::Vector3f position_m{NAN, NAN, NAN};
		matrix::Vector3f velocity_m_s{NAN, NAN, NAN};                       ///< feedforward when a position is set
		matrix::Vector3f acceleration_m_s2{NAN, NAN, NAN};                  ///< feedforward
		/// NaN: derived from the acceleration feedforward
		matrix::Vector3f jerk_m_s3{NAN, NAN, NAN};
		/// NaN: keep the yaw of the attitude estimate
		float yaw_rad{NAN};
		float yawspeed_rad_s{NAN};                                          ///< NaN: 0
	};

	struct Input {
		matrix::Vector3f position_m{NAN, NAN, NAN};
		matrix::Vector3f velocity_m_s{NAN, NAN, NAN};
		matrix::Quatf q;                                                    ///< attitude estimate, body to world
		matrix::Vector3f specific_force_body_m_s2;                          ///< accelerometer
		/// false: the force the thrust model predicts is used instead
		bool specific_force_valid{true};
		float mean_u{NAN};                                                  ///< measured mean rotor thrust, normalised
		bool mean_u_valid{false};
		bool allocator_saturated{false};                                    ///< holds the collective blend
		/// clears the horizontal velocity error integral
		bool landed{false};
		/// keeps the horizontal velocity error integral as it is
		bool hold_velocity_integral{false};
		Setpoint setpoint;
		float dt_s{0.f};                                                    ///< time since the previous update()
	};

	/// Measured state the loop starts from
	struct MeasuredState {
		matrix::Quatf q;
		matrix::Vector3f specific_force_body_m_s2;
		/// collective thrust the reset output reports, normalised
		float collective_thrust{0.f};
		/// measured mean rotor thrust that seeds the delayed measurement, NaN if not available
		float mean_u{NAN};
	};

	struct Output {
		matrix::Quatf q_d;                                                  ///< attitude setpoint
		/// yaw rate of the setpoint about the world z axis
		float yawspeed_rad_s{0.f};
		/// collective thrust, normalised; reset and held outputs can lie outside the limits
		float thrust{0.f};
		/// body rate feedforward from the jerk, z = 0
		matrix::Vector3f rate_feedforward_rad_s;
		matrix::Vector3f acceleration_setpoint_m_s2;                        ///< from the position and velocity loop
		/// vertical velocity setpoint after the position P term and the limits, NED (positive is down), NaN if not set
		float velocity_setpoint_down_m_s{NAN};
		matrix::Vector3f acceleration_measured_m_s2;                        ///< filtered
		/// collective blend state, normalised thrust
		float blend{0.f};
		bool blend_frozen{false};
		/// the inputs were rejected, the previous output is repeated
		bool held{false};
	};

	/// Largest magnitude of the horizontal acceleration the velocity error integral adds [m/s^2]
	static constexpr float kVelocityIntegralLimit_m_s2 = 2.f;

	IndiPositionLoop();

	void setConfig(const Config &config);

	/**
	 * Delivered over commanded thrust, mean of the motors. The hover thrust of the config is a command, as the hover
	 * thrust estimator learns it, the loop works on the delivered thrust.
	 */
	void setMotorGain(float motor_gain)
	{
		_motor_gain = motor_gain;
		updateThrustModel();
	}

	/**
	 * Re-design the measurement filters for another update() rate. Ignored while the rate is within 10 % of the
	 * one the filters were designed for. The filter outputs are kept.
	 * @return true if the filters were re-designed
	 */
	bool setSampleRate(float sample_rate_hz);

	/**
	 * Start every state from the measured state: the attitude setpoint of the returned output is q and its
	 * thrust is collective_thrust, the measurement filters and the delay line start at the measured force and
	 * mean_u, the blend and the jerk history are cleared. The acceleration demand of the following updates starts
	 * at the measured acceleration (see sampleSpecificForce()) and is jerk limited until it has caught up with the
	 * unlimited demand. The first accepted update() already thrusts from the delayed measurement (mean_u), so its
	 * thrust can differ from the returned one.
	 * @return the output that is held until the first accepted update()
	 */
	Output reset(const MeasuredState &state);

	/// Horizontal acceleration the velocity error integral adds [m/s^2], north and east
	matrix::Vector2f velocityIntegral() const { return _velocity_integral_m_s2; }

	/// Continue from an earlier integral, limited to kVelocityIntegralLimit_m_s2; a non finite value is ignored
	void setVelocityIntegral(const matrix::Vector2f &integral_m_s2);

	/**
	 * Feed every specific force sample, also while the loop is not running. The samples are low-passed at their own
	 * rate and update() uses that output, so a vibration line above the position rate is removed before the
	 * decimation. The next reset() starts the measurement filters and the acceleration demand from the average of
	 * the recent samples instead of the sample of the state. Non finite samples are ignored.
	 * @param dt_s time since the previous sample
	 */
	void sampleSpecificForce(const matrix::Vector3f &specific_force_body_m_s2, float dt_s);

	/**
	 * Run one cycle. When the setpoint, the state estimate or the cycle time are not usable the previous
	 * output is returned with held = true.
	 */
	Output update(const Input &input);

private:
	void updateThrustModel();

	float thrustMinDelivered() const { return _thrust_min * _motor_gain; }
	float thrustMaxDelivered() const { return math::min(_thrust_max * _motor_gain, 1.f); }

	Output holdOutput();

	/// Limits the change of the demand since the previous cycle; true while the limit is still active
	bool limitDemand(matrix::Vector3f &demand_m_s2, matrix::Vector3f &jerk_m_s3, float dt_s) const;

	PositionControl _position_control;
	IndiAccelControl _accel_control;
	Output _output;

	float _measurement_cutoff_hz{Config().measurement_cutoff_hz};
	/// update() rate the measurement filters are designed for
	float _designed_sample_rate_hz{Config().sample_rate_hz};

	float _entry_jerk_limit_m_s3{Config().entry_jerk_limit_m_s3};
	float _hover_thrust{Config().hover_thrust};
	float _motor_gain{1.f};
	/// from a reset until the demand has caught up
	bool _entry_limit_active{false};
	/// acceleration demand of the previous accepted cycle
	matrix::Vector3f _demand_m_s2;
	/// average of the recent specific force samples
	matrix::Vector3f _seed_force_body_m_s2;
	bool _seed_force_valid{false};

	float _velocity_xy_integral_gain{Config().velocity_xy_integral_gain};
	float _tilt_max_rad{Config().tilt_max_rad};
	float _thrust_min{Config().thrust_min};
	float _thrust_max{Config().thrust_max};
	float _thrust_xy_margin{Config().thrust_xy_margin};
	/// added to the horizontal acceleration setpoint
	matrix::Vector2f _velocity_integral_m_s2;
};

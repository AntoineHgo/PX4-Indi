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
 * @file IndiRateLoop.hpp
 *
 * Attitude and angular rate loop of the INDI control mode.
 *
 * The stock attitude P controller turns the attitude setpoint into a rate setpoint, the INDI rate law turns
 * the rate setpoint into a torque increment in the normalised torque units of the control allocation. The
 * feedback torque is the measured torque while it is valid and an actuator model of the allocated torque
 * otherwise.
 *
 * No uORB, no parameters: the caller passes plain structs.
 */

#pragma once

#include <matrix/matrix/math.hpp>
#include <mathlib/mathlib.h>

#include <AttitudeControl.hpp>
#include <indi_rate_control.hpp>

class IndiRateLoop
{
public:
	struct Config {
		// attitude loop, same meaning as the stock multicopter attitude controller
		matrix::Vector3f attitude_p_gain{4.f, 4.f, 2.8f};                   ///< roll, pitch, yaw [1/s]
		float yaw_weight{0.4f};                                             ///< [0, 1], yaw priority against roll and pitch
		matrix::Vector3f rate_limit_rad_s{math::radians(220.f), math::radians(220.f), math::radians(200.f)};
		float ref_model_frequency_rad_s{50.f};                              ///< natural frequency of the setpoint reference model
		float ref_feedforward_gain{0.f};                                    ///< [0, 1]
		float ref_feedforward_limit_rad_s{math::radians(100.f)};            ///< 0 = no limit

		// rate loop
		matrix::Vector3f rate_bandwidth_rad_s{10.f, 10.f, 10.f};            ///< K, closed loop rate bandwidth
		matrix::Vector3f g1{1757.f, 1640.f, 205.f};                         ///< angular acceleration per unit torque [rad/s^2]
		float g2_yaw_rad_s{27.f};                                           ///< yaw rotor spin-up term
		float actuator_time_constant_s{0.05f};                              ///< actuator model, used while the measured torque is not valid
		float actuator_blend_time_constant_s{1.f};                          ///< 0 = measured torque only
		float lead_scale{1.f};                                              ///< [0, 1], 0 = no rate prediction lead
		int delay_samples{0};                                               ///< delay of the actuator model
		int measurement_delay_samples{1};                                   ///< delay of the measured torque
		float max_increment{1.f};                                           ///< per axis limit of the torque increment
		float yaw_cutoff_hz{0.f};                                           ///< 0 = no extra yaw low pass
		// cutoffs of the angular rate and angular acceleration filters of the sensors module (IMU_GYRO_CUTOFF,
		// IMU_DGYRO_CUTOFF): the torque is filtered the same way so that it stays in step with the acceleration
		float gyro_cutoff_hz{40.f};
		float gyro_derivative_cutoff_hz{20.f};
	};

	struct Input {
		matrix::Quatf q;                                      ///< attitude estimate
		matrix::Quatf q_d;                                    ///< attitude setpoint
		float yawspeed_setpoint_rad_s{0.f};                   ///< yaw rate of the setpoint about the world z axis
		matrix::Vector3f rate_feedforward_rad_s;              ///< body rate added to the attitude loop output
		matrix::Vector3f omega_rad_s;                         ///< body angular rate
		matrix::Vector3f omega_dot_rad_s2;                    ///< filtered angular acceleration, same filters as the sensors module
		matrix::Vector3f torque_meas;                         ///< measured torque, normalised
		bool torque_meas_valid{false};
		IndiRateControl::MotorVector motor_state;             ///< motor state the torque is built from, normalised thrust
		matrix::Vector3f torque_allocated_prev;               ///< torque of the previous motor command, normalised
		float dt_s{0.001f};
		bool landed{false};
		bool maybe_landed{false};
	};

	struct Output {
		matrix::Vector3f rate_setpoint_rad_s;
		matrix::Vector3f torque_increment;                    ///< normalised, for the allocator
		matrix::Vector3f torque_cmd;                          ///< feedback torque plus increment, [-1, 1]
		matrix::Vector3f torque_filtered;                     ///< feedback torque used by the law
		IndiRateControl::MotorVector motor_state_filtered;    ///< motor state delayed and filtered like the measured torque
		matrix::Vector3f omega_dot_filtered_rad_s2;
		bool measurement_in_use{false};                       ///< the law uses the measured torque, not the model
		bool fault{false};                                    ///< the cycle was rejected, the previous command is held
	};

	/// Shortest and longest cycle time the loop accepts, a value outside is limited to them
	static constexpr float kMinDt_s = IndiRateControl::kMinDt;
	static constexpr float kMaxDt_s = IndiRateControl::kMaxDt;

	void setConfig(const Config &config);

	/**
	 * Start every state from the measured state: the attitude reference at q, the torque filters and the
	 * actuator model at the measured torque, no rate setpoint derivative. Uses q, omega_rad_s, torque_meas,
	 * torque_meas_valid, motor_state, torque_allocated_prev and dt_s of the input. While the measured torque is not valid
	 * the state starts from torque_allocated_prev.
	 */
	void reset(const Input &input);

	/**
	 * Rotate the held attitude setpoint after a reset of the attitude estimate, so that the attitude error
	 * does not jump. Same as the stock attitude controller.
	 * @param delta_q world frame rotation of the reset
	 */
	void adaptAttitudeSetpoint(const matrix::Quatf &delta_q);

	Output update(const Input &input);

	/** Slow torque offset between the actuator model and the measured torque. */
	const matrix::Vector3f &actuatorBlend() const { return _rate_control.getActuatorBlend(); }

	/** Start the offset at a previous value, for use right after reset(). */
	void setActuatorBlend(const matrix::Vector3f &blend) { _rate_control.setActuatorBlend(blend); }

private:
	static float limitedDt(float dt_s);

	void settleRateControl(const Input &input, float dt_s);

	AttitudeControl _attitude_control;
	IndiRateControl _rate_control;
	float _actuator_time_constant_s{0.05f};
};

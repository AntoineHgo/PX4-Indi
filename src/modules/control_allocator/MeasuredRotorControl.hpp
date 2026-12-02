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
 * @file MeasuredRotorControl.hpp
 *
 * Torque and thrust produced by the measured rotor speeds (ESC rpm telemetry).
 *
 * The rotor speed gives the normalised thrust u = (omega / omega_max)^2 of each motor. Torque and thrust are the
 * control that the allocation attributes to u: effectiveness * (u - trim), scaled like the allocated control.
 *
 * No dynamic allocation, no uORB: the caller feeds plain samples and gets plain values back.
 */

#pragma once

#include <stdint.h>

#include <matrix/matrix/math.hpp>
#include <ControlAllocation.hpp>

class MeasuredRotorControl
{
public:
	static constexpr int MAX_MOTORS = 12; ///< same as the number of motor outputs (actuator_motors)
	static constexpr uint64_t SAMPLE_MAX_AGE_US = 20000; ///< an older ESC sample makes the result invalid
	static constexpr float FROZEN_CMD_VARIATION = 0.02f; ///< command range that proves a motor must change speed
	static constexpr float MAX_OMEGA_RATIO = 1.5f; ///< above this multiple of omega_max a rotor speed is implausible

	using EffectivenessMatrix = matrix::Matrix<float, ControlAllocation::NUM_AXES, ControlAllocation::NUM_ACTUATORS>;
	using ActuatorVector = ControlAllocation::ActuatorVector;
	using ControlVector = matrix::Vector<float, ControlAllocation::NUM_AXES>;

	struct Result {
		float torque[3] {};           ///< roll, pitch, yaw, normalised like vehicle_torque_setpoint
		float thrust[3] {};           ///< x, y, z, normalised like vehicle_thrust_setpoint (negative z is up thrust)
		uint64_t timestamp_sample{0}; ///< time of the oldest ESC sample used
		uint8_t motor_valid_mask{0};  ///< motors (0..7) whose sample was used
		uint8_t motor_frozen_mask{0}; ///< motors (0..7) whose rpm is frozen (treated as offline)
		bool valid{false};            ///< all rotors fresh and the result finite
	};

	/** Rotor speed at full thrust in rad/s, 0 or negative disables the computation */
	void setRotorSpeedMax(float omega_max_rad_s) { _omega_max_rad_s = omega_max_rad_s; }

	bool enabled() const { return _omega_max_rad_s > 0.f; }

	/** Forget the sample of a motor that is offline */
	void setMotorOffline(int motor);

	/**
	 * Store the rotor speed sample of a motor.
	 *
	 * A failed telemetry frame (error count increments) is reported by the ESC as the last good value with a fresh
	 * timestamp: the previous sample and its time are kept, so a run of dropped frames ages it out.
	 *
	 * @param motor motor index
	 * @param rpm rotor speed of the ESC report in rpm
	 * @param error_count esc_errorcount of the report
	 * @param timestamp timestamp of the report
	 */
	void setMotorSample(int motor, float rpm, uint32_t error_count, uint64_t timestamp);

	/** Time in s that a bit-identical rpm has to persist (with a varying command) to count as frozen */
	void setFrozenWindow(float seconds) { _frozen_window_us = (uint64_t)((seconds > 0.f ? seconds : 0.f) * 1e6f); }

	/** Disarmed: no motor can be frozen, the detection restarts at the next armed sample */
	void setArmed(bool armed);

	/**
	 * Commanded normalised thrust of a motor (actuator_motors). The frozen detection needs the command to have
	 * varied by more than FROZEN_CMD_VARIATION within the window. A non finite command is ignored.
	 */
	void setMotorCommand(int motor, float command, uint64_t timestamp);

	/**
	 * Torque and thrust produced by the latest samples.
	 *
	 * @param effectiveness, trim, scale the allocation's own effectiveness matrix, trim and normalisation scale
	 * @param num_rotors number of leading actuators (columns) that are motors, in motor order
	 * @param ignored_mask motors (bit i = motor i) that are not required: removed from the matrix, e.g. failed
	 *
	 * Rotors without a fresh sample are evaluated at the trim (zero control) and make the result invalid.
	 */
	Result compute(uint64_t now, const EffectivenessMatrix &effectiveness, const ActuatorVector &trim,
		       const ControlVector &scale, int num_rotors, uint16_t ignored_mask = 0) const;

private:
	struct Sample {
		uint64_t timestamp_good{0}; ///< timestamp of the last sample that was not a repeated (dropped) one
		float thrust_normalized{0.f}; ///< normalised thrust (omega / omega_max)^2 of that sample
		uint32_t error_count{0};
		bool online{false};
		bool has_value{false};      ///< a sample was received since the motor was last seen offline
		bool u_valid{false};        ///< the last sample was finite, non negative and plausible
		float last_rpm{0.f};        ///< rpm of the last sample, compared bit-identical
		uint64_t window_start{0};   ///< start of the current frozen detection window (rpm unchanged since)
		float cmd_min{0.f};         ///< command extremes in the window
		float cmd_max{0.f};
		bool cmd_in_window{false};
		bool frozen{false};         ///< latched until the rpm changes or the vehicle disarms
	};

	void evaluateWindow(Sample &sample, uint64_t now);
	void restartWindow(Sample &sample, uint64_t now);

	Sample _samples[MAX_MOTORS] {};
	uint64_t _frozen_window_us{500000};
	bool _armed{false};
	float _omega_max_rad_s{0.f};
};

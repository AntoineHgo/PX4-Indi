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
 * @file MeasuredRotor.hpp
 *
 * Normalised thrust of each motor from the ESC rpm telemetry, with the plausibility checks
 * that decide whether the measurement can be used.
 *
 * No uORB, no dynamic allocation: the caller passes plain samples and gets plain values back.
 */

#pragma once

#include <stdint.h>

class MeasuredRotor
{
public:
	static constexpr int kNumMotors = 4;
	static constexpr uint64_t kSampleMaxAge_us = 20000; ///< an older ESC sample is stale
	static constexpr float kFrozenCommandVariation = 0.02f; ///< command range that proves a motor must change speed
	static constexpr float kMinFrozenWindow_s = 0.1f; ///< shortest frozen window, a shorter setting is raised to it

	struct Input {
		uint64_t now_us{0};
		bool armed{false};
		float rpm[kNumMotors] {};                  ///< esc_rpm of the report [rpm]
		uint64_t sample_time_us[kNumMotors] {};    ///< time of the ESC report, 0 if there is none
		uint32_t error_count[kNumMotors] {};       ///< ESC error counter of the report
		uint16_t esc_counter{0};                   ///< esc_status counter, incremented per ESC frame (stays 0 if the driver has no counter)
		bool dshot{false};                          ///< the reports come from the DShot driver
		bool online[kNumMotors] {};
		float command[kNumMotors] {};              ///< previous motor command, normalised thrust [0, 1]
	};

	struct Result {
		/// (omega / omega_max)^2 limited to [0, 1], 0 for a motor that is not usable
		float u_meas[kNumMotors] {};
		bool stale[kNumMotors] {};                 ///< no sample, offline or older than kSampleMaxAge_us
		bool frozen[kNumMotors] {};                ///< rpm unchanged although the command varied
		bool implausible[kNumMotors] {};           ///< non finite or implausibly above the full thrust speed
		bool usable[kNumMotors] {};                ///< fresh, plausible and not frozen
		uint64_t oldest_sample_time_us{0};         ///< oldest sample among the usable motors
		bool valid{false};                         ///< all motors usable
	};

	/** Rotor speed at command 1 in rad/s, 0 or negative disables the computation. */
	void setOmegaMax(float omega_max_rad_s) { _omega_max_rad_s = omega_max_rad_s; }

	bool enabled() const { return _omega_max_rad_s > 0.f; }

	/** Time during which a bit-identical rpm with a varying command counts as frozen, at least kMinFrozenWindow_s. */
	void setFrozenWindow(float window_s)
	{
		_frozen_window_us = (uint64_t)((window_s > kMinFrozenWindow_s ? window_s : kMinFrozenWindow_s) * 1e6f);
	}

	/**
	 * Evaluate the latest ESC reports.
	 *
	 * With DShot, a report with a higher error count than the previous one is a failed telemetry frame: the ESC repeats its
	 * last good rpm with a new time, so the previous sample and its time are kept and a run of failed frames
	 * ages the sample out. If the esc_status counter advanced by more than the error count since the previous
	 * report, at least one frame in between was good and the report is taken. Other ESC types count their own
	 * errors, which say nothing about the report.
	 */
	Result update(const Input &input);

private:
	struct MotorState {
		uint64_t sample_time_us{0};     ///< time of the last sample that was not a failed frame
		uint64_t last_report_time_us{0};
		uint32_t error_count{0};
		uint16_t esc_counter{0};
		float u{0.f};
		float last_rpm{0.f};            ///< compared bit-identical
		bool has_sample{false};
		bool plausible{false};
		uint64_t window_start_us{0};    ///< rpm unchanged since
		float command_min{0.f};
		float command_max{0.f};
		bool command_in_window{false};
		bool frozen{false};             ///< until the rpm changes or the vehicle disarms
	};

	void ingest(MotorState &motor, const Input &input, int index) const;
	void restartWindow(MotorState &motor, uint64_t now_us) const;
	void evaluateWindow(MotorState &motor, uint64_t now_us) const;

	MotorState _motors[kNumMotors] {};
	uint64_t _frozen_window_us{500000};
	bool _armed{false};
	float _omega_max_rad_s{0.f};
};

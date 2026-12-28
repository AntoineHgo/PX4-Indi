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
 * @file IndiControlCycle.hpp
 *
 * Control chain of the INDI control mode between the sensors and the motor command: setpoint selection,
 * position loop, rate loop and allocator, with the entry from the measured state and the attitude reset.
 *
 * No uORB: the caller passes plain structs. The position loop runs on its own cadence (updatePosition), the
 * rate loop and the allocator on every gyro cycle (updateRate).
 */

#pragma once

#include <math.h>
#include <stdint.h>

#include <matrix/matrix/math.hpp>

#include "IndiAllocator.hpp"
#include "IndiPositionLoop.hpp"
#include "IndiRateLoop.hpp"
#include "SetpointHold.hpp"
#include "TouchdownState.hpp"

bool isValidPositionConfig(const IndiPositionLoop::Config &config);

/// Valid means finite, with loop gains above zero
bool isValidRateConfig(const IndiRateLoop::Config &config);

/// Largest tilt and body rate at which the mode is offered to the commander
static constexpr float kMaxEntryTilt_rad = 0.34906585f;     ///< 20 deg
static constexpr float kMaxEntryRate_rad_s = 1.f;

/// What the mode needs at the entry, with the time the estimates were published
struct EntryEstimates {
	uint64_t now_us{0};
	uint64_t acceleration_timestamp_us{0};
	matrix::Vector3f specific_force_body_m_s2;
	uint64_t attitude_timestamp_us{0};
	matrix::Quatf q;
	matrix::Vector3f omega_rad_s;
	bool rotor_valid{false};
	bool geometry_valid{false};
	bool xy_valid{false};
	bool z_valid{false};
	bool v_xy_valid{false};
	bool v_z_valid{false};
};

/**
 * Whether the mode can start from these inputs: recent and finite estimates, valid rotor speed and geometry.
 * Used both to offer the mode while it is not active and to enter it, so an offered mode always starts.
 */
bool entryEstimatesUsable(const EntryEstimates &estimates);

/**
 * Whether the vehicle is steady enough to be handed to the mode: within kMaxEntryTilt_rad and kMaxEntryRate_rad_s.
 * Always true when mode_active is set: that is how the bound is left out while the mode runs.
 */
bool entryAllowedAtAttitudeAndRate(bool mode_active, const matrix::Quatf &q, const matrix::Vector3f &omega_rad_s);

/**
 * Whether the cycle may be entered now: the vehicle is in the air, the estimates are usable and the attitude and rate
 * are within the entry bound. Applies to every entry, also the one after the actuators were killed.
 */
bool entryPermitted(const EntryEstimates &estimates, bool landed);

/// Time between consecutive samples of a sensor, limited to a range
class SamplePeriod
{
public:
	/// Call for every sample, also while nothing uses the period. The first sample gives max_s.
	float update(uint64_t sample_time_us, float min_s, float max_s)
	{
		const float period_s = (sample_time_us - _last_sample_time_us) * 1e-6f;
		_last_sample_time_us = sample_time_us;
		return math::constrain(period_s, min_s, max_s);
	}

private:
	uint64_t _last_sample_time_us{0};
};

/// First-order mean of a sample period, so that one late or early sample does not change a conversion made from it
class MeanPeriod
{
public:
	explicit MeanPeriod(float initial_s) : _mean_s(initial_s) {}

	void update(float period_s) { _mean_s += kGain * (period_s - _mean_s); }

	float value() const { return _mean_s; }

private:
	static constexpr float kGain = 0.05f;
	float _mean_s;
};

/// Samples that best match a delay at a sample period, limited to [0, max_samples]
inline int delaySamples(float delay_s, float period_s, int max_samples)
{
	if (!PX4_ISFINITE(delay_s) || !PX4_ISFINITE(period_s) || !(period_s > 0.f)) {
		return 0;
	}

	return (int)lroundf(math::constrain(delay_s / period_s, 0.f, (float)max_samples));
}

/// Largest angle between the thrust vector and up that the acceleration loop uses, from a limit in degrees
inline float tiltLimit(float tilt_max_deg)
{
	const float tilt_max_rad = math::radians(tilt_max_deg);
	return PX4_ISFINITE(tilt_max_rad) ? math::min(tilt_max_rad, IndiAccelControl::kMaxTiltLimit) : tilt_max_rad;
}

/**
 * Hover thrust of the position loop. latch() takes the estimate when it is valid and between the thrust limits,
 * otherwise the parameter, and the value stays the same until the next latch().
 */
class HoverThrustLatch
{
public:
	float latch(bool estimate_valid, float estimate, float parameter, float thrust_min, float thrust_max)
	{
		const bool estimate_usable = estimate_valid && PX4_ISFINITE(estimate) && (estimate > thrust_min)
					     && (estimate < thrust_max);
		_hover_thrust = estimate_usable ? estimate : parameter;
		return _hover_thrust;
	}

	float value() const { return _hover_thrust; }

private:
	float _hover_thrust{NAN};
};

/// Limits of the rate setpoint of the attitude loop in rad/s, from the roll, pitch and yaw rate limits in deg/s
inline matrix::Vector3f rateLimit(float roll_deg_s, float pitch_deg_s, float yaw_deg_s)
{
	return matrix::Vector3f(math::radians(roll_deg_s), math::radians(pitch_deg_s), math::radians(yaw_deg_s));
}

/// Tells when a wait has lasted longer than a window
class WaitTimeout
{
public:
	/// True once waiting has been true for more than window_us, without a break
	bool expired(bool waiting, uint64_t now_us, uint64_t window_us)
	{
		if (!waiting) {
			_waiting = false;
			return false;
		}

		if (!_waiting) {
			_waiting = true;
			_since_us = now_us;
		}

		return (now_us - _since_us) > window_us;
	}

private:
	bool _waiting{false};
	uint64_t _since_us{0};
};

class IndiControlCycle
{
public:
	static constexpr float kRecoveryHold_s = 0.05f;  ///< usable rpm is observed this long before it is blended in
	static constexpr float kRecoveryBlend_s = 0.1f;  ///< linear ramp from the modelled to the measured motor state
	/// a re-entry within this time of the exit keeps the motor gains
	static constexpr uint64_t kReentryKeepWindow_us = 10000000;
	/// longest time the last attitude setpoint is held without an accepted position cycle
	static constexpr uint64_t kPositionLossMax_us = 1000000;
	/// a position loop output older than a few position periods is stale
	static constexpr uint64_t kPositionStale_us = 50000;

	struct EntryState {
		uint64_t now_us{0};
		matrix::Quatf q;
		matrix::Vector3f omega_rad_s;
		matrix::Vector3f position_m;
		matrix::Vector3f specific_force_body_m_s2;
		IndiAllocator::Vector4f u_meas;         ///< measured motor state, normalised thrust
		float dt_s{0.002f};
	};

	struct RateInput {
		matrix::Quatf q;
		matrix::Vector3f omega_rad_s;
		matrix::Vector3f omega_dot_rad_s2;
		IndiAllocator::Vector4f u_meas;         ///< measured motor state, normalised thrust, read where rpm_usable
		/// measured state of the motor is fresh, plausible and not frozen
		bool rpm_usable[IndiAllocator::kNumMotors] {};
		float dt_s{0.002f};
		bool landed{false};                     ///< land detector flag, a touchdown of the mode is added by updateRate()
		bool maybe_landed{false};
		bool ground_contact{false};
		uint64_t now_us{0};                     ///< time of the cycle, for the bound on a lost position estimate
	};

	struct RateOutput {
		IndiAllocator::Output allocation;
		IndiRateLoop::Output rate;
		float thrust_z_increment{0.f};
		matrix::Vector3f thrust_setpoint;          ///< allocated thrust, body frame, stock convention (z negative up)
	};

	struct PositionInput {
		uint64_t now_us{0};
		matrix::Vector3f position_m{NAN, NAN, NAN};
		matrix::Vector3f velocity_m_s{NAN, NAN, NAN};
		matrix::Quatf q;
		matrix::Vector3f specific_force_body_m_s2;
		bool specific_force_valid{true};
		/// flags of the land detector
		bool landed{false};
		bool maybe_landed{false};
		bool ground_contact{false};
		/// a vertical velocity setpoint at or above this speed is a commanded descent, see TouchdownState
		float landing_descent_speed_m_s{TouchdownState::Input().descent_speed_m_s};
		float landing_contact_thrust{0.08f};    ///< motor command collective on ground contact, at most the maybe_landed limit of the land detector
		float dt_s{0.01f};
		SetpointHold::Trajectory trajectory;
	};

	IndiAllocator &allocator() { return _allocator; }
	const IndiAllocator &allocator() const { return _allocator; }

	/** @return false if the configuration is not usable, the previous one is kept */
	bool setRateConfig(const IndiRateLoop::Config &config);

	/** @return false if the configuration is not usable, the previous one is kept */
	bool setPositionConfig(const IndiPositionLoop::Config &config);

	/** Re-design the position loop filters for another position rate, see IndiPositionLoop::setSampleRate(). */
	bool setPositionSampleRate(float sample_rate_hz) { return _position_loop.setSampleRate(sample_rate_hz); }

	/**
	 * Start every state from the measured state, so that the first command equals the measured motor state.
	 * If retainLearned() was called less than kReentryKeepWindow_us before state.now_us, the motor gains and
	 * the rate loop offset and the horizontal velocity error integral start from the retained values instead of
	 * unit gains and zero.
	 */
	void enter(const EntryState &state);

	/** Feed every accelerometer sample, also before enter(): the entry starts from their average. */
	void sampleSpecificForce(const matrix::Vector3f &specific_force_body_m_s2, float dt_s)
	{
		_position_loop.sampleSpecificForce(specific_force_body_m_s2, dt_s);
	}

	/** The mode was left in flight: remember the motor gains, the rate loop offset and the horizontal velocity error
	 * integral for a re-entry. */
	void retainLearned(uint64_t now_us);

	/** Forget what retainLearned() stored, the next enter() starts from unit gains. */
	void discardLearned() { _retained_valid = false; }

	/** Restart as enter() without a measurement: zero motor state and identity attitude; the acceleration demand
	 * still starts from the stored specific-force average once it is valid. */
	void reset() { enter(EntryState()); }

	/** Position loop cycle: selects the setpoint (fresh trajectory or hold) and updates attitude setpoint and thrust. */
	IndiPositionLoop::Output updatePosition(const PositionInput &input);

	/**
	 * The position loop has not accepted its inputs for kPositionLossMax_us, since entry or the last accepted cycle.
	 * From then on updateRate() commands the level attitude at the hover thrust instead of holding the last setpoint.
	 */
	bool positionLost(uint64_t now_us) const;

	/**
	 * Rate loop and allocation cycle, returns the motor command.
	 *
	 * An allocation that cannot be used (geometry not valid, a non finite input) is not returned: the command and
	 * motor state sent last cycle are returned instead, with allocation.command_usable false.
	 *
	 * A motor takes its state from the measurement only while its rpm is usable. Without usable rpm it takes the
	 * state of the allocator's actuator model (lagged, delayed sent command) and the other motors stay measured.
	 * When the rpm is usable again it is observed for kRecoveryHold_s, then blended in over kRecoveryBlend_s, and
	 * the gain estimate of the motor resumes once the blend is complete. Without any usable rpm all motors are
	 * modelled and the measurement is flagged invalid.
	 */
	RateOutput updateRate(const RateInput &input);

	/**
	 * The attitude estimate was reset by delta_q (world frame). The held attitude setpoint follows it unless it was
	 * generated after the estimate, as the stock attitude controller does. A heading reset also needs
	 * onLocalPositionReset, otherwise the next position cycle rebuilds the setpoint from the old yaw.
	 */
	void onAttitudeReset(const matrix::Quatf &delta_q, uint64_t attitude_timestamp_us);

	/** The position estimate was reset: the held position and yaw move with it, so the hold stays at the same place. */
	void onLocalPositionReset(const SetpointHold::Reset &reset) { _setpoint_hold.rebase(reset); }

	const IndiAllocator::Vector4f &gain() const { return _allocator.gain(); }
	const matrix::Vector3f &actuatorBlend() const { return _rate_loop.actuatorBlend(); }
	matrix::Vector2f velocityIntegral() const { return _position_loop.velocityIntegral(); }
	bool holdingSetpoint() const { return _setpoint_hold.holding(); }

	/** The ground was reached while descending: the collective goes to zero and the rate loop treats the vehicle as landed. */
	bool touchdown() const { return _touchdown.active(); }

	/** Commanded acceleration of the last accepted position cycle, NED frame, NaN until there was one since enter(). */
	matrix::Vector3f accelerationSetpoint() const;

private:
	matrix::Vector3f torqueOf(const IndiAllocator::Vector4f &u) const;
	float meanGain() const;

	IndiAllocator _allocator;
	IndiRateLoop _rate_loop;
	IndiPositionLoop _position_loop;
	SetpointHold _setpoint_hold;
	TouchdownState _touchdown;
	float _contact_thrust{0.f};

	IndiAllocator::Vector4f _u_prev;        ///< command sent in the previous cycle
	IndiAllocator::Vector4f _u_state_prev;  ///< motor state that command is expected to deliver
	/// time the rpm of the motor has been usable without a break
	float _usable_time_s[IndiAllocator::kNumMotors] {};
	float _measured_weight[IndiAllocator::kNumMotors] {};   ///< share of the measured state in the motor state, [0, 1]
	IndiAllocator::Vector4f _retained_gain;
	matrix::Vector3f _retained_actuator_blend;
	matrix::Vector2f _retained_velocity_integral_m_s2;
	uint64_t _retained_time_us{0};
	bool _retained_valid{false};
	IndiPositionLoop::Output _position_output;
	uint64_t _position_output_time_us{0};
	bool _position_accepted{false};
	uint64_t _position_accepted_us{0};      ///< entry or the last position cycle that was not held
	float _hover_thrust{IndiPositionLoop::Config().hover_thrust};
	float _mean_u{NAN};
	bool _mean_u_valid{false};
	bool _allocator_saturated{false};
};

/**
 * Whether the mode can fly on the measured rotor speed. updateRate() takes a motor from its measurement only after
 * kRecoveryHold_s of usable samples without a break, so fresh samples alone do not make a motor measured.
 */
class RotorSpeedReadiness
{
public:
	/** Rotor speed usability of one run of the module. */
	void update(uint64_t now_us, const bool usable[IndiAllocator::kNumMotors])
	{
		bool all_usable = true;
		_all_measured = true;

		for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
			if (!usable[i]) {
				_usable_since_us[i] = 0;
				all_usable = false;

			} else if (_usable_since_us[i] == 0) {
				_usable_since_us[i] = now_us;
			}

			if (usable[i] && (now_us - _usable_since_us[i] >= kHold_us)) {
				_measured_us[i] = now_us;

			} else {
				_all_measured = false;
			}
		}

		if (all_usable) {
			_all_usable_us = now_us;
		}
	}

	/**
	 * Before the mode is active every motor has to be measured now. The active mode bridges a loss of up to
	 * loss_max_us, after which a motor needs the hold time again until it is measured.
	 */
	bool ready(uint64_t now_us, bool mode_active, uint64_t loss_max_us) const
	{
		if (!mode_active) {
			return _all_measured;
		}

		bool ready = (_all_usable_us != 0) && (now_us - _all_usable_us < loss_max_us);

		for (int i = 0; i < IndiAllocator::kNumMotors; i++) {
			// the hold comes on top of the bridged loss
			ready = ready && (_measured_us[i] != 0) && (now_us - _measured_us[i] < loss_max_us + kHold_us);
		}

		return ready;
	}

private:
	static constexpr uint64_t kHold_us = static_cast<uint64_t>(IndiControlCycle::kRecoveryHold_s * 1e6f);

	uint64_t _usable_since_us[IndiAllocator::kNumMotors] {};   ///< 0 while the motor is not usable
	uint64_t _measured_us[IndiAllocator::kNumMotors] {};       ///< last time the motor was measured
	uint64_t _all_usable_us{0};
	bool _all_measured{false};
};

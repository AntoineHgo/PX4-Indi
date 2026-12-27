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
 * @file TouchdownState.hpp
 *
 * Touchdown of the INDI control mode, in two stages. On ground contact while the position loop commands a descent, the
 * mode lowers the collective to a minimum and holds the horizontal velocity error integral, the rate loop stays closed.
 * Once the land detector also reports maybe_landed, the collective goes to zero and the vehicle counts as landed in the
 * rate loop, so that the land detector can reach landed and the vehicle can be disarmed.
 *
 * No uORB: the caller passes plain values.
 */

#pragma once

#include <math.h>

#include <mathlib/mathlib.h>

class TouchdownState
{
public:
	/// A commanded descent must last this long before the ground contact flag counts as a touchdown
	static constexpr float kDescentEvidence_s = 0.5f;
	/// Time the collective takes to go from the position loop thrust to zero, lowering to a minimum is at the same rate
	static constexpr float kCollectiveRamp_s = 0.5f;
	/// A climb faster than this ends the touchdown
	static constexpr float kClimbExit_m_s = 0.1f;

	struct Input {
		bool ground_contact{false};
		bool maybe_landed{false};
		bool landed{false};
		/// vertical velocity setpoint of the position loop, NED (positive is down), NaN if not set
		float velocity_setpoint_down_m_s{NAN};
		/// a velocity setpoint at or above this speed is a commanded descent
		float descent_speed_m_s{0.275f};
		/// the position loop repeated its previous output
		bool output_held{false};
		float dt_s{0.f};
	};

	/**
	 * A touchdown starts when the ground contact flag is set after kDescentEvidence_s of commanded descent. It ends
	 * as soon as no land detector flag is set or the vertical velocity setpoint is a climb, and stays while the
	 * setpoint stops descending. A setpoint that only has an acceleration is not a commanded descent.
	 */
	void update(const Input &input)
	{
		const bool setpoint_usable = !input.output_held && PX4_ISFINITE(input.velocity_setpoint_down_m_s);
		const bool descending = setpoint_usable && (input.velocity_setpoint_down_m_s >= input.descent_speed_m_s);

		_descent_time_s = descending ? (_descent_time_s + input.dt_s) : 0.f;

		const bool climbing = setpoint_usable && (input.velocity_setpoint_down_m_s < -kClimbExit_m_s);

		if (climbing) {
			_active = false;

		} else if (input.ground_contact && (_descent_time_s >= kDescentEvidence_s)) {
			_active = true;
		}

		updateLandDetector(input.ground_contact, input.maybe_landed, input.landed);
	}

	/** Ends the touchdown once the contact is lost, and enters or leaves its landed stage. Does not start one. */
	void updateLandDetector(bool ground_contact, bool maybe_landed, bool landed)
	{
		_active = _active && (ground_contact || maybe_landed || landed);
		_landed = _active && (maybe_landed || landed);
	}

	/** Collective thrust of the position loop, lowered to contact_thrust during a touchdown and to zero once landed. */
	float collective(float thrust, float contact_thrust, float dt_s)
	{
		const float contact_factor = (thrust > contact_thrust) ? (contact_thrust / thrust) : 1.f;
		const float target = _landed ? 0.f : contact_factor;
		_collective_factor = _active ? math::max(_collective_factor - dt_s / kCollectiveRamp_s, target) : 1.f;
		return thrust * _collective_factor;
	}

	bool active() const { return _active; }
	bool landed() const { return _landed; }

	void reset()
	{
		_active = false;
		_landed = false;
		_descent_time_s = 0.f;
		_collective_factor = 1.f;
	}

private:
	bool _active{false};
	bool _landed{false};
	float _descent_time_s{0.f};
	float _collective_factor{1.f};
};

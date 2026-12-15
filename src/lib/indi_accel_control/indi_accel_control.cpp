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
 * @file indi_accel_control.cpp
 */

#include "indi_accel_control.hpp"

#include <float.h>
#include <px4_platform_common/defines.h>

using namespace matrix;

void IndiAccelControl::setGains(const Vector3f &k_pos, const Vector3f &k_vel)
{
	for (int i = 0; i < 3; i++) {
		if (PX4_ISFINITE(k_pos(i)) && (k_pos(i) >= 0.f)) {
			_k_pos(i) = k_pos(i);
		}

		if (PX4_ISFINITE(k_vel(i)) && (k_vel(i) >= 0.f)) {
			_k_vel(i) = k_vel(i);
		}
	}
}

void IndiAccelControl::setLimits(float vel_xy_max, float vel_z_up_max, float vel_z_down_max, float tilt_max_rad,
				 float thr_min, float thr_max, float thr_xy_margin)
{
	if (!PX4_ISFINITE(vel_xy_max) || !PX4_ISFINITE(vel_z_up_max) || !PX4_ISFINITE(vel_z_down_max)
	    || !PX4_ISFINITE(tilt_max_rad) || !PX4_ISFINITE(thr_min) || !PX4_ISFINITE(thr_max)
	    || (vel_xy_max <= 0.f) || (vel_z_up_max <= 0.f) || (vel_z_down_max <= 0.f)
	    || !PX4_ISFINITE(thr_xy_margin) || (thr_xy_margin < 0.f)
	    || (thr_min < 0.f) || (thr_max > 1.f) || (thr_min > thr_max)) {
		return;
	}

	_vel_xy_max = vel_xy_max;
	_vel_z_up_max = vel_z_up_max;
	_vel_z_down_max = vel_z_down_max;
	_tilt_max = math::constrain(tilt_max_rad, 0.f, kMaxTiltLimit);
	_thr_min = thr_min;
	_thr_max = thr_max;
	_thr_xy_margin = thr_xy_margin;
}

void IndiAccelControl::setFilter(float sample_freq_hz, float cutoff_hz)
{
	_force_lowpass.set_cutoff_frequency(sample_freq_hz, cutoff_hz);
	_lpf_u.set_cutoff_frequency(sample_freq_hz, cutoff_hz);
	_lpf_model_u.set_cutoff_frequency(sample_freq_hz, cutoff_hz);
	_lpf_j.set_cutoff_frequency(sample_freq_hz, cutoff_hz);

	// set_cutoff_frequency() zeroes the delay elements (output would fall to 0 and take the filter time to
	// come back): re-seed every filter from its last output instead
	_force_lowpass.reset(_last_f_b);

	// native-rate force filter: new cut-off, keeps its own sample rate (configured on the first sample)
	_force_native_cutoff_hz = cutoff_hz;

	if (_force_native_rate_hz > 0.f) {
		_force_lowpass_native.set_cutoff_frequency(_force_native_rate_hz, _force_native_cutoff_hz);
		_force_lowpass_native.reset(_force_native_last);
	}

	_lpf_u.reset(_last_u);
	_lpf_model_u.reset(_last_um);
	_lpf_j.reset(_jerk_difference_filtered);
}

void IndiAccelControl::sampleSpecificForce(const Vector3f &f_b, float dt_s)
{
	// a_f is built from _force_native_last only: reject anything that would poison the filter state
	if (!allFinite(f_b) || !PX4_ISFINITE(dt_s) || dt_s <= 0.f) {
		return;
	}

	// same hysteresis as the control-rate check: a rate deviation of more than 20 % must persist for kNativeRateDevSamples samples
	constexpr int kNativeRateDevSamples = 16;
	const float rate = roundf(1.f / dt_s);
	const bool rate_dev = (_force_native_rate_hz > 0.f) && (fabsf(rate - _force_native_rate_hz) > 0.2f * _force_native_rate_hz);
	_force_native_rate_dev_count = rate_dev ? math::min(_force_native_rate_dev_count + 1, kNativeRateDevSamples) : 0;

	if (rate >= 5.f && (_force_native_rate_hz <= 0.f || _force_native_rate_dev_count >= kNativeRateDevSamples)) {
		const bool first = !_native_fed;
		_force_native_rate_hz = rate;
		_force_native_rate_dev_count = 0;
		// zeroes the delay elements: re-seed, never from zero
		_force_lowpass_native.set_cutoff_frequency(_force_native_rate_hz, _force_native_cutoff_hz);
		_force_lowpass_native.reset(first ? f_b : _force_native_last);
	}

	if (!_native_fed) {
		_force_lowpass_native.reset(f_b); // start without a step
	}

	_force_native_last = _force_lowpass_native.apply(f_b);
	_native_fed = true;
}

void IndiAccelControl::setThrustModel(float g_t, float k_cmd)
{
	if (PX4_ISFINITE(g_t) && (g_t > FLT_EPSILON)) {
		_thrust_gain_mps2 = g_t;
	}

	if (PX4_ISFINITE(k_cmd) && (k_cmd > FLT_EPSILON)) {
		_mean_thrust_per_command = k_cmd;
	}
}

void IndiAccelControl::setBlendTimeConstant(float blend_tc_s)
{
	if (PX4_ISFINITE(blend_tc_s) && (blend_tc_s > FLT_EPSILON)) {
		_blend_time_constant_s = blend_tc_s;

	} else {
		_blend_time_constant_s = 0.f;
		_blend_offset = 0.f;
	}
}

void IndiAccelControl::reset(const Vector3f &f_b, float coll_cmd, float mean_u)
{
	const Vector3f f = allFinite(f_b) ? f_b : Vector3f(0.f, 0.f, -kGravity);
	const float c = PX4_ISFINITE(coll_cmd) ? math::max(coll_cmd, 0.f) : kGravity / (_thrust_gain_mps2 * _mean_thrust_per_command);

	// Model path = commanded collective (u_model = c * k_cmd). Measured path = the measured mean u when it is
	// given, else its steady relation to the model path, u_model - b. Only the second case gives u_meas + b = u_model
	// (no collective step); with mean_u passed there is a step equal to the gap mean_u + b - u_model.
	// b is held, never reset.
	const float u_model = c * _mean_thrust_per_command;
	const float u = PX4_ISFINITE(mean_u) ? mean_u : (u_model - _blend_offset);

	_force_lowpass.reset(f);
	_force_lowpass_native.reset(f);
	_force_native_last = f;
	_prev_f_b_valid = true;
	_lpf_u.reset(u);
	_lpf_model_u.reset(u_model);
	_last_f_b = f;
	_last_u = u;
	_last_um = u_model;

	for (int i = 0; i <= kMaxDelaySamples; i++) {
		_mean_u_delay_buf[i] = u;
		_model_u_delay_buf[i] = u_model;
	}

	_delay_buffer_index = 0;
	_thrust_prev = c;

	resetJerkHistory();
}

void IndiAccelControl::resetJerkHistory()
{
	_time = 0.f;
	_a_ff_prev.zero();
	_jerk_difference.zero();
	_lpf_j.reset(_jerk_difference);

	for (int i = 0; i < 3; i++) {
		_a_ff_prev_time[i] = 0.f;
		_a_ff_prev_valid[i] = false;
	}
}

void IndiAccelControl::updateJerkDifference(const Vector3f &a_ff, const bool a_valid[3], float dt)
{
	_time += dt;

	for (int i = 0; i < 3; i++) {
		if (!a_valid[i]) {
			// no reference: no jerk, forget the history so that the return does not create a spike
			_a_ff_prev_valid[i] = false;
			_jerk_difference(i) = 0.f;
			continue;
		}

		if (!_a_ff_prev_valid[i]) {
			_a_ff_prev(i) = a_ff(i);
			_a_ff_prev_time[i] = _time;
			_a_ff_prev_valid[i] = true;
			_jerk_difference(i) = 0.f;
			continue;
		}

		if (fabsf(a_ff(i) - _a_ff_prev(i)) > 0.f) {
			const float dt_change = math::max(_time - _a_ff_prev_time[i], kMinDt);
			_jerk_difference(i) = math::constrain((a_ff(i) - _a_ff_prev(i)) / dt_change, -kMaxJerk, kMaxJerk);
			_a_ff_prev(i) = a_ff(i);
			_a_ff_prev_time[i] = _time;

		} else if ((_time - _a_ff_prev_time[i]) > kJerkHold) {
			// unchanged for longer than the hold: the stream is constant (or has no jerk), not a step in progress
			_jerk_difference(i) = 0.f;
		}

		// else: a_ff unchanged for less than the hold, hold the last difference
	}

	// A setpoint stream slower than the loop makes the held difference a staircase: smooth it with the
	// measurement filter cut-off so that its steps do not reach the rate setpoint.
	_jerk_difference_filtered = _lpf_j.apply(_jerk_difference);
}

Quatf IndiAccelControl::bodyzToAttitude(Vector3f body_z, const float yaw_sp)
{
	// zero vector, no direction, set safe level value
	if (body_z.norm_squared() < FLT_EPSILON) {
		body_z(2) = 1.f;
	}

	body_z.normalize();

	// vector of desired yaw direction in XY plane, rotated by PI/2
	const Vector3f y_C{-sinf(yaw_sp), cosf(yaw_sp), 0.f};

	// desired body_x axis, orthogonal to body_z
	Vector3f body_x = y_C % body_z;

	// keep nose to front while inverted upside down
	if (body_z(2) < 0.f) {
		body_x = -body_x;
	}

	if (fabsf(body_z(2)) < 0.000001f) {
		// desired thrust is in XY plane, set X downside to construct correct matrix
		body_x.zero();
		body_x(2) = 1.f;
	}

	body_x.normalize();

	// desired body_y axis
	const Vector3f body_y = body_z % body_x;

	Dcmf R_sp;

	for (int i = 0; i < 3; i++) {
		R_sp(i, 0) = body_x(i);
		R_sp(i, 1) = body_y(i);
		R_sp(i, 2) = body_z(i);
	}

	return Quatf(R_sp);
}

void IndiAccelControl::setAppliedThrust(float c_applied)
{
	if (PX4_ISFINITE(c_applied)) {
		_thrust_prev = math::constrain(c_applied / (_thrust_gain_mps2 * _mean_thrust_per_command), _thr_min, _thr_max);
	}
}

bool IndiAccelControl::update(const Input &in, Output &out)
{
	// Required inputs: this early check rejects before any state is touched; the late finiteness checks (jerk
	// history, delay buffer, filters and blend are already advanced then) do not
	if ((!in.accel_only && (!allFinite(in.p) || !allFinite(in.v))) || (in.f_b_valid && !allFinite(in.f_b)) || !PX4_ISFINITE(in.q(0))
	    || !PX4_ISFINITE(in.q(1))
	    || !PX4_ISFINITE(in.q(2)) || !PX4_ISFINITE(in.q(3)) || !PX4_ISFINITE(in.dt)
	    || (in.mean_u_valid && !PX4_ISFINITE(in.mean_u))) {
		return false;
	}

	// z_only: the given thrust direction must be finite and clearly upward
	Vector3f n_dir{};

	if (in.z_only) {
		const float n_norm = allFinite(in.thrust_dir) ? in.thrust_dir.norm() : NAN;

		if (!PX4_ISFINITE(n_norm) || (n_norm < FLT_EPSILON) || (in.thrust_dir(2) >= -0.1f * n_norm)) {
			return false;
		}

		n_dir = in.thrust_dir / n_norm;
	}

	if ((in.dt < kMinDt) || (in.dt > kMaxDt) || (in.q.norm() < 0.5f)) {
		return false;
	}

	const Quatf q = in.q.normalized();
	const Dcmf R(q);
	const Vector3f z_b = R.col(2);

	// Reference handling
	Vector3f p_term{};
	Vector3f v_ff{};
	Vector3f a_ref{};
	Vector3f a_ff{};
	bool a_valid[3] {};

	for (int i = 0; i < 3; i++) {
		p_term(i) = (!in.accel_only && PX4_ISFINITE(in.p_ref(i))) ? _k_pos(i) * (in.p_ref(i) - in.p(i)) : 0.f;
		v_ff(i) = (!in.accel_only && PX4_ISFINITE(in.v_ref(i))) ? in.v_ref(i) : 0.f;
		a_ref(i) = PX4_ISFINITE(in.a_ref(i)) ? in.a_ref(i) : 0.f;
		a_valid[i] = PX4_ISFINITE(in.a_ff(i));
		a_ff(i) = a_valid[i] ? in.a_ff(i) : 0.f;
	}

	updateJerkDifference(a_ff, a_valid, in.dt);

	Vector3f j_used{};
	bool from_diff = false;

	for (int i = 0; i < 3; i++) {
		if (PX4_ISFINITE(in.j_ref(i))) {
			j_used(i) = math::constrain(in.j_ref(i), -kMaxJerk, kMaxJerk);

		} else {
			j_used(i) = _jerk_difference_filtered(i);
			from_diff = true;
		}
	}

	// Commanded acceleration
	Vector3f v_sp = p_term + v_ff;
	const float vxy = Vector2f(v_sp(0), v_sp(1)).norm();

	if (vxy > _vel_xy_max) {
		const float s = _vel_xy_max / vxy;
		v_sp(0) *= s;
		v_sp(1) *= s;
	}

	v_sp(2) = math::constrain(v_sp(2), -_vel_z_up_max, _vel_z_down_max);

	Vector3f a_c{};

	for (int i = 0; i < 3; i++) {
		a_c(i) = in.accel_only ? a_ref(i) : (_k_vel(i) * (v_sp(i) - in.v(i)) + a_ref(i));
	}

	// Measured thrust (the delay line runs first: a substituted f_b needs the delayed signal)
	// f_b_valid == false also makes mean_u unusable: the loop runs on the model alone
	const bool u_valid = in.mean_u_valid && in.f_b_valid;
	const float u_model = _thrust_prev * _mean_thrust_per_command;
	// invalid telemetry: feed u_model - b so that u_meas_f + b stays continuous (no step at loss or recovery)
	const float u_in = u_valid ? in.mean_u : (u_model - _blend_offset);
	_delay_buffer_index = (_delay_buffer_index + 1) % (kMaxDelaySamples + 1);
	_mean_u_delay_buf[_delay_buffer_index] = u_in;
	_model_u_delay_buf[_delay_buffer_index] = u_model;
	const int i_d = (_delay_buffer_index + kMaxDelaySamples + 1 - _delay_samples) % (kMaxDelaySamples + 1);
	const float u_meas_f = _lpf_u.apply(_mean_u_delay_buf[i_d]);
	const float u_model_f = _lpf_model_u.apply(_model_u_delay_buf[i_d]);
	_last_u = u_meas_f;
	_last_um = u_model_f;

	// Measured acceleration. Invalid f_b: the body specific force of the same delayed actuator signal that
	// feeds t_f below (_mean_u_delay_buf[i_d] plus the held blend, scale _thrust_gain_mps2,
	// body (0,0,-_thrust_gain_mps2*u)), through the same f_b filter.
	// Measured and modelled paths are then identical signals through identical filters and cancel: t_c = a_c - g.
	const float u_sub = _mean_u_delay_buf[i_d] + ((_blend_time_constant_s > 0.f) ? _blend_offset : 0.f);
	const Vector3f f_in = in.f_b_valid ? in.f_b : Vector3f(0.f, 0.f, -_thrust_gain_mps2 * u_sub);
	Vector3f f_bf;

	// invalid -> valid edge: the native filter held (or was not fed during) the gap while the law ran on the modelled path;
	// continue from the force used last cycle, then converge to the measured value at the filter bandwidth
	if (in.f_b_valid && !_prev_f_b_valid && _native_fed) {
		_force_lowpass_native.reset(_last_f_b);
		_force_native_last = _last_f_b;
	}

	_prev_f_b_valid = in.f_b_valid;

	if (in.f_b_valid && _native_fed) {
		// filtered at the force sample rate by sampleSpecificForce(); keep the control-rate filter on the same
		// value so a switch to the modelled path (invalid f_b) starts without a step
		f_bf = _force_native_last;
		_force_lowpass.reset(f_bf);

	} else {
		f_bf = _force_lowpass.apply(f_in);
	}

	_last_f_b = f_bf;
	const Vector3f a_f = R * f_bf + Vector3f(0.f, 0.f, kGravity);

	// Blend: b = LP_tb(u_model - u_meas), held (never reset) on the ground, at bypass edges (hold flag),
	// while the telemetry is invalid and while the collective is clamped (anti-windup)
	// anti-windup also on the measured mean_u at its physical limit and on the allocator saturation report
	const bool u_at_limit = u_valid && (in.mean_u >= kMeanUSatLimit);
	const bool blend_frozen = _blend_hold || !u_valid || _coll_clamped || u_at_limit || in.alloc_saturated;

	if ((_blend_time_constant_s > 0.f) && !blend_frozen) {
		_blend_offset += (in.dt / (_blend_time_constant_s + in.dt)) * ((u_model_f - u_meas_f) - _blend_offset);
		_blend_offset = math::constrain(_blend_offset, -kMaxBlend, kMaxBlend);
	}

	// u_f = u_meas_f + b also with invalid telemetry (the measured path was fed u_model - b)
	const float u_f = (_blend_time_constant_s > 0.f) ? (u_meas_f + _blend_offset) : u_meas_f;
	const Vector3f t_f = z_b * (-_thrust_gain_mps2 * u_f);

	// INDI increment
	Vector3f t_c = t_f + (a_c - a_f);

	// Saturation, vertical priority
	const float c_min = _thrust_gain_mps2 * _mean_thrust_per_command * _thr_min;
	const float c_max = _thrust_gain_mps2 * _mean_thrust_per_command * _thr_max;

	if (!PX4_ISFINITE(t_c(0)) || !PX4_ISFINITE(t_c(1)) || !PX4_ISFINITE(t_c(2))) {
		return false;
	}

	if (t_c(2) > -kMinUpThrust) {
		t_c(2) = -math::max(c_min, kMinUpThrust);
	}

	if (in.z_only) {
		// keep the INDI vertical command, replace the direction by the given one (already tilt limited)
		t_c = n_dir * (t_c(2) / n_dir(2));

	} else {
		// tilt: angle between t_c and -e3 (up in NED), scale the horizontal part keeping t_c,z
		const float h_max = -t_c(2) * tanf(_tilt_max);
		const float h = Vector2f(t_c(0), t_c(1)).norm();

		if (h > h_max) {
			const float s = (h > FLT_EPSILON) ? h_max / h : 0.f;
			t_c(0) *= s;
			t_c(1) *= s;
		}
	}

	float c = t_c.norm();

	bool clamped = false;

	if (c > c_max && in.z_only) {
		// direction is fixed: scale the whole vector
		clamped = true;
		t_c *= c_max / c;
		c = t_c.norm();

	} else if (c > c_max) {
		clamped = true;
		// the vertical component has priority but leaves the horizontal margin, as in the stock position control
		const float h_now = Vector2f(t_c(0), t_c(1)).norm();
		const float c_margin = _thrust_gain_mps2 * _mean_thrust_per_command * _thr_xy_margin;
		const float h_reserved = math::min(h_now, math::min(c_margin, c_max));
		const float z_max = sqrtf(math::max(c_max * c_max - h_reserved * h_reserved, 0.f));
		t_c(2) = -math::min(-t_c(2), z_max);

		// what is left of the thrust, within the tilt limit that the vertical part may have lowered
		const float z_abs = -t_c(2);
		const float h_allowed = math::min(sqrtf(math::max(c_max * c_max - z_abs * z_abs, 0.f)), z_abs * tanf(_tilt_max));

		if (h_now > h_allowed) {
			const float s = (h_now > FLT_EPSILON) ? h_allowed / h_now : 0.f;
			t_c(0) *= s;
			t_c(1) *= s;
		}

		c = t_c.norm();

	} else if (c < c_min) {
		clamped = true;
		// below the minimum thrust: scale the whole vector, direction (tilt) unchanged
		t_c *= c_min / c;
		c = t_c.norm();
	}

	// The thrust acts along the measured body z axis: size it from the desired force projected there. While the
	// attitude lags a tilt step the vertical component then stays balanced instead of jumping to g / cos(tilt).
	// A projection at or below zero is limited by _thr_min, like any other low thrust.
	const float thrust_along_z_b = -t_c.dot(z_b);
	const float thrust = math::constrain(thrust_along_z_b / (_thrust_gain_mps2 * _mean_thrust_per_command), _thr_min,
					     _thr_max);
	const bool coll_clamped = clamped || (thrust <= _thr_min) || (thrust >= _thr_max);

	// Attitude
	const float yaw = PX4_ISFINITE(in.yaw_ref) ? in.yaw_ref : Eulerf(q).psi();
	const Vector3f body_z_d = -t_c / c;
	const Quatf q_d = bodyzToAttitude(body_z_d, yaw);

	// Rate feedforward
	Vector3f omega_ff{};

	if (_jerk_ff && !in.z_only && (c >= kMinThrustForFf)) {
		const Dcmf R_d(q_d);
		const Vector3f x_b = R_d.col(0);
		const Vector3f y_b = R_d.col(1);
		omega_ff(0) = math::constrain(j_used.dot(y_b) / c, -kMaxOmegaFf, kMaxOmegaFf);
		omega_ff(1) = math::constrain(-j_used.dot(x_b) / c, -kMaxOmegaFf, kMaxOmegaFf);
	}

	if (!PX4_ISFINITE(thrust) || !allFinite(omega_ff) || !PX4_ISFINITE(q_d(0)) || !PX4_ISFINITE(q_d(1))
	    || !PX4_ISFINITE(q_d(2)) || !PX4_ISFINITE(q_d(3))) {
		return false;
	}

	_thrust_prev = thrust;
	_coll_clamped = coll_clamped;

	out.q_d = q_d;
	out.yawspeed_ff = PX4_ISFINITE(in.yawspeed_ref) ? in.yawspeed_ref : 0.f;
	out.thrust = thrust;
	out.omega_ff = omega_ff;
	out.a_c = a_c;
	out.a_f = a_f;
	out.t_f = t_f;
	out.t_c = t_c;
	out.j_used = j_used;
	out.jerk_from_difference = from_diff;
	out.blend = _blend_offset;
	out.blend_frozen = blend_frozen;
	out.thrust_limited = coll_clamped;
	return true;
}

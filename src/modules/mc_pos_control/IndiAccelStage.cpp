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
 * @file IndiAccelStage.cpp
 */

#include "IndiAccelStage.hpp"

#include <lib/mathlib/mathlib.h>
#include <px4_platform_common/events.h>
#include <string.h>

#include "PositionControl/ControlMath.hpp"

using namespace matrix;
using namespace time_literals;

IndiAccelStage::IndiAccelStage(ModuleParams *parent, px4::WorkItem *work_item) :
	ModuleParams(parent),
	_acceleration_sub(work_item, ORB_ID(vehicle_acceleration))
{
	_accel_control.setFeedforward(true);
	updateParams();
}

void IndiAccelStage::updateParams()
{
	ModuleParams::updateParams();
	_accel_control.setMeasurementDelay(_param_mc_indi_pos_dly.get());
	_accel_control.setBlendTimeConstant(_param_mc_indi_pos_tb.get());
}

void IndiAccelStage::pollAcceleration()
{
	vehicle_acceleration_s acceleration;

	if (!_acceleration_sub.update(&acceleration)) {
		return;
	}

	const Vector3f specific_force(acceleration.xyz);
	const hrt_abstime sample_time = (acceleration.timestamp_sample != 0) ? acceleration.timestamp_sample :
					acceleration.timestamp;

	if (_acceleration_sample_time != 0 && sample_time > _acceleration_sample_time) {
		const float dt = math::constrain((sample_time - _acceleration_sample_time) * 1e-6f, 1e-3f, 0.05f);
		_accel_control.sampleSpecificForce(specific_force, dt);
	}

	_acceleration_sample_time = sample_time;
	_specific_force_body_mps2 = specific_force;
	_acceleration_time = acceleration.timestamp;
}

void IndiAccelStage::pollInputs(hrt_abstime now)
{
	vehicle_attitude_s attitude;

	if (_attitude_sub.update(&attitude)) {
		_q = Quatf(attitude.q);
		_attitude_time = attitude.timestamp;
	}

	vehicle_thrust_setpoint_s thrust_setpoint;

	if (_thrust_setpoint_sub.update(&thrust_setpoint)) {
		_collective_command = -thrust_setpoint.xyz[2];
		_thrust_setpoint_time = thrust_setpoint.timestamp;
	}

	actuator_torque_measured_s measured;

	if (_measured_torque_sub.update(&measured)) {
		// the allocator reports the thrust in the frame of vehicle_thrust_setpoint: negative z is up
		_measured_thrust_valid = measured.valid && PX4_ISFINITE(measured.thrust_body[2]);
		_measured_thrust = -measured.thrust_body[2];
		_measured_thrust_time = (measured.timestamp != 0) ? measured.timestamp : now;
	}

	control_allocator_status_s allocator_status;

	if (_allocator_status_sub.update(&allocator_status)) {
		bool saturated = !allocator_status.thrust_setpoint_achieved;

		for (int i = 0; i < 4; i++) {
			saturated = saturated
				    || (allocator_status.actuator_saturation[i] != control_allocator_status_s::ACTUATOR_SATURATION_OK);
		}

		_allocator_saturated = saturated;
		_allocator_status_time = (allocator_status.timestamp != 0) ? allocator_status.timestamp : now;
	}
}

void IndiAccelStage::onArmedChange()
{
	resetState();
	_accel_control.resetBlend();
}

void IndiAccelStage::resetState()
{
	_acceleration_stale_latched = false;
	_acceleration_fresh_since = 0;
	_held_valid = false;
	_last_thrust = 0.f;
	_reset_pending = true; // filters and differencing restart on the next cycle
}

void IndiAccelStage::onEstimatorCounters(const EkfResetCounters &counters)
{
	if (_reset_detector.update(counters)) {
		_jerk_reset_pending = true;
	}
}

void IndiAccelStage::storeHeld(const vehicle_attitude_setpoint_s &att_sp,
			       const vehicle_local_position_setpoint_s &local_pos_sp)
{
	bool finite = true;

	for (int i = 0; i < 4; i++) { finite = finite && PX4_ISFINITE(att_sp.q_d[i]); }

	for (int i = 0; i < 3; i++) {
		finite = finite && PX4_ISFINITE(att_sp.thrust_body[i]) && PX4_ISFINITE(local_pos_sp.thrust[i]);
	}

	if (!finite) {
		return;
	}

	for (int i = 0; i < 4; i++) { _held_q_d[i] = att_sp.q_d[i]; }

	for (int i = 0; i < 3; i++) {
		_held_thrust_body[i] = att_sp.thrust_body[i];
		_held_thrust_ned[i] = local_pos_sp.thrust[i];
	}

	_held_valid = true;
}

void IndiAccelStage::trackDegraded(StageMode mode, hrt_abstime now)
{
	const bool degraded = (mode == StageMode::IndiModelAccel) || (mode == StageMode::Hold);

	if (!degraded) {
		_degraded_since = 0;
		_degraded_warned = false;
		return;
	}

	if (_degraded_since == 0) {
		_degraded_since = now;
	}

	if (!_degraded_warned && (now - _degraded_since > 500_ms)) {
		PX4_WARN("INDI acceleration stage degraded (%s) for more than 0.5 s",
			 (mode == StageMode::Hold) ? "holding the last setpoint" : "modelled acceleration");
		_degraded_warned = true;
	}
}

void IndiAccelStage::update(const Cycle &cycle, vehicle_local_position_setpoint_s &local_pos_sp,
			    vehicle_attitude_setpoint_s &att_sp)
{
	const hrt_abstime now = cycle.now;
	const bool want_active = computeWantIndi(cycle.armed, cycle.position_control_enabled, cycle.velocity_control_enabled,
				 cycle.climb_rate_control_enabled);
	// The measured specific force contains the ground reaction on the ground and during the take-off ramp
	const bool model_force = useModelledForce(cycle.flying, cycle.ground_contact, cycle.maybe_landed);

	_omega_ff_valid = false;
	pollInputs(now);

	// The library sees the true interval; a longer one (below 5 Hz) holds. The filters are configured for the
	// rate of the interval, a deviation of more than 20 % must persist before they are configured again.
	const bool interval_ok = stageIntervalOk(cycle.interval_s);
	const float dt = stageDt(cycle.interval_s);
	const float rate_hz = interval_ok ? roundf(1.f / dt) : 0.f;
	const float cutoff_hz = _param_mc_indi_pos_lpf.get();
	const bool rate_deviates = (rate_hz >= 5.f) && (fabsf(rate_hz - _filter_rate_hz) > 0.2f * _filter_rate_hz);
	_rate_deviation_count = rate_deviates ? math::min(_rate_deviation_count + 1, kRateDeviationCycles) : 0;

	if (rate_hz >= 5.f && (_filter_rate_hz <= 0.f || _rate_deviation_count >= kRateDeviationCycles
			       || (_was_hold && rate_deviates) || !isEqualF(cutoff_hz, _filter_cutoff_hz))) {
		_filter_rate_hz = rate_hz;
		_filter_cutoff_hz = cutoff_hz;
		_rate_deviation_count = 0;
		_accel_control.setFilter(_filter_rate_hz, cutoff_hz); // keeps the filter output
	}

	// thrust per collective unit of the thrust model, in m/s^2
	const float accel_per_thrust_mps2 = IndiAccelControl::kGravity / math::max(cycle.hover_thrust, 0.05f);
	_accel_control.setThrustModel(accel_per_thrust_mps2, 1.f);
	// as in PositionControl, the thrust ramps up from zero until the vehicle is flying
	_accel_control.setLimits(_param_mpc_xy_vel_max.get(), _param_mpc_z_vel_max_up.get(), _param_mpc_z_vel_max_dn.get(),
				 cycle.tilt_limit_rad, cycle.flying ? _param_mpc_thr_min.get() : 0.f, _param_mpc_thr_max.get());

	// a sample stamped after now has age 0
	auto age = [now](hrt_abstime t) { return (now > t) ? (now - t) : hrt_abstime{0}; };
	const bool attitude_fresh = _attitude_time != 0 && age(_attitude_time) <= kInputMaxAge;
	const bool acceleration_fresh = _acceleration_time != 0 && age(_acceleration_time) <= kInputMaxAge;
	const bool thrust_setpoint_fresh = _thrust_setpoint_time != 0 && age(_thrust_setpoint_time) <= kInputMaxAge;
	const bool measured_thrust_fresh = _measured_thrust_valid && age(_measured_thrust_time) <= kMeasuredThrustMaxAge;

	const Vector3f accel_command(local_pos_sp.acceleration[0], local_pos_sp.acceleration[1], local_pos_sp.acceleration[2]);
	const float yaw_sp = Eulerf(Quatf(att_sp.q_d)).psi();
	const bool attitude_ok = attitude_fresh && _q.isAllFinite() && (_q.norm() >= 0.5f);

	// the measured specific force is used again only after it has been fresh for kAccelerationRecoverTime
	const bool acceleration_fresh_now = acceleration_fresh && _specific_force_body_mps2.isAllFinite();

	if (!acceleration_fresh_now) {
		_acceleration_fresh_since = 0;
		_acceleration_stale_latched = true;

	} else if (_acceleration_fresh_since == 0) {
		_acceleration_fresh_since = now;
	}

	if (acceleration_fresh_now && _acceleration_stale_latched
	    && (age(_acceleration_fresh_since) >= kAccelerationRecoverTime)) {
		_acceleration_stale_latched = false;
	}

	const bool acceleration_ok = acceleration_fresh_now && !_acceleration_stale_latched;
	StageMode mode = selectStageMode(want_active, attitude_ok, acceleration_ok, accel_command.isAllFinite(), interval_ok,
					 model_force);
	const bool can_run = (mode == StageMode::Indi) || (mode == StageMode::IndiModelAccel);

	// Position control was entered: restart the loop and hold the current attitude at the commanded collective,
	// so that the first cycle never holds a setpoint from before the mode switch
	if (_position_control_entry_pending) {
		_position_control_entry_pending = false;
		_reset_pending = true;
		const float hold_collective_raw = thrust_setpoint_fresh ? _collective_command : _last_thrust;

		if (attitude_ok && PX4_ISFINITE(hold_collective_raw)) {
			const Vector3f thrust_body(0.f, 0.f, -math::max(hold_collective_raw, 0.f));
			vehicle_attitude_setpoint_s held_att{};
			vehicle_local_position_setpoint_s held_pos{};
			_q.copyTo(held_att.q_d);
			thrust_body.copyTo(held_att.thrust_body);
			(Dcmf(_q) * thrust_body).copyTo(held_pos.thrust);
			storeHeld(held_att, held_pos);

		} else {
			_held_valid = false;
		}
	}

	// The time base did not advance while holding
	if (shouldResetOnHoldToRun(_was_hold, can_run)) {
		_reset_pending = true;
	}

	_was_hold = (mode == StageMode::Hold);

	if (can_run) {
		if (_reset_pending) {
			// differencing restarts from the current state; reset() keeps the blend, so the collective does not step
			const float collective_raw = thrust_setpoint_fresh ? _collective_command : _last_thrust;
			const float collective = PX4_ISFINITE(collective_raw) ? math::max(collective_raw, 0.f) : 0.f;
			_accel_control.reset((acceleration_fresh && !model_force) ? _specific_force_body_mps2 :
					     Vector3f(0.f, 0.f, -collective * accel_per_thrust_mps2),
					     collective, measured_thrust_fresh ? _measured_thrust : NAN);
			_reset_pending = false;
			_jerk_reset_pending = false;

		} else if (_jerk_reset_pending) {
			// the estimator stepped: the setpoint step must not be differentiated, the force filters are frame independent
			_accel_control.resetJerkHistory();
			_jerk_reset_pending = false;
		}

		IndiAccelControl::Input in;
		in.accel_only = true;
		// without position and velocity control only the collective is INDI, the direction is the PID one
		in.z_only = deriveZOnly(cycle.position_control_enabled, cycle.velocity_control_enabled);
		in.thrust_dir = Vector3f(local_pos_sp.thrust[0], local_pos_sp.thrust[1], local_pos_sp.thrust[2]);

		if (in.z_only && isZeroThrustDir(in.thrust_dir(0), in.thrust_dir(1), in.thrust_dir(2))) {
			in.thrust_dir = Vector3f(0.f, 0.f, -1.f); // zero thrust on the ground: straight up
		}

		in.q = _q;
		const bool model_accel = (mode == StageMode::IndiModelAccel);
		in.f_b = _specific_force_body_mps2;
		in.f_b_valid = !model_accel; // the library then uses the delayed modelled specific force
		in.mean_u = _measured_thrust;
		in.mean_u_valid = measured_thrust_fresh && !model_accel;
		in.alloc_saturated = _allocator_saturated && (_allocator_status_time != 0)
				     && (age(_allocator_status_time) <= kAllocatorStatusMaxAge);
		in.a_ref = accel_command;
		in.a_ff = cycle.accel_feedforward_mps2; // feed-forward only: the jerk difference must not see the feedback
		// The jerk of trajectory_setpoint is not used: the generators publish a bang-bang jerk that is not the
		// derivative of the published acceleration. The library differences a_ff.
		in.j_ref = Vector3f(NAN, NAN, NAN);
		in.yaw_ref = yaw_sp;
		in.dt = dt;
		IndiAccelControl::Output out;

		// the collective blend does not adapt on the ground
		const bool blend_hold = cycle.landed || cycle.maybe_landed || model_accel;
		_accel_control.setBlendHold(blend_hold);

		if (_accel_control.update(in, out)) {
			indi_pos_status_s status{};
			status.timestamp = hrt_absolute_time();
			out.a_c.copyTo(status.a_c);
			accel_command.copyTo(status.a_c_pre_inject);
			out.a_f.copyTo(status.a_f);
			out.t_f.copyTo(status.t_f);
			out.t_c.copyTo(status.t_c);
			out.t_c.copyTo(status.t_c_applied);
			out.omega_ff.copyTo(status.omega_ff);
			_omega_ff = out.omega_ff;
			// the rate feed-forward is valid for the full loop on the measured force in flight
			_omega_ff_valid = (mode == StageMode::Indi) && !model_force && cycle.flying && !cycle.landed
					  && !in.z_only && out.omega_ff.isAllFinite();
			status.mean_u = _measured_thrust;
			status.mean_u_valid = in.mean_u_valid;
			status.stage_mode = static_cast<uint8_t>(mode);
			status.thrust = out.thrust;
			status.blend = out.blend;
			status.blend_hold = blend_hold;
			status.blend_frozen = out.blend_frozen;
			_indi_pos_status_pub.publish(status);

			// normalised thrust vector (NED), its norm is the collective
			const Vector3f thrust_vector = out.t_c / accel_per_thrust_mps2;
			ControlMath::thrustToAttitude(thrust_vector, yaw_sp, att_sp);
			local_pos_sp.thrust[0] = thrust_vector(0);
			local_pos_sp.thrust[1] = thrust_vector(1);
			local_pos_sp.thrust[2] = thrust_vector(2);
			_last_thrust = out.thrust;
			_last_mode = mode;
			storeHeld(att_sp, local_pos_sp);
			trackDegraded(model_force ? StageMode::Indi : mode, now); // planned modelled force is not degraded
			return;
		}

		// the library rejected its inputs
		mode = StageMode::Hold;
		_was_hold = true;
	}

	_last_mode = mode;

	if (mode == StageMode::Hold) {
		// Zero-order hold of the last INDI setpoint. Before the first INDI cycle it is the last bypass setpoint; with
		// none, level at hover thrust in flight and zero thrust otherwise. The PID thrust is never published.
		if (_held_valid) {
			for (int i = 0; i < 4; i++) { att_sp.q_d[i] = _held_q_d[i]; }

			for (int i = 0; i < 3; i++) {
				att_sp.thrust_body[i] = _held_thrust_body[i];
				local_pos_sp.thrust[i] = _held_thrust_ned[i];
			}

			_last_thrust = -_held_thrust_body[2];

		} else {
			const Vector3f thrust_vector(0.f, 0.f, -holdFallbackThrust(cycle.flying, cycle.hover_thrust));
			const float yaw_hold = PX4_ISFINITE(yaw_sp) ? yaw_sp : (attitude_ok ? Eulerf(_q).psi() : 0.f);
			ControlMath::thrustToAttitude(thrust_vector, yaw_hold, att_sp);
			thrust_vector.copyTo(local_pos_sp.thrust);
			_last_thrust = -att_sp.thrust_body[2];
		}

		indi_pos_status_s status{};
		status.timestamp = hrt_absolute_time();
		accel_command.copyTo(status.a_c_pre_inject);
		status.mean_u = _measured_thrust;
		status.mean_u_valid = false;
		status.thrust = -att_sp.thrust_body[2];
		status.blend_hold = true;
		status.stage_mode = static_cast<uint8_t>(StageMode::Hold);
		_indi_pos_status_pub.publish(status);
		trackDegraded(StageMode::Hold, now);
		return;
	}

	trackDegraded(StageMode::Bypass, now);
	_reset_pending = false; // reset below on every bypass cycle
	_jerk_reset_pending = false;

	// Bypass: the PID setpoint is published and the loop follows the collective actually commanded; reset() keeps
	// the blend
	_accel_control.setBlendHold(true);
	const float pid_collective = -att_sp.thrust_body[2];
	const float collective_raw = thrust_setpoint_fresh ? _collective_command :
				     (PX4_ISFINITE(pid_collective) ? pid_collective : _last_thrust);
	const float collective = PX4_ISFINITE(collective_raw) ? math::max(collective_raw, 0.f) : 0.f;
	_accel_control.reset(acceleration_fresh ? _specific_force_body_mps2 :
			     Vector3f(0.f, 0.f, -collective * accel_per_thrust_mps2),
			     collective, measured_thrust_fresh ? _measured_thrust : NAN);
	_last_thrust = PX4_ISFINITE(pid_collective) ? pid_collective : collective;
	storeHeld(att_sp, local_pos_sp); // starting point of a hold before the first INDI cycle
}

void IndiAccelStage::publishRateFeedforward(hrt_abstime timestamp)
{
	indi_rate_feedforward_s feedforward{};
	feedforward.timestamp = timestamp;
	feedforward.valid = _omega_ff_valid;

	if (_omega_ff_valid) {
		_omega_ff.copyTo(feedforward.omega_ff);
	}

	_indi_rate_feedforward_pub.publish(feedforward);
}

void IndiAccelStage::updateArmingCheck(bool armed)
{
	static constexpr hrt_abstime kRegistrationRetryInterval = 1_s;
	static constexpr hrt_abstime kRequestTimeout = 1_s; // requests come every ~300 ms, the commander drops after ~1.2 s
	static constexpr hrt_abstime kEventDelay = 2_s;
	static constexpr hrt_abstime kEventInterval = 10_s;

	const hrt_abstime now = hrt_absolute_time();

	indi_rate_status_s rate_status;

	if (_rate_status_sub.update(&rate_status)) {
		_rate_status_time = rate_status.timestamp;
	}

	register_ext_component_reply_s registration_reply;
	int tries = register_ext_component_reply_s::ORB_QUEUE_LENGTH;

	while (_register_ext_component_reply_sub.update(&registration_reply) && --tries >= 0) {
		if (registration_reply.request_id == kArmingCheckRequestId && registration_reply.success) {
			_arming_check_id = registration_reply.arming_check_id;
			_last_arming_check_request = now;
		}
	}

	// the commander takes registrations while disarmed only and drops a component that stops answering
	if (!armed) {
		if ((_arming_check_id >= 0) && (now > _last_arming_check_request + kRequestTimeout)) {
			_arming_check_id = -1;
		}

		if ((_arming_check_id < 0) && (now > _last_registration_request + kRegistrationRetryInterval)) {
			register_ext_component_request_s request{};
			request.timestamp = now;
			request.request_id = kArmingCheckRequestId;
			strncpy(request.name, "INDI acceleration", sizeof(request.name) - 1);
			request.px4_ros2_api_version = register_ext_component_request_s::LATEST_PX4_ROS2_API_VERSION;
			request.register_arming_check = true;
			_register_ext_component_request_pub.publish(request);
			_last_registration_request = now;
		}
	}

	arming_check_request_s request;

	if (!_arming_check_request_sub.update(&request) || (_arming_check_id < 0)) {
		return;
	}

	_last_arming_check_request = now;

	// the INDI rate controller is not told by a parameter: MC_INDI_EN is read once at boot
	const bool rate_controller_running = (_rate_status_time != 0) && (now <= _rate_status_time + kRateStatusMaxAge);
	const bool can_arm = armed || rate_controller_running;

	if (can_arm) {
		_arming_refused_since = 0;

	} else {
		if (_arming_refused_since == 0) {
			_arming_refused_since = now;
		}

		if ((now > _arming_refused_since + kEventDelay) && (now > _last_arming_event + kEventInterval)) {
			/* EVENT
			 * @description
			 * <param>MPC_INDI_EN</param> needs the INDI rate controller. Set <param>MC_INDI_EN</param> and reboot, or
			 * disable <param>MPC_INDI_EN</param>.
			 */
			events::send(events::ID("mc_pos_control_indi_no_rate_controller"), events::Log::Error,
				     "Arming denied: INDI acceleration control needs the INDI rate controller");
			_last_arming_event = now;
		}
	}

	arming_check_reply_s reply{};
	reply.timestamp = now;
	reply.request_id = request.request_id;
	reply.registration_id = _arming_check_id;
	reply.health_component_index = arming_check_reply_s::HEALTH_COMPONENT_INDEX_NONE;
	reply.can_arm_and_run = can_arm;
	_arming_check_reply_pub.publish(reply);
}

void IndiAccelStage::unregisterArmingCheck()
{
	if (_arming_check_id < 0) {
		return;
	}

	unregister_ext_component_s unregister{};
	unregister.timestamp = hrt_absolute_time();
	strncpy(unregister.name, "INDI acceleration", sizeof(unregister.name) - 1);
	unregister.arming_check_id = _arming_check_id;
	unregister.mode_id = -1;
	unregister.mode_executor_id = -1;
	_unregister_ext_component_pub.publish(unregister);
	_arming_check_id = -1;
}

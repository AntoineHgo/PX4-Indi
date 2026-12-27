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
 * @file McIndiControl.cpp
 */

#include "McIndiControl.hpp"

#include <px4_platform_common/events.h>

using namespace time_literals;
using matrix::Quatf;
using matrix::Vector2f;
using matrix::Vector3f;

ModuleBase::Descriptor McIndiControl::desc{task_spawn, custom_command, print_usage};

McIndiControl::McIndiControl() :
	ModuleParams(nullptr),
	ScheduledWorkItem(MODULE_NAME, px4::wq_configurations::rate_ctrl)
{
	_trajectory_setpoint.timestamp = 0;

	updateParams();

	if (_param_imu_gyro_ratemax.get() > 0) {
		_gyro_mean_period = MeanPeriod(1.f / _param_imu_gyro_ratemax.get());
	}
}

McIndiControl::~McIndiControl()
{
	perf_free(_loop_perf);
}

bool McIndiControl::init()
{
	_mode_request_id = hrt_absolute_time();

	if (!_angular_velocity_sub.registerCallback()) {
		PX4_ERR("callback registration failed");
		return false;
	}

	updateParams();
	updateConfiguration();

	// registers the mode on the first run, which must not wait for the gyro
	ScheduleNow();
	return true;
}

IndiRateLoop::Config McIndiControl::rateConfig(float dt_s)
{
	IndiRateLoop::Config config;
	config.attitude_p_gain = Vector3f(_param_mc_indi_roll_p.get(), _param_mc_indi_pitch_p.get(), _param_mc_indi_yaw_p.get());
	config.yaw_weight = _param_mc_indi_yaw_wt.get();
	config.rate_limit_rad_s = rateLimit(_param_mc_rollrate_max.get(), _param_mc_pitchrate_max.get(),
					    _param_mc_yawrate_max.get());
	config.ref_model_frequency_rad_s = _param_mc_ref_w_n.get();
	config.ref_feedforward_gain = _param_mc_ref_ff.get();
	config.ref_feedforward_limit_rad_s = math::radians(_param_mc_ref_ff_max.get());
	config.rate_bandwidth_rad_s = Vector3f(_param_mc_indi_k_r.get(), _param_mc_indi_k_p.get(), _param_mc_indi_k_y.get());
	config.g1 = Vector3f(_param_mc_indi_g1_r.get(), _param_mc_indi_g1_p.get(), _param_mc_indi_g1_y.get());
	config.g2_yaw_rad_s = _param_mc_indi_g2_y.get();
	config.actuator_time_constant_s = _param_mc_indi_act_tc.get();
	config.actuator_blend_time_constant_s = _param_mc_indi_act_bld.get();
	config.lead_scale = _param_mc_indi_lead.get();
	config.delay_samples = modelDelaySamples(dt_s);
	config.measurement_delay_samples = delaySamples(_param_mc_indi_erpm_dly.get(), dt_s, IndiRateControl::kMaxDelaySamples);
	config.yaw_cutoff_hz = _param_mc_indi_yaw_cut.get();
	config.gyro_cutoff_hz = _param_imu_gyro_cutoff.get();
	config.gyro_derivative_cutoff_hz = _param_imu_dgyro_cutoff.get();
	return config;
}

int McIndiControl::modelDelaySamples(float dt_s)
{
	return delaySamples(_param_mc_indi_delay.get(), dt_s, IndiRateControl::kMaxDelaySamples);
}

IndiPositionLoop::Config McIndiControl::positionConfig()
{
	IndiPositionLoop::Config config;
	config.position_p_gain = Vector3f(_param_mc_indi_xy_p.get(), _param_mc_indi_xy_p.get(), _param_mc_indi_z_p.get());
	config.velocity_p_gain = Vector3f(_param_mc_indi_xy_vp.get(), _param_mc_indi_xy_vp.get(), _param_mc_indi_z_vp.get());
	config.velocity_xy_integral_gain = _param_mc_indi_xy_vi_z.get() * _param_mc_indi_xy_vp.get();
	config.velocity_xy_max_m_s = _param_mpc_xy_vel_max.get();
	config.velocity_up_max_m_s = _param_mpc_z_vel_max_up.get();
	config.velocity_down_max_m_s = _param_mpc_z_vel_max_dn.get();
	config.tilt_max_rad = tiltLimit(_param_mpc_tiltmax_air.get());
	config.thrust_min = _param_mpc_thr_min.get();
	config.thrust_max = _param_mpc_thr_max.get();
	config.thrust_xy_margin = _param_mpc_thr_xy_marg.get();
	config.hover_thrust = _hover_thrust.value();
	config.sample_rate_hz = 1.f / _position_period_s;
	config.measurement_cutoff_hz = _param_mc_indi_pos_lpf.get();
	config.measurement_delay_samples = delaySamples(_param_mc_indi_pos_dly.get(), kPositionPeriod_s,
					   IndiAccelControl::kMaxDelaySamples);
	config.blend_time_constant_s = _param_mc_indi_pos_tb.get();
	config.entry_jerk_limit_m_s3 = _param_mc_indi_ent_jerk.get();
	return config;
}

void McIndiControl::latchHoverThrust()
{
	hover_thrust_estimate_s estimate{};
	_hover_thrust_estimate_sub.copy(&estimate);
	_hover_thrust.latch(estimate.valid, estimate.hover_thrust, _param_mpc_thr_hover.get(), _param_mpc_thr_min.get(),
			    _param_mpc_thr_max.get());
}

void McIndiControl::updateConfiguration()
{
	latchHoverThrust();

	// a configuration that is not usable is not applied, the previous one keeps running
	const bool rate_config_valid = _cycle.setRateConfig(rateConfig(_gyro_mean_period.value()));

	if (!rate_config_valid && _rate_config_valid) {
		/* EVENT
		 * @description
		 * The rate loop gains have to be finite and above zero. The previous values stay in use.
		 */
		events::send(events::ID("mc_indi_control_rate_config_invalid"), events::Log::Error,
			     "INDI control: invalid rate loop parameters, keeping the previous ones");
	}

	_rate_config_valid = _mode_active ? (rate_config_valid || _rate_config_valid) : rate_config_valid;
	_parameters_valid = (_param_mc_indi_w_max.get() > 0.f) && (_param_thr_mdl_fac.get() > 0.f
			    && _param_thr_mdl_fac.get() <= 1.f);
	_cycle.allocator().setGainTimeConstant(_param_mc_indi_gain_tc.get());
	_cycle.allocator().setActuatorModel(_param_mc_indi_act_tc.get(), modelDelaySamples(_gyro_mean_period.value()));

	const bool position_config_valid = _cycle.setPositionConfig(positionConfig());

	if (!position_config_valid && _position_config_valid) {
		/* EVENT
		 * @description
		 * The position loop limits and gains have to be finite, the hover thrust between MPC_THR_MIN and
		 * MPC_THR_MAX, and the velocity and tilt limits above zero. The previous values stay in use while the mode
		 * is running; entering the mode is refused until the values are valid.
		 */
		events::send(events::ID("mc_indi_control_position_config_invalid"), events::Log::Error,
			     "INDI control: invalid position loop parameters, keeping the previous ones");
	}

	_position_config_valid = _mode_active ? (position_config_valid || _position_config_valid) : position_config_valid;

	_measured_rotor.setOmegaMax(_param_mc_indi_w_max.get());
	_measured_rotor.setFrozenWindow(_param_mc_indi_frz_t.get());

	_geometry_valid = _cycle.allocator().configure(_effectiveness, (uint32_t)_param_ca_r_rev.get());
}

void McIndiControl::registerMode()
{
	register_ext_component_request_s request{};
	request.timestamp = hrt_absolute_time();
	strncpy(request.name, "INDI", sizeof(request.name) - 1);
	request.request_id = _mode_request_id;
	request.px4_ros2_api_version = register_ext_component_request_s::LATEST_PX4_ROS2_API_VERSION;
	request.register_arming_check = true;
	request.register_mode = true;
	request.request_offboard_setpoints = true;
	_register_ext_component_request_pub.publish(request);
}

void McIndiControl::unregisterMode()
{
	unregister_ext_component_s unregister{};
	unregister.timestamp = hrt_absolute_time();
	strncpy(unregister.name, "INDI", sizeof(unregister.name) - 1);
	unregister.arming_check_id = _arming_check_id;
	unregister.mode_id = _mode_id;
	_unregister_ext_component_pub.publish(unregister);
}

void McIndiControl::checkRegistration()
{
	register_ext_component_reply_s reply;
	int tries = reply.ORB_QUEUE_LENGTH;

	while (_register_ext_component_reply_sub.update(&reply) && --tries >= 0) {
		if (reply.request_id == _mode_request_id && reply.success) {
			_arming_check_id = reply.arming_check_id;
			_mode_id = reply.mode_id;
			PX4_INFO("INDI mode registered, arming_check_id: %d, mode_id: %d", _arming_check_id, _mode_id);
			break;
		}
	}
}

void McIndiControl::configureSetpoint(uint16_t type)
{
	setpoint_config_s config{};
	config.timestamp = hrt_absolute_time();
	config.source_id = _mode_id;
	config.type = type;
	config.should_apply = true;

	// the motor commands are published on every gyro sample, the commander takes over if they stop
	if (type == setpoint_config_s::TYPE_DIRECT_ACTUATORS) {
		config.timeout_ms = 100;
	}

	_setpoint_config_pub.publish(config);
}

McIndiControl::NotReady McIndiControl::evaluateReadiness(hrt_abstime now) const
{
	if (!_position_config_valid || !_rate_config_valid || !_parameters_valid) {
		return NotReady::ParametersInvalid;
	}

	if (!_geometry_valid) {
		return NotReady::GeometryInvalid;
	}

	if (_angular_velocity.timestamp == 0 || (now - _angular_velocity.timestamp) > kAngularVelocityMaxAge_us) {
		return NotReady::AngularVelocityStale;
	}

	// a short loss in the mode is bridged by the actuator model of the allocator
	if (!_rotor_readiness.ready(now, _mode_active, kRotorSpeedLoss_us)) {
		return NotReady::RotorSpeedMissing;
	}

	// the active mode meets the ground in flight and touches down by itself, it is not reported unavailable then
	const bool flying_in_mode = _mode_active && _armed;

	if (!flying_in_mode && (_land_detected.landed || _land_detected.ground_contact)) {
		return NotReady::Landed;
	}

	if (!entryAllowedAtAttitudeAndRate(_mode_active, Quatf(_attitude.q), Vector3f(_angular_velocity.xyz))) {
		return NotReady::TiltOrRateTooHigh;
	}

	if (!_mode_active && !entryEstimatesUsable(entryEstimates(now))) {
		return NotReady::EstimatesUnusable;
	}

	// the cycle levels the vehicle meanwhile, the commander takes over when the mode is reported unavailable
	if (_mode_active && _cycle_running && _cycle.positionLost(now)) {
		return NotReady::EstimatesUnusable;
	}

	if (_start_overdue) {
		return NotReady::CycleNotRunning;
	}

	return NotReady::None;
}

void McIndiControl::replyToArmingCheck(uint8_t request_id)
{
	arming_check_reply_s reply{};
	reply.timestamp = hrt_absolute_time();
	reply.request_id = request_id;
	reply.registration_id = _arming_check_id;
	reply.health_component_index = reply.HEALTH_COMPONENT_INDEX_NONE;
	reply.num_events = 0;
	reply.can_arm_and_run = (_not_ready == NotReady::None);

	if (_not_ready != NotReady::None) {
		using Reason = events::px4::enums::mc_indi_not_ready_reason_t;
		static_assert((uint8_t)NotReady::ParametersInvalid == (uint8_t)Reason::parameters_invalid
			      && (uint8_t)NotReady::GeometryInvalid == (uint8_t)Reason::geometry_unsupported
			      && (uint8_t)NotReady::RotorSpeedMissing == (uint8_t)Reason::rotor_speed_missing
			      && (uint8_t)NotReady::Landed == (uint8_t)Reason::landed
			      && (uint8_t)NotReady::AngularVelocityStale == (uint8_t)Reason::angular_velocity_stale
			      && (uint8_t)NotReady::TiltOrRateTooHigh == (uint8_t)Reason::tilt_or_rate_too_high
			      && (uint8_t)NotReady::EstimatesUnusable == (uint8_t)Reason::estimates_unusable
			      && (uint8_t)NotReady::CycleNotRunning == (uint8_t)Reason::not_running,
			      "reasons of the mode and of the event differ");

		ArmingCheckEvents reporter{reply};

		/* EVENT
		 * @description
		 * The INDI mode needs MC_INDI_W_MAX above zero, THR_MDL_FAC in (0, 1], a quadrotor X geometry, a continuous
		 * rotor speed on every motor, and a vehicle that is not landed or in ground contact, unless the mode is active and
		 * the vehicle armed. It also needs the vehicle within 20 deg of tilt and 1 rad/s of body rate while the mode
		 * is not active, recent attitude and acceleration and valid position and velocity estimates to start, and
		 * leaves the selected mode when it could not start within 100 ms.
		 */
		reporter.armingCheckFailureExt<events::px4::enums::mc_indi_not_ready_reason_t>(
			events::ID("mc_indi_control_not_ready"), events::Log::Warning,
			"INDI control: mode not available ({1})", (Reason)_not_ready);
	}

	setModeRequirements(reply);
	_arming_check_reply_pub.publish(reply);
}

void McIndiControl::updateRotorState(hrt_abstime now)
{
	MeasuredRotor::Input input{};
	input.now_us = now;
	input.armed = _armed;
	input.esc_counter = _esc_status.counter;
	input.dshot = (_esc_status.esc_connectiontype == esc_status_s::ESC_CONNECTION_TYPE_DSHOT);

	for (int j = 0; j < math::min((int)_esc_status.esc_count, (int)esc_status_s::CONNECTED_ESC_MAX); j++) {
		const esc_report_s &esc = _esc_status.esc[j];
		const int motor = (int)esc.actuator_function - (int)esc_report_s::ACTUATOR_FUNCTION_MOTOR1;

		if (motor < 0 || motor >= MeasuredRotor::kNumMotors) {
			continue;
		}

		input.online[motor] = (_esc_status.esc_online_flags & (1u << j)) != 0;
		input.rpm[motor] = (float)esc.esc_rpm;
		input.sample_time_us[motor] = esc.timestamp;
		input.error_count[motor] = esc.esc_errorcount;
	}

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		input.command[i] = _actuator_motors.control[i];
	}

	_rotor = _measured_rotor.update(input);
	_rotor_readiness.update(now, _rotor.usable);
}

EntryEstimates McIndiControl::entryEstimates(hrt_abstime now) const
{
	EntryEstimates estimates;
	estimates.now_us = now;
	estimates.acceleration_timestamp_us = _acceleration.timestamp;
	estimates.specific_force_body_m_s2 = Vector3f(_acceleration.xyz);
	estimates.attitude_timestamp_us = _attitude.timestamp;
	estimates.q = Quatf(_attitude.q);
	estimates.omega_rad_s = Vector3f(_angular_velocity.xyz);
	estimates.rotor_valid = _rotor.valid;
	estimates.geometry_valid = _geometry_valid;
	estimates.xy_valid = _local_position.xy_valid;
	estimates.z_valid = _local_position.z_valid;
	estimates.v_xy_valid = _local_position.v_xy_valid;
	estimates.v_z_valid = _local_position.v_z_valid;
	return estimates;
}

bool McIndiControl::enterMode(hrt_abstime now, float dt_s)
{
	if (!entryPermitted(entryEstimates(now), _land_detected.landed || _land_detected.ground_contact)) {
		return false;
	}

	// the hover thrust is taken now and kept while the mode is active
	latchHoverThrust();

	// the filters of the acceleration loop run at the rate the position estimate arrives
	if (!_cycle.setPositionConfig(positionConfig())) {
		return false;
	}

	// delays are converted with the mean gyro period and kept while active
	_cycle.setRateConfig(rateConfig(_gyro_mean_period.value()));
	_cycle.allocator().setActuatorModel(_param_mc_indi_act_tc.get(), modelDelaySamples(_gyro_mean_period.value()));

	IndiControlCycle::EntryState state;
	state.now_us = now;
	state.q = Quatf(_attitude.q);
	state.omega_rad_s = Vector3f(_angular_velocity.xyz);
	state.position_m = Vector3f(_local_position.x, _local_position.y, _local_position.z);
	state.specific_force_body_m_s2 = Vector3f(_acceleration.xyz);
	state.dt_s = dt_s;

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		state.u_meas(i) = _rotor.u_meas[i];
	}

	_cycle.enter(state);
	_resets.sync(attitudeResetState(), localPositionResetState());

	if (_setpoint_ownership.entered()) {
		configureSetpoint(setpoint_config_s::TYPE_DIRECT_ACTUATORS);
	}

	return true;
}

void McIndiControl::runPosition(hrt_abstime now)
{
	const float dt_s = (_last_position_run_sample_us != 0) ?
			   math::constrain((_local_position.timestamp_sample - _last_position_run_sample_us) * 1e-6f,
					   IndiAccelControl::kMinDt, IndiAccelControl::kMaxDt) : _position_period_s;
	_last_position_run_sample_us = _local_position.timestamp_sample;

	applyLocalPositionReset();

	IndiControlCycle::PositionInput input;
	input.now_us = now;
	input.position_m = Vector3f(_local_position.xy_valid ? _local_position.x : NAN,
				    _local_position.xy_valid ? _local_position.y : NAN,
				    _local_position.z_valid ? _local_position.z : NAN);
	input.velocity_m_s = Vector3f(_local_position.v_xy_valid ? _local_position.vx : NAN,
				      _local_position.v_xy_valid ? _local_position.vy : NAN,
				      _local_position.v_z_valid ? _local_position.vz : NAN);
	input.q = Quatf(_attitude.q);
	input.specific_force_body_m_s2 = Vector3f(_acceleration.xyz);
	input.specific_force_valid = input.specific_force_body_m_s2.isAllFinite()
				     && (now - _acceleration.timestamp) < kAccelerationMaxAge_us;
	input.landed = _land_detected.landed;
	input.maybe_landed = _land_detected.maybe_landed;
	input.ground_contact = _land_detected.ground_contact;
	// the threshold of the land detector for a commanded descent
	input.landing_descent_speed_m_s = 1.1f * _param_lndmc_z_vel_max.get();
	// without climb rate control the land detector needs a thrust this low for maybe_landed
	input.landing_contact_thrust = math::min(_param_mpc_manthr_min.get(), _param_mpc_thr_min.get());
	input.dt_s = dt_s;

	input.trajectory.timestamp_us = _trajectory_setpoint.timestamp;
	input.trajectory.position_m = Vector3f(_trajectory_setpoint.position);
	input.trajectory.velocity_m_s = Vector3f(_trajectory_setpoint.velocity);
	input.trajectory.acceleration_m_s2 = Vector3f(_trajectory_setpoint.acceleration);
	input.trajectory.yaw_rad = _trajectory_setpoint.yaw;
	input.trajectory.yawspeed_rad_s = _trajectory_setpoint.yawspeed;

	_cycle.updatePosition(input);
}

EstimatorResets::Attitude McIndiControl::attitudeResetState() const
{
	EstimatorResets::Attitude attitude;
	attitude.reset_counter = _attitude.quat_reset_counter;
	attitude.delta_q = Quatf(_attitude.delta_q_reset);
	return attitude;
}

EstimatorResets::LocalPosition McIndiControl::localPositionResetState() const
{
	EstimatorResets::LocalPosition position;
	position.xy_reset_counter = _local_position.xy_reset_counter;
	position.z_reset_counter = _local_position.z_reset_counter;
	position.heading_reset_counter = _local_position.heading_reset_counter;
	position.delta_xy_m = Vector2f(_local_position.delta_xy);
	position.delta_z_m = _local_position.delta_z;
	position.delta_heading_rad = _local_position.delta_heading;
	position.timestamp_us = _local_position.timestamp;
	return position;
}

void McIndiControl::applyLocalPositionReset()
{
	SetpointHold::Reset reset;

	if (!_resets.localPositionReset(localPositionResetState(), reset)) {
		return;
	}

	_cycle.onLocalPositionReset(reset);

	// a followed setpoint older than the estimate moves with it
	SetpointHold::Trajectory trajectory;
	trajectory.timestamp_us = _trajectory_setpoint.timestamp;
	trajectory.position_m = Vector3f(_trajectory_setpoint.position);
	trajectory.yaw_rad = _trajectory_setpoint.yaw;
	SetpointHold::rebase(reset, trajectory);
	trajectory.position_m.copyTo(_trajectory_setpoint.position);
	_trajectory_setpoint.yaw = trajectory.yaw_rad;
}

void McIndiControl::runRate(hrt_abstime now, float dt_s)
{
	Quatf delta_q;

	if (_resets.attitudeReset(attitudeResetState(), delta_q)) {
		_cycle.onAttitudeReset(delta_q, _attitude.timestamp);
	}

	IndiControlCycle::RateInput input;
	input.q = Quatf(_attitude.q);
	input.omega_rad_s = Vector3f(_angular_velocity.xyz);
	input.omega_dot_rad_s2 = Vector3f(_angular_velocity.xyz_derivative);

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		input.u_meas(i) = _rotor.u_meas[i];
		input.rpm_usable[i] = _rotor.usable[i];
	}

	input.dt_s = dt_s;
	input.landed = _land_detected.landed;
	input.maybe_landed = _land_detected.maybe_landed;
	input.ground_contact = _land_detected.ground_contact;
	input.now_us = now;

	const IndiControlCycle::RateOutput output = _cycle.updateRate(input);
	publishMotors(output);
	publishThrustSetpoint(output);
	publishStatus(output);
}

void McIndiControl::publishMotors(const IndiControlCycle::RateOutput &output)
{
	// the stock allocator publishes the motors until the commander has applied the direct actuator setpoint
	if (_control_mode.flag_control_allocation_enabled) {
		return;
	}

	actuator_motors_s motors{};
	motors.timestamp = hrt_absolute_time();
	motors.timestamp_sample = _angular_velocity.timestamp_sample;

	for (int i = 0; i < actuator_motors_s::NUM_CONTROLS; i++) {
		motors.control[i] = (i < MeasuredRotor::kNumMotors) ? output.allocation.u_cmd(i) : NAN;
	}

	_actuator_motors_pub.publish(motors);
}

void McIndiControl::publishThrustSetpoint(const IndiControlCycle::RateOutput &output)
{
	// the land detector and the hover thrust estimator read the thrust setpoint, which the direct actuator mode
	// does not otherwise produce. The stock rate controller publishes it until the direct actuator setpoint applies
	if (_control_mode.flag_control_allocation_enabled) {
		return;
	}

	vehicle_thrust_setpoint_s thrust_setpoint{};
	thrust_setpoint.timestamp = hrt_absolute_time();
	thrust_setpoint.timestamp_sample = _angular_velocity.timestamp_sample;
	output.thrust_setpoint.copyTo(thrust_setpoint.xyz);
	_vehicle_thrust_setpoint_pub.publish(thrust_setpoint);
}

void McIndiControl::stopAndReset()
{
	// the output driver keeps the last motor sample, NAN gives the disarmed output
	actuator_motors_s motors{};
	motors.timestamp = hrt_absolute_time();
	motors.timestamp_sample = _angular_velocity.timestamp_sample;

	for (int i = 0; i < actuator_motors_s::NUM_CONTROLS; i++) {
		motors.control[i] = NAN;
	}

	_actuator_motors_pub.publish(motors);

	_cycle.reset();
	_rotor = MeasuredRotor::Result();
	publishStatus(IndiControlCycle::RateOutput(), true);
}

void McIndiControl::publishStatus(const IndiControlCycle::RateOutput &output, bool force)
{
	if (!force && hrt_elapsed_time(&_last_status_us) < kStatusInterval_us) {
		return;
	}

	_last_status_us = hrt_absolute_time();

	indi_control_status_s status{};
	status.timestamp = _last_status_us;
	status.timestamp_sample = _angular_velocity.timestamp_sample;
	status.mode_active = _mode_active;
	status.outputs_published = _mode_active && !_control_mode.flag_control_allocation_enabled;
	status.setpoint_hold = _cycle.holdingSetpoint();
	status.allocator_valid = output.allocation.valid;
	status.fault = output.rate.fault;
	status.measurement_in_use = output.rate.measurement_in_use;

	for (int i = 0; i < MeasuredRotor::kNumMotors; i++) {
		status.motor_rpm_stale_mask |= (uint8_t)(_rotor.stale[i] << i);
		status.motor_rpm_frozen_mask |= (uint8_t)(_rotor.frozen[i] << i);
		status.motor_measured[i] = _rotor.u_meas[i];
		status.motor_command[i] = output.allocation.u_cmd(i);
		status.motor_gain[i] = _cycle.gain()(i);
	}

	_cycle.accelerationSetpoint().copyTo(status.acceleration_setpoint);

	for (int i = 0; i < 3; i++) {
		status.torque_measured[i] = output.allocation.torque_meas[i];
		status.torque_increment[i] = output.rate.torque_increment(i);
	}

	status.thrust_measured = -output.allocation.thrust_z_meas;
	status.thrust_increment = -output.thrust_z_increment;
	status.thrust_scale = output.allocation.scale_thrust;
	status.yaw_scale = output.allocation.scale_yaw;
	status.roll_pitch_scale = output.allocation.scale_roll_pitch;
	status.saturated = output.allocation.saturated;
	status.thrust_unachieved = output.allocation.thrust_unachieved;
	_indi_control_status_pub.publish(status);
}

void McIndiControl::Run()
{
	if (should_exit()) {
		_angular_velocity_sub.unregisterCallback();
		ScheduleClear();

		if (_sent_mode_registration) {
			unregisterMode();
		}

		exit_and_cleanup(desc);
		return;
	}

	// keeps the module answering the commander when the gyro stops, before the commander gives up waiting
	ScheduleDelayed(GyroCallbackRate::kFallbackDelay_us);

	if (!_sent_mode_registration) {
		registerMode();
		_sent_mode_registration = true;
		return;
	}

	if (_mode_id == -1 || _arming_check_id == -1) {
		checkRegistration();
		return;
	}

	perf_begin(_loop_perf);

	if (_parameter_update_sub.updated()) {
		parameter_update_s param_update;
		_parameter_update_sub.copy(&param_update);
		updateParams();
		_config_latch.changed();
	}

	vehicle_status_s vehicle_status;

	if (_vehicle_status_sub.update(&vehicle_status)) {
		_armed = (vehicle_status.arming_state == vehicle_status_s::ARMING_STATE_ARMED);
		_mode_selected = (vehicle_status.nav_state == _mode_id);
		_mode_intended = (vehicle_status.nav_state_user_intention == _mode_id);

		if (!_armed) {
			_cycle.discardLearned();
		}
	}

	actuator_armed_s actuator_armed;

	if (_actuator_armed_sub.update(&actuator_armed)) {
		_actuators_killed = actuator_armed.kill || actuator_armed.lockdown;
	}

	ModeActivation::Input activation_input;
	activation_input.armed = _armed;
	activation_input.mode_selected = _mode_selected;
	activation_input.actuators_killed = _actuators_killed;
	const ModeActivation::Result activation = _activation.update(activation_input);
	_mode_active = activation.active;

	if (activation.left) {
		if (_cycle_running && !activation.left_by_kill_or_disarm) {
			_cycle.retainLearned(hrt_absolute_time());
		}

		_cycle_running = false;

		// the commander keeps the direct type of a mode that stays selected, as it does through a kill
		if (_setpoint_ownership.left()) {
			configureSetpoint(setpoint_config_s::TYPE_TRAJECTORY);
		}

		if (activation.left_by_kill_or_disarm) {
			stopAndReset();

		} else {
			publishStatus(IndiControlCycle::RateOutput(), true);
		}
	}

	_stop_refused.store(!stopAllowed(_armed, _mode_active));

	if (_config_latch.apply(_cycle_running)) {
		updateConfiguration();
	}

	_vehicle_control_mode_sub.update(&_control_mode);
	_vehicle_land_detected_sub.update(&_land_detected);
	_esc_status_sub.update(&_esc_status);
	_actuator_motors_sub.update(&_actuator_motors);
	_attitude_sub.update(&_attitude);

	if (_acceleration_sub.update(&_acceleration)) {
		_cycle.sampleSpecificForce(Vector3f(_acceleration.xyz),
					   (_acceleration.timestamp_sample - _last_acceleration_sample_us) * 1e-6f);
		_last_acceleration_sample_us = _acceleration.timestamp_sample;
	}

	_trajectory_setpoint_sub.update(&_trajectory_setpoint);

	if (_local_position_sub.update(&_local_position)) {
		_position_updated = true;

		if (_last_position_sample_us != 0) {
			const float period_s = (_local_position.timestamp_sample - _last_position_sample_us) * 1e-6f;

			if (period_s > 0.002f && period_s < 0.05f) {
				_position_period_s += 0.05f * (period_s - _position_period_s);

				if (_cycle_running) {
					_cycle.setPositionSampleRate(1.f / _position_period_s);
				}
			}
		}

		_last_position_sample_us = _local_position.timestamp_sample;
	}

	const bool gyro_updated = _angular_velocity_sub.update(&_angular_velocity);

	// after the copies of the inputs, so that no sample is newer than now
	const hrt_abstime now = hrt_absolute_time();
	updateRotorState(now);

	_start_overdue = _start_wait.expired(_mode_active && !_cycle_running, now, kRotorSpeedLoss_us);
	const NotReady not_ready = evaluateReadiness(now);

	// A fault in the mode or a refused entry is kept until the user selects another mode, so that the commander does not
	// return to it from the failsafe once the cause has cleared
	if (!_mode_intended) {
		_latched_not_ready = NotReady::None;

	} else if (_mode_active && not_ready != NotReady::None) {
		_latched_not_ready = not_ready;
	}

	_not_ready = (not_ready != NotReady::None) ? not_ready : _latched_not_ready;

	if (_arming_check_request_sub.updated()) {
		arming_check_request_s request;
		_arming_check_request_sub.copy(&request);
		replyToArmingCheck(request.request_id);
	}

	// the gyro callback runs at a reduced rate while the mode is not active
	const GyroCallbackRate::Result callback_rate = _gyro_callback_rate.update(_mode_active);

	if (callback_rate.changed) {
		_angular_velocity_sub.set_interval_us(callback_rate.interval_us);
	}

	// every gyro sample, so that the first cycle of the mode gets the period of the gyro
	float dt_s = IndiRateLoop::kMaxDt_s;

	if (gyro_updated) {
		dt_s = _gyro_period.update(_angular_velocity.timestamp_sample, IndiRateLoop::kMinDt_s, IndiRateLoop::kMaxDt_s);

		// the periods of the limited callback rate are not the gyro period
		if (callback_rate.interval_us == 0 && !callback_rate.changed) {
			_gyro_mean_period.update(dt_s);
		}
	}

	if (!_mode_active || !gyro_updated || !callback_rate.entry_allowed) {
		_position_updated = _position_updated && _mode_active;
		perf_end(_loop_perf);
		return;
	}

	if (!_cycle_running) {
		_cycle_running = enterMode(now, dt_s);
		_position_updated = false;
		_last_position_run_sample_us = 0;
		perf_end(_loop_perf);
		return;
	}

	if (_position_updated) {
		runPosition(now);
		_position_updated = false;
	}

	runRate(now, dt_s);
	perf_end(_loop_perf);
}

int McIndiControl::task_spawn(int argc, char *argv[])
{
	McIndiControl *instance = new McIndiControl();

	if (instance) {
		desc.object.store(instance);
		desc.task_id = task_id_is_work_queue;

		if (instance->init()) {
			return PX4_OK;
		}

		PX4_ERR("init failed");

	} else {
		PX4_ERR("alloc failed");
	}

	delete instance;
	desc.object.store(nullptr);
	desc.task_id = -1;

	return PX4_ERROR;
}

bool McIndiControl::stopRefused()
{
	const McIndiControl *instance = get_instance<McIndiControl>(desc);
	return (instance != nullptr) && instance->_stop_refused.load();
}

int McIndiControl::custom_command(int argc, char *argv[])
{
	return print_usage("unknown command");
}

int McIndiControl::print_status()
{
	if (_mode_id == -1) {
		PX4_INFO("INDI flight mode: registration pending, request sent: %d", _sent_mode_registration);

	} else {
		PX4_INFO("INDI flight mode: registered, mode id: %d, arming check id: %d", _mode_id, _arming_check_id);
		PX4_INFO("mode active: %d, running: %d, not ready reason: %d, setpoint hold: %d", _mode_active, _cycle_running,
			 (int)_not_ready, _cycle.holdingSetpoint());
	}

	perf_print_counter(_loop_perf);
	return 0;
}

int McIndiControl::print_usage(const char *reason)
{
	if (reason) {
		PX4_ERR("%s", reason);
	}

	PRINT_MODULE_DESCRIPTION(
		R"DESCR_STR(
### Description
Multicopter INDI control as a flight mode of its own.

Registers an external flight mode "INDI" with the commander. While that mode is active the module runs the position,
attitude and rate loops (incremental nonlinear dynamic inversion on the measured motor state) and publishes
`actuator_motors`. The setpoint is `trajectory_setpoint`; when it is older than 200 ms the module holds the position and
yaw where the setpoint went stale. Needs rpm telemetry from every motor of a quadrotor in X configuration.
)DESCR_STR");

	PRINT_MODULE_USAGE_NAME("mc_indi_control", "controller");
	PRINT_MODULE_USAGE_COMMAND("start");
	PRINT_MODULE_USAGE_DEFAULT_COMMANDS();

	return 0;
}

extern "C" __EXPORT int mc_indi_control_main(int argc, char *argv[])
{
	// ModuleBase::main handles stop itself, custom_command is not reached. Stopping while armed with the mode active
	// would freeze the outputs until the commander notices the missing arming check replies
	if (argc > 1 && strcmp(argv[1], "stop") == 0 && McIndiControl::stopRefused()) {
		PX4_ERR("stop refused: armed with the INDI mode active, the module keeps running");
		return PX4_ERROR;
	}

	return ModuleBase::main(McIndiControl::desc, argc, argv);
}

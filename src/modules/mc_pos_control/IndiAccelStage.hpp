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
 * @file IndiAccelStage.hpp
 *
 * Incremental nonlinear dynamic inversion (INDI) of the acceleration, after the PID position controller.
 * The stage replaces the thrust vector and the attitude setpoint of PositionControl with the ones computed from the
 * measured specific force, and publishes the body rate feed-forward of the jerk reference for the rate controller.
 */

#pragma once

#include "EkfResetDetect.hpp"
#include "IndiStageMode.hpp"

#include <drivers/drv_hrt.h>
#include <lib/indi_accel_control/indi_accel_control.hpp>
#include <matrix/math.hpp>
#include <px4_platform_common/module_params.h>
#include <px4_platform_common/px4_work_queue/WorkItem.hpp>
#include <uORB/Publication.hpp>
#include <uORB/Subscription.hpp>
#include <uORB/SubscriptionCallback.hpp>
#include <uORB/topics/actuator_torque_measured.h>
#include <uORB/topics/arming_check_reply.h>
#include <uORB/topics/arming_check_request.h>
#include <uORB/topics/control_allocator_status.h>
#include <uORB/topics/indi_pos_status.h>
#include <uORB/topics/indi_rate_feedforward.h>
#include <uORB/topics/indi_rate_status.h>
#include <uORB/topics/register_ext_component_reply.h>
#include <uORB/topics/register_ext_component_request.h>
#include <uORB/topics/unregister_ext_component.h>
#include <uORB/topics/vehicle_acceleration.h>
#include <uORB/topics/vehicle_attitude.h>
#include <uORB/topics/vehicle_attitude_setpoint.h>
#include <uORB/topics/vehicle_local_position_setpoint.h>
#include <uORB/topics/vehicle_thrust_setpoint.h>

using namespace time_literals;

class IndiAccelStage : public ModuleParams
{
public:
	/** State of the position controller in one cycle. */
	struct Cycle {
		hrt_abstime now{0};
		float interval_s{0.f};                   ///< time since the previous cycle, not clamped
		bool armed{false};
		bool position_control_enabled{false};
		bool velocity_control_enabled{false};
		bool climb_rate_control_enabled{false};
		bool flying{false};                      ///< take-off ramp is over
		bool landed{false};
		bool maybe_landed{false};
		bool ground_contact{false};
		float tilt_limit_rad{0.f};               ///< tilt limit applied by the position controller (slewed)
		float hover_thrust{0.5f};                ///< thrust model: estimate when flying and valid, parameter otherwise
		matrix::Vector3f accel_feedforward_mps2{NAN, NAN, NAN}; ///< acceleration of the trajectory setpoint
	};

	/**
	 * @param parent    module that owns the parameters
	 * @param work_item work item scheduled by each vehicle_acceleration sample
	 */
	IndiAccelStage(ModuleParams *parent, px4::WorkItem *work_item);
	~IndiAccelStage() override = default;

	/** MPC_INDI_EN, evaluated once at start-up (reboot_required). */
	bool requested() const { return _param_mpc_indi_en.get(); }

	bool registerCallback() { return _acceleration_sub.registerCallback(); }
	void unregisterCallback() { _acceleration_sub.unregisterCallback(); }

	void updateParams() override;

	/**
	 * Read the latest vehicle_acceleration sample into the force filter. Call on every wake-up: the topic is
	 * published faster than the position controller runs and every sample has to reach the filter.
	 */
	void pollAcceleration();

	/** Registration, reply and unregistration of the arming check: INDI needs the INDI rate controller. */
	void updateArmingCheck(bool armed);
	void unregisterArmingCheck();

	/** Arm or disarm edge. */
	void onArmedChange();

	/** Rising edge of the position control mode flag. */
	void onPositionControlEntry() { _position_control_entry_pending = true; }

	/** Counters of vehicle_local_position: any change restarts the history of the jerk difference. */
	void onEstimatorCounters(const EkfResetCounters &counters);

	/**
	 * Run the stage after PositionControl::update(). While INDI is requested for the cycle, replaces the thrust
	 * of the local position setpoint and the attitude setpoint with the INDI output (or holds the last one).
	 */
	void update(const Cycle &cycle, vehicle_local_position_setpoint_s &local_pos_sp,
		    vehicle_attitude_setpoint_s &att_sp);

	/** Publish the body rate feed-forward that belongs to the attitude setpoint of the last update(). */
	void publishRateFeedforward(hrt_abstime timestamp);

	StageMode lastMode() const { return _last_mode; }

private:
	void pollInputs(hrt_abstime now);
	void resetState();
	void storeHeld(const vehicle_attitude_setpoint_s &att_sp, const vehicle_local_position_setpoint_s &local_pos_sp);
	void trackDegraded(StageMode mode, hrt_abstime now);

	static constexpr hrt_abstime kInputMaxAge{20_ms};
	static constexpr hrt_abstime kMeasuredThrustMaxAge{100_ms};
	static constexpr hrt_abstime kAllocatorStatusMaxAge{200_ms};
	static constexpr hrt_abstime kAccelerationRecoverTime{20_ms};
	static constexpr hrt_abstime kRateStatusMaxAge{500_ms};
	static constexpr int kRateDeviationCycles = 5;
	static constexpr uint64_t kArmingCheckRequestId = 0x494E444941535447;

	IndiAccelControl _accel_control;

	uORB::SubscriptionCallbackWorkItem _acceleration_sub; ///< also wakes the work item, see pollAcceleration()
	uORB::Subscription _attitude_sub{ORB_ID(vehicle_attitude)};
	uORB::Subscription _thrust_setpoint_sub{ORB_ID(vehicle_thrust_setpoint)};
	uORB::Subscription _measured_torque_sub{ORB_ID(actuator_torque_measured)};
	uORB::Subscription _allocator_status_sub{ORB_ID(control_allocator_status)};
	uORB::Subscription _rate_status_sub{ORB_ID(indi_rate_status)};
	uORB::Subscription _arming_check_request_sub{ORB_ID(arming_check_request)};
	uORB::Subscription _register_ext_component_reply_sub{ORB_ID(register_ext_component_reply)};

	uORB::Publication<indi_pos_status_s> _indi_pos_status_pub{ORB_ID(indi_pos_status)};
	uORB::Publication<indi_rate_feedforward_s> _indi_rate_feedforward_pub{ORB_ID(indi_rate_feedforward)};
	uORB::Publication<arming_check_reply_s> _arming_check_reply_pub{ORB_ID(arming_check_reply)};
	uORB::Publication<register_ext_component_request_s> _register_ext_component_request_pub{ORB_ID(register_ext_component_request)};
	uORB::Publication<unregister_ext_component_s> _unregister_ext_component_pub{ORB_ID(unregister_ext_component)};

	matrix::Quatf _q{};
	hrt_abstime _attitude_time{0};
	matrix::Vector3f _specific_force_body_mps2{};
	hrt_abstime _acceleration_sample_time{0};
	hrt_abstime _acceleration_time{0};
	hrt_abstime _acceleration_fresh_since{0};
	bool _acceleration_stale_latched{false}; ///< modelled force until the measured one has been fresh for kAccelerationRecoverTime

	float _collective_command{NAN};          ///< collective of vehicle_thrust_setpoint
	hrt_abstime _thrust_setpoint_time{0};
	float _measured_thrust{NAN};             ///< mean normalised rotor thrust of actuator_torque_measured
	bool _measured_thrust_valid{false};
	hrt_abstime _measured_thrust_time{0};
	bool _allocator_saturated{false};
	hrt_abstime _allocator_status_time{0};

	float _last_thrust{0.f};                 ///< collective of the last cycle
	StageMode _last_mode{StageMode::Bypass};
	bool _was_hold{false};
	bool _reset_pending{false};
	bool _jerk_reset_pending{false};
	bool _position_control_entry_pending{false};

	float _held_q_d[4] {};
	float _held_thrust_body[3] {};
	float _held_thrust_ned[3] {};
	bool _held_valid{false};

	float _filter_rate_hz{0.f};
	float _filter_cutoff_hz{-1.f};
	int _rate_deviation_count{0};            ///< consecutive cycles with a rate deviation above 20 %

	matrix::Vector3f _omega_ff{};
	bool _omega_ff_valid{false};

	hrt_abstime _degraded_since{0};
	bool _degraded_warned{false};

	EkfResetDetector _reset_detector{};

	int8_t _arming_check_id{-1};
	hrt_abstime _last_registration_request{0};
	hrt_abstime _last_arming_check_request{0};
	hrt_abstime _rate_status_time{0};
	hrt_abstime _arming_refused_since{0};
	hrt_abstime _last_arming_event{0};

	DEFINE_PARAMETERS(
		(ParamBool<px4::params::MPC_INDI_EN>)       _param_mpc_indi_en,
		(ParamFloat<px4::params::MPC_XY_VEL_MAX>)   _param_mpc_xy_vel_max,
		(ParamFloat<px4::params::MPC_Z_VEL_MAX_UP>) _param_mpc_z_vel_max_up,
		(ParamFloat<px4::params::MPC_Z_VEL_MAX_DN>) _param_mpc_z_vel_max_dn,
		(ParamFloat<px4::params::MPC_THR_MIN>)      _param_mpc_thr_min,
		(ParamFloat<px4::params::MPC_THR_MAX>)      _param_mpc_thr_max,
		(ParamFloat<px4::params::MC_INDI_POS_LPF>)  _param_mc_indi_pos_lpf,
		(ParamInt<px4::params::MC_INDI_POS_DLY>)    _param_mc_indi_pos_dly,
		(ParamFloat<px4::params::MC_INDI_POS_TB>)   _param_mc_indi_pos_tb
	)
};

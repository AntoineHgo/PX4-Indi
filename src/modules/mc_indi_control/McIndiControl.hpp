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
 * @file McIndiControl.hpp
 *
 * Multicopter INDI control mode: position, attitude and rate control by incremental nonlinear dynamic inversion
 * as a flight mode of its own. The mode is registered with the commander as an external mode that sets the motors
 * directly, and the module only publishes while that mode is the active one.
 */

#pragma once

#include <perf/perf_counter.h>
#include <px4_platform_common/module.h>
#include <px4_platform_common/module_params.h>
#include <px4_platform_common/px4_work_queue/ScheduledWorkItem.hpp>
#include <matrix/matrix/math.hpp>

#include <uORB/Publication.hpp>
#include <uORB/Subscription.hpp>
#include <uORB/SubscriptionCallback.hpp>
#include <uORB/topics/actuator_armed.h>
#include <uORB/topics/actuator_motors.h>
#include <uORB/topics/arming_check_reply.h>
#include <uORB/topics/arming_check_request.h>
#include <uORB/topics/esc_status.h>
#include <uORB/topics/hover_thrust_estimate.h>
#include <uORB/topics/indi_control_status.h>
#include <uORB/topics/parameter_update.h>
#include <uORB/topics/register_ext_component_reply.h>
#include <uORB/topics/register_ext_component_request.h>
#include <uORB/topics/setpoint_config.h>
#include <uORB/topics/trajectory_setpoint.h>
#include <uORB/topics/unregister_ext_component.h>
#include <uORB/topics/vehicle_acceleration.h>
#include <uORB/topics/vehicle_angular_velocity.h>
#include <uORB/topics/vehicle_attitude.h>
#include <uORB/topics/vehicle_control_mode.h>
#include <uORB/topics/vehicle_land_detected.h>
#include <uORB/topics/vehicle_local_position.h>
#include <uORB/topics/vehicle_status.h>
#include <uORB/topics/vehicle_thrust_setpoint.h>

#include <ActuatorEffectivenessMultirotor.hpp>

#include "ArmingCheckEvents.hpp"
#include "EstimatorResets.hpp"
#include "IndiControlCycle.hpp"
#include "MeasuredRotor.hpp"
#include "ModeActivation.hpp"

class McIndiControl : public ModuleBase, public ModuleParams, public px4::ScheduledWorkItem
{
public:
	static Descriptor desc;

	McIndiControl();
	~McIndiControl() override;

	/** @see ModuleBase */
	static int task_spawn(int argc, char *argv[]);

	/** @see ModuleBase */
	static int custom_command(int argc, char *argv[]);

	/** @see ModuleBase */
	static int print_usage(const char *reason = nullptr);

	/** @see ModuleBase */
	int print_status() override;

	bool init();

	/** @return true if a stop command has to be refused: armed with the mode active */
	static bool stopRefused();

private:
	/// Why the mode cannot be entered, reported in the arming check event
	enum class NotReady : uint8_t {
		None = 0,
		ParametersInvalid,
		GeometryInvalid,
		RotorSpeedMissing,
		Landed,
		AngularVelocityStale,
		TiltOrRateTooHigh,
		EstimatesUnusable,
		CycleNotRunning,
	};

	/// Longest time without a valid rotor speed measurement before the mode reports that it cannot run
	static constexpr uint64_t kRotorSpeedLoss_us = 100000;
	/// Longest time between gyro samples before the mode reports that it cannot run
	static constexpr uint64_t kAngularVelocityMaxAge_us = 100000;
	static constexpr uint64_t kAccelerationMaxAge_us = 100000;
	static constexpr uint64_t kStatusInterval_us = 10000;
	static constexpr float kPositionPeriod_s = 0.01f;       ///< nominal period of the position estimate
	static constexpr float kNominalGyroPeriod_s = 0.00125f; ///< if IMU_GYRO_RATEMAX is not set

	void Run() override;

	void registerMode();
	void unregisterMode();
	void checkRegistration();
	void configureSetpoint(uint16_t type);
	void replyToArmingCheck(uint8_t request_id);

	void updateConfiguration();
	IndiRateLoop::Config rateConfig(float dt_s);
	IndiPositionLoop::Config positionConfig();
	void latchHoverThrust();
	int modelDelaySamples(float dt_s);  ///< MC_INDI_DELAY in gyro samples
	NotReady evaluateReadiness(hrt_abstime now) const;
	EntryEstimates entryEstimates(hrt_abstime now) const;

	void updateRotorState(hrt_abstime now);
	bool enterMode(hrt_abstime now, float dt_s);
	void runPosition(hrt_abstime now);
	void applyLocalPositionReset();
	EstimatorResets::Attitude attitudeResetState() const;
	EstimatorResets::LocalPosition localPositionResetState() const;
	void runRate(hrt_abstime now, float dt_s);
	void publishMotors(const IndiControlCycle::RateOutput &output);
	void publishThrustSetpoint(const IndiControlCycle::RateOutput &output);
	void stopAndReset();
	void publishStatus(const IndiControlCycle::RateOutput &output, bool force = false);

	uORB::SubscriptionCallbackWorkItem _angular_velocity_sub{this, ORB_ID(vehicle_angular_velocity)};
	uORB::Subscription _parameter_update_sub{ORB_ID(parameter_update)};
	uORB::Subscription _register_ext_component_reply_sub{ORB_ID(register_ext_component_reply)};
	uORB::Subscription _arming_check_request_sub{ORB_ID(arming_check_request)};
	uORB::Subscription _vehicle_status_sub{ORB_ID(vehicle_status)};
	uORB::Subscription _actuator_armed_sub{ORB_ID(actuator_armed)};
	uORB::Subscription _vehicle_control_mode_sub{ORB_ID(vehicle_control_mode)};
	uORB::Subscription _vehicle_land_detected_sub{ORB_ID(vehicle_land_detected)};
	uORB::Subscription _hover_thrust_estimate_sub{ORB_ID(hover_thrust_estimate)};
	uORB::Subscription _attitude_sub{ORB_ID(vehicle_attitude)};
	uORB::Subscription _local_position_sub{ORB_ID(vehicle_local_position)};
	uORB::Subscription _acceleration_sub{ORB_ID(vehicle_acceleration)};
	uORB::Subscription _esc_status_sub{ORB_ID(esc_status)};
	uORB::Subscription _actuator_motors_sub{ORB_ID(actuator_motors)};
	uORB::Subscription _trajectory_setpoint_sub{ORB_ID(trajectory_setpoint)};

	uORB::Publication<actuator_motors_s> _actuator_motors_pub{ORB_ID(actuator_motors)};
	uORB::Publication<vehicle_thrust_setpoint_s> _vehicle_thrust_setpoint_pub{ORB_ID(vehicle_thrust_setpoint)};
	uORB::Publication<indi_control_status_s> _indi_control_status_pub{ORB_ID(indi_control_status)};
	uORB::Publication<register_ext_component_request_s> _register_ext_component_request_pub{
		ORB_ID(register_ext_component_request)};
	uORB::Publication<unregister_ext_component_s> _unregister_ext_component_pub{ORB_ID(unregister_ext_component)};
	uORB::Publication<setpoint_config_s> _setpoint_config_pub{ORB_ID(setpoint_config)};
	uORB::Publication<arming_check_reply_s> _arming_check_reply_pub{ORB_ID(arming_check_reply)};

	// latest inputs
	vehicle_angular_velocity_s _angular_velocity{};
	vehicle_attitude_s _attitude{};
	vehicle_local_position_s _local_position{};
	vehicle_acceleration_s _acceleration{};
	vehicle_land_detected_s _land_detected{};
	vehicle_control_mode_s _control_mode{};
	esc_status_s _esc_status{};
	actuator_motors_s _actuator_motors{};
	trajectory_setpoint_s _trajectory_setpoint{};

	// mode registration
	uint64_t _mode_request_id{0};         ///< start time, unique among the registration requests of a boot
	int8_t _arming_check_id{-1};
	int8_t _mode_id{-1};
	bool _sent_mode_registration{false};

	bool _armed{false};
	bool _mode_selected{false};        ///< nav_state is the mode of this module
	bool _mode_intended{false};        ///< the mode the user selected, also while a failsafe overrides it
	bool _actuators_killed{false};     ///< kill or lockdown of the actuators
	bool _mode_active{false};          ///< selected, armed and not killed
	ModeActivation _activation;
	SetpointOwnership _setpoint_ownership;
	bool _cycle_running{false};        ///< the cycle was entered from the measured state
	WaitTimeout _start_wait;
	bool _start_overdue{false};        ///< selected but not running for longer than the rotor speed loss window
	bool _position_updated{false};
	GyroCallbackRate _gyro_callback_rate;
	EstimatorResets _resets;

	// configuration, applied at the entry of the cycle
	ConfigLatch _config_latch;
	px4::atomic_bool _stop_refused{false};  ///< read by the shell command, which runs in another thread
	bool _parameters_valid{false};
	bool _rate_config_valid{false};
	bool _position_config_valid{false};
	bool _geometry_valid{false};
	float _position_period_s{kPositionPeriod_s};
	MeanPeriod _gyro_mean_period{kNominalGyroPeriod_s};  ///< gyro sample period at the full rate
	HoverThrustLatch _hover_thrust;
	uint64_t _last_position_sample_us{0};
	SamplePeriod _gyro_period;
	uint64_t _last_acceleration_sample_us{0};
	uint64_t _last_position_run_sample_us{0};

	// rotor speed measurement
	MeasuredRotor _measured_rotor;
	MeasuredRotor::Result _rotor{};
	RotorSpeedReadiness _rotor_readiness;

	NotReady _not_ready{NotReady::AngularVelocityStale};
	NotReady _latched_not_ready{NotReady::None};
	hrt_abstime _last_status_us{0};

	IndiControlCycle _cycle;
	ActuatorEffectivenessMultirotor _effectiveness{this};

	perf_counter_t _loop_perf{perf_alloc(PC_ELAPSED, MODULE_NAME": cycle")};

	DEFINE_PARAMETERS(
		(ParamFloat<px4::params::MC_INDI_G1_R>) _param_mc_indi_g1_r,
		(ParamFloat<px4::params::MC_INDI_G1_P>) _param_mc_indi_g1_p,
		(ParamFloat<px4::params::MC_INDI_G1_Y>) _param_mc_indi_g1_y,
		(ParamFloat<px4::params::MC_INDI_G2_Y>) _param_mc_indi_g2_y,
		(ParamFloat<px4::params::MC_INDI_K_R>) _param_mc_indi_k_r,
		(ParamFloat<px4::params::MC_INDI_K_P>) _param_mc_indi_k_p,
		(ParamFloat<px4::params::MC_INDI_K_Y>) _param_mc_indi_k_y,
		(ParamFloat<px4::params::MC_INDI_ACT_TC>) _param_mc_indi_act_tc,
		(ParamFloat<px4::params::MC_INDI_ACT_BLD>) _param_mc_indi_act_bld,
		(ParamFloat<px4::params::MC_INDI_LEAD>) _param_mc_indi_lead,
		(ParamFloat<px4::params::MC_INDI_DELAY>) _param_mc_indi_delay,
		(ParamFloat<px4::params::MC_INDI_ERPM_DLY>) _param_mc_indi_erpm_dly,
		(ParamFloat<px4::params::MC_INDI_YAW_CUT>) _param_mc_indi_yaw_cut,
		(ParamFloat<px4::params::MC_INDI_ROLL_P>) _param_mc_indi_roll_p,
		(ParamFloat<px4::params::MC_INDI_PITCH_P>) _param_mc_indi_pitch_p,
		(ParamFloat<px4::params::MC_INDI_YAW_P>) _param_mc_indi_yaw_p,
		(ParamFloat<px4::params::MC_INDI_YAW_WT>) _param_mc_indi_yaw_wt,
		(ParamFloat<px4::params::MC_INDI_XY_P>) _param_mc_indi_xy_p,
		(ParamFloat<px4::params::MC_INDI_XY_VP>) _param_mc_indi_xy_vp,
		(ParamFloat<px4::params::MC_INDI_XY_VI_Z>) _param_mc_indi_xy_vi_z,
		(ParamFloat<px4::params::MC_INDI_Z_P>) _param_mc_indi_z_p,
		(ParamFloat<px4::params::MC_INDI_Z_VP>) _param_mc_indi_z_vp,
		(ParamFloat<px4::params::MPC_XY_VEL_MAX>) _param_mpc_xy_vel_max,
		(ParamFloat<px4::params::MPC_Z_VEL_MAX_UP>) _param_mpc_z_vel_max_up,
		(ParamFloat<px4::params::MPC_Z_VEL_MAX_DN>) _param_mpc_z_vel_max_dn,
		(ParamFloat<px4::params::MPC_TILTMAX_AIR>) _param_mpc_tiltmax_air,
		(ParamFloat<px4::params::MC_ROLLRATE_MAX>) _param_mc_rollrate_max,
		(ParamFloat<px4::params::MC_REF_W_N>) _param_mc_ref_w_n,
		(ParamFloat<px4::params::MC_REF_FF>) _param_mc_ref_ff,
		(ParamFloat<px4::params::MC_REF_FF_MAX>) _param_mc_ref_ff_max,
		(ParamFloat<px4::params::MC_PITCHRATE_MAX>) _param_mc_pitchrate_max,
		(ParamFloat<px4::params::MC_YAWRATE_MAX>) _param_mc_yawrate_max,
		(ParamFloat<px4::params::MPC_THR_MIN>) _param_mpc_thr_min,
		(ParamFloat<px4::params::MPC_MANTHR_MIN>) _param_mpc_manthr_min,
		(ParamFloat<px4::params::MPC_THR_MAX>) _param_mpc_thr_max,
		(ParamFloat<px4::params::MPC_THR_XY_MARG>) _param_mpc_thr_xy_marg,
		(ParamFloat<px4::params::MPC_THR_HOVER>) _param_mpc_thr_hover,
		(ParamFloat<px4::params::LNDMC_Z_VEL_MAX>) _param_lndmc_z_vel_max,
		(ParamFloat<px4::params::MC_INDI_POS_LPF>) _param_mc_indi_pos_lpf,
		(ParamFloat<px4::params::MC_INDI_POS_DLY>) _param_mc_indi_pos_dly,
		(ParamFloat<px4::params::MC_INDI_POS_TB>) _param_mc_indi_pos_tb,
		(ParamFloat<px4::params::MC_INDI_ENT_JERK>) _param_mc_indi_ent_jerk,
		(ParamFloat<px4::params::MC_INDI_W_MAX>) _param_mc_indi_w_max,
		(ParamFloat<px4::params::MC_INDI_FRZ_T>) _param_mc_indi_frz_t,
		(ParamFloat<px4::params::MC_INDI_GAIN_TC>) _param_mc_indi_gain_tc,
		(ParamInt<px4::params::IMU_GYRO_RATEMAX>) _param_imu_gyro_ratemax,
		(ParamFloat<px4::params::IMU_GYRO_CUTOFF>) _param_imu_gyro_cutoff,
		(ParamFloat<px4::params::IMU_DGYRO_CUTOFF>) _param_imu_dgyro_cutoff,
		(ParamFloat<px4::params::THR_MDL_FAC>) _param_thr_mdl_fac,
		(ParamInt<px4::params::CA_R_REV>) _param_ca_r_rev
	)
};

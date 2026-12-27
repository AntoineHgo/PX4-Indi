/****************************************************************************
 *
 *   Copyright (c) 2023 PX4 Development Team. All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 *
 * 1. Redistributions of source code must retain the above copyright
 *	notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *	notice, this list of conditions and the following disclaimer in
 *	the documentation and/or other materials provided with the
 *	distribution.
 * 3. Neither the name PX4 nor the names of its contributors may be
 *	used to endorse or promote products derived from this software
 *	without specific prior written permission.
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

#include "GZMixingInterfaceESC.hpp"
#include <lib/mathlib/mathlib.h>

bool GZMixingInterfaceESC::init(const std::string &world_name, const std::string &model_name)
{
	pthread_mutex_init(&_node_mutex, nullptr);

	if (_esc_feedback >= 1) {
		// Rotor speed feedback from the JointStatePublisher system of the model: /world/default/model/x500_0/joint_state
		std::string joint_state_topic = "/world/" + world_name + "/model/" + model_name + "/joint_state";

		if (!_node.Subscribe(joint_state_topic, &GZMixingInterfaceESC::jointStateCallback, this)) {
			PX4_ERR("failed to subscribe to %s", joint_state_topic.c_str());
			return false;
		}
	}

	// ESC feedback: /x500/command/motor_speed
	std::string motor_speed_topic = "/" + model_name + "/command/motor_speed";

	if (!_node.Subscribe(motor_speed_topic, &GZMixingInterfaceESC::motorSpeedCallback, this)) {
		PX4_ERR("failed to subscribe to %s", motor_speed_topic.c_str());
		return false;
	}

	// output eg /X500/command/motor_speed
	std::string actuator_topic = "/" + model_name + "/command/motor_speed";
	_actuators_pub = _node.Advertise<gz::msgs::Actuators>(actuator_topic);

	if (!_actuators_pub.Valid()) {
		PX4_ERR("failed to advertise %s", actuator_topic.c_str());
		return false;
	}

	_esc_status_pub.advertise();

	if (_esc_feedback == 2) {
		_esc_truth_pub.advertise(); // after the telemetry instance: instance 1
	}

	PX4_INFO("SIM_GZ_DLY_ACT requested %u us (%s), applied = requested rounded up to the ESC output period (logged at first release)",
		 (unsigned)_act_delay_us, _act_delay_us == 0 ? "bypassed" : "delay line active");

	ScheduleNow();

	return true;
}

bool GZMixingInterfaceESC::updateOutputs(float outputs[MAX_ACTUATORS], unsigned num_outputs, unsigned num_control_groups_updated)
{
	unsigned active_output_count = 0;

	for (unsigned i = 0; i < num_outputs; i++) {
		if (_mixing_output.isFunctionSet(i)) {
			active_output_count++;

		} else {
			break;
		}
	}

	// Signed non-motor channels (SIM_GZ_EC_SIGNED): send reverse as a negative value,
	// mirroring the UAVCAN ESC driver.
	for (unsigned i = 0; i < active_output_count; i++) {
		// Encode reversible outputs above the disarmed value.
		if ((_signed_mask & (1u << i)) && !_mixing_output.isMotor(i)
		    && outputs[i] > (float)_mixing_output.disarmedValue(i)) {
			const float min_i = (float)_mixing_output.minValue(i);
			const float max_i = (float)_mixing_output.maxValue(i);
			outputs[i] = math::interpolate(outputs[i], min_i, max_i, -max_i, max_i);
		}
	}

	if (active_output_count > 0) {
		gz::msgs::Actuators rotor_velocity_message;

		auto *vel = rotor_velocity_message.mutable_velocity();
		vel->Clear();
		vel->Reserve(active_output_count);

		for (unsigned i = 0; i < active_output_count; ++i) {
			const float scale = _mixing_output.isMotor(i) ? _motor_speed_scale : 1.f;
			vel->Add(static_cast<double>(outputs[i] * scale));
		}

		if (_actuators_pub.Valid()) {
			if (_act_delay_us == 0) {
				return _actuators_pub.Publish(rotor_velocity_message);
			}

			return publishDelayed(rotor_velocity_message);
		}
	}

	return false;
}

bool GZMixingInterfaceESC::publishDelayed(const gz::msgs::Actuators &msg)
{
	// Called from updateOutputs() with _node_mutex held. Time base: hrt_absolute_time() (slaved to the gz clock).
	const uint64_t now = hrt_absolute_time();

	if (_act_delay_n >= ACT_DELAY_LEN) {
		// Never silent: drop the oldest entry, count it
		_act_delay_head = (_act_delay_head + 1) % ACT_DELAY_LEN;
		_act_delay_n--;

		if (++_act_overflow == 1) {
			PX4_WARN("SIM_GZ_DLY_ACT ring overflow (%d entries), oldest command dropped", ACT_DELAY_LEN);
		}
	}

	ActDelayEntry &e = _act_delay[(_act_delay_head + _act_delay_n) % ACT_DELAY_LEN];
	e.t_in = now;
	e.count = math::min((unsigned)msg.velocity_size(), (unsigned)MAX_ACTUATORS);

	for (unsigned i = 0; i < e.count; i++) {
		e.vel[i] = msg.velocity(i);
	}

	_act_delay_n++;

	// Release: newest entry that is due, older due entries are dropped (the gz side keeps only the last command)
	int due = 0;

	while (due < _act_delay_n
	       && now >= _act_delay[(_act_delay_head + due) % ACT_DELAY_LEN].t_in + _act_delay_us) {
		due++;
	}

	if (due == 0) {
		return true; // nothing due yet, not an error
	}

	const ActDelayEntry &out = _act_delay[(_act_delay_head + due - 1) % ACT_DELAY_LEN];

	if (due > 1) {
		if (_act_dropped == 0) {
			PX4_INFO("SIM_GZ_DLY_ACT: output calls irregular, due commands skipped (counted, latest wins)");
		}

		_act_dropped += due - 1;
		_act_stat_drops += due - 1;
	}

	const uint64_t age = now - out.t_in;

	if (!_act_first_logged) {
		_act_first_logged = true;
		PX4_INFO("SIM_GZ_DLY_ACT applied %u us for requested %u us (first release)",
			 (unsigned)age, (unsigned)_act_delay_us);
	}

	_act_stat_n++;
	_act_stat_age_sum += age;
	_act_stat_age_min = math::min(_act_stat_age_min, age);
	_act_stat_age_max = math::max(_act_stat_age_max, age);

	if (_act_stat_n >= ACT_STAT_WINDOW) {
		PX4_INFO("SIM_GZ_DLY_ACT window t=%llu us: releases %u, age min %u mean %u max %u us, skipped %u",
			 (unsigned long long)now, (unsigned)_act_stat_n, (unsigned)_act_stat_age_min,
			 (unsigned)(_act_stat_age_sum / _act_stat_n), (unsigned)_act_stat_age_max, (unsigned)_act_stat_drops);
		_act_stat_n = 0;
		_act_stat_drops = 0;
		_act_stat_age_min = UINT64_MAX;
		_act_stat_age_max = 0;
		_act_stat_age_sum = 0;
	}

	gz::msgs::Actuators delayed;
	auto *vel = delayed.mutable_velocity();
	vel->Reserve(out.count);

	for (unsigned i = 0; i < out.count; i++) {
		vel->Add(out.vel[i]);
	}

	_act_delay_head = (_act_delay_head + due) % ACT_DELAY_LEN;
	_act_delay_n -= due;

	return _actuators_pub.Publish(delayed);
}

void GZMixingInterfaceESC::Run()
{
	pthread_mutex_lock(&_node_mutex);
	_mixing_output.update();
	_mixing_output.updateSubscriptions(false);
	pthread_mutex_unlock(&_node_mutex);
}

void GZMixingInterfaceESC::motorSpeedCallback(const gz::msgs::Actuators &actuators)
{
	if (hrt_absolute_time() == 0) {
		return;
	}

	pthread_mutex_lock(&_node_mutex);

	esc_status_s esc_status{};
	int limited_escs = math::min(actuators.velocity_size(), (int)esc_status_s::CONNECTED_ESC_MAX);
	esc_status.esc_count = limited_escs;

	if (_esc_feedback == 2) {
		// consumers read esc_errorcount as failed telemetry frames only for DShot
		esc_status.esc_connectiontype = esc_status_s::ESC_CONNECTION_TYPE_DSHOT;
	}

	for (int i = 0; i < limited_escs; i++) {
		esc_status.esc[i].timestamp = hrt_absolute_time();

		if (_esc_feedback == 1) {
			// Zero until the first joint state arrives
			esc_status.esc[i].esc_rpm = _rotor_rpm_valid ? (int32_t)roundf(_rotor_rpm[i]) : 0;

		} else if (_esc_feedback == 2) {
			// The reply to the previous frame is read with this one: one output period of latency
			const bool lost = (_erpm_loss_mask & (1u << i)) != 0;

			const bool frozen = (_erpm_frz_mask & (1u << i)) != 0;

			if (frozen) {
				// Valid frames that all carry the same value: held rpm, fresh timestamp, no error count

			} else if (lost || (_erpm_drop_probability > 0.f && uniformRandom() < _erpm_drop_probability)) {
				// CRC failure: the driver keeps returning the last good value with a fresh timestamp
				_erpm_errors[i]++;

			} else {
				_erpm_last_rpm[i] = erpmTelemetry(_erpm_reply_rpm[i]);
			}

			esc_status.esc[i].esc_rpm = _erpm_last_rpm[i];
			esc_status.esc[i].esc_errorcount = _erpm_errors[i];
			// SIM_GZ_ERPM_LAT extra frames of latency: delay line ahead of the one-frame reply
			_erpm_delay[_erpm_delay_idx][i] = _rotor_rpm_valid ? _rotor_rpm[i] : 0.f;
			_erpm_reply_rpm[i] = _erpm_delay[(_erpm_delay_idx + ERPM_DELAY_LEN - _erpm_latency) % ERPM_DELAY_LEN][i];

		} else {
			// the motor speed command is in rad/s
			esc_status.esc[i].esc_rpm = (int32_t)roundf((float)actuators.velocity(i) * 60.f / (2.f * M_PI_F));
		}

		esc_status.esc[i].esc_temperature = 50.f; // arbitrary, fixed ESC temperature
		esc_status.esc_online_flags |= 1 << i;
		esc_status.esc[i].actuator_function = (uint8_t)_mixing_output.outputFunction(i);

		// This is a race condition with the failure detector, for smaller models it always resolves before
		// the failure detector runs, but for larger models (with more than 8 ESCs) the failure detector
		// can run before the velocity of some escs is set > 0. To mitigate this, if one esc has a velocity > 0,
		// we assume all escs are armed.
		if (actuators.velocity(i) > 0) {
			esc_status.esc_armed_flags = (1 << limited_escs) - 1;
		}
	}

	if (_esc_feedback == 2) {
		_erpm_delay_idx = (_erpm_delay_idx + 1) % ERPM_DELAY_LEN;
	}

	if (esc_status.esc_count > 0) {
		esc_status.timestamp = hrt_absolute_time();
		esc_status.counter = ++_esc_status_counter;
		_failure_config.update();
		_esc_status_pub.publish(failure_injection::process_esc(_failure_config, esc_status));

		if (_esc_feedback == 2) {
			// Same report with the true rotor speed at this output instant, no telemetry model or failure
			esc_status_s truth = esc_status;

			for (int i = 0; i < limited_escs; i++) {
				truth.esc[i].esc_rpm = _rotor_rpm_valid ? (int32_t)roundf(_rotor_rpm[i]) : 0;
				truth.esc[i].esc_errorcount = 0;
			}

			_esc_truth_pub.publish(truth);
		}
	}

	pthread_mutex_unlock(&_node_mutex);
}

void GZMixingInterfaceESC::jointStateCallback(const gz::msgs::Model &model)
{
	pthread_mutex_lock(&_node_mutex);

	for (int j = 0; j < model.joint_size(); j++) {
		const gz::msgs::Joint &joint = model.joint(j);
		unsigned index = 0;

		// Rotor joints are named rotor_<motor number>_joint
		if (sscanf(joint.name().c_str(), "rotor_%u_joint", &index) == 1 && index < esc_status_s::CONNECTED_ESC_MAX) {
			const float rotor_velocity = fabsf((float)joint.axis1().velocity()) * ROTOR_VELOCITY_SLOWDOWN_SIM; // [rad/s]
			_rotor_rpm[index] = rotor_velocity * 60.f / (2.f * M_PI_F);
			_rotor_rpm_valid = true;
		}
	}

	pthread_mutex_unlock(&_node_mutex);
}

int32_t GZMixingInterfaceESC::erpmTelemetry(float rotor_rpm) const
{
	const int32_t pole_pairs = _erpm_poles / 2;
	const float erpm = rotor_rpm * pole_pairs;

	if (erpm < 1.f) {
		return 0;
	}

	// AM32 sends the electrical period in us as a 9-bit mantissa shifted by a 3-bit exponent
	uint32_t period_us = math::min((uint32_t)roundf(60e6f / erpm), (uint32_t)(0x1FF << 7));
	uint32_t exponent = 0;

	while (period_us > 0x1FF) {
		period_us >>= 1;
		exponent++;
	}

	const uint32_t period = period_us << exponent;

	if (period == 0) {
		return 0;
	}

	// PX4 dshot.c decode: eRPM / 100, rounded; DShot.cpp: rpm = eRPM / pole pairs, integer division
	const int32_t erpm_100 = (int32_t)((1000000u * 60u / 100u + period / 2u) / period);
	return (erpm_100 * 100) / pole_pairs;
}

float GZMixingInterfaceESC::uniformRandom()
{
	// xorshift32
	_random_state ^= _random_state << 13;
	_random_state ^= _random_state >> 17;
	_random_state ^= _random_state << 5;
	return (float)(_random_state >> 8) / (float)(1u << 24);
}

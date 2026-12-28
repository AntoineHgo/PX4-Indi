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

#include <gtest/gtest.h>
#include <IndiRateControl.hpp>

#include <cmath>
#include <complex>
#include <vector>
#include <limits>

using namespace matrix;

namespace
{

constexpr float kDt = 0.0025f;
constexpr float kG1True = 100.f;
constexpr float kActuatorTc = 0.02f;

/**
 * Roll axis plant: first order actuator, rigid body, measured angular acceleration
 * filtered like PX4's gyro derivative (LPF2p then alpha filter).
 */
class RollPlant
{
public:
	RollPlant()
	{
		_lpf.set_cutoff_frequency(1.f / kDt, 40.f);
		_alpha.setCutoffFreq(1.f / kDt, 20.f);
	}

	/// apply the command for one cycle, returns the torque the allocator actually used
	void step(float torque_applied, float disturbance)
	{
		_torque += (1.f - expf(-kDt / kActuatorTc)) * (torque_applied - _torque);
		const float accel = kG1True * _torque + disturbance;
		_accel_f = _alpha.update(_lpf.apply(accel));
		_rate += accel * kDt;
	}

	float rate() const { return _rate; }
	float accelFiltered() const { return _accel_f; }

private:
	math::LowPassFilter2p<float> _lpf;
	AlphaFilter<float> _alpha;
	float _torque{0.f};
	float _accel_f{0.f};
	float _rate{0.f};
};

IndiRateControl makeController()
{
	IndiRateControl ctrl;
	ctrl.setGainK(Vector3f(20.f, 20.f, 20.f));
	ctrl.setG1(Vector3f(kG1True, kG1True, kG1True));
	ctrl.setG2Yaw(0.f);
	ctrl.setActuatorTimeConstant(kActuatorTc);
	ctrl.setFilterCutoffs(40.f, 20.f);
	ctrl.setDelaySamples(0);
	ctrl.setLeadScale(0.f); // the rate lead has dedicated tests
	return ctrl;
}

/// torque base of the last cycle: the command less the increment, valid while the command is not saturated
Vector3f torqueBase(const IndiRateControl &ctrl, const Vector3f &command)
{
	return command - ctrl.getTorqueIncrement();
}

/// filtered measured torque in flight: the base itself if the law uses the measurement without a blend,
/// otherwise the base less the blend
Vector3f measuredTorque(const IndiRateControl &ctrl, const Vector3f &command)
{
	const Vector3f base = torqueBase(ctrl, command);
	return ctrl.measurementInUse() ? base : Vector3f(base - ctrl.getActuatorBlend());
}

} // namespace

TEST(IndiRateControlTest, ZeroInputsGiveExactlyZero)
{
	IndiRateControl ctrl = makeController();
	ctrl.reset();

	for (int i = 0; i < 400; i++) {
		const Vector3f torque = ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);
		EXPECT_EQ(torque, Vector3f());
	}

	EXPECT_FALSE(ctrl.getFault());
}

TEST(IndiRateControlTest, RateStepResponse)
{
	IndiRateControl ctrl = makeController();
	RollPlant plant;
	float command = 0.f;
	float max_rate = 0.f;
	bool reached = false;

	for (int i = 0; i < 400; i++) { // 1 s
		const float t = i * kDt;
		const Vector3f torque = ctrl.update(Vector3f(plant.rate(), 0.f, 0.f), Vector3f(1.f, 0.f, 0.f),
						    Vector3f(plant.accelFiltered(), 0.f, 0.f), Vector3f(command, 0.f, 0.f), kDt, false);
		command = torque(0);
		plant.step(command, 0.f);

		max_rate = fmaxf(max_rate, plant.rate());

		if ((t <= 0.5f) && (plant.rate() > 0.95f)) {
			reached = true;
		}

		ASSERT_TRUE(std::isfinite(plant.rate()));
		ASSERT_LE(fabsf(command), 1.f);
	}

	EXPECT_TRUE(reached);
	EXPECT_LT(max_rate, 1.2f); // overshoot < 20 %
	EXPECT_NEAR(plant.rate(), 1.f, 0.05f);
}

TEST(IndiRateControlTest, ConstantDisturbanceRejectedWithoutIntegrator)
{
	IndiRateControl ctrl = makeController();
	RollPlant plant;
	float command = 0.f;

	for (int i = 0; i < 800; i++) { // 2 s
		const Vector3f torque = ctrl.update(Vector3f(plant.rate(), 0.f, 0.f), Vector3f(),
						    Vector3f(plant.accelFiltered(), 0.f, 0.f), Vector3f(command, 0.f, 0.f), kDt, false);
		command = torque(0);
		plant.step(command, -30.f);
		ASSERT_TRUE(std::isfinite(plant.rate()));
	}

	EXPECT_LT(fabsf(plant.rate()), 0.05f);
}

TEST(IndiRateControlTest, SaturatedAllocatorDoesNotWindUp)
{
	IndiRateControl ctrl = makeController();
	RollPlant plant;
	float command = 0.f;
	float allocated = 0.f;

	const int saturated_steps = 800;  // 2 s
	const int release_steps = 400;    // 1 s

	for (int i = 0; i < saturated_steps + release_steps; i++) {
		const bool saturated = i < saturated_steps;
		const float rate_sp = saturated ? 20.f : 0.f;

		const Vector3f torque = ctrl.update(Vector3f(plant.rate(), 0.f, 0.f), Vector3f(rate_sp, 0.f, 0.f),
						    Vector3f(plant.accelFiltered(), 0.f, 0.f), Vector3f(allocated, 0.f, 0.f), kDt, false);
		command = torque(0);

		ASSERT_LE(fabsf(command), 1.f);
		ASSERT_TRUE(std::isfinite(command));

		// the allocator limits the roll torque while saturated, then the limit is lifted
		allocated = saturated ? math::constrain(command, -0.05f, 0.05f) : command;
		plant.step(allocated, 0.f);
		ASSERT_TRUE(std::isfinite(plant.rate()));
	}

	EXPECT_LT(fabsf(plant.rate()), 0.05f);
}

TEST(IndiRateControlTest, LandedHasNoTorqueIncrement)
{
	IndiRateControl landed = makeController();
	IndiRateControl flying = makeController();
	Vector3f torque_landed;
	Vector3f torque_flying;

	for (int i = 0; i < 400; i++) { // 1 s, constant error 0.5 rad/s on every axis, no measured acceleration
		const Vector3f rate_sp(0.5f, 0.5f, 0.5f);
		torque_landed = landed.update(Vector3f(), rate_sp, Vector3f(), Vector3f(), kDt, true);
		torque_flying = flying.update(Vector3f(), rate_sp, Vector3f(), Vector3f(), kDt, false);

		EXPECT_EQ(torque_landed, Vector3f());
		EXPECT_EQ(landed.getTorqueIncrement(), Vector3f());
		EXPECT_EQ(torqueBase(landed, torque_landed), Vector3f());

		// nu = 20 * 0.5 = 10 rad/s^2, increment = 10 / 100 on roll and pitch, the yaw increment is of the same sign
		EXPECT_GT(flying.getTorqueIncrement()(0), 0.05f);
		EXPECT_GT(flying.getTorqueIncrement()(1), 0.05f);
		EXPECT_GT(flying.getTorqueIncrement()(2), 0.f);
	}

	EXPECT_NEAR(torque_flying(0), 0.1f, 1e-3f);
	EXPECT_NEAR(torque_flying(1), 0.1f, 1e-3f);
	EXPECT_GT(torque_flying(2), 0.f);
}

TEST(IndiRateControlTest, InvalidInputsHoldLastOutputAndFault)
{
	const float nan = std::numeric_limits<float>::quiet_NaN();
	const float inf = std::numeric_limits<float>::infinity();
	const Vector3f rate(0.1f, 0.2f, 0.3f);
	const Vector3f rate_sp(1.f, 1.f, 1.f);
	const Vector3f accel(1.f, 2.f, 3.f);
	const Vector3f prev(0.1f, 0.1f, 0.1f);
	const Vector3f bad(0.f, nan, 0.f);

	IndiRateControl ctrl = makeController();

	// warm up so that a reset is observable
	Vector3f valid;

	for (int i = 0; i < 20; i++) {
		valid = ctrl.update(rate, rate_sp, accel, prev, kDt, false);
	}

	EXPECT_FALSE(ctrl.getFault());
	EXPECT_NE(valid, Vector3f());

	struct Case {
		Vector3f rate, rate_sp, accel, prev;
		float dt;
	};
	const Case cases[] = {
		{bad, rate_sp, accel, prev, kDt},
		{rate, bad, accel, prev, kDt},
		{rate, rate_sp, bad, prev, kDt},
		{rate, rate_sp, accel, bad, kDt},
		{rate, rate_sp, accel, prev, nan},
		{rate, rate_sp, accel, prev, inf},
		{rate, rate_sp, accel, prev, 0.f},
		{rate, rate_sp, accel, prev, 0.0001f},
		{rate, rate_sp, accel, prev, 0.05f},
		{rate, rate_sp, accel, prev, -kDt},
		{Vector3f(inf, 0.f, 0.f), rate_sp, accel, prev, kDt},
	};

	IndiRateControl clean = makeController(); // same valid samples, never sees a bad one

	for (int i = 0; i < 20; i++) {
		clean.update(rate, rate_sp, accel, prev, kDt, false);
	}

	for (const Case &c : cases) {
		// a single bad sample holds the last valid output and leaves the states untouched
		const Vector3f out = ctrl.update(c.rate, c.rate_sp, c.accel, c.prev, c.dt, false);
		EXPECT_EQ(out, valid);
		EXPECT_TRUE(ctrl.getFault());

		// the next valid call works and clears the fault
		valid = ctrl.update(rate, rate_sp, accel, prev, kDt, false);
		EXPECT_EQ(valid, clean.update(rate, rate_sp, accel, prev, kDt, false));
		EXPECT_FALSE(ctrl.getFault());
		EXPECT_TRUE(valid.isAllFinite());
		EXPECT_GT(fabsf(valid(0)), 0.f);
	}

	// invalid effectiveness, consecutive rejected cycles: held output, then zero torque from reset states
	int rejected = 0;

	for (int axis = 0; axis < 3; axis++) {
		for (const float g1_bad : {0.f, 0.0005f, -5.f, nan}) {
			Vector3f g1(kG1True, kG1True, kG1True);
			g1(axis) = g1_bad;
			ctrl.setG1(g1);
			const Vector3f out = ctrl.update(rate, rate_sp, accel, prev, kDt, false);
			EXPECT_EQ(out, (rejected < IndiRateControl::kFaultHoldCycles) ? valid : Vector3f());
			EXPECT_TRUE(ctrl.getFault());
			rejected++;
		}
	}


	ctrl.setG1(Vector3f(kG1True, kG1True, kG1True));
	const Vector3f recovered = ctrl.update(rate, rate_sp, accel, prev, kDt, false);
	EXPECT_FALSE(ctrl.getFault());
	EXPECT_TRUE(recovered.isAllFinite());
	EXPECT_NE(recovered, Vector3f());
	IndiRateControl fresh = makeController();
	EXPECT_EQ(recovered, fresh.update(rate, rate_sp, accel, prev, kDt, false)); // the states were reset
}

TEST(IndiRateControlTest, YawWithoutSpinUpMatchesRollPitchForm)
{
	IndiRateControl ctrl = makeController();
	ctrl.setG2Yaw(0.f);

	// identical per axis inputs, so every axis must give the same output
	float command = 0.f;

	for (int i = 0; i < 400; i++) {
		const float t = i * kDt;
		const float rate = 0.8f * sinf(6.f * t);
		const float rate_sp = (i % 100 < 50) ? 1.f : -0.5f;
		const float accel = 4.8f * cosf(6.f * t) * 6.f * 0.2f;
		const Vector3f out = ctrl.update(Vector3f(rate, rate, rate), Vector3f(rate_sp, rate_sp, rate_sp),
						 Vector3f(accel, accel, accel), Vector3f(command, command, command), kDt, false);
		EXPECT_EQ(out(2), out(0));
		EXPECT_EQ(out(1), out(0));
		command = out(0);
	}
}

TEST(IndiRateControlTest, YawSpinUpTermChangesYawOnly)
{
	IndiRateControl with_g2 = makeController();
	with_g2.setG2Yaw(2.f);
	IndiRateControl without_g2 = makeController();

	bool yaw_differs = false;
	float command = 0.f;

	for (int i = 0; i < 200; i++) {
		const float rate_sp = (i < 100) ? 1.f : 0.f;
		const Vector3f in_rate(0.f, 0.f, 0.f);
		const Vector3f sp(rate_sp, rate_sp, rate_sp);
		const Vector3f prev(command, command, command);
		const Vector3f a = with_g2.update(in_rate, sp, Vector3f(), prev, kDt, false);
		const Vector3f b = without_g2.update(in_rate, sp, Vector3f(), prev, kDt, false);

		EXPECT_EQ(a(0), b(0));
		EXPECT_EQ(a(1), b(1));
		EXPECT_TRUE(a.isAllFinite());

		if (fabsf(a(2) - b(2)) > 1e-6f) {
			yaw_differs = true;
		}

		command = b(0);
	}

	EXPECT_TRUE(yaw_differs);
}

TEST(IndiRateControlTest, SampleRateChangeRedesignsFiltersWithoutTransient)
{
	IndiRateControl ctrl = makeController();
	const Vector3f prev(0.3f, 0.3f, 0.3f);
	Vector3f out;

	// settle at 400 Hz with a constant allocated torque and matching acceleration
	for (int i = 0; i < 800; i++) {
		out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false);
	}

	EXPECT_NEAR(torqueBase(ctrl, out)(0), 0.3f, 1e-3f);

	// switch to 200 Hz, the filtered torque must stay at the settled value
	out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, 0.005f, false);
	EXPECT_NEAR(torqueBase(ctrl, out)(0), 0.3f, 1e-3f);
	EXPECT_FALSE(ctrl.getFault());
}

TEST(IndiRateControlTest, DtJitterWithRampingTorqueKeepsOutputContinuous)
{
	// +-20 % dt jitter (hardware gyro publication) while the allocated torque ramps: the design rate is
	// low-passed, so t_f keeps its group delay instead of jumping to the actuator model state
	IndiRateControl ctrl = makeController();
	constexpr float kRampPerS = 2.f;
	float t = 0.f;
	float t_f_prev = 0.f;
	float max_step = 0.f;

	for (int i = 0; i < 400; i++) {
		const float dt = (i % 2 == 0) ? 1.2f * kDt : 0.8f * kDt;
		t += dt;
		const float torque = math::min(kRampPerS * t, 0.8f);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(torque, torque, torque), dt, false);
		const float t_f = torqueBase(ctrl, out)(0);

		if (i > 0) {
			max_step = math::max(max_step, fabsf(t_f - t_f_prev));
		}

		t_f_prev = t_f;
		EXPECT_FALSE(ctrl.getFault());
	}

	// a reset of t_f to the model state jumps by ramp x filter delay (~0.025); the ramp alone moves
	// t_f by at most kRampPerS * 1.2 kDt = 0.006 per cycle
	EXPECT_LT(max_step, 1.5f * kRampPerS * 1.2f * kDt);
	EXPECT_NEAR(t_f_prev, 0.8f, 1e-2f);
}

TEST(IndiRateControlTest, PassThroughFiltersAndDelay)
{
	IndiRateControl ctrl = makeController();
	ctrl.setFilterCutoffs(0.f, 0.f); // both filters pass-through
	ctrl.setActuatorTimeConstant(0.001f);
	ctrl.setDelaySamples(2);

	const Vector3f prev(0.5f, 0.5f, 0.5f);

	// with tc = 1 ms and dt = 2.5 ms the actuator model moves 91 % per step, the delay holds the output back
	EXPECT_EQ(ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false), Vector3f());
	EXPECT_EQ(ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false), Vector3f());
	EXPECT_GT(ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false)(0), 0.4f);

	// out of range delay is clamped to 4
	ctrl.setDelaySamples(100);
	ctrl.reset();

	for (int i = 0; i < 4; i++) {
		EXPECT_EQ(ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false), Vector3f());
	}

	EXPECT_GT(ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false)(0), 0.4f);
}

namespace
{

constexpr float kDtYaw = 0.004f; // 250 Hz

/// small linear congruential generator, uniform in [-1, 1)
class Lcg
{
public:
	float next()
	{
		_state = _state * 1664525u + 1013904223u;
		return static_cast<float>(_state >> 8) / 8388608.f - 1.f;
	}

private:
	uint32_t _state{12345u};
};

/// Run a noisy closed loop on all axes and return the std of the yaw torque increment.
/// out_roll_pitch receives the sum of the roll and pitch outputs, for equality checks.
float runYawNoise(IndiRateControl &ctrl, float &out_roll_pitch)
{
	Lcg noise_r;
	Lcg noise_p;
	Lcg noise_y;
	Vector3f command;
	float sum = 0.f;
	float sum_sq = 0.f;
	int count = 0;
	out_roll_pitch = 0.f;

	for (int i = 0; i < 1100; i++) {
		const Vector3f accel(20.f * noise_r.next(), 20.f * noise_p.next(), 20.f * noise_y.next());
		command = ctrl.update(Vector3f(), Vector3f(), accel, command, kDtYaw, false);

		if (i >= 100) { // skip the filter start-up
			const float inc = ctrl.getTorqueIncrement()(2);
			sum += inc;
			sum_sq += inc * inc;
			count++;
			out_roll_pitch += command(0) + command(1);
		}
	}

	const float mean = sum / count;
	return sqrtf(sum_sq / count - mean * mean);
}

} // namespace

TEST(IndiRateControlTest, YawCutoffZeroLeavesOutputsUnchanged)
{
	IndiRateControl untouched = makeController();
	IndiRateControl disabled = makeController();
	disabled.setYawCutoff(0.f);

	Lcg noise;
	Vector3f command_a;
	Vector3f command_b;

	for (int i = 0; i < 500; i++) {
		const float a = 10.f * noise.next();
		const float sp = (i % 100 < 50) ? 1.f : -0.5f;
		const Vector3f accel(a, -a, 0.5f * a);
		const Vector3f rate_sp(sp, sp, sp);
		command_a = untouched.update(Vector3f(), rate_sp, accel, command_a, kDtYaw, false);
		command_b = disabled.update(Vector3f(), rate_sp, accel, command_b, kDtYaw, false);

		// bit identical, and the logged feedback pair is the unfiltered one
		EXPECT_EQ(command_a, command_b);

		// increment = (K (rate_sp - rate) - a_f) / G1
		const Vector3f a_f = rate_sp * 20.f - disabled.getTorqueIncrement() * kG1True;

		for (int k = 0; k < 3; k++) {
			EXPECT_NEAR(a_f(k), accel(k), 1e-4f);
		}
	}
}

TEST(IndiRateControlTest, YawCutoffReducesYawNoiseOnly)
{
	IndiRateControl off = makeController();
	IndiRateControl on = makeController();
	on.setYawCutoff(10.f);

	float roll_pitch_off = 0.f;
	float roll_pitch_on = 0.f;
	const float std_off = runYawNoise(off, roll_pitch_off);
	const float std_on = runYawNoise(on, roll_pitch_on);

	EXPECT_GT(std_off, 0.f);
	EXPECT_LT(std_on, 0.7f * std_off);
	EXPECT_EQ(roll_pitch_on, roll_pitch_off); // roll and pitch untouched
	EXPECT_FALSE(on.getFault());
}

TEST(IndiRateControlTest, YawCutoffEnableHasNoTransient)
{
	IndiRateControl ctrl = makeController();
	const float torque = 0.3f;
	const Vector3f prev(torque, torque, torque);
	const Vector3f accel(kG1True * torque, kG1True * torque, kG1True * torque); // t_f * G1 = a_f
	Vector3f out;

	for (int i = 0; i < 1000; i++) { // settle the actuator model and the H filter
		out = ctrl.update(Vector3f(), Vector3f(), accel, prev, kDtYaw, false);
	}

	const Vector3f before = out;
	EXPECT_NEAR(torqueBase(ctrl, out)(2), torque, 1e-3f);

	ctrl.setYawCutoff(10.f);

	for (int i = 0; i < 50; i++) {
		out = ctrl.update(Vector3f(), Vector3f(), accel, prev, kDtYaw, false);
		EXPECT_NEAR(out(2), before(2), 1e-4f);
		// zero rate error: the increment is -a_f / G1
		EXPECT_NEAR(-kG1True * ctrl.getTorqueIncrement()(2), accel(2), 1e-2f);
		EXPECT_NEAR(torqueBase(ctrl, out)(2), torque, 1e-3f);
	}

	EXPECT_EQ(out(0), before(0));
	EXPECT_EQ(out(1), before(1));
}

TEST(IndiRateControlTest, YawCutoffInvalidValuesDisableFilter)
{
	const float invalid[] = {std::numeric_limits<float>::quiet_NaN(), std::numeric_limits<float>::infinity(), -5.f, 120.f};

	for (const float cutoff : invalid) { // 120 Hz is above 0.45 x the 250 Hz sample rate
		IndiRateControl reference = makeController();
		IndiRateControl ctrl = makeController();
		ctrl.setYawCutoff(cutoff);

		Lcg noise;
		Vector3f command_a;
		Vector3f command_b;

		for (int i = 0; i < 300; i++) {
			const float a = 10.f * noise.next();
			const Vector3f accel(a, a, a);
			command_a = reference.update(Vector3f(), Vector3f(1.f, 1.f, 1.f), accel, command_a, kDtYaw, false);
			command_b = ctrl.update(Vector3f(), Vector3f(1.f, 1.f, 1.f), accel, command_b, kDtYaw, false);
			EXPECT_EQ(command_a, command_b);
			EXPECT_FALSE(ctrl.getFault());
			EXPECT_TRUE(command_b.isAllFinite());
		}
	}
}

namespace
{

/// Closed loop with white noise on the measured yaw rate only. Returns the RMS of the sample to sample
/// change of the yaw output, out_roll_pitch receives the sum of the roll and pitch outputs.
float runYawRateNoise(IndiRateControl &ctrl, float &out_roll_pitch)
{
	Lcg noise;
	Vector3f command;
	float prev = 0.f;
	float sum_sq = 0.f;
	int count = 0;
	out_roll_pitch = 0.f;

	for (int i = 0; i < 1100; i++) {
		const Vector3f rate(0.f, 0.f, 0.5f * noise.next());
		command = ctrl.update(rate, Vector3f(), Vector3f(), command, kDtYaw, false);

		if (i >= 100) { // skip the filter start-up
			const float delta = command(2) - prev;
			sum_sq += delta * delta;
			count++;
			out_roll_pitch += command(0) + command(1);
		}

		prev = command(2);
	}

	return sqrtf(sum_sq / count);
}

} // namespace

TEST(IndiRateControlTest, YawRateFilterCutoffZeroLeavesOutputsUnchanged)
{
	IndiRateControl untouched = makeController();
	IndiRateControl disabled = makeController();
	disabled.setYawCutoff(0.f);

	Lcg noise;
	Vector3f command_a;
	Vector3f command_b;

	for (int i = 0; i < 500; i++) { // noisy measured rate on all axes
		const Vector3f rate(0.3f * noise.next(), 0.3f * noise.next(), 0.3f * noise.next());
		const float sp = (i % 100 < 50) ? 1.f : -0.5f;
		const Vector3f rate_sp(sp, sp, sp);
		const Vector3f accel(5.f * noise.next(), 5.f * noise.next(), 5.f * noise.next());
		command_a = untouched.update(rate, rate_sp, accel, command_a, kDtYaw, false);
		command_b = disabled.update(rate, rate_sp, accel, command_b, kDtYaw, false);

		EXPECT_EQ(command_a, command_b);
		EXPECT_EQ(untouched.getTorqueIncrement(), disabled.getTorqueIncrement());
	}
}

TEST(IndiRateControlTest, YawRateFilterReducesYawRateNoiseOnly)
{
	IndiRateControl off = makeController();
	IndiRateControl on = makeController();
	on.setYawCutoff(2.f);

	float roll_pitch_off = 0.f;
	float roll_pitch_on = 0.f;
	const float rms_off = runYawRateNoise(off, roll_pitch_off);
	const float rms_on = runYawRateNoise(on, roll_pitch_on);

	EXPECT_GT(rms_off, 0.f);
	EXPECT_LT(rms_on, rms_off / 3.f);
	EXPECT_EQ(roll_pitch_on, roll_pitch_off); // roll and pitch untouched
	EXPECT_FALSE(on.getFault());
}

TEST(IndiRateControlTest, YawRateFilterSteadyStateNuIsGainTimesError)
{
	IndiRateControl ctrl = makeController();
	ctrl.setYawCutoff(2.f);

	const float rate_sp = 1.f;
	const float rate_meas = 0.4f;
	Vector3f command;

	for (int i = 0; i < 1500; i++) { // 6 s, many filter time constants
		command = ctrl.update(Vector3f(0.f, 0.f, rate_meas), Vector3f(0.f, 0.f, rate_sp), Vector3f(), command, kDtYaw, false);
	}

	// the gain is not exposed, so compare with the unfiltered controller which gives K_Y * (r_sp - r) at once
	IndiRateControl ref = makeController();
	ref.update(Vector3f(0.f, 0.f, rate_meas), Vector3f(0.f, 0.f, rate_sp), Vector3f(), Vector3f(), kDtYaw, false);

	EXPECT_GT(ref.getTorqueIncrement()(2), 0.f);
	EXPECT_NEAR(ctrl.getTorqueIncrement()(2), ref.getTorqueIncrement()(2), 1e-4f * ref.getTorqueIncrement()(2));
}

TEST(IndiRateControlTest, YawCutoffSmoothsYawRateSetpointStep)
{
	IndiRateControl off = makeController();
	IndiRateControl on = makeController();
	on.setYawCutoff(2.f);

	Vector3f command_off;
	Vector3f command_on;
	const Vector3f rate_sp(0.f, 0.f, 1.f);

	for (int i = 0; i < 50; i++) { // settle at zero error so the filters are initialised
		command_off = off.update(Vector3f(), Vector3f(), Vector3f(), command_off, kDtYaw, false);
		command_on = on.update(Vector3f(), Vector3f(), Vector3f(), command_on, kDtYaw, false);
	}

	command_off = off.update(Vector3f(), rate_sp, Vector3f(), command_off, kDtYaw, false);
	command_on = on.update(Vector3f(), rate_sp, Vector3f(), command_on, kDtYaw, false);

	// unfiltered nu jumps to K_Y at once, the filtered one only starts to rise
	EXPECT_GT(off.getTorqueIncrement()(2), 0.f);
	EXPECT_GT(on.getTorqueIncrement()(2), 0.f);
	EXPECT_LT(on.getTorqueIncrement()(2), 0.1f * off.getTorqueIncrement()(2));
	EXPECT_EQ(on.getTorqueIncrement()(0), off.getTorqueIncrement()(0));
	EXPECT_EQ(on.getTorqueIncrement()(1), off.getTorqueIncrement()(1));

	for (int i = 0; i < 1500; i++) { // 6 s, many filter time constants
		command_off = off.update(Vector3f(), rate_sp, Vector3f(), command_off, kDtYaw, false);
		command_on = on.update(Vector3f(), rate_sp, Vector3f(), command_on, kDtYaw, false);
	}

	EXPECT_NEAR(on.getTorqueIncrement()(2), off.getTorqueIncrement()(2), 1e-3f * off.getTorqueIncrement()(2));
	EXPECT_FALSE(on.getFault());
}

TEST(IndiRateControlTest, LandedYawIncrementIsZeroWithYawCutoff)
{
	IndiRateControl ctrl = makeController();
	ctrl.setYawCutoff(2.f);
	Vector3f torque;

	for (int i = 0; i < 400; i++) { // 1 s on ground, constant yaw rate error 0.5 rad/s
		torque = ctrl.update(Vector3f(), Vector3f(0.f, 0.f, 0.5f), Vector3f(), torque, kDt, true);

		EXPECT_EQ(torque(2), 0.f);
	}

	// takeoff: the yaw filters continue from the landed values, nothing of the landed cycles is in the increment
	const Vector3f airborne = ctrl.update(Vector3f(), Vector3f(0.f, 0.f, 0.5f), Vector3f(), torque, kDt, false);
	EXPECT_NEAR(airborne(2), 0.1f, 0.01f);
}

TEST(IndiRateControlTest, LandedKeepsActuatorModelRunning)
{
	IndiRateControl ctrl = makeController();
	Vector3f torque;

	const Vector3f applied(0.1f, 0.f, 0.f);

	for (int i = 0; i < 400; i++) { // 1 s on ground, constant roll rate error 0.5 rad/s, torque of 0.1 applied
		torque = ctrl.update(Vector3f(), Vector3f(0.5f, 0.f, 0.f), Vector3f(), applied, kDt, true);
		EXPECT_EQ(torque, Vector3f());
		EXPECT_EQ(torqueBase(ctrl, torque), Vector3f());
	}

	// takeoff: the model followed the applied torque on ground, the feedback torque ramps from zero by one slew step
	// next to the increment
	const Vector3f airborne = ctrl.update(Vector3f(), Vector3f(0.5f, 0.f, 0.f), Vector3f(), applied, kDt, false);
	EXPECT_NEAR(torqueBase(ctrl, airborne)(0), 5.f * kDt, 1e-3f);
	EXPECT_NEAR(airborne(0), 0.1f + 5.f * kDt, 1e-3f); // increment nu / G1 = 20 * 0.5 / 100

	// the ramp ends after 8 cycles on the modelled torque; a model frozen on ground would still be far below it
	for (int i = 0; i < 8; i++) {
		torque = ctrl.update(Vector3f(), Vector3f(0.5f, 0.f, 0.f), Vector3f(), applied, kDt, false);
	}

	EXPECT_NEAR(torqueBase(ctrl, torque)(0), 0.1f, 1e-3f);
}

TEST(IndiRateControlTest, DelayChangeMidRunMovesOneSamplePerCycle)
{
	IndiRateControl ctrl = makeController();
	ctrl.setFilterCutoffs(0.f, 0.f); // pass-through, so t_f is the delayed actuator model output
	ctrl.setActuatorTimeConstant(0.001f);

	// applied torque ramps up by 0.002 per cycle; with tc = 1 ms the model tracks it within one ramp step
	const float slope = 0.002f;
	Vector3f prev;
	float t_f_last = 0.f;

	for (int i = 0; i < 40; i++) {
		prev = Vector3f(slope * i, 0.f, 0.f);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false);
		t_f_last = torqueBase(ctrl, out)(0);
	}

	// 0 -> 4 in flight: t_f holds for 4 cycles instead of jumping back 4 cycles of history
	ctrl.setDelaySamples(4);

	for (int i = 40; i < 50; i++) {
		prev = Vector3f(slope * i, 0.f, 0.f);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false);
		const float t_f = torqueBase(ctrl, out)(0);
		EXPECT_GE(t_f, t_f_last - 1e-6f);
		EXPECT_LE(t_f - t_f_last, slope + 1e-4f);
		t_f_last = t_f;
	}

	// 4 -> 0: one skipped sample per cycle, never a jump of the whole delay
	ctrl.setDelaySamples(0);

	for (int i = 50; i < 60; i++) {
		prev = Vector3f(slope * i, 0.f, 0.f);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), prev, kDt, false);
		const float t_f = torqueBase(ctrl, out)(0);
		EXPECT_GE(t_f, t_f_last - 1e-6f);
		EXPECT_LE(t_f - t_f_last, 2.f * slope + 1e-4f);
		t_f_last = t_f;
	}

	// settled at delay 0: the model output trails the applied torque by less than one ramp step
	EXPECT_NEAR(t_f_last, slope * 59, slope);
}

namespace
{

constexpr int kN = IndiRateControl::kMeasValidCycles;

/// varying but deterministic inputs for the measurement path tests
struct Excitation {
	Vector3f rate;
	Vector3f rate_sp;
	Vector3f accel;
	Vector3f alloc;
};

Excitation excitation(int i)
{
	const float t = i * kDt;
	Excitation e;
	e.rate = Vector3f(0.3f * sinf(7.f * t), 0.2f * cosf(5.f * t), 0.1f * sinf(3.f * t));
	e.rate_sp = Vector3f(0.5f * sinf(2.f * t), 0.4f * cosf(1.5f * t), 0.2f * sinf(t));
	e.accel = Vector3f(2.f * sinf(11.f * t), 1.5f * cosf(9.f * t), 0.5f * sinf(4.f * t));
	e.alloc = Vector3f(0.4f * sinf(6.f * t), 0.3f * cosf(8.f * t), 0.2f * sinf(2.5f * t));
	return e;
}

Vector3f step(IndiRateControl &ctrl, int i)
{
	const Excitation e = excitation(i);
	return ctrl.update(e.rate, e.rate_sp, e.accel, e.alloc, kDt, false);
}

/// constant measured torque, zero everything else, returns after n cycles
Vector3f runConstantMeasurement(IndiRateControl &ctrl, const Vector3f &alloc, const Vector3f &meas, int n)
{
	Vector3f command;

	for (int i = 0; i < n; i++) {
		ctrl.setMeasuredTorque(meas, true);
		command = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	}

	return command;
}

} // namespace

TEST(IndiRateControlMeasurementTest, NeverValidIsBitIdenticalToModelOnly)
{
	IndiRateControl ref = makeController();
	IndiRateControl ctrl = makeController();
	ctrl.setMeasurementDelaySamples(3);
	ref.setDelaySamples(2);
	ctrl.setDelaySamples(2);
	ref.setYawCutoff(15.f);
	ctrl.setYawCutoff(15.f);
	ref.setG2Yaw(0.5f);
	ctrl.setG2Yaw(0.5f);

	for (int i = 0; i < 600; i++) {
		// measurement supplied but never valid, with garbage content, and cycles with no call at all
		if (i % 2 == 0) {
			ctrl.setMeasuredTorque(Vector3f(0.9f, -0.9f, 0.7f), false);
		}

		const Vector3f a = step(ref, i);
		const Vector3f b = step(ctrl, i);
		ASSERT_EQ(a, b) << "cycle " << i;
		ASSERT_EQ(ref.getTorqueIncrement(), ctrl.getTorqueIncrement()); // with a == b: same torque base
		ASSERT_FALSE(ctrl.measurementInUse());
	}
}

TEST(IndiRateControlMeasurementTest, MeasurementEqualToModelSwitchesWithoutTransient)
{
	IndiRateControl ref = makeController();
	IndiRateControl ctrl = makeController();
	Vector3f meas;
	const float alpha = 1.f - expf(-kDt / kActuatorTc);
	bool in_use_seen = false;

	for (int i = 0; i < 400; i++) {
		const Excitation e = excitation(i);
		// the actuator model run outside the library on the same allocated torque
		meas += alpha * (e.alloc - meas);
		ctrl.setMeasuredTorque(meas, true);

		const Vector3f a = step(ref, i);
		const Vector3f b = step(ctrl, i);
		in_use_seen = in_use_seen || ctrl.measurementInUse();

		for (int k = 0; k < 3; k++) {
			ASSERT_NEAR(a(k), b(k), 1e-4f) << "cycle " << i << " axis " << k;
		}
	}

	EXPECT_TRUE(in_use_seen);
	EXPECT_TRUE(ctrl.measurementInUse());
}

TEST(IndiRateControlMeasurementTest, SwitchesOnlyAfterRequiredValidCycles)
{
	IndiRateControl ctrl = makeController();

	for (int i = 1; i <= kN + 5; i++) {
		ctrl.setMeasuredTorque(Vector3f(0.3f, 0.f, 0.f), true);
		ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(0.5f, 0.f, 0.f), kDt, false);
		// the kN-th consecutive valid cycle is the first to use the measurement
		EXPECT_EQ(ctrl.measurementInUse(), i >= kN) << "cycle " << i;
	}
}

TEST(IndiRateControlMeasurementTest, OneInvalidCycleFallsBackAndRestartsCount)
{
	IndiRateControl ctrl = makeController();
	const Vector3f alloc(0.5f, 0.f, 0.f);
	const Vector3f settled = runConstantMeasurement(ctrl, alloc, Vector3f(0.3f, 0.f, 0.f), 300);
	ASSERT_TRUE(ctrl.measurementInUse());
	EXPECT_NEAR(torqueBase(ctrl, settled)(0), 0.3f, 1e-3f);

	IndiRateControl model = makeController(); // same allocated torque, never a measurement

	for (int i = 0; i < 300; i++) {
		model.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	}

	// a cycle without any setMeasuredTorque() call is invalid
	const Vector3f fallback = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	EXPECT_FALSE(ctrl.measurementInUse());
	EXPECT_EQ(fallback, model.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false));

	// an explicit valid = false is the same, the counter starts over
	ctrl.setMeasuredTorque(Vector3f(0.3f, 0.f, 0.f), false);
	ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	EXPECT_FALSE(ctrl.measurementInUse());

	for (int i = 1; i <= kN; i++) {
		ctrl.setMeasuredTorque(Vector3f(0.3f, 0.f, 0.f), true);
		ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
		EXPECT_EQ(ctrl.measurementInUse(), i >= kN) << "cycle " << i;
	}

	// a rejected cycle (non finite input) counts as invalid too
	ctrl.setMeasuredTorque(Vector3f(0.3f, 0.f, 0.f), true);
	ctrl.update(Vector3f(NAN, 0.f, 0.f), Vector3f(), Vector3f(), alloc, kDt, false);
	EXPECT_TRUE(ctrl.getFault());
	EXPECT_FALSE(ctrl.measurementInUse());
}

TEST(IndiRateControlMeasurementTest, InvalidFeedKeepsMeasurementFiltersNearModel)
{
	IndiRateControl ctrl = makeController();
	const Vector3f alloc(0.5f, -0.2f, 0.1f);

	// invalid for a long time: the measurement filters follow the model, not the stale content
	Vector3f command;

	for (int i = 0; i < 300; i++) {
		ctrl.setMeasuredTorque(Vector3f(-0.9f, 0.9f, -0.9f), false);
		command = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	}

	for (int k = 0; k < 3; k++) {
		EXPECT_NEAR(measuredTorque(ctrl, command)(k), alloc(k), 1e-3f);
		EXPECT_NEAR(torqueBase(ctrl, command)(k), alloc(k), 1e-3f); // the model torque
	}
}

TEST(IndiRateControlMeasurementTest, NonFiniteMeasurementIsInvalid)
{
	IndiRateControl ctrl = makeController();
	const Vector3f alloc(0.5f, 0.f, 0.f);
	runConstantMeasurement(ctrl, alloc, Vector3f(0.3f, 0.f, 0.f), 300);
	ASSERT_TRUE(ctrl.measurementInUse());

	const float bad[3] = {NAN, INFINITY, -INFINITY};

	for (int k = 0; k < 3; k++) {
		Vector3f meas(0.3f, 0.f, 0.f);
		meas(k) = bad[k];
		ctrl.setMeasuredTorque(meas, true); // flagged valid but not finite
		const Vector3f torque = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
		EXPECT_FALSE(ctrl.measurementInUse());
		EXPECT_TRUE(torque.isAllFinite());
		EXPECT_FALSE(ctrl.getFault());
		// a non-finite filtered measurement would zero the blend, a sane one is still away from the model
		EXPECT_GT(fabsf(ctrl.getActuatorBlend()(0)), 0.1f);
	}

	// the filters were not poisoned: valid cycles bring the measurement back
	const Vector3f back = runConstantMeasurement(ctrl, alloc, Vector3f(0.3f, 0.f, 0.f), 300);
	EXPECT_TRUE(ctrl.measurementInUse());
	EXPECT_NEAR(torqueBase(ctrl, back)(0), 0.3f, 1e-3f);
}

TEST(IndiRateControlMeasurementTest, MeasurementDelayClampsAndSlewsOneSamplePerCycle)
{
	IndiRateControl ctrl = makeController();
	ctrl.setFilterCutoffs(0.f, 0.f); // pass-through, so the filtered measurement is the delayed measurement

	const float slope = 0.002f;
	float last = 0.f;
	Vector3f command;

	for (int i = 0; i < 40; i++) {
		ctrl.setMeasuredTorque(Vector3f(slope * i, 0.f, 0.f), true);
		command = ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);
		last = measuredTorque(ctrl, command)(0);
	}

	EXPECT_NEAR(last, slope * 39, 1e-6f); // delay 0

	// 0 -> 4 in flight, requested far above the maximum: held back one sample per cycle, clamped at 4
	ctrl.setMeasurementDelaySamples(100);

	for (int i = 40; i < 50; i++) {
		ctrl.setMeasuredTorque(Vector3f(slope * i, 0.f, 0.f), true);
		command = ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);
		const float value = measuredTorque(ctrl, command)(0);
		EXPECT_GE(value, last - 1e-6f);
		EXPECT_LE(value - last, slope + 1e-6f);
		last = value;
	}

	EXPECT_NEAR(last, slope * (49 - IndiRateControl::kMaxDelaySamples), 1e-6f);

	// 4 -> 0 (negative request clamps to 0): one skipped sample per cycle
	ctrl.setMeasurementDelaySamples(-3);

	for (int i = 50; i < 60; i++) {
		ctrl.setMeasuredTorque(Vector3f(slope * i, 0.f, 0.f), true);
		command = ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);
		const float value = measuredTorque(ctrl, command)(0);
		EXPECT_GE(value, last - 1e-6f);
		EXPECT_LE(value - last, 2.f * slope + 1e-6f);
		last = value;
	}

	EXPECT_NEAR(last, slope * 59, 1e-6f);

	// the model path delay is independent: still 0, the model output is not shifted by the measurement delay
	// the measurement is in use without a blend: model = base + blend
	EXPECT_NEAR(torqueBase(ctrl, command)(0) + ctrl.getActuatorBlend()(0), 0.f, 1e-6f);
}

TEST(IndiRateControlMeasurementTest, FollowsMeasurementWhenModelIsWrong)
{
	// the model time constant is 10 x too slow for the 0.5 allocated torque that is not what is measured
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorTimeConstant(0.2f);
	const Vector3f alloc(0.5f, 0.f, -0.4f);
	const Vector3f meas(0.3f, 0.1f, -0.1f);

	// model only: t_f converges to the allocated torque
	Vector3f model_only;

	for (int i = 0; i < 1200; i++) {
		model_only = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	}

	EXPECT_NEAR(torqueBase(ctrl, model_only)(0), 0.5f, 1e-3f);

	// measurement valid: after the switch t_f settles at the measurement and the command with it (zero error)
	Vector3f torque;

	for (int i = 0; i < 1200; i++) {
		ctrl.setMeasuredTorque(meas, true);
		torque = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	}

	ASSERT_TRUE(ctrl.measurementInUse());

	for (int k = 0; k < 3; k++) {
		EXPECT_NEAR(torqueBase(ctrl, torque)(k), meas(k), 1e-3f);
		EXPECT_NEAR(torque(k), meas(k), 1e-3f);
	}

	// the model path keeps its own value
	EXPECT_NEAR(torqueBase(ctrl, torque)(0) + ctrl.getActuatorBlend()(0), 0.5f, 1e-3f);
}

TEST(IndiRateControlMeasurementTest, LandedUsesMeasurementLikeModel)
{
	IndiRateControl ctrl = makeController();
	Vector3f torque;

	for (int i = 0; i < 100; i++) {
		ctrl.setMeasuredTorque(Vector3f(0.3f, 0.f, 0.f), true);
		torque = ctrl.update(Vector3f(), Vector3f(0.5f, 0.f, 0.f), Vector3f(), Vector3f(), kDt, true);
		EXPECT_EQ(torque, Vector3f()); // no increment, as with the model
		EXPECT_EQ(torqueBase(ctrl, torque), Vector3f());
	}

	// the measurement path ran on ground and is already in use at takeoff
	EXPECT_TRUE(ctrl.measurementInUse());
	// nothing allocated, so the model torque is zero and the blend is minus the measured torque
	EXPECT_NEAR(-ctrl.getActuatorBlend()(0), 0.3f, 1e-3f);
	ctrl.setMeasuredTorque(Vector3f(0.3f, 0.f, 0.f), true);
	torque = ctrl.update(Vector3f(), Vector3f(0.5f, 0.f, 0.f), Vector3f(), Vector3f(), kDt, false);
	// the feedback torque is ramped from zero with the landed slew (5 /s default) instead of stepping by 0.3
	EXPECT_NEAR(torque(0), 0.1f + 5.f * kDt, 1e-3f);
}

TEST(IndiRateControlMeasurementTest, ResetClearsMeasurementPath)
{
	IndiRateControl ctrl = makeController();
	ctrl.setMeasurementDelaySamples(2);
	runConstantMeasurement(ctrl, Vector3f(0.5f, 0.f, 0.f), Vector3f(0.3f, 0.f, 0.f), 300);
	ASSERT_TRUE(ctrl.measurementInUse());

	ctrl.reset();
	EXPECT_FALSE(ctrl.measurementInUse());
	const Vector3f cleared = ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);
	EXPECT_EQ(cleared, Vector3f());
	EXPECT_EQ(ctrl.getActuatorBlend(), Vector3f()); // model and measurement path both at zero

	// a pending measurement is not carried over by reset() only if it is re-supplied; counting restarts at zero
	for (int i = 1; i <= kN; i++) {
		ctrl.setMeasuredTorque(Vector3f(0.3f, 0.f, 0.f), true);
		ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(0.5f, 0.f, 0.f), kDt, false);
		EXPECT_EQ(ctrl.measurementInUse(), i >= kN) << "cycle " << i;
	}
}

TEST(IndiRateControlMeasurementTest, SampleRateChangeKeepsMeasurementFiltersContinuous)
{
	IndiRateControl ctrl = makeController();
	const Vector3f alloc(0.5f, 0.f, 0.f);
	const Vector3f meas(0.3f, 0.f, 0.f);

	for (int i = 0; i < 400; i++) {
		ctrl.setMeasuredTorque(meas, true);
		ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	}

	ASSERT_TRUE(ctrl.measurementInUse());

	// 400 Hz -> 800 Hz redesigns the filters, the filtered measurement must not jump
	for (int i = 0; i < 400; i++) {
		ctrl.setMeasuredTorque(meas, true);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt / 2.f, false);
		ASSERT_NEAR(measuredTorque(ctrl, out)(0), 0.3f, 2e-3f) << "cycle " << i;
	}
}

TEST(IndiRateControlMeasurementTest, NormalisedThrustFromRotorSpeed)
{
	float u = -1.f;

	EXPECT_TRUE(IndiRateControl::normalisedThrustFromRotorSpeed(0.f, 10000.f, u));
	EXPECT_FLOAT_EQ(u, 0.f);
	EXPECT_TRUE(IndiRateControl::normalisedThrustFromRotorSpeed(5000.f, 10000.f, u));
	EXPECT_FLOAT_EQ(u, 0.25f);
	EXPECT_TRUE(IndiRateControl::normalisedThrustFromRotorSpeed(10000.f, 10000.f, u));
	EXPECT_FLOAT_EQ(u, 1.f);

	// above rpm_max but plausible: clamped to 1
	EXPECT_TRUE(IndiRateControl::normalisedThrustFromRotorSpeed(12000.f, 10000.f, u));
	EXPECT_FLOAT_EQ(u, 1.f);
	EXPECT_TRUE(IndiRateControl::normalisedThrustFromRotorSpeed(15000.f, 10000.f, u));
	EXPECT_FLOAT_EQ(u, 1.f);

	// rejected cases leave u untouched
	u = 0.123f;
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(15001.f, 10000.f, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(-1.f, 10000.f, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(5000.f, 0.f, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(5000.f, -10000.f, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(NAN, 10000.f, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(INFINITY, 10000.f, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(5000.f, NAN, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(5000.f, INFINITY, u));
	EXPECT_FLOAT_EQ(u, 0.123f);
}

TEST(IndiRateControlMeasurementTest, NormalisedThrustFromRotorSpeedZeroBoundary)
{
	float u = 0.123f;

	// a tiny negative rpm is rejected, squared it would be a valid thrust
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(-1e-3f, 10000.f, u));
	EXPECT_FALSE(IndiRateControl::normalisedThrustFromRotorSpeed(-1e-6f, 10000.f, u));
	EXPECT_FLOAT_EQ(u, 0.123f);

	// a tiny positive rpm gives the exact square, not a raised floor
	EXPECT_TRUE(IndiRateControl::normalisedThrustFromRotorSpeed(1.f, 10000.f, u));
	EXPECT_FLOAT_EQ(u, 1e-8f);
	EXPECT_GT(u, 0.f);

	// zero and negative zero are valid and give no thrust
	EXPECT_TRUE(IndiRateControl::normalisedThrustFromRotorSpeed(-0.f, 10000.f, u));
	EXPECT_EQ(u, 0.f);
}

TEST(IndiRateControlBlendTest, DisabledIsBitIdenticalToNoSetterCall)
{
	const float disabled[] = {0.f, NAN, -0.5f, -INFINITY};

	for (const float tb : disabled) {
		IndiRateControl ref = makeController();
		IndiRateControl ctrl = makeController();
		ctrl.setActuatorBlendTimeConstant(tb);

		IndiRateControl model = makeController(); // never a measurement
		Vector3f command;
		Vector3f model_command;

		for (int i = 0; i < 400; i++) {
			// valid measurement that differs from the model
			ref.setMeasuredTorque(Vector3f(0.2f, -0.1f, 0.3f), true);
			ctrl.setMeasuredTorque(Vector3f(0.2f, -0.1f, 0.3f), true);
			const Vector3f a = step(ref, i);
			const Vector3f b = step(ctrl, i);
			command = b;
			model_command = step(model, i);
			ASSERT_EQ(a, b) << "tb " << tb << " cycle " << i;
			ASSERT_EQ(ref.getTorqueIncrement(), ctrl.getTorqueIncrement()); // with a == b: same torque base
		}

		ASSERT_TRUE(ctrl.measurementInUse());
		// the base is the measured torque: base = model - gap, the blend state holds the gap
		const Vector3f expected = torqueBase(model, model_command) - ctrl.getActuatorBlend();

		for (int k = 0; k < 3; k++) {
			EXPECT_NEAR(torqueBase(ctrl, command)(k), expected(k), 1e-6f);
		}
	}
}

TEST(IndiRateControlBlendTest, SteadyGapConvergesToModel)
{
	const Vector3f alloc(0.5f, 0.f, 0.f);
	const Vector3f meas(0.35f, 0.f, 0.f); // 0.7 x the settled model torque
	IndiRateControl ctrl = makeController();
	IndiRateControl ref = makeController();
	ctrl.setActuatorBlendTimeConstant(0.3f);

	// 1200 cycles of kDt are 10 Tb
	const Vector3f out = runConstantMeasurement(ctrl, alloc, meas, 1200);
	const Vector3f ref_out = runConstantMeasurement(ref, alloc, meas, 1200);

	ASSERT_TRUE(ctrl.measurementInUse());
	// the settled model torque is the allocated 0.5
	EXPECT_NEAR(torqueBase(ctrl, out)(0), 0.5f, 0.01f * 0.5f);
	EXPECT_NEAR(ctrl.getActuatorBlend()(0), 0.15f, 1e-3f);

	// without the blend the fed back torque is the measured value
	EXPECT_NEAR(torqueBase(ref, ref_out)(0), 0.35f, 1e-3f);
}

TEST(IndiRateControlBlendTest, HighFrequencyFollowsMeasurement)
{
	const Vector3f alloc(0.5f, 0.f, 0.f);
	IndiRateControl ctrl = makeController();
	IndiRateControl ref = makeController();
	ctrl.setActuatorBlendTimeConstant(0.3f);
	Vector3f out = runConstantMeasurement(ctrl, alloc, Vector3f(0.35f, 0.f, 0.f), 1200);
	Vector3f ref_out = runConstantMeasurement(ref, alloc, Vector3f(0.35f, 0.f, 0.f), 1200);
	const float t_f_before = torqueBase(ctrl, out)(0);
	const float ref_before = torqueBase(ref, ref_out)(0);

	// step of the measured torque only, the allocated torque stays the same
	out = runConstantMeasurement(ctrl, alloc, Vector3f(0.65f, 0.f, 0.f), 6);
	ref_out = runConstantMeasurement(ref, alloc, Vector3f(0.65f, 0.f, 0.f), 6);

	const float response = torqueBase(ctrl, out)(0) - t_f_before;
	const float ref_response = torqueBase(ref, ref_out)(0) - ref_before;
	ASSERT_GT(ref_response, 0.05f);
	EXPECT_GE(response, 0.9f * ref_response);
}

TEST(IndiRateControlBlendTest, SwitchFromModelToMeasurementIsBumpless)
{
	const Vector3f alloc(0.5f, 0.f, 0.f);
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(0.3f);

	IndiRateControl model = makeController(); // never a measurement
	Vector3f command;
	Vector3f model_command;

	// measurement invalid, the model settles
	for (int i = 0; i < 300; i++) {
		model_command = model.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
		ctrl.setMeasuredTorque(Vector3f(0.35f, 0.f, 0.f), false);
		command = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	}

	float t_f_prev = torqueBase(ctrl, command)(0);
	float model_prev = torqueBase(model, model_command)(0);
	bool switched = false;

	for (int i = 1; i <= kN + 5; i++) {
		ctrl.setMeasuredTorque(Vector3f(0.35f, 0.f, 0.f), true);
		command = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
		model_command = model.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
		const float t_f = torqueBase(ctrl, command)(0);
		const float model_t_f = torqueBase(model, model_command)(0);
		// the measurement filters are still converging from the model value, a few 1e-4 per cycle, against a gap of 0.15
		EXPECT_LE(fabsf(t_f - t_f_prev), fabsf(model_t_f - model_prev) + 1e-3f) << "cycle " << i;
		switched = switched || ctrl.measurementInUse();
		t_f_prev = t_f;
		model_prev = model_t_f;
	}

	EXPECT_TRUE(switched);
}

TEST(IndiRateControlBlendTest, LandedBlendTracksWithoutAccumulating)
{
	const Vector3f alloc(0.5f, 0.f, 0.f);
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(0.3f);
	IndiRateControl unblended = makeController(); // without a blend its blend state is the model-measurement gap

	// on ground with a gap between model and measurement
	for (int i = 0; i < 600; i++) {
		ctrl.setMeasuredTorque(Vector3f(0.35f, 0.f, 0.f), true);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, true);
		unblended.setMeasuredTorque(Vector3f(0.35f, 0.f, 0.f), true);
		unblended.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, true);
		EXPECT_EQ(torqueBase(ctrl, out), Vector3f());
		EXPECT_NEAR(ctrl.getActuatorBlend()(0),
			    unblended.getActuatorBlend()(0), 1e-6f);
	}

	ASSERT_TRUE(ctrl.measurementInUse());

	// the first airborne feedback torque is one slew step of the ramp, the blend has no memory of
	// its own: it has moved by one cycle only from the tracked gap
	const float gap = unblended.getActuatorBlend()(0);
	ctrl.setMeasuredTorque(Vector3f(0.35f, 0.f, 0.f), true);
	const Vector3f air = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false);
	EXPECT_NEAR(torqueBase(ctrl, air)(0), 5.f * kDt, 1e-4f);
	EXPECT_NEAR(ctrl.getActuatorBlend()(0), gap, 1e-3f);
}

// asserts: the blend is a first order low pass of the gap with time constant Tb sampled at dt. After the gap
// has settled to a constant g, the distance to it shrinks per cycle by the closed form factor Tb/(Tb+dt) (backward
// Euler step of Tb*db/dt = g - b), so d_N = d_0 (Tb/(Tb+dt))^N within 1%
TEST(IndiRateControlBlendTest, BlendFollowsFirstOrderStepResponse)
{
	const float tb = 0.1f;
	const Vector3f alloc(0.5f, 0.f, 0.f);
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(tb);
	IndiRateControl unblended = makeController(); // without a blend its blend state is the model-measurement gap
	runConstantMeasurement(ctrl, alloc, Vector3f(0.35f, 0.f, 0.f), 1200);
	runConstantMeasurement(unblended, alloc, Vector3f(0.35f, 0.f, 0.f), 1200);

	// measured torque steps, the gap jumps by -0.3 once the (fast) measurement filters have settled
	runConstantMeasurement(ctrl, alloc, Vector3f(0.65f, 0.f, 0.f), 80);
	runConstantMeasurement(unblended, alloc, Vector3f(0.65f, 0.f, 0.f), 80);
	const float gap = unblended.getActuatorBlend()(0);
	ASSERT_NEAR(gap, -0.15f, 2e-3f);
	const float d0 = gap - ctrl.getActuatorBlend()(0);
	ASSERT_GT(fabsf(d0), 0.01f); // the blend is still on its way

	const int n = 100;
	runConstantMeasurement(ctrl, alloc, Vector3f(0.65f, 0.f, 0.f), n);
	const float dn = gap - ctrl.getActuatorBlend()(0);
	const float expected = d0 * powf(tb / (tb + kDt), static_cast<float>(n));
	EXPECT_NEAR(dn, expected, 0.01f * fabsf(expected));
}

// asserts: maybe_landed holds the slow blend integrator: the blend is bit
// identical across a maybe_landed stretch while the gap is still moving it in the free running control
TEST(IndiRateControlBlendTest, MaybeLandedHoldsBlend)
{
	const Vector3f alloc(0.5f, 0.f, 0.f);
	IndiRateControl held = makeController();
	IndiRateControl free_run = makeController();
	held.setActuatorBlendTimeConstant(0.3f);
	free_run.setActuatorBlendTimeConstant(0.3f);
	runConstantMeasurement(held, alloc, Vector3f(0.35f, 0.f, 0.f), 1200);
	runConstantMeasurement(free_run, alloc, Vector3f(0.35f, 0.f, 0.f), 1200);
	runConstantMeasurement(held, alloc, Vector3f(0.65f, 0.f, 0.f), 40);
	runConstantMeasurement(free_run, alloc, Vector3f(0.65f, 0.f, 0.f), 40);
	ASSERT_EQ(held.getActuatorBlend(), free_run.getActuatorBlend());
	const float before = held.getActuatorBlend()(0);

	for (int i = 0; i < 100; i++) {
		held.setMeasuredTorque(Vector3f(0.65f, 0.f, 0.f), true);
		held.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, false, true);
		ASSERT_EQ(held.getActuatorBlend()(0), before) << "cycle " << i;
	}

	runConstantMeasurement(free_run, alloc, Vector3f(0.65f, 0.f, 0.f), 100);
	ASSERT_TRUE(held.measurementInUse());
	EXPECT_GT(fabsf(free_run.getActuatorBlend()(0) - before), 0.01f); // the hold was not trivially satisfied
}

// asserts: the blend state is bounded by kMaxBlend per axis (both torques are within [-1, 1], so
// a gap beyond +-2 is not physical). A model at +1 against a measurement at -1 with a very fast blend leaves a gap of
// 2 plus the filter overshoot of the measurement path, the blend must not exceed kMaxBlend
TEST(IndiRateControlBlendTest, BlendIsBoundedByMaxBlend)
{
	const float kMaxBlend = 2.f; // IndiRateControl::kMaxBlend is private
	IndiRateControl ctrl = makeController();
	ctrl.setFilterCutoffs(180.f, 180.f);
	ctrl.setActuatorBlendTimeConstant(1e-4f);
	runConstantMeasurement(ctrl, Vector3f(1.f, 0.f, 0.f), Vector3f(1.f, 0.f, 0.f), 600);
	// model torque and measured torque from two unblended controllers, an acceleration offset keeps their
	// commands away from saturation
	IndiRateControl model = makeController();
	IndiRateControl measured = makeController();
	model.setFilterCutoffs(180.f, 180.f);
	measured.setFilterCutoffs(180.f, 180.f);
	runConstantMeasurement(measured, Vector3f(1.f, 0.f, 0.f), Vector3f(1.f, 0.f, 0.f), 600);

	for (int i = 0; i < 600; i++) {
		model.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(1.f, 0.f, 0.f), kDt, false);
	}

	float max_gap = 0.f;
	float max_blend = 0.f;

	for (int i = 0; i < 600; i++) {
		ctrl.setMeasuredTorque(Vector3f(-1.f, 0.f, 0.f), true);
		ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(1.f, 0.f, 0.f), kDt, false);
		const Vector3f model_cmd = model.update(Vector3f(), Vector3f(), Vector3f(50.f, 0.f, 0.f),
							Vector3f(1.f, 0.f, 0.f), kDt, false);
		measured.setMeasuredTorque(Vector3f(-1.f, 0.f, 0.f), true);
		const Vector3f meas_cmd = measured.update(Vector3f(), Vector3f(), Vector3f(-50.f, 0.f, 0.f),
					  Vector3f(1.f, 0.f, 0.f), kDt, false);
		max_gap = fmaxf(max_gap, fabsf(torqueBase(model, model_cmd)(0) - torqueBase(measured, meas_cmd)(0)));
		max_blend = fmaxf(max_blend, fabsf(ctrl.getActuatorBlend()(0)));
	}

	ASSERT_TRUE(ctrl.measurementInUse());
	EXPECT_GT(max_gap, kMaxBlend); // the scenario really exceeds the bound
	EXPECT_LE(max_blend, kMaxBlend);
}

// asserts: the allocated torque is normalised and bounded to [-1, 1] before the actuator model, so an
// out of range input gives the same modelled torque as the bound itself
TEST(IndiRateControlBlendTest, AllocatedTorqueIsBoundedBeforeActuatorModel)
{
	IndiRateControl out_of_range = makeController();
	IndiRateControl at_bound = makeController();

	Vector3f base;

	for (int i = 0; i < 200; i++) {
		const float s = (i < 100) ? 1.f : -1.f;
		// an acceleration offset toward zero keeps the commands away from saturation
		const Vector3f accel(base(0) > 0.f ? 50.f : -50.f, base(1) > 0.f ? 50.f : -50.f, base(2) > 0.f ? 50.f : -50.f);
		const Vector3f a = out_of_range.update(Vector3f(), Vector3f(), accel, Vector3f(5.f * s, -5.f * s, 100.f * s),
						       kDt, false);
		const Vector3f b = at_bound.update(Vector3f(), Vector3f(), accel, Vector3f(s, -s, s), kDt, false);
		ASSERT_EQ(a, b) << "cycle " << i;
		base = torqueBase(at_bound, b);
		ASSERT_LE(fabsf(base(0)), 1.1f) << "cycle " << i;
	}

	EXPECT_GT(fabsf(base(0)), 0.1f); // the model is actually excited
}

namespace
{

/// largest one cycle change of the fed back torque
struct BlendStepResult {
	float max_step_tf{0.f};
};

void blendCycle(IndiRateControl &ctrl, const Vector3f &alloc, const Vector3f &meas, bool valid, bool landed,
		float &prev_tf, BlendStepResult &res, bool record)
{
	ctrl.setMeasuredTorque(meas, valid);
	const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), alloc, kDt, landed);
	const float tf = torqueBase(ctrl, out)(0);

	if (record) {
		res.max_step_tf = fmaxf(res.max_step_tf, fabsf(tf - prev_tf));
	}

	prev_tf = tf;
}

} // namespace

// telemetry loss and recovery with a standing gap (measured = 0.8 x model) must not step the fed back torque.
// Tolerance 1e-3 normalised: 0.2 % of the 0.5 torque, 100x below the 0.1 gap that a snap failure would expose.
TEST(IndiRateControlBlendTest, TelemetryRecoveryWithSteadyGapHasNoStep)
{
	const Vector3f alloc(0.5f, 0.f, 0.f);
	const Vector3f meas(0.4f, 0.f, 0.f);
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(1.f);
	BlendStepResult res;
	float tf = 0.f;

	for (int i = 0; i < 4000; i++) { // 10 s, 10 Tb
		blendCycle(ctrl, alloc, meas, true, false, tf, res, false);
	}

	ASSERT_TRUE(ctrl.measurementInUse());
	ASSERT_NEAR(ctrl.getActuatorBlend()(0), 0.1f, 2e-3f);
	const float tf_converged = tf;

	// loss for 200 cycles (0.5 s), then recovery including the kN cycle warm-up
	for (int i = 0; i < 200; i++) {
		blendCycle(ctrl, alloc, meas, false, false, tf, res, true);
		ASSERT_FALSE(ctrl.measurementInUse());
	}

	for (int i = 0; i < 4 * kN + 400; i++) {
		blendCycle(ctrl, alloc, meas, true, false, tf, res, true);
	}

	ASSERT_TRUE(ctrl.measurementInUse());
	EXPECT_LT(res.max_step_tf, 1e-3f);
	EXPECT_NEAR(tf, tf_converged, 2e-3f);
}

// landed -> airborne with a standing gap: the blend holds the tracked gap, no step beyond the landed ramp.
TEST(IndiRateControlBlendTest, LandedToAirborneWithSteadyGapHasNoBlendStep)
{
	const Vector3f alloc(0.5f, 0.f, 0.f);
	const Vector3f meas(0.4f, 0.f, 0.f);
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(1.f);
	IndiRateControl unblended = makeController(); // without a blend its blend state is the model-measurement gap
	float unblended_tf = 0.f;
	BlendStepResult res;
	float tf = 0.f;

	for (int i = 0; i < 1200; i++) {
		blendCycle(ctrl, alloc, meas, true, true, tf, res, false);
		blendCycle(unblended, alloc, meas, true, true, unblended_tf, res, false);
	}

	ASSERT_TRUE(ctrl.measurementInUse());
	const float gap = unblended.getActuatorBlend()(0);
	ASSERT_GT(gap, 0.09f);
	ASSERT_NEAR(ctrl.getActuatorBlend()(0), gap, 1e-6f);

	// airborne: the blend and the complementary sum stay on the gap / the model for the whole transition
	for (int i = 0; i < 400; i++) {
		blendCycle(ctrl, alloc, meas, true, false, tf, res, false);
		ASSERT_NEAR(ctrl.getActuatorBlend()(0), gap, 1e-3f) << "cycle " << i;
		blendCycle(unblended, alloc, meas, true, false, unblended_tf, res, false);
		// measured + blend = model
		ASSERT_NEAR(ctrl.getActuatorBlend()(0), unblended.getActuatorBlend()(0), 1e-3f) << "cycle " << i;
	}
}

namespace
{

/// Roll plant with its own actuator lag (0.04 s, the controller assumes kActuatorTc) and a weak motor: the true torque
/// is 0.8 x the actuator state. The controller is given the true torque as its measurement.
class WeakMotorPlant
{
public:
	WeakMotorPlant()
	{
		_lpf.set_cutoff_frequency(1.f / kDt, 40.f);
		_alpha.setCutoffFreq(1.f / kDt, 20.f);
	}

	void step(float command, float disturbance)
	{
		_act += (1.f - expf(-kDt / 0.04f)) * (command - _act);
		const float accel = kG1True * kEff * _act + disturbance;
		_accel_f = _alpha.update(_lpf.apply(accel));
		_rate += accel * kDt;
	}

	float rate() const { return _rate; }
	float accelFiltered() const { return _accel_f; }
	float trueTorque() const { return kEff * _act; }

	static constexpr float kEff = 0.8f;

private:
	math::LowPassFilter2p<float> _lpf;
	AlphaFilter<float> _alpha;
	float _act{0.f};
	float _accel_f{0.f};
	float _rate{0.f};
};

/// mean rate over the last second after 10 s of zero rate setpoint with a constant -20 rad/s^2 disturbance
float weakMotorRateError(float blend_tc)
{
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(blend_tc);
	WeakMotorPlant plant;
	float command = 0.f;
	float err_sum = 0.f;
	int err_n = 0;

	for (int i = 0; i < 4000; i++) {
		ctrl.setMeasuredTorque(Vector3f(plant.trueTorque(), 0.f, 0.f), true);
		command = ctrl.update(Vector3f(plant.rate(), 0.f, 0.f), Vector3f(), Vector3f(plant.accelFiltered(), 0.f, 0.f),
				      Vector3f(command, 0.f, 0.f), kDt, false)(0);
		plant.step(command, -20.f);

		if (i >= 3600) {
			err_sum += plant.rate();
			err_n++;
		}
	}

	return err_sum / err_n;
}

} // namespace

// the measured actuator state already contains the weak motor, so without the blend the INDI
// increment cancels the integral action and leaves a standing rate error. With tb = 1 s the model carries the low
// frequencies and the error vanishes.
TEST(IndiRateControlBlendClosedLoopTest, WeakMotorStandingErrorRemovedByBlend)
{
	const float err_blend = weakMotorRateError(1.f);
	const float err_off = weakMotorRateError(0.f);
	printf("weak motor rate error: tb=1 %g, tb=0 %g\n", (double)err_blend, (double)err_off);
	EXPECT_LT(fabsf(err_blend), 0.01f);
	EXPECT_GT(fabsf(err_off), 0.1f);
}

// ---------------------------------------------------------------------------------------------------------------
// Rate prediction lead: num_i = nu_i - (1 + c_i) a_f_i + ..., c_i = lead K_i tau_c, 0 on ground, <= 2
// ---------------------------------------------------------------------------------------------------------------

namespace
{

/// controller for the lead tests: K 20/40/10, G1 100, ACT_TC 0.02, no filters on a_f (the argument is used as is)
IndiRateControl makeLeadController(float lead)
{
	IndiRateControl ctrl = makeController();
	ctrl.setGainK(Vector3f(20.f, 40.f, 10.f));
	ctrl.setLeadScale(lead);
	return ctrl;
}

} // namespace

TEST(IndiRateControlLeadTest, LeadZeroIsBitIdentical)
{
	// scale 0 is the law without lead, however it is set (0, NaN and negative all give 0), on a noisy sequence
	IndiRateControl a = makeLeadController(0.f);
	IndiRateControl b = makeLeadController(std::numeric_limits<float>::quiet_NaN());
	IndiRateControl c = makeLeadController(-3.f);
	IndiRateControl on = makeLeadController(1.f);
	bool lead_differs = false;

	for (int i = 0; i < 600; i++) {
		const Vector3f ua = step(a, i);
		ASSERT_EQ(ua, step(b, i)) << i;
		ASSERT_EQ(ua, step(c, i)) << i;
		lead_differs = lead_differs || (step(on, i) != ua);
	}

	EXPECT_TRUE(lead_differs);

	// first cycle against the law written out: t = (K e - a_f)/G1, the law without lead
	IndiRateControl d = makeLeadController(0.f);
	const Vector3f out = d.update(Vector3f(), Vector3f(1.f, 1.f, 1.f), Vector3f(5.f, 5.f, 5.f), Vector3f(), kDt, false);
	EXPECT_EQ(out(0), (20.f * 1.f - 5.f) / kG1True);
	EXPECT_EQ(out(1), (40.f * 1.f - 5.f) / kG1True);
	EXPECT_EQ(out(2), (10.f * 1.f - 5.f) / kG1True);
}

TEST(IndiRateControlLeadTest, DefaultScaleIsOne)
{
	IndiRateControl ctrl; // never called setLeadScale
	ctrl.setGainK(Vector3f(20.f, 20.f, 20.f));
	ctrl.setG1(Vector3f(kG1True, kG1True, kG1True));
	ctrl.setActuatorTimeConstant(0.02f);
	ctrl.update(Vector3f(), Vector3f(), Vector3f(1.f, 0.f, 0.f), Vector3f(), kDt, false);
	// zero rate error: increment = -(1 + lead gain) a_f / G1
	EXPECT_NEAR(-ctrl.getTorqueIncrement()(0) * kG1True - 1.f, 0.4f, 1e-6f);
}

TEST(IndiRateControlLeadTest, LeadAddsKTauAccel)
{
	IndiRateControl ctrl = makeLeadController(1.f);
	const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(5.f, 0.f, 0.f), Vector3f(), kDt, false);
	EXPECT_NEAR(out(0), -(1.f + 20.f * 0.02f) * 5.f / kG1True, 1e-6f); // -0.07, not -0.03 (sign flip) or -0.05 (no tau)
}

TEST(IndiRateControlLeadTest, LeadUsesActuatorTc)
{
	IndiRateControl ctrl = makeLeadController(1.f);
	ctrl.setActuatorTimeConstant(0.05f);
	const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(5.f, 0.f, 0.f), Vector3f(), kDt, false);
	EXPECT_NEAR(out(0), -(1.f + 20.f * 0.05f) * 5.f / kG1True, 1e-6f);
}

TEST(IndiRateControlLeadTest, LeadPerAxisGain)
{
	IndiRateControl ctrl = makeLeadController(1.f);
	Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(5.f, 5.f, 5.f), Vector3f(), kDt, false);
	EXPECT_NEAR(out(0), -(1.f + 20.f * 0.02f) * 5.f / kG1True, 1e-6f);
	EXPECT_NEAR(out(1), -(1.f + 40.f * 0.02f) * 5.f / kG1True, 1e-6f);
	EXPECT_NEAR(out(2), -(1.f + 10.f * 0.02f) * 5.f / kG1True, 1e-6f);

	IndiRateControl pitch_only = makeLeadController(1.f);
	out = pitch_only.update(Vector3f(), Vector3f(), Vector3f(0.f, 5.f, 0.f), Vector3f(), kDt, false);
	EXPECT_EQ(out(0), 0.f);
	EXPECT_EQ(out(2), 0.f);
	EXPECT_NEAR(out(1), -(1.f + 40.f * 0.02f) * 5.f / kG1True, 1e-6f);
}

TEST(IndiRateControlLeadTest, LeadRateErrorUnchanged)
{
	IndiRateControl on = makeLeadController(1.f);
	IndiRateControl off = makeLeadController(0.f);

	for (int i = 0; i < 50; i++) {
		const Vector3f a = on.update(Vector3f(), Vector3f(1.f, -1.f, 0.5f), Vector3f(), Vector3f(), kDt, false);
		const Vector3f b = off.update(Vector3f(), Vector3f(1.f, -1.f, 0.5f), Vector3f(), Vector3f(), kDt, false);
		ASSERT_EQ(a, b);
		ASSERT_EQ(on.getTorqueIncrement(), off.getTorqueIncrement());
	}
}

TEST(IndiRateControlLeadTest, LeadOffWhenLanded)
{
	IndiRateControl on = makeLeadController(1.f);
	IndiRateControl off = makeLeadController(0.f);

	for (int i = 0; i < 100; i++) {
		const Excitation e = excitation(i);
		const Vector3f a = on.update(e.rate, e.rate_sp, e.accel, e.alloc, kDt, true);
		const Vector3f b = off.update(e.rate, e.rate_sp, e.accel, e.alloc, kDt, true);
		ASSERT_EQ(a, b) << i;
	}
}

TEST(IndiRateControlLeadTest, LeadYawWithSpinUp)
{
	IndiRateControl ctrl = makeLeadController(1.f);
	ctrl.setG2Yaw(2.f);
	const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(0.f, 0.f, 5.f), Vector3f(), kDt, false);
	const float c_y = 10.f * 0.02f;
	// the lead sits in the numerator, inside the (G1 + G2/dt) denominator
	EXPECT_NEAR(out(2), -(1.f + c_y) * 5.f / (kG1True + 2.f / kDt), 1e-6f);
}

TEST(IndiRateControlLeadTest, LeadScaleInvalidAndClamped)
{
	const float nan = std::numeric_limits<float>::quiet_NaN();
	const float inf = std::numeric_limits<float>::infinity();
	const float scales[] = {nan, -1.f, inf, -inf, 0.5f, 2.f};
	const float expected[] = {0.f, 0.f, 0.f, 0.f, 0.5f, 1.f};

	for (int k = 0; k < 6; k++) {
		IndiRateControl ctrl = makeLeadController(scales[k]);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(5.f, 0.f, 0.f), Vector3f(), kDt, false);
		EXPECT_FALSE(ctrl.getFault());
		EXPECT_NEAR(out(0), -(1.f + expected[k] * 0.4f) * 5.f / kG1True, 1e-6f) << k;
	}
}

TEST(IndiRateControlLeadTest, LeadGainIsClampedToTwo)
{
	IndiRateControl ctrl = makeLeadController(1.f);
	ctrl.setGainK(Vector3f(100.f, 100.f, 100.f));
	ctrl.setActuatorTimeConstant(0.05f); // K tau_c = 5
	const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(5.f, 0.f, 0.f), Vector3f(), kDt, false);
	EXPECT_NEAR(out(0), -3.f * 5.f / kG1True, 1e-6f); // not -6 * 5 / G1
}

TEST(IndiRateControlLeadTest, LeadKeepsFaultHold)
{
	const float nan = std::numeric_limits<float>::quiet_NaN();
	IndiRateControl ctrl = makeLeadController(1.f);
	Vector3f valid;

	for (int i = 0; i < 20; i++) {
		valid = ctrl.update(Vector3f(0.1f, 0.2f, 0.3f), Vector3f(1.f, 1.f, 1.f), Vector3f(1.f, 2.f, 3.f),
				    Vector3f(0.1f, 0.1f, 0.1f), kDt, false);
	}

	EXPECT_FALSE(ctrl.getFault());
	EXPECT_NE(valid, Vector3f());
	const Vector3f held = ctrl.update(Vector3f(0.1f, 0.2f, 0.3f), Vector3f(1.f, 1.f, 1.f), Vector3f(0.f, nan, 0.f),
					  Vector3f(0.1f, 0.1f, 0.1f), kDt, false);
	EXPECT_TRUE(ctrl.getFault());
	EXPECT_EQ(held, valid);
}

TEST(IndiRateControlLeadTest, MeasuredPathStaysBumplessWithLead)
{
	IndiRateControl ref = makeLeadController(1.f);
	IndiRateControl ctrl = makeLeadController(1.f);
	Vector3f meas;
	const float alpha = 1.f - expf(-kDt / kActuatorTc);
	bool in_use_seen = false;

	for (int i = 0; i < 400; i++) {
		const Excitation e = excitation(i);
		meas += alpha * (e.alloc - meas);
		ctrl.setMeasuredTorque(meas, true);
		const Vector3f a = step(ref, i);
		const Vector3f b = step(ctrl, i);
		in_use_seen = in_use_seen || ctrl.measurementInUse();

		for (int k = 0; k < 3; k++) {
			ASSERT_NEAR(a(k), b(k), 1e-4f) << "cycle " << i << " axis " << k;
		}
	}

	EXPECT_TRUE(in_use_seen);
}

// ---------------------------------------------------------------------------------------------------------------
// Closed loop: loop broken numerically by sinusoidal injection d at the command, u = c + d fed back (as the module
// does), L = -c/u. Plant: first order actuator, one sample command delay, gyro derivative filtered like PX4.
// ---------------------------------------------------------------------------------------------------------------

namespace
{

constexpr float kLagDt = 0.00125f;
constexpr float kLagTc = 0.033f;
constexpr float kPAtt = 8.f;

class RollPlantLag
{
public:
	RollPlantLag()
	{
		_lpf.set_cutoff_frequency(1.f / kLagDt, 40.f);
		_alpha.setCutoffFreq(1.f / kLagDt, 20.f);
	}

	void step(float command)
	{
		const float applied = _delayed; // one sample command delay
		_delayed = command;
		_torque += (1.f - expf(-kLagDt / kLagTc)) * (applied - _torque);
		const float accel = kG1True * _torque;
		_accel_f = _alpha.update(_lpf.apply(accel));
		_rate += accel * kLagDt;
		_att += _rate * kLagDt;
	}

	float rate() const { return _rate; }
	float att() const { return _att; }
	float accelFiltered() const { return _accel_f; }

private:
	math::LowPassFilter2p<float> _lpf;
	AlphaFilter<float> _alpha;
	float _delayed{0.f};
	float _torque{0.f};
	float _accel_f{0.f};
	float _rate{0.f};
	float _att{0.f};
};

struct LoopMargins {
	float pm_deg{NAN};
	float gm_db{NAN};
	float crossover_hz{NAN};
	std::vector<double> freq;
	std::vector<std::complex<double>> L;
};

/// L(jw) at one frequency by sinusoidal injection, returns -c/u
std::complex<double> measureL(float lead, float act_tc, float f_hz)
{
	IndiRateControl ctrl = makeController();
	ctrl.setGainK(Vector3f(20.f, 20.f, 20.f));
	ctrl.setActuatorTimeConstant(act_tc);
	ctrl.setLeadScale(lead);
	RollPlantLag plant;

	const int periods_measure = 10;
	const int n_measure = (int)lroundf(periods_measure / (f_hz * kLagDt));
	const double w = 2. * M_PI * periods_measure / (n_measure * (double)kLagDt); // integer number of periods
	const int n_transient = (int)fmaxf(4.f / kLagDt, 10.f / (f_hz * kLagDt)); // >= 4 s and 10 periods
	const float amp = 0.01f;
	float u_prev = 0.f;
	std::complex<double> sum_c{0., 0.};
	std::complex<double> sum_u{0., 0.};

	for (int i = 0; i < n_transient + n_measure; i++) {
		const double t = i * (double)kLagDt;
		const float rate_sp = -kPAtt * plant.att();
		const float c = ctrl.update(Vector3f(plant.rate(), 0.f, 0.f), Vector3f(rate_sp, 0.f, 0.f),
					    Vector3f(plant.accelFiltered(), 0.f, 0.f), Vector3f(u_prev, 0.f, 0.f), kLagDt, false)(0);
		const float u = c + amp * (float)sin(w * t);
		plant.step(u);
		u_prev = u;

		if (i >= n_transient) {
			const std::complex<double> e = std::polar(1., -w * t);
			sum_c += (double)c * e;
			sum_u += (double)u * e;
		}
	}

	return -sum_c / sum_u;
}

LoopMargins loopMargins(float lead, float act_tc)
{
	LoopMargins m;
	// 12 log spaced points 0.5-30 Hz, then points above for the gain margin
	const double extra[] = {40.f, 50.f, 65.f, 80.f, 100.f, 130.f, 170.f};

	for (int k = 0; k < 12; k++) {
		m.freq.push_back(0.5 * pow(60., k / 11.));
	}

	for (double f : extra) {
		m.freq.push_back(f);
	}

	for (size_t k = 0; k < m.freq.size(); k++) {
		m.L.push_back(measureL(lead, act_tc, (float)m.freq[k]));
	}

	// phase unwrapped along frequency, the first point (L ~ K/s) is put in (-270, 90] deg
	std::vector<double> ph(m.L.size()), mag_db(m.L.size());

	for (size_t k = 0; k < m.L.size(); k++) {
		double p = std::arg(m.L[k]);

		if (k == 0) {
			while (p > M_PI / 2.) { p -= 2. * M_PI; }

		} else {
			while (p - ph[k - 1] * M_PI / 180. > M_PI) { p -= 2. * M_PI; }

			while (p - ph[k - 1] * M_PI / 180. < -M_PI) { p += 2. * M_PI; }
		}

		ph[k] = p * 180. / M_PI;
		mag_db[k] = 20. * log10(std::abs(m.L[k]));
	}

	for (size_t k = 1; k < m.L.size(); k++) {
		if (std::isnan(m.pm_deg) && mag_db[k - 1] >= 0. && mag_db[k] < 0.) {
			const double a = mag_db[k - 1] / (mag_db[k - 1] - mag_db[k]);
			const double lf = log(m.freq[k - 1]) + a * (log(m.freq[k]) - log(m.freq[k - 1]));
			m.crossover_hz = (float)exp(lf);
			m.pm_deg = (float)(180. + ph[k - 1] + a * (ph[k] - ph[k - 1]));
		}

		if (std::isnan(m.gm_db) && ph[k - 1] > -180. && ph[k] <= -180.) {
			const double a = (-180. - ph[k - 1]) / (ph[k] - ph[k - 1]);
			m.gm_db = (float)(-(mag_db[k - 1] + a * (mag_db[k] - mag_db[k - 1])));
		}
	}

	return m;
}

void printMargins(const char *name, const LoopMargins &m)
{
	printf("MARGINS %s: PM %.1f deg, GM %.1f dB, crossover %.2f Hz\n", name, (double)m.pm_deg, (double)m.gm_db,
	       (double)m.crossover_hz);

	for (size_t k = 0; k < m.freq.size(); k++) {
		printf("  f %7.2f Hz |L| %8.3f dB arg %8.1f deg\n", m.freq[k], 20. * log10(std::abs(m.L[k])),
		       std::arg(m.L[k]) * 180. / M_PI);
	}
}

} // namespace

TEST(IndiRateControlLeadTest, LeadImprovesPhaseMargin)
{
	const LoopMargins off = loopMargins(0.f, kLagTc);
	const LoopMargins on = loopMargins(1.f, kLagTc);
	const LoopMargins low = loopMargins(1.f, kLagTc * 0.6f);
	const LoopMargins high = loopMargins(1.f, kLagTc * 1.4f);
	printMargins("lead0", off);
	printMargins("lead1_matched", on);
	printMargins("lead1_x0.6", low);
	printMargins("lead1_x1.4", high);

	for (const LoopMargins *m : {&off, &on, &low, &high}) {
		for (const auto &l : m->L) {
			ASSERT_TRUE(std::isfinite(std::abs(l)));
		}

		ASSERT_FALSE(std::isnan(m->pm_deg)); // a crossover exists
		EXPECT_GT(m->pm_deg, 0.f); // no instability
	}

	EXPECT_GE(on.pm_deg, 50.f);
	EXPECT_GE(on.pm_deg - off.pm_deg, 20.f);
	EXPECT_GE(on.gm_db, 10.f);
}

namespace
{

IndiRateControl makeYawSpinUpController(float g2, float g1 = 205.f)
{
	IndiRateControl ctrl = makeController();
	ctrl.setG1(Vector3f(kG1True, kG1True, g1));
	ctrl.setG2Yaw(g2);
	return ctrl;
}

/// yaw increment after n cycles of a constant nu = 20 * 0.1, no measured acceleration, zero allocated torque
float yawIncrementAfter(float dt, int n)
{
	IndiRateControl ctrl = makeYawSpinUpController(27.f);
	Vector3f out;

	for (int i = 0; i < n; i++) {
		out = ctrl.update(Vector3f(), Vector3f(0.f, 0.f, 0.1f), Vector3f(), Vector3f(), dt, false);
	}

	return out(2);
}

/// yaw plant: first order rotor lag, acceleration = G1 m + G2 dm/dt, sampled at 800 Hz. Returns the rate trajectory
/// error metrics for a 1 rad/s step: max |rate - 1| over the last second, peak rate and max |command|.
void runYawLoop(float g2_plant, float &tail_err, float &peak, float &max_cmd)
{
	constexpr float dt = 0.00125f;
	constexpr float tau = 0.033f;
	constexpr float g1 = 205.f;
	IndiRateControl ctrl = makeYawSpinUpController(27.f);
	ctrl.setActuatorTimeConstant(tau);
	float m = 0.f;
	float rate = 0.f;
	float accel = 0.f;
	float u = 0.f;
	tail_err = 0.f;
	peak = 0.f;
	max_cmd = 0.f;

	for (int i = 0; i < 4000; i++) { // 5 s
		u = ctrl.update(Vector3f(0.f, 0.f, rate), Vector3f(0.f, 0.f, 1.f), Vector3f(0.f, 0.f, accel),
				Vector3f(0.f, 0.f, u), dt, false)(2);
		const float m_old = m;
		m += (1.f - expf(-dt / tau)) * (u - m);
		accel = g1 * m + g2_plant * (m - m_old) / dt;
		rate += accel * dt;
		peak = fmaxf(peak, rate);
		max_cmd = fmaxf(max_cmd, fabsf(u));

		if (i >= 3200) {
			tail_err = fmaxf(tail_err, fabsf(rate - 1.f));
		}
	}
}

} // namespace

TEST(IndiRateControlYawInvTest, DcGainAndTimeConstantIndependentOfDt)
{
	const float dc = 2.f / 205.f; // nu / G1
	const float tc = 27.f / 205.f;

	for (const float dt : {0.0025f, 0.00125f}) {
		const int n_tau = static_cast<int>(tc / dt + 0.5f);
		EXPECT_NEAR(yawIncrementAfter(dt, n_tau), dc * (1.f - expf(-1.f)), 0.05f * dc) << dt;
		EXPECT_NEAR(yawIncrementAfter(dt, 10 * n_tau), dc, 0.01f * dc) << dt;
	}
}

TEST(IndiRateControlYawInvTest, LandedStateIsZeroAndTakeoffHasNoDoubleCount)
{
	IndiRateControl ctrl = makeYawSpinUpController(27.f);
	const float expected = (2.f - 3.f) / (205.f + 27.f / kDt);

	for (int i = 0; i < 20; i++) {
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(0.f, 0.f, 0.1f), Vector3f(0.f, 0.f, 3.f), Vector3f(), kDt, true);
		EXPECT_EQ(out(2), 0.f) << i;
	}

	const Vector3f air = ctrl.update(Vector3f(), Vector3f(0.f, 0.f, 0.1f), Vector3f(0.f, 0.f, 3.f), Vector3f(), kDt, false);
	EXPECT_NEAR(air(2), expected, 1e-7f);
}

TEST(IndiRateControlYawInvTest, FirstLandedCycleDropsTheFlightIncrement)
{
	IndiRateControl ctrl = makeYawSpinUpController(27.f);
	Vector3f prev;

	for (int i = 0; i < 400; i++) { // in flight the increment converges to (2 - 3) / 205, far from expected
		prev = ctrl.update(Vector3f(), Vector3f(0.f, 0.f, 0.1f), Vector3f(0.f, 0.f, 3.f), prev, kDt, false);
	}

	const float t_fb_flight = torqueBase(ctrl, prev)(2);
	const Vector3f landed = ctrl.update(Vector3f(), Vector3f(0.f, 0.f, 0.1f), Vector3f(0.f, 0.f, 3.f), prev, kDt, true);
	// the yaw increment of the flight is dropped; the feedback torque ramps to zero by one slew step
	const float ramp_step = 5.f * kDt;
	const float t_fb = t_fb_flight + math::constrain(-t_fb_flight, -ramp_step, ramp_step);
	EXPECT_NEAR(landed(2), t_fb, 1e-6f);
	EXPECT_EQ(ctrl.getTorqueIncrement()(2), 0.f);
}

TEST(IndiRateControlYawInvTest, FaultHoldThenRecoveryHasNoStep)
{
	const float nan = std::numeric_limits<float>::quiet_NaN();
	IndiRateControl ctrl = makeYawSpinUpController(27.f);
	IndiRateControl fresh = makeYawSpinUpController(27.f);
	const Vector3f sp(0.f, 0.f, 2.f); // nu = 40
	Vector3f prev;

	for (int i = 0; i < 400; i++) {
		prev = ctrl.update(Vector3f(), sp, Vector3f(), prev, kDt, false);
	}

	for (int i = 0; i < 200; i++) { // long enough for the hold to expire and reset everything
		prev = ctrl.update(Vector3f(), sp, Vector3f(nan, 0.f, 0.f), prev, kDt, false);
		EXPECT_TRUE(prev.isAllFinite());
	}

	Vector3f a;
	Vector3f b;

	for (int i = 0; i < 50; i++) {
		const Vector3f last_a = a;
		a = ctrl.update(Vector3f(), sp, Vector3f(), a, kDt, false);
		b = fresh.update(Vector3f(), sp, Vector3f(), b, kDt, false);
		EXPECT_LE(fabsf(a(2) - last_a(2)), 0.3f + 1e-6f) << i;
		EXPECT_NEAR(a(2), b(2), 1e-6f) << i;
	}
}

TEST(IndiRateControlYawInvTest, ClosedLoopYawStepSettlesWithoutOscillation)
{
	for (const float scale : {1.f, 0.5f, 2.f}) {
		float tail_err;
		float peak;
		float max_cmd;
		runYawLoop(27.f * scale, tail_err, peak, max_cmd);
		EXPECT_LT(tail_err, 0.02f) << scale;
		EXPECT_LT(peak, 1.5f) << scale;
		EXPECT_LE(max_cmd, 1.f) << scale;
	}
}

namespace
{
// steady in-flight state with a trim torque of 0.1 on roll, model and measurement path both running
Vector3f stepSteady(IndiRateControl &ctrl, bool landed, bool maybe_landed)
{
	ctrl.setMeasuredTorque(Vector3f(0.1f, 0.f, 0.f), true);
	return ctrl.update(Vector3f(), Vector3f(0.5f, 0.f, 0.f), Vector3f(), Vector3f(0.1f, 0.f, 0.f), kDt, landed,
			   maybe_landed);
}
}

// asserts: output with a 50 cycle maybe_landed pulse equals the run without it within 1e-6 on every cycle (the
// blend gap is converged, so the held blend integrator does not change the value); no output slew limit is applied
TEST(IndiRateControlLandedTest, MaybeLandedPulseNoStep)
{
	IndiRateControl a = makeController();
	IndiRateControl b = makeController();

	for (int i = 0; i < 1500; i++) {
		stepSteady(a, false, false);
		stepSteady(b, false, false);
	}

	ASSERT_TRUE(a.measurementInUse());
	ASSERT_GT(stepSteady(b, false, false)(0), 0.15f); // nonzero trim in the output

	for (int i = 0; i < 200; i++) {
		const bool pulse = (i >= 50) && (i < 100);
		const Vector3f ua = stepSteady(a, false, false);
		const Vector3f ub = stepSteady(b, false, pulse);
		EXPECT_NEAR(ua(0), ub(0), 1e-6f) << i;
	}
}

TEST(IndiRateControlLandedTest, TakeoffRamp)
{
	IndiRateControl ctrl = makeController();
	Vector3f prev;

	for (int i = 0; i < 400; i++) { // landed 1 s
		prev = stepSteady(ctrl, true, true);
	}

	const float max_step = 5.f * kDt;
	float t_fb_prev = torqueBase(ctrl, prev)(0);
	EXPECT_EQ(t_fb_prev, 0.f);
	float reach_time = -1.f;

	for (int i = 0; i < 400; i++) {
		const Vector3f u = stepSteady(ctrl, false, false);
		const float t_fb = torqueBase(ctrl, u)(0);
		EXPECT_LE(fabsf(t_fb - t_fb_prev), max_step + 1e-6f) << i;

		// the torque increment, zero on ground, steps in with the first airborne cycle
		const float increment_step = (i == 0) ? ctrl.getTorqueIncrement()(0) : 0.f;
		EXPECT_LE(fabsf(u(0) - prev(0)), max_step + increment_step + 1e-6f) << i;
		t_fb_prev = t_fb;
		prev = u;

		if (reach_time < 0.f && fabsf(t_fb - 0.1f) < 1e-4f) {
			reach_time = (i + 1) * kDt;
		}
	}

	EXPECT_GT(reach_time, 0.f);
	EXPECT_LT(reach_time, 0.5f);
}

TEST(IndiRateControlLandedTest, TouchdownRamp)
{
	IndiRateControl ctrl = makeController();
	Vector3f prev;

	for (int i = 0; i < 1500; i++) {
		prev = stepSteady(ctrl, false, false);
	}

	const float max_step = 5.f * kDt;
	float t_fb_prev = torqueBase(ctrl, prev)(0);
	EXPECT_NEAR(t_fb_prev, 0.1f, 1e-3f);
	float reach_time = -1.f;

	for (int i = 0; i < 400; i++) {
		const Vector3f u = stepSteady(ctrl, true, true);
		const float t_fb = torqueBase(ctrl, u)(0);
		EXPECT_LE(fabsf(t_fb - t_fb_prev), max_step + 1e-6f) << i;

		// the torque increment drops out with the first landed cycle
		const float increment_step = (i == 0) ? prev(0) - t_fb_prev : 0.f;
		EXPECT_LE(fabsf(u(0) - prev(0)), max_step + increment_step + 1e-6f) << i;
		t_fb_prev = t_fb;
		prev = u;

		if (reach_time < 0.f && t_fb <= 0.f) {
			reach_time = (i + 1) * kDt;
		}
	}

	EXPECT_GT(reach_time, 0.f);
	EXPECT_LT(reach_time, 0.5f);
}

// ---- rate setpoint lead ----

namespace
{

constexpr float kSpDt = 1.f / 800.f;
constexpr int kSpDelay = 8; // 10 ms pure delay of the measured rate and acceleration

/// roll plant for the attitude step: first order actuator, delayed measurements, attitude integrated
class AttitudePlant
{
public:
	AttitudePlant()
	{
		_lpf.set_cutoff_frequency(1.f / kSpDt, 40.f);
		_alpha.setCutoffFreq(1.f / kSpDt, 20.f);
	}

	void step(float torque_command)
	{
		_torque += (1.f - expf(-kSpDt / 0.033f)) * (torque_command - _torque);
		const float accel = kG1True * _torque;
		_accel_f = _alpha.update(_lpf.apply(accel));
		_rate += accel * kSpDt;
		_att += _rate * kSpDt;
		_rate_buf[_head] = _rate;
		_accel_buf[_head] = _accel_f;
		_head = (_head + 1) % (kSpDelay + 1);
	}

	float rateMeasured() const { return _rate_buf[_head]; } // oldest entry: kSpDelay samples old
	float accelMeasured() const { return _accel_buf[_head]; }
	float att() const { return _att; }

private:
	math::LowPassFilter2p<float> _lpf;
	AlphaFilter<float> _alpha;
	float _torque{0.f};
	float _accel_f{0.f};
	float _rate{0.f};
	float _att{0.f};
	float _rate_buf[kSpDelay + 1] {};
	float _accel_buf[kSpDelay + 1] {};
	int _head{0};
};

/// overshoot (fraction of the step) of a 0.35 rad attitude step, P 8 around the INDI rate loop
float attitudeStepOvershoot(float lead_scale)
{
	IndiRateControl ctrl = makeController();
	ctrl.setGainK(Vector3f(20.f, 20.f, 20.f));
	ctrl.setActuatorTimeConstant(0.05f);
	ctrl.setLeadScale(lead_scale);
	ctrl.setFilterCutoffs(40.f, 20.f);
	AttitudePlant plant;
	const float step_rad = 0.35f;
	float torque = 0.f;
	float peak = 0.f;

	for (int i = 0; i < 40 + 2400; i++) {
		const float att_sp = (i < 40) ? 0.f : step_rad;
		const float rate_sp = 8.f * (att_sp - plant.att());
		const float rate_meas = plant.rateMeasured();
		torque = ctrl.update(Vector3f(rate_meas, 0.f, 0.f), Vector3f(rate_sp, 0.f, 0.f),
				     Vector3f(plant.accelMeasured(), 0.f, 0.f), Vector3f(torque, 0.f, 0.f), kSpDt, false)(0);
		plant.step(torque);
		peak = fmaxf(peak, plant.att());
	}

	return peak / step_rad - 1.f;
}

IndiRateControl makeSpController()
{
	IndiRateControl ctrl = makeController();
	ctrl.setLeadScale(1.f);
	return ctrl;
}

/// one cycle with the rate on the setpoint and no acceleration: the increment is the lead term alone,
/// returns the filtered setpoint derivative (lead gain K tau_c = 20 * 0.02)
Vector3f spDotAfter(IndiRateControl &ctrl, const Vector3f &rate_sp, float dt = kDt)
{
	ctrl.update(rate_sp, rate_sp, Vector3f(), Vector3f(), dt, false);
	return ctrl.getTorqueIncrement() * (kG1True / 0.4f);
}

} // namespace

TEST(IndiRateControlSetpointLeadTest, AttitudeStepOvershootBounded)
{
	const float overshoot = attitudeStepOvershoot(1.f);
	printf("attitude step overshoot with setpoint lead: %.2f %%\n", (double)(100.f * overshoot));
	EXPECT_LE(overshoot, 0.05f);
}

TEST(IndiRateControlSetpointLeadTest, NoImpulseFromSetpointStepOrReset)
{
	const Vector3f zero;
	IndiRateControl ctrl = makeSpController();

	// first cycle after construction sees a large setpoint: no derivative
	Vector3f sp_dot = spDotAfter(ctrl, Vector3f(5.f, 0.f, 0.f));
	EXPECT_EQ(sp_dot, zero);

	for (int i = 0; i < 40; i++) {
		ctrl.update(zero, Vector3f(5.f, 0.f, 0.f), zero, zero, kDt, false);
	}

	// 5 rad/s step in flight: finite, within the bound, and non zero
	sp_dot = spDotAfter(ctrl, Vector3f(10.f, 0.f, 0.f));
	EXPECT_GT(sp_dot(0), 0.f);
	EXPECT_LE(fabsf(sp_dot(0)), IndiRateControl::kMaxRateSpDot);

	// a huge step saturates the impulse guard exactly
	sp_dot = spDotAfter(ctrl, Vector3f(-500.f, 0.f, 0.f));
	EXPECT_FLOAT_EQ(sp_dot(0), -IndiRateControl::kMaxRateSpDot);

	// resetSetpointLead(): first cycle after is 0 whatever the jump
	ctrl.resetSetpointLead();
	sp_dot = spDotAfter(ctrl, Vector3f(20.f, 0.f, 0.f));
	EXPECT_EQ(sp_dot, zero);
	sp_dot = spDotAfter(ctrl, Vector3f(21.f, 0.f, 0.f)); // and it runs again
	EXPECT_GT(sp_dot(0), 0.f);

	// reset()
	ctrl.reset();
	sp_dot = spDotAfter(ctrl, Vector3f(-30.f, 0.f, 0.f));
	EXPECT_EQ(sp_dot, zero);

	// rejected cycle: zero now, no impulse at the recovery
	ctrl.update(zero, Vector3f(-30.f, 0.f, 0.f), zero, zero, kDt, false);
	sp_dot = spDotAfter(ctrl, Vector3f(-25.f, 0.f, 0.f));
	EXPECT_NE(sp_dot(0), 0.f);
	sp_dot = spDotAfter(ctrl, Vector3f(NAN, 0.f, 0.f));
	EXPECT_EQ(sp_dot, zero);
	sp_dot = spDotAfter(ctrl, Vector3f(-5.f, 0.f, 0.f));
	EXPECT_EQ(sp_dot, zero);
}

TEST(IndiRateControlSetpointLeadTest, FeedForwardEnableStepNeedsTheLeadRestart)
{
	const Vector3f zero;
	constexpr float kFeedForward_radps = 3.f;

	for (const bool restart : {false, true}) {
		IndiRateControl ctrl = makeSpController();

		for (int i = 0; i < 40; i++) {
			ctrl.update(zero, zero, zero, zero, kDt, false);
		}

		// the feed-forward is added to the setpoint from this cycle on: the effective setpoint steps
		if (restart) {
			ctrl.resetSetpointLead();
		}

		const Vector3f sp_dot = spDotAfter(ctrl, Vector3f(kFeedForward_radps, 0.f, 0.f));

		if (restart) {
			EXPECT_EQ(sp_dot, zero);

		} else {
			EXPECT_GT(sp_dot(0), 0.f);
		}

		EXPECT_GT(spDotAfter(ctrl, Vector3f(kFeedForward_radps + 1.f, 0.f, 0.f))(0), 0.f); // the lead runs again
	}
}

TEST(IndiRateControlSetpointLeadTest, LandedHoldsZeroAndTakeoffStartsAtZero)
{
	const Vector3f zero;
	IndiRateControl ctrl = makeSpController();

	for (int i = 0; i < 10; i++) {
		ctrl.update(zero, Vector3f(), zero, zero, kDt, true);
	}

	// the setpoint moves while landed: derivative stays 0 and the previous value follows
	for (int i = 0; i < 5; i++) {
		EXPECT_EQ(ctrl.update(zero, Vector3f(5.f, 0.f, 0.f), zero, zero, kDt, true), zero) << i;
	}

	// first cycle in flight with the same setpoint: 0, no step from the landed edge
	EXPECT_EQ(spDotAfter(ctrl, Vector3f(5.f, 0.f, 0.f)), zero);

	// lead gain in flight, from the acceleration response at zero rate error
	ctrl.update(Vector3f(5.f, 0.f, 0.f), Vector3f(5.f, 0.f, 0.f), Vector3f(1.f, 0.f, 0.f), zero, kDt, false);
	EXPECT_NEAR(-ctrl.getTorqueIncrement()(0) * kG1True - 1.f, 0.4f, 1e-6f);
}

TEST(IndiRateControlSetpointLeadTest, LeadZeroIsPreviousLawOnRandomInput)
{
	// lead 0 never reads the derivative: the output equals the law with the derivative forced to 0 every cycle
	IndiRateControl a = makeController();
	IndiRateControl b = makeController();
	a.setLeadScale(0.f);
	b.setLeadScale(0.f);
	Lcg rng;

	for (int i = 0; i < 1000; i++) {
		const Vector3f rate(rng.next(), rng.next(), rng.next());
		const Vector3f sp(3.f * rng.next(), 3.f * rng.next(), 3.f * rng.next());
		const Vector3f accel(10.f * rng.next(), 10.f * rng.next(), 10.f * rng.next());
		const Vector3f alloc(0.1f * rng.next(), 0.1f * rng.next(), 0.1f * rng.next());
		const Vector3f ua = a.update(rate, sp, accel, alloc, kDt, false);
		b.resetSetpointLead();
		const Vector3f ub = b.update(rate, sp, accel, alloc, kDt, false);

		for (int k = 0; k < 3; k++) {
			ASSERT_NEAR(ua(k), ub(k), 1e-6f) << i;
		}
	}
}

TEST(IndiRateControlSetpointLeadTest, StaircaseSetpointRippleIsFilteredAt889Hz)
{
	// outer loop at 88.9 Hz (11.25 ms) feeds a staircase of a 2 rad/s^2 ramp to an 800 Hz inner loop. The raw
	// derivative is a 18 rad/s^2 spike every 9th cycle. Computed ripple (peak to peak) of rate_sp_dot: 0.65 rad/s^2 with
	// kSetpointLeadTc = 0.03 s, 1.87 rad/s^2 with 0.01 s. The bound is 0.6 of the mean ramp rate (1.2 rad/s^2): between
	// the two, so the lead may not carry a ripple of more than ~60 % of the signal at the outer loop frequency
	const float dt = 0.00125f;
	const float ramp = 2.f;
	const Vector3f zero;
	IndiRateControl ctrl = makeSpController();

	float sp = 0.f;
	float sum = 0.f;
	float lo = 1e9f;
	float hi = -1e9f;
	int n = 0;

	for (int k = 0; k < 1600; k++) {
		if (k % 9 == 0) {
			sp = ramp * (float)k * dt;
		}

		const Vector3f sp_dot = spDotAfter(ctrl, Vector3f(sp, 0.f, 0.f), dt);

		if (k >= 800) {
			const float v = sp_dot(0);
			sum += v;
			lo = fminf(lo, v);
			hi = fmaxf(hi, v);
			n++;
		}
	}

	const float mean = sum / (float)n;
	printf("staircase lead: mean %.3f rad/s^2, ripple p-p %.3f rad/s^2\n", (double)mean, (double)(hi - lo));
	EXPECT_NEAR(mean, ramp, 0.1f * ramp);
	EXPECT_LT(hi - lo, 0.6f * ramp);
}

TEST(IndiRateControlSetpointLeadTest, YawFilterToggleGivesNoDerivativeImpulse)
{
	// the yaw derivative switches between the filtered and the raw setpoint when the yaw filter is toggled: the
	// first cycle after the toggle must restart the derivative instead of differencing filtered against raw
	IndiRateControl ctrl = makeController();
	ctrl.setLeadScale(1.f);
	ctrl.setYawCutoff(5.f);
	const Vector3f zero{};
	const Vector3f sp(0.f, 0.f, 2.f);

	for (int i = 0; i < 20; i++) {
		ctrl.update(zero, (i < 10) ? zero : sp, zero, zero, kDt, false); // filtered yaw setpoint lags the step
	}

	ctrl.setYawCutoff(0.f);
	EXPECT_EQ(spDotAfter(ctrl, sp)(2), 0.f);

	ctrl.setYawCutoff(5.f);
	EXPECT_EQ(spDotAfter(ctrl, sp)(2), 0.f);
}

namespace
{

// the filters are linear: any linear map of the motor state gives a torque with the same lag
Vector3f torqueOfMotors(const IndiRateControl::MotorVector &u)
{
	return Vector3f(0.5f * (u(0) - u(1) - u(2) + u(3)), 0.5f * (u(0) + u(1) - u(2) - u(3)),
			0.2f * (u(0) - u(1) + u(2) - u(3)));
}

} // namespace

TEST(IndiRateControlMotorStateTest, FilteredMotorStateLagsLikeTheFilteredMeasuredTorque)
{
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(0.f); // the law uses the measured torque alone
	ctrl.setMeasurementDelaySamples(1);
	ctrl.reset();

	IndiRateControl::MotorVector u;
	u(0) = 0.4f;
	u(1) = 0.5f;
	u(2) = 0.45f;
	u(3) = 0.55f;
	float worst = 0.f;
	float max_lag = 0.f;

	for (int i = 0; i < 160; i++) {
		if (i == 60) {
			// step of the motor state, and a change of the delay that is slewed one sample per cycle
			u(0) = 0.8f;
			u(2) = 0.2f;
			ctrl.setMeasurementDelaySamples(3);
		}

		ctrl.setMeasuredTorque(torqueOfMotors(u), true);
		ctrl.setMotorState(u);
		const Vector3f out = ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);

		if (i >= 40) {
			ASSERT_TRUE(ctrl.measurementInUse());
			const Vector3f from_motors = torqueOfMotors(ctrl.getFilteredMotorState());
			worst = fmaxf(worst, (from_motors - torqueBase(ctrl, out)).abs().max());
			max_lag = fmaxf(max_lag, fabsf(ctrl.getFilteredMotorState()(0) - u(0)));
		}
	}

	EXPECT_LT(worst, 1e-5f);
	// the base is delayed and filtered, not the raw state
	EXPECT_GT(max_lag, 0.2f);
	EXPECT_NEAR(ctrl.getFilteredMotorState()(0), 0.8f, 1e-3f);
}

namespace
{

enum class MotorPathEvent { Landed, SampleRateStep, Reset, CutoffChange };

// The motor state follows a slow sweep, one event is applied at cycle 80; returns the largest torque mismatch.
// A reset or a cutoff change seeds the measured path from the model torque and the motor path from the motor
// state, so these two are compared again once the filters and the delay have flushed (settle_cycles).
float motorPathMismatch(MotorPathEvent event, int settle_cycles, int &cycles_compared)
{
	IndiRateControl ctrl = makeController();
	ctrl.setActuatorBlendTimeConstant(0.f);
	ctrl.setMeasurementDelaySamples(2);
	ctrl.reset();

	float dt = kDt;
	float worst = 0.f;
	cycles_compared = 0;

	for (int i = 0; i < 400; i++) {
		bool landed = false;

		if (i == 80 && event == MotorPathEvent::CutoffChange) {
			ctrl.setFilterCutoffs(25.f, 12.f);
		}

		if (i == 80 && event == MotorPathEvent::Reset) {
			ctrl.reset();
		}

		if (i >= 80 && event == MotorPathEvent::SampleRateStep) {
			dt = 1.5f * kDt;
		}

		if (i >= 80 && i < 120 && event == MotorPathEvent::Landed) {
			landed = true;
		}

		IndiRateControl::MotorVector u;
		const float phase = 0.05f * i;

		for (int m = 0; m < 4; m++) {
			u(m) = 0.5f + 0.2f * sinf(phase + 1.3f * m);
		}

		ctrl.setMeasuredTorque(torqueOfMotors(u), true);
		ctrl.setMotorState(u);
		ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), dt, landed);

		// cycles without a valid measurement diverge by design
		const bool settling = (i >= 80) && (i < 80 + settle_cycles);

		if (i >= 40 && !settling && ctrl.measurementInUse()) {
			const Vector3f from_motors = torqueOfMotors(ctrl.getFilteredMotorState());
			// nothing is allocated: the model torque is zero and the blend is minus the filtered measured torque
			worst = fmaxf(worst, (from_motors + ctrl.getActuatorBlend()).abs().max());
			cycles_compared++;
		}
	}

	return worst;
}

} // namespace

TEST(IndiRateControlMotorStateTest, StaysInStepWithTheFilteredTorqueThroughLandedRedesignResetAndCutoffChange)
{
	const struct {
		MotorPathEvent event;
		int settle_cycles;
		const char *name;
	} cases[] = {
		{MotorPathEvent::Landed, 0, "landed"},
		{MotorPathEvent::SampleRateStep, 0, "sample rate step"},
		{MotorPathEvent::Reset, 100, "reset"},
		{MotorPathEvent::CutoffChange, 100, "cutoff change"},
	};

	for (const auto &c : cases) {
		int compared = 0;
		const float worst = motorPathMismatch(c.event, c.settle_cycles, compared);
		// the sweep is not steady, so a skipped write or another redesign would show well above rounding
		EXPECT_GT(compared, 200) << c.name;
		EXPECT_LT(worst, 1e-5f) << c.name;
	}
}

TEST(IndiRateControlMotorStateTest, ResetStartsTheFilteredMotorStateAtTheMotorState)
{
	IndiRateControl ctrl = makeController();
	IndiRateControl::MotorVector u;
	u.setAll(0.2f);

	for (int i = 0; i < 50; i++) {
		ctrl.setMotorState(u);
		ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);
	}

	u.setAll(0.6f);
	ctrl.reset();
	ctrl.setMotorState(u);
	ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);

	for (int i = 0; i < 4; i++) {
		EXPECT_FLOAT_EQ(ctrl.getFilteredMotorState()(i), 0.6f);
	}

	// a non finite motor state is ignored
	IndiRateControl::MotorVector bad = u;
	bad(2) = std::numeric_limits<float>::quiet_NaN();
	ctrl.setMotorState(bad);
	ctrl.update(Vector3f(), Vector3f(), Vector3f(), Vector3f(), kDt, false);
	EXPECT_TRUE(ctrl.getFilteredMotorState().isAllFinite());
	EXPECT_FLOAT_EQ(ctrl.getFilteredMotorState()(2), 0.6f);
}

TEST(IndiRateControlTest, TorqueIncrementIsZeroWhileTheLastOutputIsHeld)
{
	const Vector3f rate_sp(1.f, 1.f, 1.f);
	IndiRateControl ctrl = makeController();
	Vector3f valid;

	for (int i = 0; i < 20; i++) {
		valid = ctrl.update(Vector3f(), rate_sp, Vector3f(), Vector3f(), kDt, false);
	}

	ASSERT_GT(ctrl.getTorqueIncrement().abs().max(), 0.01f);

	for (int i = 0; i < IndiRateControl::kFaultHoldCycles; i++) {
		const Vector3f held = ctrl.update(Vector3f(NAN, 0.f, 0.f), rate_sp, Vector3f(), Vector3f(), kDt, false);
		EXPECT_TRUE(ctrl.getFault());
		EXPECT_EQ(held, valid);
		EXPECT_EQ(ctrl.getTorqueIncrement(), Vector3f());
	}
}

namespace
{

struct SettleCase {
	bool measurement_usable;
	float yaw_cutoff_hz;
	int delay_samples;
	int measurement_delay_samples;
	float blend_tc_s;
	float torque_scale;
};

IndiRateControl makeSettleController(const SettleCase &c)
{
	IndiRateControl ctrl = makeController();
	ctrl.setLeadScale(1.f);
	ctrl.setG2Yaw(5.f);
	ctrl.setYawCutoff(c.yaw_cutoff_hz);
	ctrl.setDelaySamples(c.delay_samples);
	ctrl.setMeasurementDelaySamples(c.measurement_delay_samples);
	ctrl.setActuatorBlendTimeConstant(c.blend_tc_s);
	return ctrl;
}

/// Entry state as built by running the controller at rest on the torque, kept to compare the state setter with it
void settleByRunning(IndiRateControl &ctrl, const Vector3f &torque, const Vector3f &rate,
		     const IndiRateControl::MotorVector &motor_state, bool measurement_usable, float time_constants)
{
	constexpr int kMeasurementCycles = IndiRateControl::kMeasValidCycles + IndiRateControl::kMaxDelaySamples + 2;
	ctrl.reset();
	const int model_cycles = math::constrain(static_cast<int>(time_constants * kActuatorTc / kDt) + 1, 0, 2000);

	for (int i = 0; i < model_cycles + kMeasurementCycles; i++) {
		ctrl.setMeasuredTorque(torque, (i >= model_cycles) && measurement_usable);
		ctrl.setMotorState(motor_state);
		ctrl.update(rate, rate, Vector3f(), torque, kDt, false);
	}

	ctrl.resetSetpointLead();
}

/// Cycles after entry: the rate setpoint steps away from the rate, the torque stays measured
void expectSameAfterEntry(IndiRateControl &expected, IndiRateControl &actual, const Vector3f &torque,
			  const Vector3f &rate, const IndiRateControl::MotorVector &motor_state, bool measurement_usable,
			  float tolerance)
{
	for (int i = 0; i < 80; i++) {
		const Vector3f rate_sp = rate + ((i >= 5) ? Vector3f(0.4f, -0.3f, 0.2f) : Vector3f());
		const Vector3f accel = (i >= 5) ? Vector3f(3.f, -2.f, 1.f) : Vector3f();
		expected.setMeasuredTorque(torque, measurement_usable);
		expected.setMotorState(motor_state);
		actual.setMeasuredTorque(torque, measurement_usable);
		actual.setMotorState(motor_state);
		const Vector3f cmd_expected = expected.update(rate, rate_sp, accel, torque, kDt, false);
		const Vector3f cmd_actual = actual.update(rate, rate_sp, accel, torque, kDt, false);

		for (int axis = 0; axis < 3; axis++) {
			EXPECT_NEAR(cmd_actual(axis), cmd_expected(axis), tolerance) << "cycle " << i << " axis " << axis;
			EXPECT_NEAR(torqueBase(actual, cmd_actual)(axis), torqueBase(expected, cmd_expected)(axis), tolerance)
					<< "feedback torque, cycle " << i << " axis " << axis;
			// same parameters and setpoints: the increment differs by the angular acceleration difference over G1
			EXPECT_NEAR(actual.getTorqueIncrement()(axis), expected.getTorqueIncrement()(axis), tolerance / kG1True)
					<< "angular acceleration, cycle " << i << " axis " << axis;
			EXPECT_NEAR(actual.getActuatorBlend()(axis), expected.getActuatorBlend()(axis), tolerance)
					<< "blend, cycle " << i << " axis " << axis;
		}

		EXPECT_EQ(actual.measurementInUse(), expected.measurementInUse()) << "cycle " << i;
		EXPECT_FALSE(actual.getFault());

		for (int motor = 0; motor < IndiRateControl::kNumMotors; motor++) {
			EXPECT_NEAR(actual.getFilteredMotorState()(motor), expected.getFilteredMotorState()(motor), tolerance)
					<< "motor " << motor;
		}
	}
}

const SettleCase kSettleCases[] = {
	{true, 0.f, 0, 0, 0.f, 1.f},
	{true, 15.f, 0, 0, 0.f, 1.f},
	{true, 15.f, 3, 2, 0.f, 1.f},
	{true, 15.f, 3, 2, 0.1f, 1.f},
	{false, 15.f, 3, 2, 0.1f, 1.f},
	{false, 0.f, 0, 0, 0.f, 1.f},
	{true, 15.f, 2, 1, 0.1f, 0.f},
	{true, 15.f, 2, 1, 0.1f, 3.f}, // torque beyond the bound is limited like the model input
};

} // namespace

TEST(IndiRateControlTest, SteadyStateResetEqualsTheFullySettledRun)
{
	const Vector3f rate(0.5f, -0.3f, 0.4f);
	IndiRateControl::MotorVector motor_state;
	motor_state(0) = 0.5f;
	motor_state(1) = 0.6f;
	motor_state(2) = 0.55f;
	motor_state(3) = 0.45f;

	for (const SettleCase &c : kSettleCases) {
		const Vector3f torque = c.torque_scale * Vector3f(0.3f, -0.2f, 0.1f);
		const Vector3f bounded(math::constrain(torque(0), -1.f, 1.f), math::constrain(torque(1), -1.f, 1.f),
				       math::constrain(torque(2), -1.f, 1.f));

		for (const bool used_before : {false, true}) {
			IndiRateControl expected = makeSettleController(c);
			IndiRateControl actual = makeSettleController(c);

			if (used_before) {
				// a second entry: designed filters, states left from the previous flight
				for (int i = 0; i < 300; i++) {
					const Vector3f noise(sinf(0.1f * i), cosf(0.07f * i), sinf(0.05f * i));
					expected.setMeasuredTorque(noise * 0.5f, true);
					actual.setMeasuredTorque(noise * 0.5f, true);
					expected.update(noise, Vector3f(), noise, noise * 0.3f, kDt, false);
					actual.update(noise, Vector3f(), noise, noise * 0.3f, kDt, false);
				}
			}

			// the reference runs until the model has settled to 1e-7 of the torque
			settleByRunning(expected, bounded, rate, motor_state, c.measurement_usable, 16.f);
			actual.resetToSteadyState(torque, rate, motor_state, c.measurement_usable, kDt);
			actual.resetSetpointLead();

			expectSameAfterEntry(expected, actual, bounded, rate, motor_state, c.measurement_usable, 2e-4f);
		}
	}
}

TEST(IndiRateControlTest, SteadyStateResetIsWithinTheResidualOfTheFiveTimeConstantRun)
{
	// the run that settles for five actuator time constants leaves 0.7 % of the torque in the model
	const Vector3f torque(0.3f, -0.2f, 0.1f);
	const Vector3f rate(0.5f, -0.3f, 0.4f);
	IndiRateControl::MotorVector motor_state;
	motor_state.setAll(0.5f);

	for (const SettleCase &c : kSettleCases) {
		if (!(c.torque_scale > 0.5f && c.torque_scale < 1.5f)) {
			continue;
		}

		IndiRateControl expected = makeSettleController(c);
		IndiRateControl actual = makeSettleController(c);
		settleByRunning(expected, torque, rate, motor_state, c.measurement_usable, 5.f);
		actual.resetToSteadyState(torque, rate, motor_state, c.measurement_usable, kDt);
		actual.resetSetpointLead();

		expectSameAfterEntry(expected, actual, torque, rate, motor_state, c.measurement_usable, 0.01f * 0.3f + 1e-4f);
	}
}

TEST(IndiRateControlTest, SteadyStateResetGivesTheTorqueAtOnceAndNoFault)
{
	const Vector3f torque(0.3f, -0.2f, 0.1f);
	const Vector3f rate(0.5f, -0.3f, 0.4f);
	IndiRateControl::MotorVector motor_state;
	motor_state.setAll(0.5f);

	for (const bool measurement_usable : {true, false}) {
		IndiRateControl ctrl = makeController();
		ctrl.resetToSteadyState(torque, rate, motor_state, measurement_usable, kDt);
		ctrl.setMeasuredTorque(torque, measurement_usable);
		ctrl.setMotorState(motor_state);
		const Vector3f cmd = ctrl.update(rate, rate, Vector3f(), torque, kDt, false);

		EXPECT_FALSE(ctrl.getFault());
		EXPECT_EQ(ctrl.measurementInUse(), measurement_usable);

		for (int axis = 0; axis < 3; axis++) {
			EXPECT_NEAR(cmd(axis), torque(axis), 1e-4f) << "axis " << axis;
			EXPECT_NEAR(torqueBase(ctrl, cmd)(axis), torque(axis), 1e-4f) << "axis " << axis;
		}

		for (int motor = 0; motor < IndiRateControl::kNumMotors; motor++) {
			EXPECT_NEAR(ctrl.getFilteredMotorState()(motor), 0.5f, 1e-5f);
		}
	}
}

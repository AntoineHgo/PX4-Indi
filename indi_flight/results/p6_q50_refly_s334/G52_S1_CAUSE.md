# G5.2 INDI s1 x settle 4.20 s: cause on the log (read-only, probe: g52_s1_probe.py)

Metric facts (g52_check.py, steps.json path): final value = start + d_cmd (3.000 m, commanded, NOT the measured mean); band 6 cm;
window = release + 6 s. Truth is vehicle_local_position_groundtruth. All numbers are e = x_truth - start - 3.000 m.

| seed | e at release | min e 0.5-1.5 s | max e (t after rel) | e at 4/5/6 s | mean e 0.5-6 s | settle (cmd final) | settle (measured final) |
|---|---|---|---|---|---|---|---|
| s1 | +0.106 | +0.025 | +0.112 (2.69 s) | +0.067/+0.050/+0.034 | +0.068 | 4.20 s | 3.12 s |
| s2 | +0.042 | -0.031 | +0.046 (4.0 s) | +0.046/+0.031/+0.015 | +0.018 | 0.00 s | 0.00 s |
| s3 | +0.011 | -0.067 | +0.031 (4.7 s) | +0.031/+0.031/+0.019 | +0.005 | 0.69 s | 1.53 s |

(1) Shape, s1: truth passes 3.106 m at release (moving back at -0.32 m/s), stops by +0.5 s at e=+0.025 (inside band), then
creeps outward again: vx +0.03..+0.06 m/s for 0.5-2.5 s, e rises to +0.112 at 2.69 s, then returns (vx -0.04) to +0.034 at 6 s.
This is a slow, lightly damped position wave (half-period about 2.2 s from the 0.5 s min to the 2.7 s max, so period roughly 4-5 s),
amplitude about 0.04-0.05 m around a mean of about +0.07; not a late disturbance, no step in anything.
(2) Last exit of the band: release + 4.20 s (t = 85.00 s), e = +0.060, on the DECAYING side of the slow wave (e crosses 0.06 going down).
INDI status then: setpoint_hold 0, saturated 0, thrust_unachieved 0 for the whole window; acceleration command is a small smooth
sine (+0.09 at 0.5 s, -0.113 at 2.5 s, +0.043 at 4.0 s, -0.033 at 5.0 s; |a| < 0.12 m/s2), i.e. the position/velocity loop is
correcting, not saturating; no mode change, no setpoint jump.
(3) s2 and s3 show the same wave with smaller amplitude and a smaller offset: peak e +0.046 / +0.031 (s1 +0.112); mean e +0.018 / +0.005
(s1 +0.068). s2 stays inside +-6 cm by luck of its offset; s3 leaves the band on the low side early (-0.067 at 0.5 s, 0.69 s) and
ends near +0.03. Margin is thin on all seeds (peak e 3 to 11 cm against a 6 cm band); s1 is the same shape with the largest offset,
set by how far the vehicle was past 3 m at release (3.106 vs 3.042 vs 3.011).
(4) Sensitivity: yes. (a) The reference is the commanded 3.000 m, so any stop-point offset or slow settling to a point not equal to
start+3 counts directly; against the measured final (3.044 mean of last 1 s) s1 settles at 3.12 s, not 4.20 s. (b) The band is only 6 cm
while the slow wave is +-4-5 cm and the stop point sits +3 to +11 cm from 3.000 m, so the last crossing time is set by where a slow
decay crosses 6 cm (the e curve is flat near 0.06: 0.067 at 4.0 s, 0.060 at 4.20, 0.053 at 4.5). (c) No late setpoint change: the
INDI status shows no hold toggle; vehicle_local_position_setpoint is logged too sparsely (26 samples) to read the position setpoint.
Not resolved on the log: why the loop pushes outward after the stop (ax_cmd +0.09 m/s2 at 0.5 s while e is +0.025); needs the
EKF-vs-truth x offset (vehicle_local_position x vs truth) at the stop, not computed here.

## Follow-up: EKF vs truth vs hold point (g52_ekf_probe.py; release..+6 s, x, m; start = value at t_on, hold = start + 3)
| run | truth-3 range | EKF-truth mean [range] | EKF-hold mean [range] | EKF-hold last 1 s |
|---|---|---|---|---|
| indi s1 | +0.025..+0.112 | -0.016 [-0.039,+0.006] | +0.051 [+0.013,+0.091] | +0.047 |
| indi s2 | -0.031..+0.046 | -0.012 [-0.030,+0.018] | +0.004 [-0.024,+0.045] | +0.009 |
| indi s3 | -0.067..+0.032 | -0.005 [-0.021,+0.027] | -0.003 [-0.049,+0.035] | +0.028 |
| PID s1 (s309, log exists) | -0.094..+0.055 | +0.031 [+0.024,+0.041] | +0.041 [-0.061,+0.085] | +0.035 |
Reading: on s1 the EKF itself is away from the hold point and follows the same wave (EKF-3: +0.013 at 0.5 s, +0.088 at 2.7 s, +0.048 at 4.2 s,
vs truth +0.025/+0.112/+0.060). The EKF-truth gap is small (-0.04..+0.01) and has the opposite sign, so it trims the truth wave by 1-4 cm
instead of causing it: the wave is loop behaviour (EKF excursion up to +9 cm), not estimator error. Truth is 1-2 cm above the EKF at the
wave peak, which is what pushes s1 over the band at 4.20 s (EKF alone would be at +0.048, inside 6 cm).
Same on s2/s3 (EKF excursion +0.045 / +0.035, EKF-truth <= 3 cm). PID s1 shows a similar-size EKF excursion (-0.061..+0.085 about
start+3) but with a constant +3 cm EKF-truth bias; its truth range is -0.094..+0.055 and it settled in 0.64 s because the wave crossed
the band early rather than being smaller. Caveat: start+3 is the scorer's hold point; the loop's own hold point is the stock stop point
set at release (not logged: position setpoint topic sparse), so "EKF-hold" is relative to the scorer, not necessarily to the loop target.

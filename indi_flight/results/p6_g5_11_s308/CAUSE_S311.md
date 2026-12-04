# S311 cause of the ~1 m truth move after the xy reset in INDI hold (log analysis, no flight, no firmware edit)
Tool: `python3 indi_flight/bench/reset_trace.py RUN` (self-test: `--selftest`, synthetic jump + exponential pull-back recovers J and tau). Runs read: indi1, indi2, pid1 (POSCTL), pidhold1, pidhold2.
Truth is sim_ground_truth shifted by its pre-reset offset to the estimate (offset < 0.01 m, same local origin). Setpoint: stock = vehicle_local_position_setpoint; INDI logs none, so the held point is INFERRED: pos + (a_sp/Kv + v)/Kp (Kp 0.95, Kv 1.8, integrator and limits ignored).

## indi1 (t_a 71.157 s, delta_xy 0.597 / 0.796 = 0.995 m)
| dt (s) | est x,y | truth x,y | est-truth | held point (inferred) | GNSS innov x,y |
|---|---|---|---|---|---|
| -1 | -0.022, 0.040 | -0.026, 0.043 | 0.004, -0.003 | -0.004, 0.012 | 0.03, -0.01 |
| +0.1 | 0.477, 0.683 | -0.018, 0.010 | 0.496, 0.673 | 0.640, 0.883 | 0.29, 0.43 |
| +0.5 | 0.206, 0.293 | 0.021, 0.040 | 0.185, 0.254 | 0.770, 1.073 | 0.09, 0.13 |
| +1 | 0.239, 0.323 | 0.213, 0.246 | 0.025, 0.077 | 0.684, 0.962 | 0.07, 0.08 |
| +2 | 0.554, 0.702 | 0.579, 0.691 | -0.025, 0.011 | 0.542, 0.790 | -0.01, 0.05 |
| +5 | 0.568, 0.826 | 0.542, 0.823 | 0.026, 0.003 | 0.593, 0.818 | 0.02, 0.02 |
| +12 | 0.604, 0.803 | 0.601, 0.832 | 0.003, -0.029 | 0.577, 0.820 | 0.00, -0.01 |
GNSS innovation at the first sample at t_a: 0.609, 0.808 (fused, not rejected). Counters: xy_reset_counter 3->4 once, vxy once, estimator_status.reset_count_pos_ne 3->4 once; no later increment.

## Same window, other runs (setpoint mean over [t_a+3, t_a+8] minus mean over [t_a-1, t_a), and the same for truth)
| run | est-truth jump at t_a (m) | fit tau (s) | setpoint shift | truth shift |
|---|---|---|---|---|
| indi1 | 0.98 | 0.38 | 0.594, 0.790 (inferred) | 0.595, 0.805 |
| indi2 | 0.995 | 0.37 | 0.587, 0.789 (inferred) | 0.598, 0.815 |
| pid1 POSCTL | 0.98 | 0.33 | 0.487, 0.624 (setpoint stays 0.517, 0.575 from +0.5 s) | 0.518, 0.722 |
| pidhold1 Hold | 1.00 | 0.39 | 0.028, 0.039 | 0.128, 0.060 |
| pidhold2 Hold | 0.99 | 0.49 | 0.030, 0.039 | -0.007, 0.050 |
(tau: log-linear fit of est-truth along the reset direction over [t_a, t_a+1.5 s]; the first-sample jump and the fit J differ by up to 20 %, so tau is +-0.1 s.)

## Answers
(a) The estimate jumps by +0.597 / +0.796 at t_a (est-truth 0.98-1.00 m along the reset direction), equal to delta_xy (0.995 m) in size and sign, same frame (NED, ref lat/lon constant).
(b) INDI held point: after the reset it sits at old + delta (inferred shift 0.594, 0.790 vs delta 0.597, 0.796; indi2 0.587, 0.789 vs 0.591, 0.795), i.e. shifted once and not re-captured. This is inferred from the acceleration setpoint, not logged directly.
(c) Yes. est-truth decays back to ~0 within about 1 s (+0.5 s: 0.19/0.25 m, +1 s: 0.03/0.08 m) with tau about 0.35-0.4 s and NO further counter increment (one each in xy, vxy, pos_ne). Cause in the EKF: the command has param3 = 0, so EKF2.cpp:585 uses the default accuracy kDefaultExternalPosAccuracy = 50 m; ekf.cpp:~346-353 then hard-resets the position state with variance 2500 m^2 (GNSS aiding is active) and the next GNSS fusions, with a Kalman gain near 1, pull it back to the GNSS position (innovation 0.6/0.8 at t_a, fused every sample). So the estimate returns to truth; the reset leaves a ~1 s spike, not a lasting offset.
(d) Stock Hold: the setpoint is re-pinned to the jumped estimate at t_a (+0.1 s: 0.598, 0.865) but the navigator loiter point (position_setpoint_triplet current lat/lon, local 0.032, 0.067) is not republished (one sample before and one 14 s after the event) and the setpoint decays back to it (0.545, 0.784 at +0.5 s, 0.218, 0.323 at +2 s, 0.057, 0.102 at +5 s, 0.032, 0.067 at +12 s). Truth moves only 0.13-0.23 m during the decay. The global anchor does not follow the transient jump.
(e) Verdict: both parts. Mechanism = the injected reset is not a pure reset (the estimate is dragged back to GNSS within ~1 s, so truth never moved), and a hold anchored in the local frame and shifted by delta_xy (INDI SetpointHold.cpp:59-63 via McIndiControl.cpp:393-397; POSCTL likewise) is left 1 m away from the true point after the estimate has returned. No sign/frame/ordering defect found: the shift is exactly delta, applied once. Stock Hold is immune only because its anchor is global (lat/lon) and its setpoint is re-pinned then relaxed to that anchor. With a real jump of the estimate (estimate stays at the new value, as after a real position reset) shifting the held point is the right behaviour and truth would not move.
Minimal fix options in words (no edit): (1) test side: send the 43003 with param3 (accuracy) small, or a path that does not let GNSS pull back, if the intention is a "pure" reset; (2) mode side: make the INDI hold anchor global (store lat/lon of the hold point and convert at each update, like the navigator loiter point) instead of shifting the local point by delta_xy; or keep the local shift but re-capture the hold point from the first estimate after the reset settles (fragile). Needs owner decision, option (2) changes the rebase design.

## Unverified
- The INDI held point is reconstructed (Kp, Kv, no integrator, no velocity limit), not logged; a direct log of the hold point (or position setpoint) is not available in indi_control_status.
- Whether a real (non-GNSS-pulled) reset behaves differently was not flown; seeds 1-2 analysed, indi3/pid2/pid3/pidhold3 not read.
- Navigator side of stock Hold (why the setpoint decays over ~5 s) not read in code, only seen in logs; the triplet was read for pidhold1 only.
- Time constant is a rough single-exponential fit (+-0.1 s).

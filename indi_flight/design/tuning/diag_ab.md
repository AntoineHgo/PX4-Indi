# Step 1 a) and b): outer-loop tracking diagnosis from logged flights (S402, no new flight)

Logs: `build/p6_refly_frozen_s337/indi_o1_lemniscate_s{1,2,3}.ulg` (binary 0986b4b7, no wind; same as `results/tracking_nominal/`) and
`indi_offb_vel_step_s{1,2,3}.ulg`. Script `bench/diag_outer_tracking.py` (self-test `bench/tests/test_diag_outer_tracking.py`), numbers in
`results/tuning_diag_s402/{lemn_s*,indi_offb_vel_step_s*}.json`. Flown gains: XY_P 1.2, XY_VP 2.4, Z_P 1, Z_VP 4, POS_LPF 10 Hz, POS_DLY 1, POS_TB 0.3 s, ACT_TC 0.033.
Tags: [log] measured on the log, [model] linear model or a reconstruction, [?] not verified. Seed 1 quoted, seeds 2-3 agree within 1-2 %.

## a) xy: the overshoot is not PI peaking, it is the delivered acceleration in the feed-forward path
Figure `results/tuning_diag_s402/lemn_s1_xy_split.png`.
1. [log] Feed-forward is full and on time. Stream 30 ms period; logged arrival is 2 ms after the analytic reference instant; ff amplitude 3.60 / 7.20 m/s2 (x / y), exact.
   In the module the ff goes straight into a_c (POS_LPF, POS_DLY, POS_TB act only on the measurement side), so no delay is added before a_c. [?] the 33 Hz staircase on the derived jerk (rate ff) was not examined.
2. [log] Feedback does not do the work: rms fb 0.40 / 0.57 vs ff 2.62 / 4.97 m/s2 (15 % / 11 %). Peak a_c 4.32 / 8.31 vs ff 3.60 / 7.20 (+20 % / +16 %). fb is in phase with ff (+14 % / +11 % at the line): it is the reaction to the outward error, not its source.
3. [log] The loss is after a_c. Achieved / a_c at the lemniscate line (x 0.135 Hz, y 0.27 Hz): gain 0.91 / 0.97, delay 25 / 38 ms (seeds 20-25 / 38-39 ms). Same with the accelerometer as the controller sees it (0.91 / 0.96, truth/accelerometer 1.01, 0 ms), so not a truth artefact. [?] why x (roll) delivers only 91 %, y (pitch) 97 % is not isolated (candidates: attitude P 6.5, blend POS_TB, G1 roll/pitch).
4. [log+model] Measured path/reference 1.033 / 1.082 (x 5.17 m, y 2.70 m peak; seeds 1.033-1.034 / 1.082-1.090). Linear model with ideal feed-forward, T = G(s2+Kv s+Kv Kp)/(s2+G(Kv s+Kv Kp)), with the measured G and the measured estimator transfer (position/velocity estimate vs truth: gain 0.97-1.0, delay <= 7 ms) gives 1.032 / 1.078: it reproduces the log. Exact identity T - 1 = (G - 1) S: |S| = 0.27 (x), 0.76 (y). y: delay part alone 1.077, gain part alone 1.026.
5. [model, contradicts a G2 number] With an ideal plant (G = 1) T = 1 at every frequency whatever Kv, Kp: the PI gains cannot cause overshoot with full ff. A pure 0.213 s delay (G2.ACCEL DM) would give |T| 1.33 at 0.27 Hz and 2.06 at 0.55 Hz; the log shows 1.08, and the log-measured G gives PM 59 deg, not 31. [?] G2.ACCEL PM 31 deg does not describe this loop; reason not found (G2 is a 1 m/s2 hover disturbance injection, scorer-derived L, single scorer).
Verdict a): not closed-loop peaking from the gains. Overshoot = ff passing a plant that delivers 0.91-0.97 of a_c, 20-39 ms late, with a loop (crossover 0.42 Hz) that only suppresses it by S 0.3-0.8 at 0.14-0.27 Hz.

## b) z: the lag is the tilt, not the collective chain
Figures `lemn_s1_z_chain.png`, `indi_offb_vel_step_s1_z_chain.png`.
1. [log] Lemniscate: z acceleration lags a_c,z by 0.30 s (cross-correlation 0.295-0.299 s; dominant line 0.54 Hz 0.287-0.293 s). Step: 0.18-0.19 s.
2. [log] Collective/actuator chain is short: collective command to measured rotor thrust 42 ms (lemniscate), 25-28 ms (step) = ACT_TC 0.033 + ESC; measured vertical thrust to achieved az -5..-8 ms, residual 0.08 m/s2 (step; the proxy fails on the lemniscate, residual 0.49 > az rms 0.2, so no stage claim there). Estimated vz tracks truth within 3 ms. Filters (2nd order 10 Hz on f and u, identical, cancel in t_f + a_c - a_f) [model].
3. [log + model] On the step the collective command jumps to |t_c| (g/cos of the demanded tilt, 27 deg) in one cycle, the truth tilt arrives 0.22-0.28 s later (cos(tilt) behind demand; demanded tilt reconstructed from a_c, q_d not logged). Vertical force c*cos(tilt) is then too large: +1.1-1.2 m/s2 (model) vs achieved +1.1 m/s2 (log), vz 0.19-0.20 m/s UP (NED -0.18..-0.20), climb 5.3-6.4 cm at 0.53 s (sign: up, not a dip), then undershoot -1.1 m/s2. a_c,z appears only afterwards (feedback of vz, Z_VP 4, no z ff), hence the apparent 0.19-0.30 s lag.
4. [model] Lemniscate: tilt-lag vertical force error rms 0.66, peak 1.2 m/s2 (kappa = g/THR_HOV); achieved az rms 0.20, z rms 3.1-3.4 cm, vz peak 0.11 m/s.
Verdict b): time is lost in the attitude path (tilt lags the demanded direction), and the collective is sized for the demanded tilt instead of the achieved one. Not in the thrust filter, ACT_TC or the z gains.

## Direction for step 2 (nothing changed)
- z (largest, simplest): size the collective from the vertical balance with the achieved tilt, c = -t_c,z / z_b,z (estimated attitude, clamped), so vertical force follows a_c,z with only the 25-40 ms actuator lag; expect the climb/dip on tilt transients to fall by most of the 1.1 m/s2 peak [model, needs a SITL run]. Z gains stay (z PM 60 deg).
- xy: feed-forward first. Lead a_ff, v_ff by the delivered delay (~0.035 s, via the jerk) and scale by 1/|G| (1.03-1.1); the model says y 1.08 -> ~1.00. First find why x delivers 0.91 (attitude P 6.5 and blend are the suspects).
- Then outer gains: model |T(0.27 Hz)|, S, PM for G = 0.97 e^(-j w 0.038): (Kp,Kv) (1.2,2.4) 1.049, 0.76, 59 deg; (1.2,3.6) 1.034, 0.49, 64; (1.5,4.8) 1.023, 0.33, 62 [model; the G2 PM 31 deg conflict must be settled before trusting these].

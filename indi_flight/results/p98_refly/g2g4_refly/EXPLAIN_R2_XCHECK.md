# R2 G2.ACCEL: why xy margins dropped, per-bin cross-check breaches, x_amp2.0_s1 INVALID

Freeze ba446c3aa1 (new) vs 8bd32ce9b5 (old, p85). Read-only analysis; scratch script /tmp/xc/xchk.py imports bench/g2_accel_cell.py unchanged and only swaps
`outer_law` (cross-check model) at run time, so "model + F5" numbers below are a what-if, not a scorer output. Logs: build/p98_g2g4/<cell>/z.ulg, build/p85/<cell>/z.ulg.

## 1. Loop break and cross-check; F5 is in the measured path, not in the model
- Break: c = `indi_control_status.acceleration_setpoint` (NED, position/velocity loop output, 100 Hz), a = vehicle_acceleration rotated to NED, d = sim force / 0.61 kg
  entering at the plant. L = -G_cd (G_ad - 1) / (G_ad (G_cd - 1)) (g2_accel_cell.py:351). Cross-check (:456) = (-G_cd/G_ad) / F per bin, i.e. measured -c/a against the
  model F(s) = Kv (Kp + s)/s^2 (`outer_law`, :213, gains MC_INDI_XY_P 0.6, XY_VP 2.4 read from the log). Model PM/GM = F x T_est (:476).
- F5 (51552f0957, ba446c3aa1; IndiPositionLoop.cpp `update`): `demand += _velocity_integral` (x,y), integral of (vsp - v) with gain MC_INDI_XY_VI_Z x XY_VP = 0.2 x 2.4
  = 0.48 1/s^2; vsp is the velocity setpoint after the position P term. This enters acceleration_setpoint, so it is inside c. Result: F_true = Kv (Kp + s)/s^2 x (1 + wz/s),
  wz = 0.2 rad/s. The scorer model has no integral term (stock P-PI, I = 0), and the param is logged (0.2) but never read. So F5 is in the measured path and absent from the model.
- Predicted extra lag, atan(wz/w): 0.20 Hz 9.0 deg, 0.25 Hz 7.3, 0.30 Hz 6.1, 0.35 Hz 5.2, crossover 0.38-0.40 Hz 4.6-5.0, 1.05 Hz 1.7, 2.9 Hz 0.6. Magnitude effect <= 0.11 dB.
- Measured: breached bins 0.20-0.35 Hz have -10.1..-17.1 deg (xcheck table). The same bins at p85 (no F5) were -1.4..-6.3 deg (unmodelled ZOH/EKF-type lag, all within 10).
  Excess new minus old about 6-11 deg = the 5-9 deg predicted plus bin noise.
- What-if (model F x (1 + wz/s)): per-bin breaches in xy go from 18 bins in 7 cells to 2 bins (both at 2.90 Hz, x_amp2.0_s1 -10.1, y_amp1.0_s2 -10.3 deg; item 4);
  model PM minus measured PM falls from 7.2-8.7 to 2.5-3.9 deg (p85, old model: 1.6-4.5). Example x_amp1.0_s1: phase at 0.20/0.25/0.30/0.35 Hz -19.9/-17.1/-9.0/-9.9 -> -10.9/-9.8/-2.9/-4.7.
- PM drop: measured PM p85 -> R2 drops 6.4/5.2/2.7/4.7/4.5/5.0/4.3, mean 4.7 deg; predicted lag at the new crossover 4.6-5.0 deg (|1 + wz/jw| = 1.003, crossover barely moves).
  Residual spread across cells (2.7-6.4) is cell-to-cell estimate scatter, not tested further. PM 45.5-48.2 is therefore the p85 PM minus the F5 lag.
- GM drop 8.6-9.0 -> 7.7-7.9: |L| is identical (x_amp1.0_s1, 1.05 Hz: 7.87 vs 7.82 dB). The plateau GM is the min over bins with phase within +-10 deg of -180 (g2_key2_outer_s164.py:82);
  the F5 lag moves the 1.05 Hz bin from -169.2 deg (outside) to -171.0 deg (inside), which pulls in a 7.8 dB bin. Classic GM only moved 8.77 -> 8.58 (phase crossing 1.166 -> 1.148 Hz).
  So the GM change is a window effect of the same 1.7 deg lag, not a gain change.

## 2. z cells (one breach each at 0.30-0.40 Hz)
F5 is xy only (demand(0), demand(1)); z model unchanged, so a different cause. Breached bin (phase, mag, coherence c / a):
z_s1 0.40 Hz -10.9 deg, -0.63 dB, 0.990 / 0.972; z_s2 0.40 Hz +11.8, -0.31, 0.967 / 0.919; z_s3 0.40 Hz +13.9, -0.33, 0.972 / 0.913; z2_s1 0.30 Hz +10.3, -0.98, 0.976 / 0.911.
Coherences are not low (0.91-0.99, vs 0.942 in the p85 z_s2 breach) but not high enough to rule out noise: with 4 averaged periods the coherence-based phase sigma is about 4-7 deg
(Carter approximation, unverified), so the breaches are 1.4-2.7 sigma. Sign alternates (-10.9, +11.8, +13.9, -4.5 at 0.4 Hz) so there is no systematic offset; z PM/GM/DM are unchanged
(PM 58.4-61.7 vs 59.5-61.6). Cross-cell scatter at 0.3-0.4 Hz is larger than p85 (about 11 vs 2 deg at 0.4 Hz): not explained, only 4 cells; candidate causes not tested
(F4 motor-gain learning on thrust, host load). Classification: low-coherence/noise at the lowest bins, unexplained scatter increase flagged. z_s3 plateau GM 14.58 dB (others 16.2) not examined.

## 3. x_amp2.0_s1: setpoint_hold on 1/9924 status samples
- Sample index 5116 of indi_control_status, t = 113.3462 s (ulog), window 76.85-176.85 s (inside). dt to previous 11.3 ms (others 10.0). Its acceleration_setpoint z = -0.22 vs
  -0.60/-0.54 on neighbours, y -0.001 vs -0.0167, x 1.384 vs 1.35-1.37. The next sample (113.3562) is hold = 0. The 42 hold samples at 61.9-62.3 s are the normal mode entry.
- Trigger (SetpointHold::select, SetpointHold.cpp:102): trajectory not `isFresh` = timestamp 0, `now_us < timestamp`, or age > 200 ms (kSetpointMaxAge_us), or timestamp < entry time, or `isUsable` false.
  `now` is `hrt_absolute_time()` taken at the top of the cycle (McIndiControl.cpp:569) and `_trajectory_setpoint_sub.update()` runs later (:629).
- Driver stream: not a gap. trajectory_setpoint is 20.0 ms spaced with one 21.3/18.7 ms jitter pair at 113.3438/113.3625 s; largest gap after entry 21.3 ms; sample age at the hold = 2.4 ms;
  fields finite in position, NaN in velocity/acceleration (usable). offboard_control_mode 100 ms spaced. So the 200 ms age rule did not fire.
- Most likely cause (not directly observable, `now` is not logged): the message was stamped after the cycle's `now` and before `update()`, so `now_us < timestamp_us` and the cycle held for one
  cycle. This is firmware behaviour of the new design (stale/held-setpoint safety), pre-existing (SetpointHold.* and the `now` ordering are not in the diff 8bd32ce9b5..ba446c3aa1), made more likely by scheduling jitter: R2
  xy windows hold 9896-9947 status samples vs 9997-9999 in p85 (status interval stretched by host load while the batch ran; unverified). 0 of the other 10 R2 cells and 0 of 11 p85 cells have a hold in the window.
- Effect on c: one 800 Hz cycle of a 100 Hz sample; for x about 0.03 m/s^2 against a 1.3 m/s^2 level, negligible for the FRF but the scorer rule (any hold = INVALID) stands.
- Remedy: a re-fly of that one cell is proportionate (rule is binary, margins 48.2 / 8.2 / 369 ms were fine, same freeze, same arguments). Expect it to recur at a low rate; do not excuse the sample.

## 4. Defect or expected?
- Margins and xy breaches: expected behaviour of the new design (F5 is a deliberate integral, wz 0.2 rad/s, documented as a decade below the velocity-loop crossover). The PM cost
  (about 4.7 deg, now 45.5-46.9 on 6 cells, 0.5-1.9 deg above the 45 limit) is a design consequence, not a regression of the loop.
- Scorer gap (not a firmware defect): the cross-check model F ignores MC_INDI_XY_VI_Z, so the cross-check is out of date for xy on this freeze. With the term in the model the
  xy breaches fall to the two 2.90 Hz bins and the margin-level dPM to 2.5-3.9 deg. Changing the scorer is not done here (read-only).
- Remaining 2.90 Hz bins (x_amp2.0_s1, y_amp1.0_s2, 10.1 and 10.3 deg vs 10.0): lag growing with frequency (-6.8..-10.3 deg at 2.25-2.9 Hz, scorer comment :52 "ZOH/EKF lags of the real c not modelled"); p85 had -7.2..-8.8 at 2.9 Hz;
  1.0-3.1 deg more now, cause not identified (F5 contributes 0.6 deg and is in the what-if). Unverified.
- x_amp2.0_s1 hold: pre-existing latent race between `now` capture and the setpoint subscription read (candidate firmware nit, one cycle, benign); not a driver gap.
- z breaches: noise-class on coherence 0.91-0.99 bins, unexplained wider scatter than p85; F5 not involved.

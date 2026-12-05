# A-69 yaw plant check (S335, read-only analysis, no flights, firmware untouched)

Script `indi_flight/bench/yaw_plant_fit.py`, test `indi_flight/bench/tests/test_yaw_plant_fit.py` (4 tests pass), logs `build/g2_rate_s330/yaw_*`. Reproduce: `python3 indi_flight/bench/yaw_plant_fit.py build/g2_rate_s330/yaw_800_s2 --lines`.
## 1. Is the G2 term in u, and what plant fits
- Firmware (/tmp/indi_pr_control, pr/indi-control): `indi_control_status.torque_measured = B * u_meas` (IndiAllocator.cpp:276-279), u_meas from motor rpm. The key-1/key-2 u is B x (rpm/W_MAX)^2 from esc_status. Both EXCLUDE the G2 term (rpm^2 is the drag torque only). The controller does model it: `(G1 + G2 s) Delta = nu - (1+c) a` (indi_rate_control.hpp:59-62), i.e. it assumes yaw accel = G1 (u + d) + G2 du/dt.
- Fit per line, Y = j w Omega / G1 (sensor_gyro), regressors D (injected, key-2 scale), U, j w U. Yaw_800_s2, MC_INDI_G1_Y 205, G2_Y 27 (G2/G1 = 0.1317 s):
  - M0, Y = aD + bU (old check): residual 0.31 (10-30 Hz), 0.77 (3-12), 0.80 (1-30). Reproduces A-69.
  - M1, Y = aD + bU + c jwU: a 0.996, c 0.131 s (vs 0.1317, within 1 %), residual 1.8 % (10-30 Hz), 2.3 % (3-12), 4.0 % (1-30). Free b is ill conditioned at 10-30 Hz (b 0.07; U and jwU nearly collinear), so quote b = 1 fixed: a 0.953, c 0.136, residual 3.8 %.
  - No free parameter, a = b = 1, c = G2/G1: residual 4.6 % (800 Hz s1/s2), 7.0-7.4 % (400 Hz), 10.0 % (267 Hz, reported only). 3-12 Hz is worse (9, 13, 17 %): fitted b 0.73-0.84, a 0.87-0.93, i.e. U (rpm path) overstates u by 15-25 % below 12 Hz, unexplained (rotor lag / rpm-to-torque shape suspected, not tested).
  - Roll/pitch need no such term (A-69 / KEY2: 1 %).
## 2. Is the margin computation affected
- Yes, not only the plant check. The injected d bypasses the rotor, so the true plant input is Ue = (1 + tau s) U, tau = G2/G1, not U. Break at the plant input: L = -Ue/(Ue + D). The scored L = -U/(U + D) uses the wrong v = U + D (the correct d' = D/(1 + tau s)). At 1.2 Hz |tau s| = 1, so the error is large. Synthetic test: L_eff reproduces the true loop to 1e-9, scored L is off by > 30 %.
- Same lines, same key-2 margin routine, lines <= 25 Hz (1 + 5 cells):
| cell | scored PM / GM / DM | corrected PM / GM / DM (fc) |
|---|---|---|
| yaw_800_s1 | 76.95 / 16.68 dB / 178.9 ms | 48.9 / 9.46 dB / 22.6 ms (6.0 Hz) |
| yaw_800_s2 | 76.97 / 16.66 / 178.8 | 48.5 / 9.67 / 22.1 (6.1 Hz) |
| yaw_400_s1 | 75.66 / 17.36 / 177.2 | 50.1 / 10.21 / 25.4 (5.5 Hz) |
| yaw_400_s2 | 75.49 / 17.34 / 177.3 | 50.3 / 10.47 / 25.6 (5.5 Hz) |
| yaw_267_s1 | 74.47 / 17.68 / 176.7 | 52.0 / 10.55 / 28.9 (5.0 Hz) |
  Corrected PM 48.5-52 still passes 45, GM 9.5-10.5 passes 6, but the "yaw PM ~75 / DM 177 ms" numbers were wrong (artifact of the missing term).
## 3. Change for the yaw re-fly scorer (g2_rate_cell.py and g2_rate_key2_cli.py, axis yaw only)
1. Use Ue = (1 + j w G2/G1) U (tau = MC_INDI_G2_Y / MC_INDI_G1_Y from the log parameters; 0 for roll/pitch) in L = -Ue/(Ue+D) before coherence and margins.
2. Add the plant check (this script: M1 and the a = b = 1, c = G2/G1 residual at 10-30 Hz) and require residual < 10 % (met: 4.6-7.4 % at 800/400 Hz).
3. Re-run the yaw coherence/validity rule: the crossover moves to 5-6 Hz, so the "within one decade" rule now reaches 50-60 Hz where lines >= 31.6 Hz fail 0.9 (key 2 note); the re-fly must decide the rule, not this script.
## Unverified
- Corrected margins use the scored-L lines <= 25 Hz without re-evaluating coherence of L_eff; coherence of U+D, Ue+D not recomputed.
- Sim side not read: that gz applies rotor inertia reaction with J_r giving G2 = 27 (S107 doc: J_r in SDF "not found by grep"); the fit (c within 1-5 % of 0.1317) supports it indirectly.
- The 15-25 % low-frequency (< 12 Hz) U overstatement; one log per cell, no repeat variance. Stale: A-39 notes PM/GM mismatch in yaw; may share this cause (not checked).

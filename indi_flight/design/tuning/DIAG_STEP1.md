# Step 1 diagnosis (owner directive 2026-12-08), S402

Logs already flown (build/p6_refly_frozen_s337, frozen config D-FREEZE-0986b4b7); no flight, no firmware change.
Details: `diag_ab.md` (items a, b), `diag_cde.md` (items c, d, e). Figures: `results/tuning_diag_s402/`.
Scripts: `bench/diag_outer_tracking.py` (self-test `bench/tests/test_diag_outer_tracking.py`), `bench/diag_step_drag_yaw.py`.

| item | finding | basis |
|---|---|---|
| a xy | Feed-forward is used in full and on time (33 Hz stream 2 ms late, no filter before a_c); feedback is 11-15 % rms of ff. Overshoot comes from the achieved/commanded acceleration ratio at the lemniscate line: gain 0.91 (x) / 0.97 (y), delay 25 / 38 ms. A linear model with the measured plant predicts path/ref 1.032 / 1.078 vs measured 1.033 / 1.082. Not closed-loop peaking from the outer gains (|S| 0.27 / 0.76 barely suppresses the mismatch). | log + model |
| a open | Why x delivers only 91 % of a_c; why G2.ACCEL measures PM 31 deg when the plant seen on the lemniscate implies ~59 deg. | unverified |
| b z | z accel lags a_c,z 0.30 s (lemniscate), 0.19 s (step). Rotor chain costs only 25-42 ms. Cause: the collective jumps to g/cos(theta_desired) in one cycle while the real tilt arrives 0.22-0.28 s later: ~1.1 m/s2 vertical excess, the vehicle climbs 5-6 cm (NED vz -0.19, a climb, not a dip). | log (tilt reconstructed from a_c; q_d not logged) |
| c STEP_RP | Not a definition mismatch: scorer quantity = the one the law closes on (truth 2.399 vs accel-derived 2.400 m/s2). The 8.7 % gap is a ramp still rising at release (tilt lag 1.2 deg = the whole gap); 5 P6 cells 8.1-9.5 %. Reason (iv) does not apply; fix by tuning. | log |
| d yaw | 1.3 deg offset = estimator heading bias vs truth (present before INDI engages, 0.3-1.7 deg by seed); controller error ~0.01 deg. | log |
| e PID | Rate P/I/D are hand-scaled x500 values in 4040 (0.03/0.06/0.0006 r/p, 0.1/0.05/0 yaw), att P 8/8/3, all MPC_XY_*/MPC_Z_* stock. Not tuned for quad5in (ref_airframe_model.md says so). PID margins exist only for roll/pitch rate 800 Hz: PM 40.9/42.1 deg, GM 8.9/9.5 dB (one seed, old binary). | files + logs |

Consequence for step 2: the outer-loop gains are not the first lever. The two shown causes sit in the attitude/tilt
path that feeds the outer loop: the collective is sized for the desired tilt, not the achieved one (z), and the
achieved acceleration falls short and late of the command (xy).

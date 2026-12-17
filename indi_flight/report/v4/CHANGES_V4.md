
## Ch 3 and ch 4 (design text, freeze 84a82071; task 2)

Changed since v3 (one line per section, for the appendix list):

Chapter 3 (03_architecture.tex)
- sec:arch_mode: changed since v3: readiness list adds tilt 20 deg, rate 1 rad/s, estimates; reasons reported as arming-check event enum (C6); prevent-arming flag; position loss over 1 s reported unavailable; inactive gyro callback 100 Hz.
- sec:arch_takeover: changed since v3: direct-actuator setpoint published only after a successful entry and returned to stock at exit (C6); vehicle_thrust_setpoint published with the allocated collective (C3).
- sec:arch_flow: changed since v3: allocator base passes through the same delay and filter chain H as the measured acceleration (C1); stale-rpm fallback is the allocator actuator model (C4).
- sec:arch_alloc: changed since v3: base state filtered by H and clamped into [0, g_i] (C1, C2); priority roll/pitch > thrust > yaw with collective lowered only, 15 % yaw margin (C2); thrust limits MPC_THR_MIN/MAX/XY_MARG (C2).
- sec:arch_entry: changed since v3: entry checks (landed, estimates, tilt, rate) in the entry itself, also after kill; configuration and geometry latched at entry; `stop` refused while armed and active (C6).
- sec:arch_zero: changed since v3: lists event enum, Kconfig dependency, and the simulation-only changes (gz bridge, scenario player) (C8).

Chapter 4 (04_inner_loop.tex)
- sec:inner_law (ground handling): changed since v3: landed or ground contact gives zero torque increment, not only zero feedback (C3). New subsection "Rejected cycles": fault hold zeroes the increment, holds the last command up to 3 cycles (C1).
- INC_MAX: changed since v3: limit is per second, bound per cycle is INC_MAX times Ts (C7).
- sec:inner_feedback: changed since v3: rotor-speed check uses the esc_status frame counter, newest good report accepted (Q67); model and allocator share the exact exp discretisation (C1); delays in seconds (C7); motor-state path added as third filter copy.
- sec:inner_base (new): changed since v3: filtered base state u_base = H{u_state}, torque request tau_cmd - B u_base, unsaturated command independent of the base (C1).
- sec:inner_motorloss: changed since v3: stale motor takes gain times the allocator actuator model state; recovery ramp starts at the model value of that cycle (C4).
- sec:inner_alloc: changed since v3: base is the filtered clamped state; priority order and collective-only lowering (C2); allocation not usable repeats the last command (C6).
- sec:inner_reentry: changed since v3: entry bounds checked in the entry itself, config latched (C6).
- Table tab:inner_params: changed since v3: defaults are the module defaults of the yaml at 84a82071 (G1 176.5/175.7/12.43, G2 0.1565, delays in s, INC_MAX 800 1/s); airframe column carries the 5-inch values (G1 1757/1640/205, G2 27, K 8.5, ACT_TC 0.033, W_MAX 2700, ROLL_P/PITCH_P 9) (C7).

Build: report/pdf_v4/build.sh rc 0, no undefined references. Not touched: any other chapter.

Unverified (ch 3 and 4):
- Unverified: that the land detector now reacts to the published vehicle_thrust_setpoint; the v3 sentence on thrust-based ground contact was removed because the code and C3 notes do not settle it.
- Unverified: that selecting the mode on the ground is accepted by the commander (C6C notes say so; commander code not read). Text says only that the mode does not start and arming in it is refused.
- Unverified: "inner_base" text that the filter output is clamped again to [0, g_i]: read in IndiControlCycle.cpp (u_base constrain), the lib itself does not clamp.
- Unverified: the effect of C1 on the linear margin model (chapter 6) is not stated here; PLAN says the model does not include the synchronised base.
- Unverified: delay conversion rounds to the nearest sample (lroundf in delaySamples); yaml says "converted to controller cycles". The position loop delay MC_INDI_POS_DLY is in ch 5, not checked.
- Unverified: the C8 claim of zero stock diff was checked with git diff --stat against main (stock flight code unchanged except enums.json, msg, CMake lists, logged_topics, rc.mc_apps, rcS); no file-by-file diff read.
- Unverified: "inactive 100 Hz" is kInactiveInterval_us = 10000 in ModeActivation.hpp; the restore and fallback behaviour was not read.
- Not covered here (belongs to ch 5/10): MPC_THR_* behaviour details, MC_INDI_THR_MIN removal, C5 anti-alias path.

## Ch 7 G3 text (task 4), changed since v3
- Verdict now NOT PASSED on items 2 and 5 (v3: items 2, 3, 5). Counts from g3_q67/SCORE_SUMMARY_INDI.md: item 1 0 of 147; item 2 9 (all INDI only); item 3 0; item 4 4 raw, 0 counted (Q35 C); item 5 12 (11 INDI only, 147 shared); 23 draws with any fail (v3 49), 96 clean (v3 70).
- Draws 75, 76, 143 entry refused again; body-rate values and ack times taken from RC1.md.
- Item 4 table reduced to draws 135-138 (v3 had 9 draws); item-4 GNSS-delay analysis, item-2 6-draw 1.66-2.25 Hz note and item-5 three-group classification from v3 removed (not repeated on this freeze).
- Summary row G3 in the ch 7 table updated.
- Kept as-is, marked `% STALE v3`: figure g3_b150 caption, all of subsection "Tracking compared with the PID reference" (figure captions and text numbers from ba446c3a); figures are a later task.
- Not touched, still carry v3 G3 numbers: 00_summary.tex, 01_introduction.tex, 08_limits.tex, B_review_changes.tex, C_traceability.tex.

### Unverified (G3 text)
- Plant factors shared by the failing draws of items 2 and 5: not in the score files, stated as not investigated.
- PID reference reused from the p98 re-fly; same-draw identity checked on draw 96 only (SCORE file).
- Rate-bound cause of the entry refusal rests on code reading and rate values, ack not decoded (RC1.md).
- Item 4 comparison uses horizontal RMS (guard does not name the metric); one flight per stack and draw.
- PID item-2/5 draw lists and v3 comparison counts are taken from SCORE_SUMMARY_INDI.md, not from SCORES_PID.md directly.
- Text says "Both scorers agree" per SCORES_INDI.md; PID scorer agreement not re-checked.

## Ch 5 outer loop and ch 9 bring-up (task 3), changed since v3
Chapter 5 (05_outer_loop.tex)
- sec:outer_cascade: changed since v3: velocity limits are the stock MPC_XY_VEL_MAX, MPC_Z_VEL_MAX_UP, MPC_Z_VEL_MAX_DN (C7).
- sec:outer_thrust: changed since v3: hover thrust is latched at entry and on parameter change from hover_thrust_estimate (valid, strictly inside MPC_THR_MIN/MAX) else MPC_THR_HOVER; MC_INDI_THR_HOV removed (C7).
- sec:outer_filters: changed since v3: force filter fed per vehicle_acceleration sample (anti-alias, C5); filters redesigned when the position period moves by more than 10 %, outputs kept; MC_INDI_POS_DLY in seconds (0 to 0.04), converted to cycles of 10 ms (C7).
- sec:outer_sat: changed since v3: tilt limit MPC_TILTMAX_AIR (library cap 85.9 deg), thrust limits MPC_THR_MIN/MAX, horizontal margin MPC_THR_XY_MARG; MC_INDI_THR_MIN (stale in v3 text) and MC_INDI_TILT_MAX removed; above-maximum rule described with the margin (C2, C7).
- sec:outer_resets: changed since v3: position loss over 1 s gives level hold at hover thrust and "unavailable".
- Table tab:outer_params: changed since v3: rows XY_VMAX, VMAX_UP, VMAX_DN, TILT_MAX, THR_MIN, THR_HOV removed; XY_P quad value 0.6; POS_DLY in s. New list of reused stock parameters (incl. MC_*RATE_MAX).
Chapter 9 (09_bringup.tex)
- sec:bring_bench: changed since v3: MC_INDI_EN needs a restart; reasons are the enum mc_indi_not_ready_reason_t in an arming check warning event, two config-invalid error events, prevent-arming flag, `stop` refused while armed and active (C6); ERPM_DLY in s; G1/G2 defaults are the x500 values, 4040 carries the 5-inch values; ACT_TC default 0.05, 4040 0.033; hover thrust row uses MPC_THR_HOVER and the estimate; new row for the stock limits (C7).
- sec:bring_flight: changed since v3: reason numbers on the loss cases, config latched at entry, entry bounds also after kill (C6).

Unverified (ch 5 and 9):
- Unverified: level hold at hover thrust after 1 s without accepted position input: kPositionLossMax_us and the C7C test names read, hold attitude code not read.
- Unverified: that the mode does not start on the ground via the commander (only evaluateReadiness reason 4 read).
- Unverified: the x500 default G1/G2 values describe the x500 simulation model (C7D/C7_X500_G1 notes, not flown).
- Unverified: "tone above Nyquist removed" rests on the C5 unit test only; no flight.
- Unverified: position-loop landed uses landed only (not ground_contact), per code read at McIndiControl.cpp l.431.
- Unverified: ch 9 "refused after a kill" from C6 notes, not simulated.
- Unverified: delay rounding to nearest cycle for POS_DLY and the cap of 4 cycles read in the code, not tested on hardware.
- Not touched: sec:outer_gap blend text (no change found in the code read for ch 5 beyond the above); other chapters that may still cite MC_INDI_THR_*, MC_INDI_TILT_MAX (A_parameters, others): not checked.

Appendix A (A_parameters.tex)
- ch:A_parameters: changed since v3: rows XY_VMAX, VMAX_UP, VMAX_DN, TILT_MAX, THR_MIN, THR_HOV removed (31 MC_INDI_* remain, as in yaml at 84a820713c); G1_R/P/Y and G2_Y defaults now 176.5/175.7/12.43/0.1565 (1757/1640/205/27 are the 4040 values); ERPM_DLY 0.0015 s, POS_DLY 0.01 s, DELAY in s, INC_MAX 800 1/s; 4040 values added for ROLL_P/PITCH_P (9) and XY_P (0.6); new list of reused stock MPC_*/MC_*RATE_MAX parameters.
- Mismatch found: v4 appendix claimed ROLL_P, PITCH_P flown at defaults and listed no XY_P value; 4040 sets 9, 9 and 0.6. Ch 4/5 tables agree with the yaml and 4040 (no mismatch found there).

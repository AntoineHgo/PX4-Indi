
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

"""Scenario table for the SITL benchmark runner (v0).

All durations are SIM seconds. Every scenario starts after the vehicle hovers at ~5 m in offboard mode.

mode:   "position"  -> hold the position/yaw captured at offboard start
        "attitude"  -> roll/pitch/yaw attitude setpoints (deg, yaw relative to initial yaw), thrust = hover
        "rate"      -> body-rate setpoints (deg/s), thrust = hover
axis:   which channel the segment values drive (roll | pitch | yaw | rollpitch = roll and pitch together)
segments: (name, duration_s, value). `settle` segments are not step events (value 0, lead-in);
          every other segment starts a step from the previous value to `value`.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import disturbance as _dist  # noqa: E402  profile constants only (stdlib imports)

STEP_DEG = 15.0
DIAG_STEP_DEG = 20.0
YAW_STEP_DEG = 45.0
RATE_STEP_DPS = 120.0

LEMNISCATE = dict(shape="lemniscate", ax=4.0, ay=2.0, w=5.0 / math.sqrt(32.0), laps=2, ramp_s=3.0)
CIRCLE_FAST = dict(shape="circle", r=4.0, z_amp=1.0, w=7.0 / 4.0, laps=3, ramp_s=3.0)
# Stage-8 outer-loop set O1-O7 (plan/s8_impl_spec.md sec. 5; new paths, never used for tuning; frozen in scenarios.md
# sec. 10 only after the O-13 pid_tuned pre-check). O1: Gerono lemniscate 10 m x 5 m, peak speed 6 m/s (at phi = 0 the
# speed is w sqrt(ax^2 + 4 ay^2)). O2: circle r 5 m at 5 m/s with a vertical sine of 1.5 m peak to peak (8 m/s and then
# 6.5 m/s were replaced after the O-13 pre-check: pid_tuned saturated 20 % / 7.6 % of the time and O5 crashed at both,
# collective thrust saturated by the circle plus the com_shift weight, results/s8i_o13_precheck.md).
# O6: vertical sine 2 m peak to peak, period 4 s (2.5 m/s^2 peak).
LEMNISCATE_O1 = dict(shape="lemniscate", ax=5.0, ay=2.5, w=6.0 / math.sqrt(50.0), laps=2, ramp_s=3.0)
CIRCLE_O2 = dict(shape="circle", r=5.0, z_amp=0.75, w=5.0 / 5.0, laps=3, ramp_s=3.0)
ZSINE_O6 = dict(shape="zmulti", harm=[1], amps=[1.0], w=math.pi / 2, laps=4, ramp_s=2.0)


def _traj_segments(traj, hold_s=3.0):
    return [("settle", 3.0, 0.0), ("traj", _traj_dur(traj), 0.0), ("hold", hold_s, 0.0)]


# Diagnostic vertical multisine (stage-8 finding 2, a_f / t_f lag identification): base period 4 s, harmonics 1, 3, 7, 13
# (0.25 to 3.25 Hz), each with an acceleration amplitude of about 0.8 m/s^2, 6 periods.
Z_MULTISINE = dict(shape="zmulti", harm=[1, 3, 7, 13], amps=[0.3, 0.036, 0.0066, 0.0019], w=math.pi / 2, laps=6,
                   ramp_s=2.0)


def _traj_dur(traj):
    return 2 * math.pi * traj["laps"] / traj["w"] + traj["ramp_s"]


def _attitude_steps(axis, amp, dur):
    return [
        ("settle", 2.0, 0.0),
        ("up", dur, +amp),
        ("zero1", dur, 0.0),
        ("down", dur, -amp),
        ("zero2", dur, 0.0),
    ]


def _rate_pulses(n=3):
    seq = [("settle", 2.0, 0.0)]
    for i in range(n):
        seq += [(f"pulse{i}_up", 0.25, +RATE_STEP_DPS), (f"pulse{i}_gap1", 2.0, 0.0),
                (f"pulse{i}_down", 0.25, -RATE_STEP_DPS), (f"pulse{i}_gap2", 2.0, 0.0)]
    return seq


SCENARIOS = {
    "hover": dict(mode="position", axis=None, segments=[("hold", 30.0, 0.0)]),
    "hover_long": dict(mode="position", axis=None, segments=[("hold", 60.0, 0.0)]),  # G2 margin windows (S40)
    "hover_xlong": dict(mode="position", axis=None, segments=[("hold", 150.0, 0.0)]),  # G2 xy cells, TP 20 x NP 5 (S87)
    "step_roll": dict(mode="attitude", axis="roll", segments=_attitude_steps("roll", STEP_DEG, 3.0)),
    # T9: plant mismatch, Ixx and Iyy x1.3 in the sim (controllers unchanged), T2 attitude step pattern.
    # model_variant: scale factors, see bench/model_variant.py (reused by held-out H5).
    "mismatch_inertia": dict(mode="attitude", axis="roll", segments=_attitude_steps("roll", STEP_DEG, 3.0),
                             model_variant=dict(ixx=1.3, iyy=1.3)),
    "step_pitch": dict(mode="attitude", axis="pitch", segments=_attitude_steps("pitch", STEP_DEG, 3.0)),
    "step_yaw": dict(mode="attitude", axis="yaw", segments=_attitude_steps("yaw", YAW_STEP_DEG, 4.0)),
    # Held-out H6: simultaneous roll and pitch steps.
    "step_diag": dict(mode="attitude", axis="rollpitch", segments=_attitude_steps("rollpitch", DIAG_STEP_DEG, 3.0)),
    "rate_step_roll": dict(mode="rate", axis="roll", segments=_rate_pulses(3)),
    # Held-out H5: combined plant mismatch (inertia x0.8 on all three axes, mass x1.15, motor time constants x2),
    # flown as two runs: the T2 attitude step pattern and the T4 rate pulses (D-h5).
    "mismatch_combined_att": dict(mode="attitude", axis="roll", segments=_attitude_steps("roll", STEP_DEG, 3.0),
                                  model_variant=dict(ixx=0.8, iyy=0.8, izz=0.8, mass=1.15, tau=2.0)),
    # Diagnostics for H5 (not part of the benchmark, never used for tuning): each H5 plant change on its own.
    "diag_h5_tau": dict(mode="attitude", axis="roll", segments=_attitude_steps("roll", STEP_DEG, 3.0),
                        model_variant=dict(tau=2.0)),
    "diag_h5_inertia": dict(mode="attitude", axis="roll", segments=_attitude_steps("roll", STEP_DEG, 3.0),
                            model_variant=dict(ixx=0.8, iyy=0.8, izz=0.8, mass=1.15)),
    "mismatch_combined_rate": dict(mode="rate", axis="roll", segments=_rate_pulses(3),
                                   model_variant=dict(ixx=0.8, iyy=0.8, izz=0.8, mass=1.15, tau=2.0)),
    # Trajectories (mode "trajectory"): the segment named "traj" flies a closed path from the hold position with
    # position, velocity and acceleration feedforward (bench/run_scenario.py traj_pva); other segments hold position.
    # T5: Gerono lemniscate 8 m x 4 m, peak speed 5 m/s (w = 5 / sqrt(32)), 2 laps.
    "traj_lemniscate": dict(mode="trajectory", axis=None, traj=LEMNISCATE,
                            segments=[("settle", 3.0, 0.0), ("traj", _traj_dur(LEMNISCATE), 0.0), ("hold", 3.0, 0.0)]),
    # Held-out H1: circle radius 4 m at 7 m/s (w = 1.75 rad/s) with a +-1 m vertical sine (2 m peak to peak), 3 laps.
    "traj_circle_fast": dict(mode="trajectory", axis=None, traj=CIRCLE_FAST,
                             segments=[("settle", 3.0, 0.0), ("traj", _traj_dur(CIRCLE_FAST), 0.0), ("hold", 3.0, 0.0)]),
    # Stage-8 set O (see LEMNISCATE_O1). Disturbances start with the path (dist_segment "traj"); the hold after the path
    # is long enough for the whole injector profile (gust_x 28 s, payload_add / com_shift 30 s).
    "o1_lemniscate": dict(mode="trajectory", axis=None, traj=LEMNISCATE_O1, segments=_traj_segments(LEMNISCATE_O1)),
    "o2_circle_z": dict(mode="trajectory", axis=None, traj=CIRCLE_O2, segments=_traj_segments(CIRCLE_O2)),
    "o3_lemniscate_gust": dict(mode="trajectory", axis=None, traj=LEMNISCATE_O1, disturbance="gust_x",
                               dist_segment="traj", segments=_traj_segments(LEMNISCATE_O1, 12.0)),
    "o4_lemniscate_payload": dict(mode="trajectory", axis=None, traj=LEMNISCATE_O1, disturbance="payload_add",
                                  dist_segment="traj", segments=_traj_segments(LEMNISCATE_O1, 13.0)),
    # O5 flies com_shift on the near-level vertical sine: the injector's world-fixed torque (level-hover approximation)
    # projects onto body yaw at the circle's 15-35 deg tilts and saturated yaw for pid_tuned (results/s8i_o13_precheck.md).
    "o5_zsine_com_shift": dict(mode="trajectory", axis=None, traj=ZSINE_O6, disturbance="com_shift",
                               dist_segment="traj", segments=_traj_segments(ZSINE_O6, 16.0)),
    "o6_zsine_mass": dict(mode="trajectory", axis=None, traj=ZSINE_O6, segments=_traj_segments(ZSINE_O6),
                          model_variant=dict(mass=1.15)),
    "o7_lemniscate_tau2": dict(mode="trajectory", axis=None, traj=LEMNISCATE_O1, segments=_traj_segments(LEMNISCATE_O1),
                               model_variant=dict(tau=2.0)),
    # Diagnostic only (outside the T/H/V sets, never used for tuning or a verdict): vertical excitation for the a_f / t_f
    # lag identification of INDI POS (bench/ident_s8_delay.py).
    "diag_z_multisine": dict(mode="trajectory", axis=None, traj=Z_MULTISINE,
                             segments=[("settle", 3.0, 0.0), ("traj", _traj_dur(Z_MULTISINE), 0.0), ("hold", 3.0, 0.0)]),
    # Held-out H4: motor 2 thrust x0.6 from the start of the T5 lemniscate.
    "motor_loss_2": dict(mode="trajectory", axis=None, traj=LEMNISCATE,
                         motor_fault=dict(segment="traj", motor=2, thrust_scale=0.6),
                         segments=[("settle", 3.0, 0.0), ("traj", _traj_dur(LEMNISCATE), 0.0), ("hold", 3.0, 0.0)]),
    # Disturbance scenarios (bench/disturbance.py). Position mode; the segment named "dist" starts the disturbance
    # profile (profile time 0 = start of that segment). The key `disturbance` selects the injector profile.
    # gust_x: profile 28 s = 2 ramp + 10 hold + 1 gust + 15 hold at 3 m/s. payload_add: step held 30 s.
    # inner-loop disturbance rejection: roll, pitch, yaw torque steps of 2 s each (disturbance.py torque_steps, 12 s)
    "torque_steps": dict(mode="position", axis=None, disturbance="torque_steps",
                         segments=[("settle", 5.0, 0.0), ("dist", 15.0, 0.0)]),
    "gust_x": dict(mode="position", axis=None, disturbance="gust_x",
                   segments=[("settle", 10.0, 0.0), ("dist", 28.0, 0.0)]),
    "payload_add": dict(mode="position", axis=None, disturbance="payload_add",
                        segments=[("settle", 10.0, 0.0), ("dist", 30.0, 0.0)]),
    # Held-out H2/H3, same structure as T6/T7 (profiles in bench/disturbance.py).
    "gust_diag": dict(mode="position", axis=None, disturbance="gust_diag",
                      segments=[("settle", 10.0, 0.0), ("dist", 27.6, 0.0)]),
    "com_shift": dict(mode="position", axis=None, disturbance="com_shift",
                      segments=[("settle", 10.0, 0.0), ("dist", 30.0, 0.0)]),
    # Plant fault (T8): attitude mode (level hold + yaw step). At the start of the segment named "loss" the runner sets
    # SIM_GZ_EC_MIN1/MAX1 (motor 0) to sqrt(scale) x their start value; omega = MIN + (MAX-MIN)*c and gz thrust ~ omega^2, so
    # thrust of motor 0 is `scale` x nominal at every command. Same plant change for every controller.
    # segments: 5 s settle, 10 s hold with the weak motor, 45 deg yaw step 4 s, back to 0 for 4 s.
    "motor_loss_0": dict(mode="attitude", axis="yaw", motor_fault=dict(segment="loss", motor=0, thrust_scale=0.7),
                         segments=[("settle", 5.0, 0.0), ("loss", 10.0, 0.0), ("up", 4.0, +YAW_STEP_DEG),
                                   ("zero", 4.0, 0.0)]),
}

# Stage-2 held-out set (plan/s2_heldout_v2.md, frozen in scenarios.md v2): run with --sim v2 only. Step pattern and rate
# pulses of H5, with one actuator or telemetry change each so that a loss is attributable. V7-V9 are H2, H3 and T8
# (gust_diag, com_shift, motor_loss_0) flown on the v2 configuration and need no new entry.
_ATT = dict(mode="attitude", axis="roll", segments=_attitude_steps("roll", STEP_DEG, 3.0))
_RATE = dict(mode="rate", axis="roll", segments=_rate_pulses(3))
_V_PLANT = {
    "tau2": dict(model_variant=dict(tau=2.0)),                                    # V1 slow actuator
    "asym": dict(model_variant=dict(tau_down=3.0)),                               # V2 slow spin-down
    "lat": dict(sim_params=dict(SIM_GZ_ERPM_LAT=2)),                              # V3 eRPM latency +2 frames
    "drop": dict(sim_params=dict(SIM_GZ_ERPM_DRP=0.2)),                           # V4 dropouts (+ total loss below)
}
for _k, _plant in _V_PLANT.items():
    SCENARIOS[f"v2_{_k}_att"] = {**_ATT, **_plant}
    SCENARIOS[f"v2_{_k}_rate"] = {**_RATE, **_plant}
# S81 manual-mode stick scenarios (run_scenario.py --stick-mode): the throttle stick follows the vertical velocity of
# ZSINE_O6 (altctl / posctl: vertical-velocity demand; stabilized / acro: thrust about hover), then a hold segment.
# Segment times are from the observed main mode. No --sched (runner streams MANUAL_CONTROL).
SCENARIOS["stick_zsine_o6"] = dict(mode="stick", axis=None, traj=ZSINE_O6,
                                   segments=[("settle", 3.0, 0.0), ("stick", _traj_dur(ZSINE_O6), 0.0), ("hold", 3.0, 0.0)])
# S214 (GATES "Owner amendment S214", Q30 B) dedicated G3 scenarios: the main segment of o1_lemniscate / stick_zsine_o6 (G5 keeps
# those two unchanged), then one hold of G3_HOLD_S starting at the arrival from the main segment. Since Q33 the injected events
# start in the event hover before the main segment (below); the steady wind and the final sag stay on to the end (g3_run sets wind
# hold_to_end and the sag ramp_s). Item 3 = last 10 s of the hold, item 6 = last 20 s.
G3_HOLD_S = 35.0
# Q33 (GATES "Owner amendment Q33"): settle -> event hover -> main segment -> hold. The event hover is a hover at the settle
# position (neutral sticks in stick mode) in which every G3 injected event starts: fault step and wind ramp at its start t0, gust
# at t0 + G3_GUST_OFFSET_S (fixed gust_x timing). Its length is derived from the disturbance.py gust_x profile constants:
# gust end + G3_EVENT_QUIET_S (item 5 allows 5 s to recover and 5 s without re-excursion). Steady wind, drawn faults and the final
# sag stay on to the end of the run; the sag is a slow ramp from the scenario start, not an event.
G3_GUST_OFFSET_S = _dist.WIND_RAMP_T + _dist.WIND_HOLD1_T       # 12 s after the event-hover start
G3_GUST_END_S = G3_GUST_OFFSET_S + _dist.GUST_T                 # 13 s
G3_EVENT_QUIET_S = 10.0
G3_EVENT_HOVER_S = G3_GUST_END_S + G3_EVENT_QUIET_S             # 23 s
G3_EVENT_SEGMENT = "event"
SCENARIOS["g3_lemniscate"] = dict(mode="trajectory", axis=None, traj=LEMNISCATE_O1,
                                  segments=[("settle", 3.0, 0.0), (G3_EVENT_SEGMENT, G3_EVENT_HOVER_S, 0.0),
                                            ("traj", _traj_dur(LEMNISCATE_O1), 0.0), ("hold", G3_HOLD_S, 0.0)])
SCENARIOS["g3_stick_zsine"] = dict(mode="stick", axis=None, traj=ZSINE_O6,
                                   segments=[("settle", 3.0, 0.0), (G3_EVENT_SEGMENT, G3_EVENT_HOVER_S, 0.0),
                                             ("stick", _traj_dur(ZSINE_O6), 0.0), ("hold", G3_HOLD_S, 0.0)])
# S153 --ground-arm: the runner's own phase sequence replaces the segments (placeholder for the mode='stick' check)
SCENARIOS["stick_ground_arm"] = dict(mode="stick", axis=None, traj=None, segments=[("settle", 1.0, 0.0)])
# S136 G5.1 flight-mode stick steps (GATES 5b): throttle at hover, roll / pitch / yaw doublets from stick_profile.step_sticks
# (fly with --stick-mode acro or stabilized). The "stick" segment is 3 axes x 3.5 s.
SCENARIOS["stick_steps"] = dict(mode="stick", axis=None, traj=None, steps=True,
                                segments=[("settle", 3.0, 0.0), ("stick", 10.5, 0.0), ("hold", 3.0, 0.0)])
# S138 G5.2 position-mode stick steps (GATES 5b): z step (2 s) + 6 s centred, posctl only x step (up to 2.5 s, ended by the runner at
# 3 m of travel) + 6 s centred. altctl runs drop the x segments (runner). Sticks from stick_profile.pos_step_sample by segment name.
SCENARIOS["stick_pos_steps"] = dict(mode="stick", axis=None, traj=None, pos_steps=True,
                                    segments=[("settle", 3.0, 0.0), ("zstep", 2.0, 0.0), ("zhold", 6.0, 0.0),
                                              ("xstep", 2.5, 0.0), ("xhold", 6.0, 0.0), ("hold", 3.0, 0.0)])
SCENARIOS["v2_drop_att"]["erpm_loss"] = dict(motor=0, start="up", end="zero1")              # 3 s on motor 0
SCENARIOS["v2_drop_rate"]["erpm_loss"] = dict(motor=0, start="pulse1_up", end="pulse1_down")  # 2.25 s
_VIB3 = dict(sim_params=dict(SIM_GZ_VIB_ACC=3.0, SIM_GZ_VIB_GYR=0.15))           # V5 vibration x3
SCENARIOS["v2_vib3_hover"] = {**SCENARIOS["hover"], **_VIB3}
SCENARIOS["v2_vib3_att"] = {**_ATT, **_VIB3}
SCENARIOS["v2_sag_att"] = {**_ATT, "thrust_sag": dict(scale=0.85)}               # V6 thrust -15 % over the window

# Stage-2 held-out set V' (scenarios.md section 9, frozen for v3, run with --sim v2 only). Same patterns and hooks as V:
# W1/W2 = T8 segments with another motor / scale, W3 = motors 0 and 3 at 0.85 from "up" (motor_fault `motors` list),
# W4 = V6 hook at 75 %, W5 = V1 (tau x2 from the start) plus motor 2 at 0.8 from "up".
SCENARIOS["vp_loss1_06"] = {**SCENARIOS["motor_loss_0"], "motor_fault": dict(segment="loss", motor=1, thrust_scale=0.6)}
SCENARIOS["vp_loss2_08"] = {**SCENARIOS["motor_loss_0"], "motor_fault": dict(segment="loss", motor=2, thrust_scale=0.8)}
SCENARIOS["vp_gain03_att"] = {**_ATT, "motor_fault": dict(segment="up", motors=[0, 3], thrust_scale=0.85)}
SCENARIOS["vp_sag75_att"] = {**_ATT, "thrust_sag": dict(scale=0.75)}
SCENARIOS["vp_tau2_loss2_att"] = {**_ATT, **_V_PLANT["tau2"], "motor_fault": dict(segment="up", motor=2, thrust_scale=0.8)}

# Stage-5 slice 2 (S70): position-mode thrust gap. Offboard position hold, motors lose thrust at segment "up" and stay lost.
_S5_GAP = dict(mode="position", axis=None, segments=[("settle", 15.0, 0.0), ("up", 5.0, 0.0), ("hold", 40.0, 0.0)])
SCENARIOS["s5_gap085"] = {**_S5_GAP, "motor_fault": dict(segment="up", motors=[0, 1, 2, 3], thrust_scale=0.85)}
SCENARIOS["s5_loss08"] = {**_S5_GAP, "motor_fault": dict(segment="up", motor=2, thrust_scale=0.8)}

# Stage-5 P98: ALTCTL thrust gap. Neutral sticks (no "stick" segment), motors lose 15 % at "up" and stay lost (D-ALTCTL-Z).
SCENARIOS["s5_gap085_altctl"] = dict(mode="stick", axis=None, traj=ZSINE_O6,
                                     segments=[("settle", 15.0, 0.0), ("up", 5.0, 0.0), ("hold", 40.0, 0.0)],
                                     motor_fault=dict(segment="up", motors=[0, 1, 2, 3], thrust_scale=0.85))
# S103: same in manual POSCTL (fly with --stick-mode posctl), G5 pre-test of the position-mode thrust gap.
SCENARIOS["s5_gap085_posctl"] = {**SCENARIOS["s5_gap085_altctl"]}


# S131 AUTO smoke (mode "auto": navigator-driven, run_scenario.run_auto). `commander takeoff` to takeoff_alt, hold in loiter,
# optional mission (square, (north_m, east_m) from home), then RTL or land; the run ends at auto-disarm.
_AUTO_P = {"NAV_ACC_RAD": 2.0, "RTL_RETURN_ALT": 10.0, "RTL_DESCEND_ALT": 5.0, "RTL_LAND_DELAY": 0}
SCENARIOS["auto_tour"] = dict(mode="auto", axis=None, segments=[], auto=dict(
    takeoff_alt=5.0, hold_s=10.0, end="rtl", mission_max_s=120.0, post_mission_s=3.0,
    mission=[(20.0, 0.0), (20.0, 20.0), (0.0, 20.0), (0.0, 0.0)], params={**_AUTO_P, "MIS_TAKEOFF_ALT": 5.0}))
# G5.4 RTL-from-20 m row: same as auto_tour but the mission ends at (20, 20), so RTL starts about 28 m from home.
SCENARIOS["auto_rtl20"] = dict(SCENARIOS["auto_tour"], auto=dict(SCENARIOS["auto_tour"]["auto"], mission=[(20.0, 0.0), (20.0, 20.0)]))
SCENARIOS["auto_land10"] = dict(mode="auto", axis=None, segments=[], auto=dict(
    takeoff_alt=10.0, hold_s=10.0, end="land", params={**_AUTO_P, "MIS_TAKEOFF_ALT": 10.0}))

# S133 T7: offboard WITHOUT position setpoint. mode "velocity": the segment value is vx [m/s] sent as a velocity-only
# SET_POSITION_TARGET_LOCAL_NED (run_scenario.Sim.send_vel; position and acceleration ignored, yaw held, vy = vz = 0).
SCENARIOS["offb_vel_step"] = dict(mode="velocity", axis=None,
                                  segments=[("settle", 3.0, 0.0), ("vstep", 5.0, 2.0), ("vhold", 4.0, 0.0)])

# S139 G5.7 (GATES 5b "G5.7 exact test"): 3 s settle, posctl pitch stick (3 m/s) 4 s, then 10 mode switches 2.0 s apart
# (P posctl, A altctl, S stabilized, H hold), pitch stick in P segments, centred in A / S / H, 3 s posctl centred.
# seg_modes: segment -> mode sent by MAV_CMD_DO_SET_MODE at the segment start; seg_sticks: segment -> (mode, pitch stick).
_MS10 = [("p0", "posctl"), ("e1", "altctl"), ("e2", "posctl"), ("e3", "stabilized"), ("e4", "posctl"), ("e5", "hold"),
         ("e6", "posctl"), ("e7", "altctl"), ("e8", "stabilized"), ("e9", "hold"), ("e10", "posctl")]
_MS10_SEGS = [("settle", 3.0, 0.0), ("p0", 4.0, 0.0)] + [(n, 2.0, 0.0) for n, _ in _MS10[1:]] + [("end", 3.0, 0.0)]
SCENARIOS["mode_switch10"] = dict(
    mode="stick", axis=None, traj=None, segments=_MS10_SEGS,
    seg_modes={n: m for n, m in _MS10[1:]},
    seg_sticks={"settle": ("posctl", False), "end": ("posctl", False),
                **{n: (m, m == "posctl") for n, m in _MS10}})
# S139 G5.3 hold: posctl settle 3 s, switch to HOLD (AUTO_LOITER) with centred sticks, wind (override json) 2 s later, 28 s window.
SCENARIOS["hold_wind"] = dict(
    mode="stick", axis=None, traj=None, disturbance="gust_x", dist_segment="dist",
    segments=[("settle", 3.0, 0.0), ("hsettle", 2.0, 0.0), ("dist", 28.0, 0.0), ("tail", 1.0, 0.0)],
    seg_modes={"hsettle": "hold"},
    seg_sticks={"settle": ("posctl", False), "hsettle": ("hold", False), "dist": ("hold", False), "tail": ("hold", False)})

# S327 G5.7 AMEND row (MODE_GATE_AMENDMENTS.md line 69): 10 edges with INDI mode (nav 23, MAV_CMD_DO_SET_MODE 4/11) as I.
# Sequence P->I, I->P, P->I, I->H, H->I, I->A, A->I, I->S, S->I, I->P; same settle/pitch-stick layout as mode_switch10
# (pitch stick 3 m/s in posctl segments only, centred elsewhere).
_MS10I = [("p0", "posctl"), ("e1", "indi"), ("e2", "posctl"), ("e3", "indi"), ("e4", "hold"), ("e5", "indi"),
          ("e6", "altctl"), ("e7", "indi"), ("e8", "stabilized"), ("e9", "indi"), ("e10", "posctl")]
_MS10I_SEGS = [("settle", 3.0, 0.0), ("p0", 4.0, 0.0)] + [(n, 2.0, 0.0) for n, _ in _MS10I[1:]] + [("end", 3.0, 0.0)]
SCENARIOS["mode_switch10_indi"] = dict(
    mode="stick", axis=None, traj=None, segments=_MS10I_SEGS,
    seg_modes={n: m for n, m in _MS10I[1:]},
    seg_sticks={"settle": ("posctl", False), "end": ("posctl", False),
                **{n: (m, m == "posctl") for n, m in _MS10I}})
# S147 G5.10 (GATES 5b): sustained saturation. Available thrust 2.0 x hover (0.274 of nominal, hover 0.137) for 5 s ("sat",
# motor_fault all motors, `reset` returns the cumulative scale to 1 at "rec") with a 3 m x position step; then at full scale
# a 37 m x / 15 m up step (first try 20 m / 4 m: no saturation, cmd max 0.49) ("agg") that saturates the motors. seg_pos = NED offset from the hold position per segment.
SCENARIOS["sat_sustained"] = dict(
    mode="position", axis=None,
    segments=[("settle", 3.0, 0.0), ("sat", 5.0, 0.0), ("rec", 10.0, 0.0), ("agg", 8.0, 0.0), ("aghold", 12.0, 0.0)],
    seg_pos={"sat": [3.0, 0.0, 0.0], "rec": [3.0, 0.0, 0.0], "agg": [40.0, 0.0, -15.0], "aghold": [40.0, 0.0, -15.0]},
    motor_fault=[dict(segment="sat", motors=[0, 1, 2, 3], thrust_scale=0.274),
                 dict(segment="rec", motors=[0, 1, 2, 3], thrust_scale=1.0, reset=True)])

# S187 G5.10 SAT part, owner Q21 (GATES "Owner amendments S187"): thrust scale 0.30 (T/W 2.19, hover cmd ~0.46) applied during the
# settled hover ("hov", 4 s), then at "sat" a 3 m climb (NED z -3) plus the 3 m x step; "rec" resets the scale to 1 (as sat_sustained).
# Separate from sat_sustained, which keeps its other users (g510_check, S147 results). Event name "sat" is what g510_score_motors reads.
SCENARIOS["sat_q21"] = dict(
    mode="position", axis=None,
    segments=[("settle", 3.0, 0.0), ("hov", 4.0, 0.0), ("sat", 6.0, 0.0), ("rec", 10.0, 0.0)],
    seg_pos={"sat": [3.0, 0.0, -3.0], "rec": [3.0, 0.0, -3.0]},
    motor_fault=[dict(segment="hov", motors=[0, 1, 2, 3], thrust_scale=0.30),
                 dict(segment="rec", motors=[0, 1, 2, 3], thrust_scale=1.0, reset=True)])

# S178 G5.10 redefined full-scale part (GATES owner amendment S175, Q9 b): stabilized, full throttle + full roll stick for 1 s
# (raw z 1000, y 1000), then centred sticks. Fly with --stick-mode stabilized. No existing scenario can command it
# (seg_sticks had centred / pitch-3 m/s only; stick_steps uses 0.5 of the stick).
SCENARIOS["g510_stab_full"] = dict(
    mode="stick", axis=None, traj=None,
    segments=[("settle", 3.0, 0.0), ("full", 1.0, 0.0), ("rec", 9.0, 0.0)],
    seg_sticks={"settle": ("stabilized", False), "full": ("stabilized", False, {"y": 1000, "z": 1000}),
                "rec": ("stabilized", False)})

"""S343 G2.STEP_YAW driver: INDI mode (nav 23), stock take-off to 10 m, POSCTL hover, entry, then absolute-setpoint rows of the frozen-binary player ("sp x y z yaw", position of the hover point (0, 0, -9.9), yaw 91 deg from 0.5 s after entry), at T_ON = 10 s the yaw steps to 136 deg (+45 deg exactly in trajectory_setpoint, position unchanged), held HOLD_S = 4 s, then back to the pre-step setpoint. The frozen player has no relative-yaw row (sp_hold/pva keep the captured heading), so the position part is absolute: the hover point was within 0.07 m in xy and z -9.84..-9.97 in earlier logs, hence a settled <= 0.1 m / 0.5 deg correction 9.5 s before the step. Writes run.json (scenario step_yaw, t_window_start_us = anchor + T_ON - 2 s) for g2_step_metrics.py. args: speed name seed axis(yaw). Copy of the S343 STEP_RP driver: NO TUNE overrides, MC_INDI_W_MAX override removed (4040 airframe defaults fly: K 8.5, ACT_TC 0.033, W_MAX 2700); only MC_INDI_EN and the sim/harness params are set. S336 text: G2.STEP_RP driver (INDI mode, nav 23): stock take-off to 10 m, POSCTL hover, entry into INDI mode, 10 s hold, then an ACCELERATION step (trajectory_setpoint with NaN x/y position and velocity, finite x/y acceleration; z held by position) of g*tan(15 deg) along body y (roll) or x (pitch) for HOLD_S, then a zero-velocity brake, then POSCTL and land. args: speed name seed axis(roll|pitch). Parameter overrides from env TUNE as in drive_shaped.py. Flight sequence copied from p6_k_resp_s336/drive_shaped.py."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # PX4_CUSTOM_MAIN_MODE_AUTO, PX4_CUSTOM_SUB_MODE_EXTERNAL1 (px4_custom_mode.h); nav_state 23
import run_scenario as rs

SPEED, NAME, SEED, AXIS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]   # AXIS roll|pitch
TASK, MODE = "step", "indi"
import math
YAW0_DEG = 91.0       # absolute pre-step heading (NED, deg), ~ the hover heading (90.5-91.2 in the S343 roll/pitch logs); commanded from 0.5 s after entry, so the step is exactly 45 deg
YAW_ABS_DEG = YAW0_DEG + 45.0
HOVER_XYZ = (0.0, 0.0, -9.9)   # absolute NED hover point of the position part of the step row (hover xy within 0.07 m, z -9.84..-9.96 in the S343 roll/pitch logs); the frozen player has no relative-yaw row
T_ON = 10.0; HOLD_S = 4.0; BRAKE_S = 3.0; T_STOP = T_ON + HOLD_S + BRAKE_S
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p6_g2_step_yaw_s343/" + NAME
os.makedirs(OUT, exist_ok=True)
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=float((sys.argv[1] if len(sys.argv)>1 else "1")), seed=int(sys.argv[3]) if len(sys.argv)>3 else 1, paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
[rs.LOG_TOPICS.append(t) for t in ("indi_control_status","vehicle_command","action_request","event","vehicle_command_ack") if t not in rs.LOG_TOPICS]
sim = rs.Sim(a)
vel = [0.0, 0.0]
gs = lambda: (vel[0]**2 + vel[1]**2) ** 0.5
log = []
def note(s):
    log.append(f"sim_t={sim.t:.2f} wall={time.time()-t0:.0f} {s}"); print(log[-1], flush=True)
_run = sim.run
def run2(d, sp=None, **k):
    return _run(d, sp=(lambda: sim.mav.mav.manual_control_send(sim.sysid, 0, 0, 500, 0, 0)), **k)
sim.run = run2
t0 = time.time()
sim.wall0 = t0

INDI = MODE == "indi"
G53 = False
NAN = "nan"
us = lambda t: int(round(t * 1e6))
prows = [f"{us(T_ON)} sp {HOVER_XYZ[0]} {HOVER_XYZ[1]} {HOVER_XYZ[2]} {math.radians(YAW_ABS_DEG):.7f}",   # step: absolute position of the hover point, yaw absolute
         f"{us(T_ON + HOLD_S)} sp {HOVER_XYZ[0]} {HOVER_XYZ[1]} {HOVER_XYZ[2]} {math.radians(YAW0_DEG):.7f}"]   # return: the pre-step setpoint
META = {"axis": AXIS, "t_on": T_ON, "t_release": T_ON + HOLD_S, "t_stop": T_STOP}
NAV = 23 if INDI else 14
if INDI:
    pre = ["0 anchor nav_state=23", f"500000 sp {HOVER_XYZ[0]} {HOVER_XYZ[1]} {HOVER_XYZ[2]} {math.radians(YAW0_DEG):.7f}"]
else:
    pre = ["0 anchor nav_state=2", "500000 sp_hold", "1000000 pva 0 0 0 0 0 0 0 0 0", "3000000 mode_offboard", "4000000 anchor nav_state=14", "500000 sp_hold"]
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 1 if INDI else 0, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    _t = "\n".join(pre + prows) + "\n"
    os.makedirs(sim.rootfs, exist_ok=True)
    open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t)
    sim.start_gz(); sim.start_px4()
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 10.0, "NAV_DLL_ACT": 0}.items():
        sim.set_param(k, v)
    sim.cli("px4-logger", "stop"); time.sleep(1)
    sim.cli("px4-logger", "start", "-b", "200", "-t", "-p", "actuator_motors", "-f")
    sim.wait_log("Ready for takeoff", 180)
    sim.connect()
    _rm = sim.mav.recv_match
    def _rm2(*aa, **kk):
        m = _rm(*aa, **kk)
        if m is not None and m.get_type() == "LOCAL_POSITION_NED":
            vel[0], vel[1] = m.vx, m.vy
        return m
    sim.mav.recv_match = _rm2
    sim.run(1.0, what="warmup")
    sim.run(None, until=lambda: sim.t >= 30, wall_timeout=200, what="wait30")
    for i in range(40):
        if sim.cmd(400, 1): break
        sim.run(1.0, what="arm_retry")
    sim.run(None, until=lambda: sim.armed, wall_timeout=30, what="armed"); note("armed")
    assert sim.cmd(22, float("nan"), 0, 0, float("nan"), float("nan"), float("nan"), float("nan")), "takeoff rejected"
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -9.7, wall_timeout=120, what="climb"); note(f"climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")  # POSCTL main mode 3
    sim.run(20.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
    if INDI:
        r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"INDI DO_SET_MODE ack {r}")
        sim.run(None, until=lambda: (sim.main_mode, sim.sub_mode) == (INDI_MAIN, INDI_SUB), wall_timeout=30, what="indi_entry")
    else:
        sim.run(None, until=lambda: sim.main_mode == 6, wall_timeout=60, what="offboard_entry")
    t_entry = sim.t; note(f"entered main={sim.main_mode} sub={sim.sub_mode} t_entry={t_entry:.2f} pos={sim.pos}")
    sim.run(None, until=lambda: sim.t >= t_entry + T_STOP + 1.5, wall_timeout=200, what="steps"); note(f"steps end pos={sim.pos} vel_xy={gs():.2f} main={sim.main_mode} sub={sim.sub_mode}")
    r = sim.cmd(176, 1, 3, 0); note(f"back posctl ack {r}")
    if not r:
        r2 = sim.cmd(176, 1, 4, 3); note(f"FALLBACK Hold ack {r2}")
    sim.run(8.0, what="exit_hover"); note(f"exit hover main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
    sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land"); note("disarmed")
    sim.run(2.0, what="post"); note("OK")
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()
    try:
        import glob, shutil
        from pyulog import ULog
        ul = sorted(glob.glob(os.path.join(sim.rootfs, "**", "*.ulg"), recursive=True), key=os.path.getmtime)[-1]
        shutil.copy(ul, OUT + "/flight.ulg")
        d = {x.name: x.data for x in ULog(ul, message_name_filter_list=["sim_schedule_applied"]).data_list}["sim_schedule_applied"]
        anc = float(d["anchor_us"][d["anchor_us"] > 0][0] if INDI else d["anchor_us"][-1]) * 1e-6
        seen = {round(float(x) * 1e-6 - anc, 3) for x in d["t_sched_us"]}
        mode = "indi" if INDI else "pid_offboard"
        ok = all(any(abs(e - T) < 0.06 for e in seen) for T in (META["t_on"], META["t_release"]))
        json.dump({"mode": mode, "nav_state": NAV, "axis": AXIS, "tune": "none (shipped 4040 defaults)", "anchor_s": anc, "yaw_abs_deg": YAW_ABS_DEG, "yaw0_deg": YAW0_DEG, "hover_xyz_cmd": list(HOVER_XYZ),
                   "t_on_sched_s": anc + META["t_on"], "t_release_sched_s": anc + META["t_release"], "window": [anc, anc + T_STOP],
                   "edges_logged_as_applied": bool(ok)}, open(OUT + "/steps.json", "w"), indent=1)
        json.dump({"scenario": "step_yaw", "t_window_start_us": int(round((anc + T_ON - 2.0) * 1e6)), "seed": int(SEED), "note": "t_on scheduled at anchor+10 s (= t_window_start + 2 s)"}, open(OUT + "/run.json", "w"), indent=1)
    except BaseException as ex2:
        print("json FAILED", type(ex2).__name__, ex2, flush=True)

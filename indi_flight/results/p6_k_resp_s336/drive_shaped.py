"""S309 shaped-setpoint driver with acceleration feed-forward (D-OWNER-Q43, Q46; the player sends the ax ay az columns in trajectory_setpoint.acceleration) for G5.2 and G5.3M, INDI (nav 23) and PID reference (stock OFFBOARD, MC_INDI_EN 0). args speed name seed task(g52|g53m) mode(indi|pid). Flight sequence copied from p6_g5_2_s299/drive.py and p6_g5_3m_s300/drive.py; only the setpoint rows differ (read from setpoints_<task>_shaped.txt, the same file for both modes)."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # PX4_CUSTOM_MAIN_MODE_AUTO, PX4_CUSTOM_SUB_MODE_EXTERNAL1 (px4_custom_mode.h); nav_state 23
import run_scenario as rs

SPEED, NAME, SEED, TASK, MODE = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]   # TASK g52|g53m, MODE indi|pid
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p6_k_resp_s336/work/" + NAME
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
G53 = TASK == "g53m"
SPF = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p6_g5_shaped_ff_s309" + "/setpoints_%s_shaped.txt" % TASK   # identical file for INDI and PID
prows = [l for l in open(SPF).read().split("\n") if l and not l.startswith("#")]
META = eval(open(SPF).readline().split("; ", 1)[1])   # meta dict written by setpoint_shaping.py
T_STOP = META["t_stop"]
NAV = 23 if INDI else 14
if INDI:
    pre = ["0 anchor nav_state=23", "500000 sp_hold"]
else:
    pre = ["0 anchor nav_state=2", "500000 sp_hold", "1000000 pva 0 0 0 0 0 0 0 0 0", "3000000 mode_offboard", "4000000 anchor nav_state=14", "500000 sp_hold"]
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 1 if INDI else 0, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ, **{kk: vv for kk, vv in (p.split("=") for p in os.environ.get("TUNE","").split(",") if p)}}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    _t = "\n".join(pre + prows) + "\n"
    os.makedirs(sim.rootfs, exist_ok=True)
    open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t)
    sim.start_gz(); sim.start_px4()
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 5.0 if G53 else 3.0, "NAV_DLL_ACT": 0}.items():
        sim.set_param(k, v)
    if not INDI:   # P8.5.a: pin MPC limits to INDI's and apply the PID params file (PID_PARAMS) before arming, as p84b_campaign/drive.py; INDI path untouched
        sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p83c_pid")
        import pid_cfg
        _pp = pid_cfg.apply(sim, note)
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
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= (-4.7 if G53 else -2.7), wall_timeout=120, what="climb"); note(f"climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")  # POSCTL main mode 3
    sim.run(20.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
    if INDI:
        r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"INDI DO_SET_MODE ack {r}")
        sim.run(None, until=lambda: (sim.main_mode, sim.sub_mode) == (INDI_MAIN, INDI_SUB), wall_timeout=30, what="indi_entry")
    else:
        sim.run(None, until=lambda: sim.main_mode == 6, wall_timeout=60, what="offboard_entry")
    t_entry = sim.t; note(f"entered main={sim.main_mode} sub={sim.sub_mode} t_entry={t_entry:.2f} pos={sim.pos}")
    sim.run(None, until=lambda: sim.t >= t_entry + T_STOP, wall_timeout=200, what="steps"); note(f"steps end pos={sim.pos} vel_xy={gs():.2f} main={sim.main_mode} sub={sim.sub_mode}")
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
        if not G53:
            ok = all(any(abs(e - T) < 0.06 for e in seen) for T in (META["z"]["t_on"], META["z"]["t_release"], META["x"]["t_on"], META["x"]["t_release"]))
            json.dump({"mode": mode, "nav_state": NAV, "window": [anc, anc + T_STOP], "anchor_s": anc, "edges_logged_as_applied": bool(ok),
                       "z": {k: (anc + v if k.startswith("t_") else v) for k, v in META["z"].items() if k != "peak"},
                       "x": {k: (anc + v if k.startswith("t_") else v) for k, v in META["x"].items() if k != "peak"}}, open(OUT + "/steps.json", "w"), indent=1)
        else:
            legs = META["legs"]
            ok = all(any(abs(e - T) < 0.06 for e in seen) for T in [L[k] for L in legs for k in ("t0", "t1")])
            json.dump({"mode": mode, "nav_state": NAV, "anchor_s": anc, "cruise_mps": META["cruise_mps"], "hold_s": META["hold_s"], "edges_logged_as_applied": bool(ok),
                       "waypoints_ne_m": [L["wp"] for L in legs], "window": [anc + legs[0]["t0"], anc + T_STOP],
                       "legs": [dict(wp=L["wp"], start_s=anc + L["t0"], end_s=anc + L["t1"]) for L in legs]}, open(OUT + "/waypoints.json", "w"), indent=1)
    except BaseException as ex2:
        print("json FAILED", type(ex2).__name__, ex2, flush=True)

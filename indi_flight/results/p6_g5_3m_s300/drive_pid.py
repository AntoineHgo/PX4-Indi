"""S300 G5.3 4-waypoint mission as trajectory_setpoint legs (P6.G5.3M), PID reference (stock OFFBOARD, MC_INDI_EN 0). args speed name seed. Derived from p6_g5_2_s299/drive_pid.py."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # PX4_CUSTOM_MAIN_MODE_AUTO, PX4_CUSTOM_SUB_MODE_EXTERNAL1 (px4_custom_mode.h); nav_state 23
import run_scenario as rs

OUT = os.path.dirname(os.path.abspath(__file__)) + "/" + (sys.argv[2] if len(sys.argv)>2 else "flight2")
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
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 0, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    # G5.3 mission: legs from SCENARIOS["auto_tour"] waypoints (north, east from home = entry point), position ramp at CRUISE with matching
    # velocity feed-forward (velocity ends as a step at each leg end), hold HOLD_S at each waypoint. Row position = offset from sp_hold.
    from scenarios import SCENARIOS
    WPS = [tuple(w) for w in SCENARIOS["auto_tour"]["auto"]["mission"]]
    CRUISE = 5.0     # MPC_XY_CRUISE (ULog initial parameter, checked by the scorer)
    HOLD_S, T_FIRST = 3.0, 1.0
    legs = []; tt = T_FIRST; prev = (0.0, 0.0)
    for w in WPS:
        dist = ((w[0]-prev[0])**2 + (w[1]-prev[1])**2) ** 0.5; dur = dist / CRUISE
        legs.append(dict(wp=list(w), frm=list(prev), t0=tt, t1=tt+dur, dist=dist, dir=[(w[0]-prev[0])/dist, (w[1]-prev[1])/dist]))
        tt += dur + HOLD_S; prev = w
    T_STOP = round(tt, 1)
    def cmd_at(t):
        p = [0.0, 0.0]; v = [0.0, 0.0]
        for L in legs:
            if t >= L["t1"]: p = list(L["wp"])
            elif t >= L["t0"]:
                p = [L["frm"][i] + L["dir"][i] * CRUISE * (t - L["t0"]) for i in range(2)]; v = [L["dir"][i] * CRUISE for i in range(2)]
        return p, v
    rows = ["0 anchor nav_state=2", "500000 sp_hold", "1000000 pva 0 0 0 0 0 0 0 0 0", "3000000 mode_offboard", "4000000 anchor nav_state=14", "500000 sp_hold"]
    t = 1.0
    while t < T_STOP - 0.1:
        p, v = cmd_at(t)
        rows.append(f"{int(round(t*1e6))} pva {p[0]:.4f} {p[1]:.4f} 0 {v[0]:.4f} {v[1]:.4f} 0 0 0 0"); t = round(t + 0.1, 3)
    _t = "# S300 G5.3 mission legs (position ramp + velocity ff), entry-relative times; legs %s\n" % [(L["wp"], L["t0"], L["t1"]) for L in legs] + "\n".join(rows) + "\n"
    os.makedirs(sim.rootfs, exist_ok=True)
    open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t); open(OUT + "/sim_schedule.txt", "w").write(_t)
    sim.start_gz(); sim.start_px4()
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 5.0, "NAV_DLL_ACT": 0}.items():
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
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -4.7, wall_timeout=120, what="climb"); note(f"climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")  # POSCTL main mode 3
    sim.run(20.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
    sim.run(None, until=lambda: sim.main_mode == 6, wall_timeout=60, what="offboard_entry")   # player rows: mode_offboard
    t_entry = sim.t; note(f"OFFBOARD entered main={sim.main_mode} sub={sim.sub_mode} t_entry={t_entry:.2f} pos={sim.pos}")
    sim.run(None, until=lambda: sim.t >= t_entry + T_STOP, wall_timeout=200, what="mission"); note(f"steps end pos={sim.pos} vel_xy={gs():.2f} main={sim.main_mode} sub={sim.sub_mode}")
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
    try:   # flight.ulg + steps.json (edges in the ULog sim-time base: anchor_us of the logged sim_schedule_applied + the schedule offsets)
        import glob, shutil
        from pyulog import ULog
        ul = sorted(glob.glob(os.path.join(sim.rootfs, "**", "*.ulg"), recursive=True), key=os.path.getmtime)[-1]
        shutil.copy(ul, OUT + "/flight.ulg")
        d = {x.name: x.data for x in ULog(ul, message_name_filter_list=["sim_schedule_applied"]).data_list}["sim_schedule_applied"]
        anc = float(d["anchor_us"][-1]) * 1e-6   # the offboard anchor (last)
        seen = {round(float(x) * 1e-6 - anc, 3) for x in d["t_sched_us"]}   # t_sched_us is absolute (anchor + row time)
        ok = all(any(abs(e - T) < 0.06 for e in seen) for T in [L[k] for L in legs for k in ("t0", "t1")])
        json.dump({"mode": "pid_offboard", "nav_state": 14, "anchor_s": anc, "cruise_mps": CRUISE, "hold_s": HOLD_S, "edges_logged_as_applied": bool(ok),
                   "waypoints_ne_m": [list(w) for w in WPS], "window": [anc + legs[0]["t0"], anc + T_STOP],
                   "legs": [dict(wp=L["wp"], start_s=anc + L["t0"], end_s=anc + L["t1"]) for L in legs]}, open(OUT + "/waypoints.json", "w"), indent=1)
    except BaseException as ex2:
        print("waypoints.json FAILED", type(ex2).__name__, ex2, flush=True)

"""S299 G5.3 hold in wind, INDI mode: args speed name seed. Derived from S297 N3 drive.py (INDI entry at hover, constant sp_hold) plus the v1 G5.3 wind (disturbance.py gust_x, steady 5, peak 8, dir 0, started like run_scenario.py hold_wind). Writes run.json (disturbance.onset_us) and flight.ulg for bench/g53_hold_check.py."""
import os, sys, time, json, argparse
MODE = sys.argv[4] if len(sys.argv) > 4 else "indi"   # P8.5.a: optional 4th arg indi|pid (default indi = P6 driver); pid = stock OFFBOARD hold, MC_INDI_EN 0, PID_PARAMS applied
INDI = MODE == "indi"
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
    for k, v in {"MC_INDI_EN": 1 if INDI else 0, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    T_WIND = 2.0   # wind onset after INDI entry (v1: wind 2 s after the HOLD edge)
    T_WIN = 28.0
    _t = "# S299 G5.3 hold in wind: INDI entry, constant setpoint = entry point\n0 anchor nav_state=23\n500000 sp_hold\n"
    if not INDI:   # same pre-entry sequence as p6_k_resp_s336/drive_shaped.py PID mode, then the constant hold setpoint
        _t = "# P8.5.a G5.3 hold in wind, PID: stock OFFBOARD, constant setpoint = entry point\n0 anchor nav_state=2\n500000 sp_hold\n1000000 pva 0 0 0 0 0 0 0 0 0\n3000000 mode_offboard\n4000000 anchor nav_state=14\n500000 sp_hold\n"
    os.makedirs(sim.rootfs, exist_ok=True)
    open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t); open(OUT + "/sim_schedule.txt", "w").write(_t)
    sim.start_gz(); sim.start_px4()
    # idle wind injector, same call as run_scenario.py for scenario hold_wind (wind override steady 5, peak 8, dir 0 deg)
    sim.spawn(["python3", "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/disturbance.py", "--profile", "gust_x", "--out", OUT,
               "--model", "quad5in_0", "--wind-steady", "5.0", "--wind-peak", "8.0", "--wind-dir", "0.0"], "disturbance.stdout")
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 3.0, "NAV_DLL_ACT": 0}.items():
        sim.set_param(k, v)
    if not INDI:   # P8.5.a: as p84b_campaign/drive.py
        sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p83c_pid")
        import pid_cfg
        _pp = pid_cfg.apply(sim, note)
    sim.cli("px4-logger", "stop"); time.sleep(1)
    sim.cli("px4-logger", "start", "-b", "200", "-t", "-p", "actuator_motors", "-f")
    sim.wait_log("Ready for takeoff", 180)
    sim.connect()
    sim.run(1.0, what="warmup")
    sim.run(None, until=lambda: sim.t >= 30, wall_timeout=200, what="wait30")
    for i in range(40):
        if sim.cmd(400, 1): break
        sim.run(1.0, what="arm_retry")
    sim.run(None, until=lambda: sim.armed, wall_timeout=30, what="armed"); note("armed")
    assert sim.cmd(22, float("nan"), 0, 0, float("nan"), float("nan"), float("nan"), float("nan")), "takeoff rejected"
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -2.7, wall_timeout=120, what="climb"); note(f"climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")
    sim.run(20.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
    if INDI:
        r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"INDI DO_SET_MODE ack {r}")
        sim.run(None, until=lambda: (sim.main_mode, sim.sub_mode) == (INDI_MAIN, INDI_SUB), wall_timeout=30, what="indi_entry")
    else:
        sim.run(None, until=lambda: sim.main_mode == 6, wall_timeout=60, what="offboard_entry")
    t_entry = sim.t; note(f"INDI entered t_entry={t_entry:.2f} pos={sim.pos}")
    onset = t_entry + T_WIND
    json.dump({"onset_px4_s": onset}, open(os.path.join(OUT, "disturbance_trigger.json"), "w"))
    meta = {"disturbance": {"profile": "gust_x", "onset_px4_s": onset, "onset_us": int(onset * 1e6), "csv": "disturbance.csv",
                            "wind": {"steady": 5.0, "peak": 8.0, "dir_deg": 0.0}}, "t_entry_s": t_entry, "seed": a.seed, "speed": a.speed}
    json.dump(meta, open(OUT + "/run.json", "w"), indent=1)
    sim.run(None, until=lambda: sim.t >= onset + T_WIN + 2.0, wall_timeout=300, what="window")
    note(f"window end main={sim.main_mode} sub={sim.sub_mode} pos={sim.pos}")
    r = sim.cmd(176, 1, 3, 0); note(f"back posctl ack {r}")
    sim.run(5.0, what="exit_hover"); note(f"exit hover main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
    sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land"); note("disarmed")
    sim.run(2.0, what="post"); note("OK")
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()
    import glob, shutil
    ul = sorted(glob.glob(os.path.join(sim.rootfs, "fs/log/*/*.ulg")), key=os.path.getmtime)
    if ul: shutil.copy(ul[-1], OUT + "/flight.ulg")

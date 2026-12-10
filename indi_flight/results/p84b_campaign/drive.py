"""S311 P6 G5.5 driver: v1 offboard trajectories o1-o7 and offb_vel_step as trajectory_setpoint (MAVLink SET_POSITION_TARGET_LOCAL_NED,
as the v1 runner sent them) in the INDI mode (nav_state 23) or, for the PID reference, in stock OFFBOARD (MC_INDI_EN 0).
Based on p6_g5_11_s308/drive.py (stock take-off 5 m as v1 TAKEOFF_ALT, POSCTL hover, DO_SET_MODE INDI) and run_scenario.main's timeline:
POSCTL hover to hold_pos/hold_yaw capture, 2 s position pre-stream, mode entry, 3 s position stream (offboard_settle), then the
scenario segments of bench/scenarios.py (settle 3 s / traj / hold, or settle / vstep / vhold) with the runner's own sp functions
(traj_pva + send_pva, send_vel). run.json is written in the v1 layout (events, trajectory, hold_pos_ned) so g55_check / key 2 read it.
P8.4.b additions over p84a_pretest/drive.py (copy): (1) raw dir build/p84b/OUTNAME; (2) scenario corner_square (corner_path.py, new: no corner path in bench);
(3) env WIND_STEADY / WIND_PEAK (m/s, gust_x profile of bench/disturbance.py, trigger at the traj or dist segment; WIND=1 = steady 3 peak 4.5 as p84a);
scenario gust_x (bench, position mode, hover) uses 3 / 9 unless WIND_* given; (5) scenario lem_slow (peak 3 m/s lemniscate); (4) env MASS (e.g. 1.2) -> sim.apply_model_variant({"mass": MASS}) before start_gz.
Seed: SEED goes to Sim(a.seed) = gz sim --seed (sensor noise), SIM_GZ_SEED stays 0 as in all earlier seeds 1-3 sets.
usage: drive.py SCENARIO OUTNAME SEED indi|pid   (PID needs PID_PARAMS=<file>)"""
import os, sys, time, json, argparse, math
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # AUTO / EXTERNAL1, nav_state 23
import run_scenario as rs
import scenarios
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corner_path

SCEN, NAME, SEED, MODE = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
INDI = MODE == "indi"
BASE = False   # e4: frozen-config gains 6.5/6.5/1.2/2.4 instead of set B 10/10/0.6/2.4
WS, WP = os.environ.get("WIND_STEADY"), os.environ.get("WIND_PEAK")
if os.environ.get("WIND") == "1" and WS is None: WS, WP = "3", "4.5"          # p84a setting
if SCEN == "gust_x" and WS is None: WS, WP = "3", "9"                          # bench default gust_x profile
if WS is not None and WP is None: WP = str(float(WS) + 1.5)
WIND = WS is not None and float(WP) > 0
MASS = float(os.environ["MASS"]) if os.environ.get("MASS") else None
if SCEN == "corner_square":
    sc = dict(mode="trajectory", axis=None, traj=dict(shape="corner_square", **{k: getattr(corner_path, k) for k in ("SIDE", "V", "A", "LAPS")}),
              segments=[("settle", 3.0, 0.0), ("traj", corner_path.DUR, 0.0), ("hold", 3.0, 0.0)])
elif SCEN == "lem_slow":   # third lemniscate speed: traj_lemniscate geometry (8 x 4 m), peak speed 3 m/s (traj_lemniscate 5, o1 6)
    _t = dict(shape="lemniscate", ax=4.0, ay=2.0, w=3.0 / math.sqrt(32.0), laps=2, ramp_s=3.0)
    sc = dict(mode="trajectory", axis=None, traj=_t, segments=[("settle", 3.0, 0.0), ("traj", scenarios._traj_dur(_t), 0.0), ("hold", 3.0, 0.0)])
else:
    sc = scenarios.SCENARIOS[SCEN]
OUT = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p84b/" + NAME
os.makedirs(OUT, exist_ok=True)
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=1.0, seed=SEED, paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
[rs.LOG_TOPICS.append(t) for t in ("indi_control_status", "vehicle_command", "action_request", "event", "vehicle_command_ack",
                                   "failsafe_flags", "actuator_outputs", "actuator_armed") if t not in rs.LOG_TOPICS]
sim = rs.Sim(a)
log = []; st = {"rc_t": -9.0, "hb_t": -9.0}
cur = {"sp": None}
def note(s):
    log.append(f"sim_t={sim.t:.2f} wall={time.time()-t0:.0f} {s}"); print(log[-1], flush=True)
def tick():   # RC override 50 Hz (centred) and GCS heartbeat 1 Hz, as p6_g5_11_s308/drive.py
    t = sim.t
    if t - st["rc_t"] >= 0.0199:
        sim.mav.mav.rc_channels_override_send(sim.sysid, 1, *[1500, 1500, 1500, 1500, 1500, 1500, 1000, 1500], *([65535] * 10)); st["rc_t"] = t
    if t - st["hb_t"] >= 1.0:
        sim.mav.mav.heartbeat_send(6, 8, 0, 0, 4); st["hb_t"] = t
_run = sim.run
def run2(d, sp=None, **k):
    def both():
        tick()
        if sp is not None:
            sp()
    return _run(d, sp=both, **k)
sim.run = run2
t0 = time.time(); sim.wall0 = t0
FS = {"COM_RC_IN_MODE": 0, "COM_RCL_EXCEPT": 0, "COM_RC_OVERRIDE": 0, "RC_MAP_ROLL": 1, "RC_MAP_PITCH": 2, "RC_MAP_THROTTLE": 3,
      "RC_MAP_YAW": 4, "RC_MAP_KILL_SW": 7, "RC_CHAN_CNT": 8, "MIS_TAKEOFF_ALT": 5.0, "NAV_DLL_ACT": 0, "NAV_RCL_ACT": 0}
FS2 = {"NAV_DLL_ACT": 1, "NAV_RCL_ACT": 1, "COM_DLL_EXCEPT": 0, "COM_OBL_RC_ACT": 5, "COM_RC_LOSS_T": 0.5, "COM_DL_LOSS_T": 3}
meta = {"scenario": SCEN, "seed": SEED, "controller": MODE, "events": [], "exit_status": "running", "error": None,
        "physics_step_s": 0.00125, "driver": "p84b_campaign/drive.py (from p84a_pretest/drive.py; INDI gains from airframe 4040, no MC_INDI_* gain override)", "mass_factor": MASS, "nav_state_expected": 23 if INDI else 14}
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 1 if INDI else 0, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    if MASS is not None: meta["model_variant"] = sim.apply_model_variant({"mass": MASS})
    sim.start_gz(); sim.start_px4()
    if WIND:   # idle injector waits for disturbance_trigger.json (written at path start below)
        sim.spawn(["python3", "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/disturbance.py", "--profile", "gust_x", "--out", OUT,
                   "--model", "quad5in_0", "--wind-steady", WS, "--wind-peak", WP, "--wind-dir", "0",
                   "--duration", str(sum(d for n, d, _ in sc["segments"]) + 5)], "disturbance.stdout")
    for k, v in {**rs.BASE_PARAMS, **FS}.items():
        try: sim.set_param(k, v)
        except rs.RunError as ex: note(f"PARAM SKIPPED {k}: {ex}")
    if not INDI:   # P8.3.c: pin MPC limits to INDI's and apply the PID params file (PID_PARAMS) before arming; INDI path untouched
        sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p83c_pid")
        import pid_cfg
        meta["pid_params"] = pid_cfg.apply(sim, note)
    sim.cli("px4-logger", "stop"); time.sleep(1)
    sim.cli("px4-logger", "start", "-b", "200", "-t", "-p", "actuator_motors", "-f")
    sim.wait_log("Ready for takeoff", 180)
    sim.connect()
    sim.run(1.0, what="warmup")
    sim.run(None, until=lambda: sim.t >= 30, wall_timeout=200, what="wait30")
    for k, v in FS2.items():
        try: sim.set_param(k, v)
        except rs.RunError as ex: note(f"PARAM SKIPPED {k}: {ex}")
    sim.run(2.0, what="fs_params")
    for i in range(40):
        if sim.cmd(400, 1): break
        sim.run(1.0, what="arm_retry")
    sim.run(None, until=lambda: sim.armed, wall_timeout=30, what="armed"); note("armed")
    assert sim.cmd(22, float("nan"), 0, 0, float("nan"), float("nan"), float("nan"), float("nan")), "takeoff rejected"
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -(rs.TAKEOFF_ALT - 0.3), wall_timeout=120, what="climb"); note(f"climb done {sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")
    sim.run(15.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} pos={sim.pos}")
    hold_pos, hold_yaw = sim.pos, sim.yaw
    meta["hold_pos_ned"], meta["hold_yaw_rad"] = list(hold_pos), hold_yaw
    pos_sp = lambda: sim.send_pos(hold_pos, hold_yaw)
    sim.run(2.0, sp=pos_sp, what="pre_offboard_stream")
    if INDI:
        r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"INDI DO_SET_MODE ack {r}")
        sim.run(None, sp=pos_sp, until=lambda: (sim.main_mode, sim.sub_mode) == (INDI_MAIN, INDI_SUB), wall_timeout=30, what="indi_entry")
    else:
        r = sim.cmd(176, 1, 6); note(f"OFFBOARD DO_SET_MODE ack {r}")
        sim.run(None, sp=pos_sp, until=lambda: sim.main_mode == 6, wall_timeout=30, what="offboard_entry")
    meta["t_entry_us"] = int(sim.t * 1e6)
    note(f"entered main={sim.main_mode} sub={sim.sub_mode} pos={sim.pos}")
    sim.run(3.0, sp=pos_sp, what="offboard_settle")
    meta["t_window_start_us"] = int(sim.t * 1e6)
    mode = sc["mode"]
    for name, dur, val in sc["segments"]:
        meta["events"].append({"name": name, "t_us": int(sim.t * 1e6), "dur_s": dur, "mode": mode, "axis": None, "value": val, "prev": 0.0, "step": False})
        sp = pos_sp
        if WIND and name == sc.get("dist_segment", "traj" if mode == "trajectory" else "dist"):
            json.dump({"onset_px4_s": sim.t}, open(os.path.join(OUT, "disturbance_trigger.json"), "w")); meta["wind"] = {"steady": float(WS), "peak": float(WP), "dir_deg": 0, "onset_px4_s": sim.t}
        if mode == "trajectory" and name == "traj":
            traj = sc["traj"]; t_seg0 = sim.t
            meta["trajectory"] = {**traj, "t0_us": int(t_seg0 * 1e6), "dur_s": dur}
            fn = (lambda t: corner_path.ref(t)) if traj["shape"] == "corner_square" else (lambda t, traj=traj: rs.traj_pva(traj, t))
            def sp(t_seg0=t_seg0, fn=fn):
                p, v, acc = fn(sim.t - t_seg0)
                sim.send_pva([hold_pos[i] + p[i] for i in range(3)], v, acc, hold_yaw)
        elif mode == "velocity":
            sp = (lambda vx=val: sim.send_vel([vx, 0.0, 0.0], hold_yaw)) if name != "settle" else pos_sp
        t_seg = sim.t
        sim.run(None, sp=sp, until=lambda: sim.t - t_seg >= dur, wall_timeout=300, what=name)
        note(f"seg {name} done pos={sim.pos} main={sim.main_mode} sub={sim.sub_mode}")
    meta["t_end_us"] = int(sim.t * 1e6)
    sim.run(2.0, sp=pos_sp, what="sp_back")
    r = sim.cmd(176, 1, 3, 0); note(f"back posctl ack {r}")
    sim.run(6.0, what="exit_hover")
    sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land"); note("disarmed")
    sim.run(2.0, what="post"); note("OK")
    meta["exit_status"] = "ok"
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
    meta["exit_status"] = "failed"; meta["error"] = f"{type(ex).__name__}: {ex}"
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()
    try:
        import glob, shutil
        ul = sorted(glob.glob(os.path.join(sim.rootfs, "**", "*.ulg"), recursive=True), key=os.path.getmtime)[-1]
        shutil.copy(ul, OUT + "/flight.ulg")
        for pl in glob.glob(os.path.join(sim.rootfs, "**", "px4.log"), recursive=True)[:1]:
            shutil.copy(pl, OUT + "/px4.log")
    except BaseException as ex2:
        print("ulg copy FAILED", type(ex2).__name__, ex2, flush=True)
    json.dump(meta, open(OUT + "/run.json", "w"), indent=1)

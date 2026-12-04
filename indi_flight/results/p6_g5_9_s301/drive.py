"""S301 P6.G5.9K/9R driver: stock take-off 3 m, POSCTL hover, INDI entry (DO_SET_MODE, nav_state 23), kill by the v1 method
(RC kill switch ch7 via rc_channels_override, RC_MAP_KILL_SW 7, as bench/g5_events.py) while nav_state 23 at hover, wait disarm,
unkill, re-arm, stock take-off, POSCTL hover, INDI entry again, hold 10 s, POSCTL, land. Writes flight.ulg + run.json (g5_events
kill/rearm/takeoff2, physics_step_s) in the format bench/g5_rows_check.py reads. args: speed name seed."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # AUTO / EXTERNAL1, nav_state 23
import run_scenario as rs

OUT = os.path.dirname(os.path.abspath(__file__)) + "/" + (sys.argv[2] if len(sys.argv)>2 else "flight2")
os.makedirs(OUT, exist_ok=True)
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=float((sys.argv[1] if len(sys.argv)>1 else "1")), seed=int(sys.argv[3]) if len(sys.argv)>3 else 1, paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
# event topics at every publication (as g5_events.py), module status and takeoff state
[rs.LOG_TOPICS.append(t) for t in ("indi_control_status","vehicle_command","action_request","event","vehicle_command_ack",
                                   "failsafe_flags","actuator_outputs","actuator_armed","manual_control_switches") if t not in rs.LOG_TOPICS]
sim = rs.Sim(a)
log = []; evs = []; st = {"kill": False, "rc_t": -9.0, "hb_t": -9.0}
def note(s):
    log.append(f"sim_t={sim.t:.2f} wall={time.time()-t0:.0f} {s}"); print(log[-1], flush=True)
def ev(name, **kw):
    evs.append({"name": name, "t_cmd_us": int(sim.t*1e6), "t_applied_us": int(sim.t*1e6), **kw})
def tick():   # RC override 50 Hz: sticks centred (POSCTL hover), ch7 kill switch (as g5_events.tick, throttle centred instead of 1000)
    t = sim.t
    if t - st["rc_t"] >= 0.0199:
        ch = [1500, 1500, 1500, 1500, 1500, 1500, 2000 if st["kill"] else 1000, 1500]
        sim.log_send("rc_override", f"kill={int(st['kill'])}")
        sim.mav.mav.rc_channels_override_send(sim.sysid, 1, *ch, *([65535] * 10)); st["rc_t"] = t
    if t - st["hb_t"] >= 1.0:   # GCS heartbeat 1 Hz as g5_events.tick
        sim.mav.mav.heartbeat_send(6, 8, 0, 0, 4); st["hb_t"] = t
_run = sim.run
def run2(d, sp=None, **k):
    return _run(d, sp=tick, **k)
sim.run = run2
t0 = time.time()
sim.wall0 = t0
FS = {"COM_RC_IN_MODE": 0, "COM_RCL_EXCEPT": 0, "COM_RC_OVERRIDE": 0, "RC_MAP_ROLL": 1, "RC_MAP_PITCH": 2, "RC_MAP_THROTTLE": 3,
      "RC_MAP_YAW": 4, "RC_MAP_KILL_SW": 7, "RC_CHAN_CNT": 8, "MIS_TAKEOFF_ALT": 3.0, "NAV_DLL_ACT": 0, "NAV_RCL_ACT": 0}
def enter_indi(tag):
    r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"{tag} INDI DO_SET_MODE ack {r}")
    sim.run(None, until=lambda: (sim.main_mode, sim.sub_mode) == (INDI_MAIN, INDI_SUB), wall_timeout=30, what="indi_entry")
    note(f"{tag} INDI entered main={sim.main_mode} sub={sim.sub_mode} t={sim.t:.2f} pos={sim.pos}")
def takeoff_hover(tag):
    assert sim.cmd(22, float("nan"), 0, 0, float("nan"), float("nan"), float("nan"), float("nan")), "takeoff rejected"
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -2.7, wall_timeout=120, what="climb"); note(f"{tag} climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"{tag} posctl ack {r}")
    sim.run(15.0, what="pos_hover"); note(f"{tag} pos hover end main={sim.main_mode} z={sim.pos}")
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 1, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    sim.start_gz(); sim.start_px4()
    for k, v in {**rs.BASE_PARAMS, **FS}.items():
        try:
            sim.set_param(k, v)
        except rs.RunError as ex:   # renamed/absent param (as g5_events.py): noted, flight continues
            note(f"PARAM SKIPPED {k}: {ex}")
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
    takeoff_hover("flight1")
    enter_indi("flight1")
    sim.run(10.0, what="indi_hold1"); note(f"before kill main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
    st["kill"] = True; ev("kill"); note("KILL sent (ch7 2000)")
    sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="g59_disarm"); note("disarmed after kill")
    sim.run(2.0, what="ground"); st["kill"] = False; ev("unkill")
    sim.run(2.0, what="unkill")
    note(f"nav_state intent before re-arm: main={sim.main_mode} sub={sim.sub_mode}")
    r = sim.cmd(400, 1); note(f"re-arm attempt 1 with the INDI mode still selected: ack ok={r}")   # S301 finding: denied (mode reports Landed)
    ev("rearm_try_in_indi_mode", ack_ok=bool(r))
    if not r:
        r = sim.cmd(176, 1, 3, 0); note(f"on ground: POSCTL selected ack {r}"); ev("posctl_on_ground"); sim.run(1.0, what="posctl_ground")
    for i in range(20):
        if sim.armed or sim.cmd(400, 1): break
        sim.run(1.0, what="rearm_retry")
    else:
        raise rs.RunError("re-arm rejected 20 times")
    ev("rearm"); sim.run(None, until=lambda: sim.armed, wall_timeout=30, what="rearmed"); note("re-armed")
    sim.run(1.0, what="rearm_settle")
    ev("takeoff2")
    takeoff_hover("flight2")
    enter_indi("flight2"); t_in2 = sim.t
    sim.run(10.0, what="indi_hold2"); note(f"indi hold 2 end main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
    r = sim.cmd(176, 1, 3, 0); note(f"back posctl ack {r}")
    if not r:
        r2 = sim.cmd(176, 1, 4, 3); note(f"FALLBACK Hold ack {r2}")
    sim.run(6.0, what="exit_hover"); note(f"exit hover main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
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
        ul = sorted(glob.glob(os.path.join(sim.rootfs, "**", "*.ulg"), recursive=True), key=os.path.getmtime)[-1]
        shutil.copy(ul, OUT + "/flight.ulg")
        json.dump({"physics_step_s": 0.00125, "g5_events": evs, "driver": "p6_g5_9_s301/drive.py"}, open(OUT + "/run.json", "w"), indent=1)
    except BaseException as ex2:
        print("run.json FAILED", type(ex2).__name__, ex2, flush=True)

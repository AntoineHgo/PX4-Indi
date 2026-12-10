"""P8.3.c PID copy of p82e2_accel_xy/drive.py (force_multisine break-point cell). Differences: MC_INDI_EN 0, no scenario player, mode = stock OFFBOARD holding the entry position (send_pos stream) instead of INDI DO_SET_MODE, MPC limits pinned + PID_PARAMS applied (pid_cfg.py). args: speed name seed AXIS TP AMP. Output build/p83c_pid/<name>/z.ulg."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # PX4_CUSTOM_MAIN_MODE_AUTO, PX4_CUSTOM_SUB_MODE_EXTERNAL1 (px4_custom_mode.h); nav_state 23
import run_scenario as rs

OUT = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p83c_pid/" + sys.argv[2]
AXIS, TP, AMP = sys.argv[4], sys.argv[5], sys.argv[6]; CASE = "ms"
GSET = "PID"
GAINS = {}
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
hold = {"p": None}
def run2(d, sp=None, **k):
    def both():
        sim.mav.mav.manual_control_send(sim.sysid, 0, 0, 500, 0, 0)
        if hold["p"] is not None:
            sim.send_pos(hold["p"], hold["y"])   # OFFBOARD position hold = the INDI cell's held setpoint
    return _run(d, sp=both, **k)
sim.run = run2
t0 = time.time()
sim.wall0 = t0
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 0, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    if False:  # fresh held setpoint for the INDI mode: the player publishes trajectory_setpoint after nav_state 23
        os.makedirs(sim.rootfs, exist_ok=True)
        _t = "# S296: anchor at INDI entry, then a held setpoint at the entry position\n0 anchor nav_state=23\n500000 sp_hold\n"
        open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t); open(OUT + "/sim_schedule.txt", "w").write(_t)
    sim.start_gz(); sim.start_px4()
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 3.0, "NAV_DLL_ACT": 0}.items():
        sim.set_param(k, v)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pid_cfg
    PIDP = pid_cfg.apply(sim, note)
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
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -2.7, wall_timeout=120, what="climb"); note(f"climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")  # POSCTL main mode 3
    sim.run(20.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
    hold["p"], hold["y"] = sim.pos, sim.yaw
    sim.run(2.0, what="pre_offboard_stream")
    r = sim.cmd(176, 1, 6); note(f"OFFBOARD DO_SET_MODE ack {r}")
    sim.run(5.0, what="offboard_settle"); note(f"after OFFBOARD request main={sim.main_mode} sub={sim.sub_mode} hold={hold['p']}")
    assert sim.main_mode == 6, "offboard not entered"
    sim.spawn(["python3", "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/disturbance.py", "--profile", "force_multisine",
               "--out", OUT, "--model", "quad5in_0", "--axis", AXIS, "--Tp", TP, "--np", "5", "--accel-amp", AMP, "--stop-after", "5"], "disturbance.stdout")
    sim.run(8.0, what="inj_wait")
    onset = sim.t + 2.0
    json.dump({"onset_px4_s": onset}, open(OUT + "/disturbance_trigger.json", "w")); note(f"onset_px4_s {onset:.3f}")
    sim.run(2.0 + 5 * float(TP) + 3.0, what="multisine"); note(f"multisine end main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
    hold["p"] = None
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
        json.dump({"note": "S297 driver: nominal plant, no model_variant", "model_variant": None, "axis": AXIS, "Tp": TP, "amp": AMP, "gain_set": GSET, "pid_params": PIDP, "seed": a.seed}, open(OUT + "/run.json", "w"))
        ulgs = sorted(glob.glob(os.path.join(sim.rootfs, "fs/log/*/*.ulg")), key=os.path.getsize)
        if ulgs: shutil.copy(ulgs[-1], OUT + "/z.ulg")
    except Exception as ex2:
        print("post-copy failed", ex2, flush=True)

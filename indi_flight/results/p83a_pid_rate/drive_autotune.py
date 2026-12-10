"""P8.3a autotune driver, derived from S333 PID reference copy of p6_g2_rate_s329/drive.py: identical except no INDI DO_SET_MODE (stays in POSCTL) and no schedule file. Original docstring: S329 G2 rate cell driver. args: speed OUTDIR seed AXIS TP AMP RATE. S297: writes run.json (no model_variant) and copies the larger ulg to OUT/z.ulg after cleanup. S296 G2 accel pre-test: args speed name seed AXIS TP AMP. Derived from S295 drive.py. S295 move/failsafe variant (4th arg: move|fs). Derived from S294 P6 pre-test driver (RETEST_PLAN s1): takeoff 3 m, Position 20 s, INDI by MAVLink DO_SET_MODE 25 s, Position (else Hold) 10 s, land. Reuses run_scenario.Sim."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # PX4_CUSTOM_MAIN_MODE_AUTO, PX4_CUSTOM_SUB_MODE_EXTERNAL1 (px4_custom_mode.h); nav_state 23
import run_scenario as rs

OUT = sys.argv[2]
AXIS, TP, AMP, RATE = "roll", "10", "0", sys.argv[4]; CASE = "ms"; AT_MAX_S = 150
os.makedirs(OUT, exist_ok=True)
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=float((sys.argv[1] if len(sys.argv)>1 else "1")), seed=int(sys.argv[3]) if len(sys.argv)>3 else 1, paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
[rs.LOG_TOPICS.append(t) for t in ("autotune_attitude_control_status","indi_control_status","vehicle_command","action_request","event","vehicle_command_ack") if t not in rs.LOG_TOPICS]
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
    for k, v in {"MC_INDI_EN": 0, "MC_AT_EN": 1, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": int(RATE), "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    if os.environ.get("S296_SCHED", "1") == "1":  # fresh held setpoint for the INDI mode: the player publishes trajectory_setpoint after nav_state 23
        os.makedirs(sim.rootfs, exist_ok=True)
        _t = "# S296: anchor at INDI entry, then a held setpoint at the entry position\n0 anchor nav_state=23\n500000 sp_hold\n"
        open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t); open(OUT + "/sim_schedule.txt", "w").write(_t)
    _sch = os.path.join(sim.rootfs, "sim_schedule.txt")
    if os.path.exists(_sch): os.remove(_sch)  # S333: no scenario player (no INDI anchor) in the PID reference
    sim.start_gz(); sim.start_px4()
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 3.0, "NAV_DLL_ACT": 0}.items():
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
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -2.7, wall_timeout=120, what="climb"); note(f"climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")  # POSCTL main mode 3
    sim.run(20.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
    note(f"PID reference: stay in POSCTL (stock PID rate control), no INDI request main={sim.main_mode} sub={sim.sub_mode}")
    sim.run(5.0, what="pid_settle")
    note("MC_AT_EN=%s MC_AT_APPLY=%s" % (sim.get_param("MC_AT_EN"), sim.get_param("MC_AT_APPLY")))
    r = sim.cmd(220, 1, 0, wait_ack=False); note(f"DO_AUTOTUNE_ENABLE ack {r} main={sim.main_mode} sub={sim.sub_mode}")
    # Run() of the autotune module is only scheduled by parameter_update while idle (torque callback registered after start): nudge a param to wake it
    _rt = sim.get_param_float("MC_AT_RISE_TIME"); sim.set_param("MC_AT_RISE_TIME", _rt + 0.001); sim.run(0.5, what="wake"); sim.set_param("MC_AT_RISE_TIME", _rt); note(f"wake nudge MC_AT_RISE_TIME {_rt}")
    for cmdl in (("px4-mc_autotune_attitude_control","status"),("px4-listener","vehicle_command","-n","1"),("px4-param","show","MC_INDI_EN")):
        try: note("diag " + " ".join(cmdl) + ": " + sim.cli(*cmdl)[-400:].replace("\n"," | "))
        except Exception as ex: note(f"diag {cmdl} failed {ex}")
    for k in range(int(AT_MAX_S / 5)):
        sim.run(5.0, what="autotune")
        out = sim.cli("px4-listener", "autotune_attitude_control_status", "-n", "1")
        st = [l.strip() for l in out.splitlines() if l.strip().startswith(("state:", "fitness:", "kc:", "ki:", "kd:", "att_p:"))]
        note(f"autotune {k} main={sim.main_mode} z={sim.pos} " + " ".join(st))
        if "state: 0" in out and k > 1: break
    open(OUT + "/listener_final.txt", "w").write(out)
    sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land"); note("disarmed")
    sim.run(2.0, what="post")
    gains = {}
    for n in ["MC_ROLLRATE_K","MC_ROLLRATE_P","MC_ROLLRATE_I","MC_ROLLRATE_D","MC_PITCHRATE_K","MC_PITCHRATE_P","MC_PITCHRATE_I","MC_PITCHRATE_D","MC_YAWRATE_K","MC_YAWRATE_P","MC_YAWRATE_I","MC_YAWRATE_D","MC_ROLL_P","MC_PITCH_P","MC_YAW_P"]:
        gains[n] = sim.get_param_float(n)
    json.dump(gains, open(OUT + "/gains.json", "w"), indent=1); note(f"gains {gains}"); note("OK")
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()
    try:
        import glob, shutil
        json.dump({"note": "S333 PID reference driver (POSCTL, no INDI) from S329 drive.py (from p6_g2_accel_z_s318): torque_multisine, nominal plant, no model_variant", "model_variant": None, "axis": AXIS, "Tp": TP, "amp": AMP, "seed": a.seed, "rate_hz": int(RATE)}, open(OUT + "/run.json", "w"))
        ulgs = sorted(glob.glob(os.path.join(sim.rootfs, "fs/log/*/*.ulg")), key=os.path.getsize)
        if ulgs: shutil.copy(ulgs[-1], OUT + "/z.ulg")
    except Exception as ex2:
        print("post-copy failed", ex2, flush=True)

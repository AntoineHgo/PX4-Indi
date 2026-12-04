"""S293 driver: stock PID only (INDI mode never selected). Takeoff 3 m, Position mode hover, wind via wind_wrap.py, land."""
import os, sys, time, argparse, json
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import run_scenario as rs
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=1.0, seed=1, paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
sim = rs.Sim(a)
log = []
def note(s):
    log.append(f"sim_t={sim.t:.2f} wall={time.time()-t0:.0f} {s}"); print(log[-1], flush=True)
_run = sim.run
def run2(d, sp=None, **k):
    return _run(d, sp=(lambda: sim.mav.mav.manual_control_send(sim.sysid, 0, 0, 500, 0, 0)), **k)
sim.run = run2
t0 = time.time(); sim.wall0 = t0
try:
    sim.load_env(); e = sim.env
    for k, v in {"SIM_GZ_ESC_FB": 2, "SIM_GZ_SEED": 0, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ,
                 "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    sim.start_gz(); sim.start_px4()
    sim.spawn(["python3", "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/g3_wind_corner_pid_s293/wind_wrap.py",
               "--profile", "gust_x", "--out", OUT, "--model", "quad5in_0", "--wind-steady", sys.argv[2], "--wind-peak", sys.argv[3],
               "--wind-dir", "0", "--duration", "50", "--stop-after", "5"], "disturbance.stdout")
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 3.0, "NAV_DLL_ACT": 0}.items():
        sim.set_param(k, v)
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
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -2.7, wall_timeout=120, what="climb"); note(f"climb done {sim.pos}")
    sim.run(3.0, what="settle")
    note(f"posctl ack {sim.cmd(176, 1, 3, 0)}")
    sim.run(8.0, what="pos_hover"); note(f"hover main={sim.main_mode} pos={sim.pos}")
    onset = sim.t + 0.5
    json.dump({"onset_px4_s": onset}, open(OUT + "/disturbance_trigger.json", "w"))
    meta = {"onset_px4_s": onset, "hold_pos_ned": list(sim.pos)}
    json.dump(meta, open(OUT + "/meta.json", "w"))
    note(f"wind onset {onset:.2f}")
    sim.run(0.5 + 52.0, what="wind"); note(f"wind end main={sim.main_mode} pos={sim.pos}")
    sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    sim.run(None, until=lambda: not sim.armed, wall_timeout=150, what="land"); note("disarmed")
    sim.run(2.0, what="post"); note("OK")
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()

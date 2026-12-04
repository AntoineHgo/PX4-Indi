"""S301 P6.G5.N5 stock regression: MC_INDI_EN given, INDI mode never entered. args speed name seed indi_en.
Stock AUTO flow of run_scenario._run_auto (take-off 3 m, hold 10 s, mission to (20 m N, 0), RTL, land, disarm); setup as p6_g5_3m_s300/drive.py.
Writes flight.ulg + run.json (auto_phases) so bench/auto_smoke_check.py scores it."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import run_scenario as rs
from scenarios import _AUTO_P

OUT = os.path.dirname(os.path.abspath(__file__)) + "/" + sys.argv[2]
os.makedirs(OUT, exist_ok=True)
INDI_EN = int(sys.argv[4])
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=float(sys.argv[1]), seed=int(sys.argv[3]), paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
SC = dict(mode="auto", auto=dict(takeoff_alt=3.0, hold_s=10.0, end="rtl", mission_max_s=60.0, post_mission_s=3.0,
          mission=[(20.0, 0.0)], params={**_AUTO_P, "MIS_TAKEOFF_ALT": 3.0}))
meta = {"scenario": "n5_takeoff3_rtl20", "exit_status": None, "error": None, "params_applied": {}, "indi_en": INDI_EN}
[rs.LOG_TOPICS.append(t) for t in ("indi_control_status","vehicle_command","action_request","event","vehicle_command_ack","takeoff_status") if t not in rs.LOG_TOPICS]
sim = rs.Sim(a)
log = []; t0 = time.time()
def note(s):
    log.append(f"sim_t={sim.t:.2f} wall={time.time()-t0:.0f} {s}"); print(log[-1], flush=True)
sim.wall0 = t0
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": INDI_EN, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    sim.start_gz(); sim.start_px4()
    for k, v in {**rs.BASE_PARAMS, "COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "NAV_DLL_ACT": 0}.items():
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
    rs.run_auto(sim, a, SC, meta)
    meta["exit_status"] = "ok"; note("OK")
except BaseException as ex:
    meta["exit_status"] = "error"; meta["error"] = f"{type(ex).__name__}: {ex}"; note(f"FAILED {meta['error']}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()
    try:
        import glob, shutil
        ul = sorted(glob.glob(os.path.join(sim.rootfs, "**", "*.ulg"), recursive=True), key=os.path.getmtime)[-1]
        shutil.copy(ul, OUT + "/flight.ulg")
    except BaseException as ex2:
        print("ulg copy FAILED", ex2, flush=True)
    json.dump(meta, open(OUT + "/run.json", "w"), indent=1, default=str)

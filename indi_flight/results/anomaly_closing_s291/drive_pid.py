"""S289 setpoint probe: takeoff 3 m, Position 10 s, INDI 10 s hold, 20 s position setpoint 5 m N at 10 Hz, 10 s no sender, Position, land. Reuses run_scenario.Sim."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import run_scenario as rs

OUT = os.path.dirname(os.path.abspath(__file__)) + "/" + (sys.argv[2] if len(sys.argv)>2 else "flight")
os.makedirs(OUT, exist_ok=True)
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=float((sys.argv[1] if len(sys.argv)>1 else "1")), seed=1, paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
rs.LOG_TOPICS.append("indi_control_status")
sim = rs.Sim(a)
log = []
def note(s):
    log.append(f"sim_t={sim.t:.2f} wall={time.time()-t0:.0f} {s}"); print(log[-1], flush=True)
_run = sim.run
def run2(d, sp=None, **k):
    return _run(d, sp=(sp or (lambda: sim.mav.mav.manual_control_send(sim.sysid, 0, 0, 500, 0, 0))), **k)
sim.run = run2
t0 = time.time()
sim.wall0 = t0
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 0, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    sim.start_gz(); sim.start_px4()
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
    sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -2.7, wall_timeout=120, what="climb"); note(f"climb done z={sim.pos}")
    sim.run(3.0, what="settle")
    r = sim.cmd(176, 1, 3, 0); note(f"posctl ack {r}")
    sim.run(10.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
    hold = sim.pos; yaw = sim.yaw
    hold = sim.pos
    def sp0():
        sim.mav.mav.manual_control_send(sim.sysid, 0, 0, 500, 0, 0)
        sim.mav.mav.set_position_target_local_ned_send(int(sim.t * 1e3), sim.sysid, 1, 1, 0b110111111000,
                                                       hold[0], hold[1], hold[2], 0, 0, 0, 0, 0, 0, 0, 0)
    sim.sp_period = 0.1
    sim.run(2.0, sp=sp0, what="pre_stream")
    r = sim.cmd(176, 1, 6, 0); note(f"OFFBOARD ack {r}")
    sim.run(8.0, sp=sp0, what="pid_hold"); hold = sim.pos; note(f"offboard hold end main={sim.main_mode} nav hold={hold}")
    tgt = (hold[0] + 5.0, hold[1], hold[2]); note(f"TARGET {tgt}")
    sim.sp_period = 0.1
    def spf():
        sim.mav.mav.manual_control_send(sim.sysid, 0, 0, 500, 0, 0)
        sim.mav.mav.set_position_target_local_ned_send(int(sim.t * 1e3), sim.sysid, 1, 1, 0b110111111000,
                                                       tgt[0], tgt[1], tgt[2], 0, 0, 0, 0, 0, 0, 0, 0)
    note("SENDER_START"); sim.run(20.0, sp=spf, what="leg"); note(f"SENDER_STOP pos={sim.pos}")
    sim.sp_period = 0.02
    sim.run(10.0, sp=spf, what="after_stop"); note(f"after stop end pos={sim.pos}")
    r = sim.cmd(176, 1, 3, 0); note(f"back posctl ack {r}")
    sim.run(3.0, what="pos_hover2"); note(f"pos hover2 end main={sim.main_mode}")
    sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land"); note("disarmed")
    sim.run(2.0, what="post")
    note("OK")
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()

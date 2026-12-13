"""S295 move/failsafe variant (4th arg: move|fs). Derived from S294 P6 pre-test driver (RETEST_PLAN s1): takeoff 3 m, Position 20 s, INDI by MAVLink DO_SET_MODE 25 s, Position (else Hold) 10 s, land. Reuses run_scenario.Sim."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # PX4_CUSTOM_MAIN_MODE_AUTO, PX4_CUSTOM_SUB_MODE_EXTERNAL1 (px4_custom_mode.h); nav_state 23
import run_scenario as rs

OUT = os.path.dirname(os.path.abspath(__file__)) + "/" + (sys.argv[2] if len(sys.argv)>2 else "flight2")
CASE = sys.argv[4] if len(sys.argv)>4 else "move"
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
    for k, v in {"MC_INDI_EN": 1, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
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
    if CASE == "move":
        st = {"x": 0.0}
        def fwd():
            st["x"] = max(0.0, min(700.0, st["x"] + 15.0 * (3.0 - gs())))
            sim.mav.mav.manual_control_send(sim.sysid, int(st["x"]), 0, 500, 0, 0)
        _r = _run
        _r(8.0, sp=fwd, what="accel"); note(f"accel end gs={gs():.2f} x={st['x']:.0f}")
        _r(8.0, sp=fwd, what="steady"); note(f"steady gs={gs():.2f} x={st['x']:.0f} pos={sim.pos}")
        v_entry = gs()
        open(OUT + "/entry_speed.txt", "w").write(f"{v_entry:.3f}\n")
    r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"INDI DO_SET_MODE(main {INDI_MAIN} sub {INDI_SUB}) ack {r}")
    sim.run(1.0, what="indi_settle"); note(f"after INDI request main={sim.main_mode} sub={sim.sub_mode}")
    t_in = sim.t
    if CASE == "move":
        note(f"entry speed truth-ish (mavlink est) {v_entry:.2f}")
        sim.run(5.0, what="indi_decel"); note(f"gs after 5 s INDI {gs():.2f} pos={sim.pos}")
        sim.run(19.0, what="indi_hold"); note(f"indi hold end gs={gs():.2f} main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
    else:
        sim.run(10.0, what="indi_hold"); note(f"indi hold 10 s main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
        note("FAILSAFE: stop MANUAL_CONTROL stream (RC loss)")
        sim.run = lambda d, sp=None, **k: _run(d, sp=None, **k)
        sim.run(None, until=lambda: not (sim.main_mode == INDI_MAIN and sim.sub_mode == INDI_SUB), wall_timeout=120, what="fs_wait")
        note(f"left INDI: main={sim.main_mode} sub={sim.sub_mode} gs={gs():.2f} pos={sim.pos}")
        sim.run(12.0, what="fs_follow"); note(f"fs +12 s main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
        sim.run(None, until=lambda: not sim.armed, wall_timeout=300, what="fs_land"); note("disarmed")
        sim.run(2.0, what="post"); note("OK")
    if CASE == "move":
        r = sim.cmd(176, 1, 3, 0); note(f"back posctl ack {r}")
        if not r:
            r2 = sim.cmd(176, 1, 4, 3); note(f"FALLBACK Hold (AUTO_LOITER) ack {r2}")
        sim.run(10.0, what="exit_hover"); note(f"exit hover end main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
        sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
        sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land"); note("disarmed")
        sim.run(2.0, what="post")
        note("OK")
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    sim.cleanup()

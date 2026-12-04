"""S297 N3 stale-setpoint hold: args speed name seed CASE(A|B). Derived from S296 G2 accel pre-test: args speed name seed AXIS TP AMP. Derived from S295 drive.py. S295 move/failsafe variant (4th arg: move|fs). Derived from S294 P6 pre-test driver (RETEST_PLAN s1): takeoff 3 m, Position 20 s, INDI by MAVLink DO_SET_MODE 25 s, Position (else Hold) 10 s, land. Reuses run_scenario.Sim."""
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
    for k, v in {"MC_INDI_EN": 1, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    CASEX = sys.argv[4]  # A: 2 m offset hover then stop; B: 1 m/s ramp then stop
    rows = ["0 anchor nav_state=23"]
    if CASEX == "A":
        rows.append("500000 sp_hold 2 0 0"); T_STOP = 16.0
    else:
        rows.append("500000 sp_hold")  # captures entry point as hold of the pva rows
        for i in range(0, 81):  # t_rel 0..8 s, 0.1 s steps from entry+1.0 s; a = 1 m/s^2 for 1 s, then 1 m/s
            t = i * 0.1
            if t <= 1.0: p, v, ac = 0.5 * t * t, t, 1.0
            else: p, v, ac = 0.5 + (t - 1.0), 1.0, 0.0
            rows.append(f"{int((1.0 + t) * 1e6)} pva {p:.4f} 0 0 {v:.3f} 0 0 {ac:.1f} 0 0")
        T_STOP = 7.5
    _t = "# S297 N3 case %s\n" % CASEX + "\n".join(rows) + "\n"
    os.makedirs(sim.rootfs, exist_ok=True)
    open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t); open(OUT + "/sim_schedule.txt", "w").write(_t)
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
    r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"INDI DO_SET_MODE ack {r}")
    sim.run(None, until=lambda: (sim.main_mode, sim.sub_mode) == (INDI_MAIN, INDI_SUB), wall_timeout=30, what="indi_entry")
    t_entry = sim.t; note(f"INDI entered main={sim.main_mode} sub={sim.sub_mode} t_entry={t_entry:.2f} pos={sim.pos}")
    sim.run(None, until=lambda: sim.t >= t_entry + T_STOP, wall_timeout=120, what="stream")
    note(f"pos before stop {sim.pos} vel_xy={gs():.2f}")
    note("player stop: " + sim.cli("px4-sim_scenario_player", "stop").strip().replace("\n", " | ")); t_stop = sim.t; note(f"t_stop={t_stop:.2f}")
    sim.run(12.0, what="stale_hold"); note(f"hold end main={sim.main_mode} sub={sim.sub_mode} pos={sim.pos} vel_xy={gs():.2f}")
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

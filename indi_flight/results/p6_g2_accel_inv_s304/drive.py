"""S304 G2 accel inversion check: NO force disturbance (d = 0); the z excitation is a sum of sines added to trajectory_setpoint.acceleration[2] by sim_scenario_player pva rows (offsets 0, velocity 0, az only). Args: speed name seed AMP_PER_SINE FREQS(comma Hz) TP NP. Derived from s299 drive.py. Earlier header: S297: writes run.json (no model_variant) and copies the larger ulg to OUT/z.ulg after cleanup. S296 G2 accel pre-test: args speed name seed AXIS TP AMP. Derived from S295 drive.py. S295 move/failsafe variant (4th arg: move|fs). Derived from S294 P6 pre-test driver (RETEST_PLAN s1): takeoff 3 m, Position 20 s, INDI by MAVLink DO_SET_MODE 25 s, Position (else Hold) 10 s, land. Reuses run_scenario.Sim."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # PX4_CUSTOM_MAIN_MODE_AUTO, PX4_CUSTOM_SUB_MODE_EXTERNAL1 (px4_custom_mode.h); nav_state 23
import run_scenario as rs

OUT = os.path.dirname(os.path.abspath(__file__)) + "/" + (sys.argv[2] if len(sys.argv)>2 else "flight2")
import math
AMP, FREQS, TP, NP = float(sys.argv[4]), [float(x) for x in sys.argv[5].split(",")], float(sys.argv[6]), int(sys.argv[7]); AXIS = "z"
SEG = float(os.environ.get("S304_SEG", "0"))  # > 0: stepped sine, one frequency per SEG seconds (FREQS in order, ramp RAMP at the start of each step), else multisine
ONSET_REL, RAMP, ROW_US = 10.0, 2.0, 1250  # onset after the anchor [s], raised-cosine fade-in [s], row spacing [us]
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
    os.makedirs(sim.rootfs, exist_ok=True)
    K = len(FREQS)
    PH = [-math.pi * k * (k + 1) / K for k in range(K)]  # Schroeder phases (K = 1: 0)
    def az(t):
        if t < 0 or t >= NP * float(TP): return 0.0
        if SEG > 0:
            i = int(t // SEG); ts = t - i * SEG
            w = 0.5 * (1 - math.cos(math.pi * ts / RAMP)) if ts < RAMP else 1.0
            return w * AMP * math.sin(2 * math.pi * FREQS[i] * ts)
        w = 0.5 * (1 - math.cos(math.pi * t / RAMP)) if t < RAMP else 1.0
        return w * sum(AMP * math.sin(2 * math.pi * f * t + p) for f, p in zip(FREQS, PH))
    rows = ["# S304: anchor at INDI entry, held setpoint, then pva rows (az = sum of sines on the z acceleration feed-forward)",
            "0 anchor nav_state=23", "500000 sp_hold", "1000000 pva 0 0 0 0 0 0 0 0 0"]
    for k in range(int(NP * float(TP) * 1e6 / ROW_US) + 1):
        rows.append(f"{int(ONSET_REL * 1e6) + k * ROW_US} pva 0 0 0 0 0 0 0 0 {az(k * ROW_US * 1e-6):.6f}")
    rows.append(f"{int((ONSET_REL + NP * float(TP)) * 1e6) + 2 * ROW_US} pva 0 0 0 0 0 0 0 0 0")
    _t = "\n".join(rows) + "\n"
    open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write(_t); open(OUT + "/sim_schedule.txt", "w").write(_t)
    json.dump({"freqs_hz": FREQS, "phases_rad": PH, "amp_per_sine": AMP, "Tp": float(TP), "np": NP, "onset_rel_anchor_s": ONSET_REL, "ramp_s": RAMP, "seg_s": SEG, "row_us": ROW_US}, open(OUT + "/excitation.json", "w"))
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
    sim.run(5.0, what="indi_settle"); note(f"after INDI request main={sim.main_mode} sub={sim.sub_mode}")
    sim.run(ONSET_REL - 5.0 + NP * float(TP) + 4.0, what="excitation"); note(f"excitation end main={sim.main_mode} sub={sim.sub_mode} z={sim.pos}")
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
        json.dump({"note": "S304 driver: nominal plant, d = 0, setpoint-acceleration excitation", "model_variant": None, "axis": AXIS, "Tp": TP, "amp": AMP, "freqs": FREQS, "seed": a.seed}, open(OUT + "/run.json", "w"))
        ulgs = sorted(glob.glob(os.path.join(sim.rootfs, "fs/log/*/*.ulg")), key=os.path.getsize)
        if ulgs: shutil.copy(ulgs[-1], OUT + "/z.ulg")
    except Exception as ex2:
        print("post-copy failed", ex2, flush=True)

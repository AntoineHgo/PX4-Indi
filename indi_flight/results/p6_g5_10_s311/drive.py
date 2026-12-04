"""S311 G5.10 SAT part (Q21) in the INDI mode, PID reference in stock OFFBOARD. args: speed name seed mode(indi|pid).
Flight (from p6_g5_shaped_ff_s309/drive_shaped.py + p6_g5_11_s308/drive.py): stock take-off 3 m, POSCTL hover, entry (INDI DO_SET_MODE nav 23, or the player's
offboard nav 14 for PID, as v1), then relative to the entry anchor: +4 s SIM_GZ_THR_SC 0.30 (sim plant, as v1 motor_fault hov), +8 s position step (3,0,-3 NED = 3 m x, 3 m up)
via the schedule player (pva rows), window 'sat' = 6 s, +14 s scale back to 1 ('rec', as v1), hold to +24 s, back to POSCTL, land.
Writes flight.ulg + run.json (scenario sat_q21, events hov/sat/rec, hold_pos_ned = truth hover + (3,0,-3)) + driver.log."""
import os, sys, time, json, argparse
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
INDI_MAIN, INDI_SUB = 4, 11  # nav_state 23
import run_scenario as rs

SPEED, NAME, SEED, MODE = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
INDI = MODE == "indi"
T_SC, T_STEP, T_SATLEN, T_REC, T_STOP, SCALE = 4.0, 8.0, 6.0, 14.0, 24.0, 0.30
STEP = (3.0, 0.0, -3.0)
OUT = os.path.dirname(os.path.abspath(__file__)) + "/" + NAME
os.makedirs(OUT, exist_ok=True)
a = argparse.Namespace(out=OUT, instance=0, model="quad5in", speed=float(SPEED), seed=SEED, paused_start=False, scenario="hover",
                       sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
[rs.LOG_TOPICS.append(t) for t in ("indi_control_status","vehicle_command","action_request","event","vehicle_command_ack",
                                   "failsafe_flags","actuator_outputs","actuator_armed") if t not in rs.LOG_TOPICS]
sim = rs.Sim(a)
log = []; evt = {}
def note(s):
    log.append(f"sim_t={sim.t:.2f} wall={time.time()-t0:.0f} {s}"); print(log[-1], flush=True)
_run = sim.run
def run2(d, sp=None, **k):
    return _run(d, sp=(lambda: sim.mav.mav.manual_control_send(sim.sysid, 0, 0, 500, 0, 0)), **k)
sim.run = run2
t0 = time.time()
sim.wall0 = t0
rows = []
n = 10
for i in range(10, int(T_STOP * 10) + 1):
    t = i / 10.0
    d = STEP if t >= T_STEP else (0.0, 0.0, 0.0)
    rows.append("%d pva %.4f %.4f %.4f 0 0 0 0 0 0" % (int(round(t * 1e6)), *d))
# row times: first row at 1.0 s after the anchor (sp_hold at 0.5 s), as the s309 files
prev = 0
if INDI:
    pre = ["0 anchor nav_state=23", "500000 sp_hold"]
else:
    pre = ["0 anchor nav_state=2", "500000 sp_hold", "1000000 pva 0 0 0 0 0 0 0 0 0", "3000000 mode_offboard", "4000000 anchor nav_state=14", "500000 sp_hold"]
try:
    sim.load_env()
    e = sim.env
    for k, v in {"MC_INDI_EN": 1 if INDI else 0, "MC_INDI_W_MAX": 2700, "SIM_GZ_ESC_FB": 2, "SIM_GZ_ERPM_DRP": 0, "SIM_GZ_SEED": 0,
                 "SIM_GZ_GPS_DLY": 110, "SENS_GNSS0_DELAY": 110, "IMU_GYRO_RATEMAX": 800, "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
        e[f"PX4_PARAM_{k}"] = str(v)
    os.makedirs(sim.rootfs, exist_ok=True)
    open(os.path.join(sim.rootfs, "sim_schedule.txt"), "w").write("\n".join(pre + rows) + "\n")
    sim.start_gz(); sim.start_px4()
    FS = {"COM_RC_IN_MODE": 1, "COM_RCL_EXCEPT": 7, "MIS_TAKEOFF_ALT": 3.0, "NAV_DLL_ACT": 0}
    for k, v in {**rs.BASE_PARAMS, **FS}.items():
        try: sim.set_param(k, v)
        except rs.RunError as ex: note(f"PARAM SKIPPED {k}: {ex}")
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
    if INDI:
        sim.run(15.0, what="pos_hover"); note(f"pos hover end main={sim.main_mode} z={sim.pos}")
        r = sim.cmd(176, 1, INDI_MAIN, INDI_SUB); note(f"INDI DO_SET_MODE ack {r}")
        sim.run(None, until=lambda: (sim.main_mode, sim.sub_mode) == (INDI_MAIN, INDI_SUB), wall_timeout=30, what="indi_entry")
    else:
        sim.run(None, until=lambda: sim.main_mode == 6, wall_timeout=60, what="offboard_entry")
    t_entry = sim.t; note(f"entered main={sim.main_mode} sub={sim.sub_mode} t_entry={t_entry:.2f} pos={sim.pos}")
    sim.run(None, until=lambda: sim.t >= t_entry + T_SC, wall_timeout=60, what="to_scale")
    sim.set_param("SIM_GZ_THR_SC", SCALE, kind="motor_fault"); evt["hov"] = sim.t; note(f"scale {SCALE} set, main={sim.main_mode} sub={sim.sub_mode}")
    sim.run(None, until=lambda: sim.t >= t_entry + T_REC, wall_timeout=100, what="to_rec")
    sim.set_param("SIM_GZ_THR_SC", 1.0, kind="motor_fault"); evt["rec"] = sim.t; note(f"scale 1.0 set, main={sim.main_mode} sub={sim.sub_mode} pos={sim.pos}")
    sim.run(None, until=lambda: sim.t >= t_entry + T_STOP, wall_timeout=100, what="hold"); note(f"end hold pos={sim.pos} main={sim.main_mode} sub={sim.sub_mode}")
    r = sim.cmd(176, 1, 3, 0); note(f"back posctl ack {r}")
    if not r:
        r2 = sim.cmd(176, 1, 4, 3); note(f"FALLBACK Hold ack {r2}")
    sim.run(5.0, what="exit_hover"); note(f"exit hover main={sim.main_mode} z={sim.pos}")
    sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land"); note("disarmed")
    sim.run(2.0, what="post"); note("OK")
except BaseException as ex:
    note(f"FAILED {type(ex).__name__}: {ex}")
finally:
    open(OUT + "/driver.log", "w").write("\n".join(log) + "\n")
    try: sim.set_param("SIM_GZ_THR_SC", 1.0)
    except BaseException: pass
    sim.cleanup()
    try:
        import glob, shutil
        import numpy as np
        from pyulog import ULog
        import metrics
        ul = sorted(glob.glob(os.path.join(sim.rootfs, "**", "*.ulg"), recursive=True), key=os.path.getmtime)[-1]
        shutil.copy(ul, OUT + "/flight.ulg")
        u = ULog(ul)
        d = {x.name: x.data for x in u.data_list if x.name == "sim_schedule_applied"}["sim_schedule_applied"]
        anc = float(d["anchor_us"][d["anchor_us"] > 0][0] if INDI else d["anchor_us"][-1]) * 1e-6
        seen = sorted({round(float(x) * 1e-6 - anc, 3) for x in d["t_sched_us"]})
        gt, _ = metrics.truth_local_position(u)
        tp = gt["timestamp"] * 1e-6
        ts = anc + T_STEP
        pre = (tp >= ts - 1.0) & (tp < ts)
        p0 = [float(np.median(gt[k][pre])) for k in ("x", "y", "z")]
        hold = [p0[i] + STEP[i] for i in range(3)]
        events = [{"name": "hov", "t_us": int(evt.get("hov", anc + T_SC) * 1e6), "dur_s": T_SATLEN - 2.0},
                  {"name": "sat", "t_us": int(ts * 1e6), "dur_s": T_SATLEN},
                  {"name": "rec", "t_us": int(evt.get("rec", anc + T_REC) * 1e6), "dur_s": 10.0}]
        json.dump({"physics_step_s": 0.00125, "scenario": "sat_q21", "driver": "p6_g5_10_s311/drive.py", "mode": MODE, "seed": SEED,
                   "nav_state_expected": 23 if INDI else 14, "anchor_s": anc, "step_row_applied": bool(any(abs(x - T_STEP) < 0.06 for x in seen)),
                   "thrust_scale": SCALE, "step_ned": STEP, "events": events, "hold_pos_ned": hold, "hover_truth_ned": p0, "exit_status": "ok"},
                  open(OUT + "/run.json", "w"), indent=1)
    except BaseException as ex2:
        print("run.json FAILED", type(ex2).__name__, ex2, flush=True)

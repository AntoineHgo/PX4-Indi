#!/usr/bin/env python3
"""P6 G3 flight of one draw in the INDI flight mode (nav_state 23), on the pr/indi-control SITL binary.

  run_wt_control.sh -n g3p6_I -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- \
      python3 indi_flight/bench/g3p6_run.py --samples DIR --index I --out-dir build/g3p6/SET           # flies
  python3 indi_flight/bench/g3p6_run.py --samples DIR --index I --dry-run                              # prints the plan, host only

Why a new file: bench/g3_run.py (the v1 runner, flies run_scenario.py) is pinned by chain_freeze.sha256; it is reused for the draw ->
flags/overrides mapping (g3_run.build_run, g3_run.timeline), not copied. The flight sequence is new:
  arm, stock take-off 3 m, POSCTL hover, 2 s position pre-stream, DO_SET_MODE INDI (entry), then the scenarios.g3_lemniscate segments
  settle 3 s -> event hover 23 s (every timed event anchors at its start, Q33) -> lemniscate (trajectory_setpoint, MAVLink
  SET_POSITION_TARGET_LOCAL_NED as the P6 G4/G5.5 drivers) -> hold 35 s -> stock POSCTL, land.
  Telemetry loss / frozen draws: applied in the event hover at anchor + start_offset_s; the firmware leaves INDI (exit to stock);
  the flight is then ended EXIT_TAIL_S after the exit edge (item 1 must hold through fault, exit and 5 s after) and landed.
Output (outside git, --out-dir under build/): run_III_TAG.json (run.json: draw, applied, binary sha, params, events, g3_timeline),
run_III_TAG.ulg, run_III_TAG.driver.log. No folder per run.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g3_run  # noqa: E402
import scenarios  # noqa: E402
import scenario_overrides  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
INDI_MAIN, INDI_SUB = 4, 11    # AUTO / EXTERNAL1 = nav_state 23
STACK_MODE = {"indi": (INDI_MAIN, INDI_SUB), "pid": (6, 0)}   # pid: stock OFFBOARD (nav_state 14), as the v1 runner flew the stock stack
EXIT_TAIL_S = 6.0              # flight ends this long after the INDI exit edge (item 1: fault, exit, 5 s after)
TAKEOFF_ALT = 3.0
SCENARIO = "g3_lemniscate"
PX4_BUILD = os.environ.get("PX4_INDI_BUILD", "/tmp/indi_pr_control/build/px4_sitl_indi")
AIRFRAME = os.path.join(os.path.dirname(os.path.dirname(PX4_BUILD)), "ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in")
FS = {"COM_RC_IN_MODE": 0, "COM_RCL_EXCEPT": 0, "COM_RC_OVERRIDE": 0, "RC_MAP_ROLL": 1, "RC_MAP_PITCH": 2, "RC_MAP_THROTTLE": 3,
      "RC_MAP_YAW": 4, "RC_MAP_KILL_SW": 7, "RC_CHAN_CNT": 8, "MIS_TAKEOFF_ALT": TAKEOFF_ALT, "NAV_DLL_ACT": 0, "NAV_RCL_ACT": 0}
FS2 = {"NAV_DLL_ACT": 1, "NAV_RCL_ACT": 1, "COM_DLL_EXCEPT": 0, "COM_OBL_RC_ACT": 5, "COM_RC_LOSS_T": 0.5, "COM_DL_LOSS_T": 3}


def airframe_nominals(path=AIRFRAME):
    """MC_INDI_* `param set-default` values of the frozen airframe file (the nominal the G1 multiplier scales)."""
    out = {}
    px = open(os.path.join(PX4_BUILD, "parameters.xml")).read()   # module defaults (yaml); the airframe set-default wins
    for n, dflt in re.findall(r'name="(MC_INDI_\w+)"[^>]*default="([^"]*)"', px):
        out[n] = float(dflt)
    for line in open(path):
        m = re.match(r"\s*param set-default (MC_INDI_\w+)\s+(\S+)", line)
        if m:
            out[m.group(1)] = float(m.group(2))
    return out


def tag_of(d):
    return d["kind"].replace("pretest ", "").replace(" ", "_")


def plan(d, out_dir="/nonexistent", nominals=None):
    """Pure: draw -> {env, model_variant, params, overrides, segments, applied, ...} (no flight)."""
    nom = nominals if nominals is not None else airframe_nominals()
    base_path = os.path.join(out_dir, "g3p6_base.params")
    base = {k: v for k, v in nom.items() if k in ("MC_INDI_G1_R", "MC_INDI_G1_P", "MC_INDI_G1_Y", "MC_INDI_ACT_TC")}
    if out_dir != "/nonexistent":
        os.makedirs(out_dir, exist_ok=True)
        open(base_path, "w").write("".join(f"{k} {v}\n" for k, v in base.items()))
    else:
        base_path = os.path.join("/tmp", "g3p6_base.params")
        open(base_path, "w").write("".join(f"{k} {v}\n" for k, v in base.items()))
    br = g3_run.build_run({**d, "mode": "position"}, base_path, out_dir)     # v1 mapping; the mode is applied by this runner
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for fl, ty, df in (("--dly-act", int, 0), ("--dly-imu", int, 0), ("--vib-acc", float, 0.0), ("--vib-gyr", float, 0.0),
                       ("--imu-noise-scale", float, 1.0), ("--gps-dly", int, 0), ("--gnss-delay", int, None),
                       ("--erpm-drop", float, 0.0), ("--model-variant", str, ""), ("--sim-seed", int, 1)):
        ap.add_argument(fl, type=ty, default=df)
    fl = ap.parse_known_args(br["argv"])[0]
    env = {"SIM_GZ_DLY_ACT": fl.dly_act, "SIM_GZ_DLY_IMU": fl.dly_imu, "SIM_GZ_GPS_DLY": fl.gps_dly, "SIM_GZ_ESC_FB": 2,
           "SIM_GZ_ERPM_DRP": fl.erpm_drop, "SIM_GZ_SEED": fl.sim_seed, "SIM_GZ_IMU_NSC": fl.imu_noise_scale,
           "SIM_GZ_VIB_RPM": 9540.0, "SIM_GZ_VIB_NB": 3, "MC_INDI_EN": 1,
           "IMU_GYRO_RATEMAX": g3_run.RATE_HZ}
    if fl.vib_acc > 0 or fl.vib_gyr > 0:
        env["SIM_GZ_VIB_ACC"], env["SIM_GZ_VIB_GYR"] = fl.vib_acc, fl.vib_gyr
    if fl.gnss_delay is not None:
        env["SENS_GNSS0_DELAY"] = fl.gnss_delay
    variant = {}
    for kv in fl.model_variant.split(","):
        if kv:
            k, _, v = kv.partition("=")
            variant[k] = float(v)
    sc = {"segments": scenarios.SCENARIOS[SCENARIO]["segments"], "traj": scenarios.SCENARIOS[SCENARIO]["traj"]}
    ov = br["overrides"]
    wind_flags = []
    if ov.get("wind"):
        wind_flags = scenario_overrides.wind_flags({"segments": sc["segments"], "wind": ov["wind"], "dist_segment": "event"})
    params = {k: v for k, v in br["params"].items() if k not in ("SIM_GZ_ERPM_LAT", "MC_RATE_CTL_TYPE")}   # v1-only alias dropped
    return {"env": env, "variant": variant, "params": params, "boot_params": {"SIM_GZ_ERPM_LAT": br["params"].get("SIM_GZ_ERPM_LAT", 0)},
            "overrides": ov, "wind_flags": wind_flags, "segments": sc["segments"], "traj": sc["traj"], "applied": br["applied"],
            "not_applied": br["not_applied"], "notes": br["notes"], "g1_nominal": base}


def fly(d, p, out_dir, oname, speed, stack="indi"):
    sys.path.insert(0, HERE)
    mode = STACK_MODE[stack]     # (main, sub) of the flown mode: INDI mode, or stock OFFBOARD for --stack pid
    import run_scenario as rs
    import argparse as ap
    os.makedirs(out_dir, exist_ok=True)
    OUT = os.path.join(out_dir, "_work_" + oname)
    os.makedirs(OUT, exist_ok=True)
    a = ap.Namespace(out=OUT, instance=0, model="quad5in", speed=speed, seed=int(d["sampler_seed"]) % (2 ** 31), paused_start=False,
                     scenario="hover", sched=False, sched_anchor=False, stick_mode=None, unpause_after="", watchdog=False)
    [rs.LOG_TOPICS.append(t) for t in ("indi_control_status", "vehicle_command", "action_request", "event", "vehicle_command_ack",
                                       "failsafe_flags", "actuator_outputs", "actuator_armed") if t not in rs.LOG_TOPICS]
    sim = rs.Sim(a)
    sha = hashlib.sha256(open(os.path.join(PX4_BUILD, "bin/px4"), "rb").read()).hexdigest()
    log, st = [], {"rc_t": -9.0, "hb_t": -9.0}
    meta = {"scenario": SCENARIO, "p6": True, "controller": stack, "stack": stack, "nav_state_expected": 23 if stack == "indi" else 14, "events": [], "exit_status": "running",
            "error": None, "run_index": d["run_index"], "kind": d["kind"], "sampler_seed": d["sampler_seed"], "gz_seed": d["gz_seed"],
            "binary": os.path.join(PX4_BUILD, "bin/px4"), "binary_sha256": sha, "speed": speed, "master_seed": d.get("master_seed"),
            "applied": p["applied"], "not_applied": p["not_applied"], "notes": p["notes"], "overrides": p["overrides"],
            "model_variant_requested": p["variant"], "params_requested": p["params"], "boot_params": {**p["env"], **p["boot_params"]},
            "g1_nominal_airframe": p["g1_nominal"], "draw_factors": d["factors"], "physics_step_s": 0.00125}
    t0 = time.time()
    sim.wall0 = t0

    def note(s):
        log.append(f"sim_t={sim.t:.2f} wall={time.time() - t0:.0f} {s}")
        print(log[-1], flush=True)

    actions = []     # (t_abs, fn): timed hooks of the event hover, run from the setpoint tick
    state = {"exit_t": None, "entered": False}

    def tick():
        t = sim.t
        if t - st["rc_t"] >= 0.0199:
            sim.mav.mav.rc_channels_override_send(sim.sysid, 1, *[1500, 1500, 1500, 1500, 1500, 1500, 1000, 1500], *([65535] * 10))
            st["rc_t"] = t
        if t - st["hb_t"] >= 1.0:
            sim.mav.mav.heartbeat_send(6, 8, 0, 0, 4)
            st["hb_t"] = t
        while actions and actions[0][0] <= t:
            actions.pop(0)[1]()
        if state["entered"] and state["exit_t"] is None and (sim.main_mode, sim.sub_mode) != mode:
            state["exit_t"] = t
            meta["exit_t_us"] = int(t * 1e6)
            note(f"INDI EXIT main={sim.main_mode} sub={sim.sub_mode} pos={sim.pos}")
    _run = sim.run

    def run2(dur, sp=None, **k):
        def both():
            tick()
            if sp is not None:
                sp()
        return _run(dur, sp=both, **k)
    sim.run = run2
    ov = p["overrides"]
    try:
        sim.load_env()
        e = sim.env
        for k, v in {**p["env"], **p["boot_params"], "IMU_GYRO_CUTOFF": rs.IMU_GYRO_CUTOFF_HZ, "IMU_DGYRO_CUTOFF": rs.IMU_DGYRO_CUTOFF_HZ}.items():
            e[f"PX4_PARAM_{k}"] = str(v)
        if p["variant"]:
            meta["model_variant"] = sim.apply_model_variant(dict(p["variant"]))
        sim.start_gz()
        sim.start_px4()
        if ov.get("wind"):
            sim.spawn(["python3", os.path.join(HERE, "disturbance.py"), "--profile", "gust_x", "--out", OUT, "--model", "quad5in_0"]
                      + p["wind_flags"], "disturbance.stdout")
        for k, v in {**rs.BASE_PARAMS, **FS, **p["params"]}.items():
            try:
                sim.set_param(k, v)
            except rs.RunError as ex:
                note(f"PARAM SKIPPED {k}: {ex}")
        sim.cli("px4-logger", "stop")
        time.sleep(1)
        sim.cli("px4-logger", "start", "-b", "200", "-t", "-p", "actuator_motors", "-f")
        sim.wait_log("Ready for takeoff", 180)
        sim.connect()
        sim.run(1.0, what="warmup")
        sim.run(None, until=lambda: sim.t >= 30, wall_timeout=200, what="wait30")
        for k, v in FS2.items():      # failsafe params only after the GCS link is up (arm blocked otherwise)
            try:
                sim.set_param(k, v)
            except rs.RunError as ex:
                note(f"PARAM SKIPPED {k}: {ex}")
        sim.run(2.0, what="fs_params")
        meta["params_read_back"] = {k: sim.get_param(k) for k in list(p["params"])}
        for i in range(40):
            if sim.cmd(400, 1):
                break
            sim.run(1.0, what="arm_retry")
        sim.run(None, until=lambda: sim.armed, wall_timeout=30, what="armed")
        note("armed")
        assert sim.cmd(22, float("nan"), 0, 0, float("nan"), float("nan"), float("nan"), float("nan")), "takeoff rejected"
        sim.run(None, until=lambda: sim.pos and sim.pos[2] <= -(TAKEOFF_ALT - 0.3), wall_timeout=120, what="climb")
        note(f"climb done {sim.pos}")
        sim.run(3.0, what="settle")
        note(f"posctl ack {sim.cmd(176, 1, 3, 0)}")
        sim.run(10.0, what="pos_hover")
        hold_pos, hold_yaw = sim.pos, sim.yaw
        meta["hold_pos_ned"], meta["hold_yaw_rad"] = list(hold_pos), hold_yaw
        pos_sp = lambda: sim.send_pos(hold_pos, hold_yaw)   # noqa: E731
        sim.run(2.0, sp=pos_sp, what="pre_stream")
        note(f"INDI DO_SET_MODE ack {sim.cmd(176, 1, mode[0], mode[1])}")
        sim.run(None, sp=pos_sp, until=lambda: (sim.main_mode, sim.sub_mode) == mode, wall_timeout=30, what="indi_entry")
        state["entered"] = True
        meta["t_entry_us"] = int(sim.t * 1e6)
        note(f"INDI entered main={sim.main_mode} sub={sim.sub_mode} pos={sim.pos}")
        meta["t_window_start_us"] = int(sim.t * 1e6)
        stop = lambda: state["exit_t"] is not None and sim.t - state["exit_t"] >= EXIT_TAIL_S   # noqa: E731
        for name, dur, val in p["segments"]:
            seg_t = sim.t
            meta["events"].append({"name": name, "t_us": int(seg_t * 1e6), "dur_s": dur, "mode": "trajectory", "axis": None, "value": val,
                                   "prev": 0.0, "step": False})
            sp = pos_sp
            if name == "event":
                if ov.get("wind"):
                    json.dump({"onset_px4_s": seg_t}, open(os.path.join(OUT, "disturbance_trigger.json"), "w"))
                    meta["disturbance"] = {"profile": "gust_x", "onset_px4_s": seg_t, "onset_us": int(seg_t * 1e6), "csv": "disturbance.csv",
                                           "wind": ov["wind"]}
                sag = ov.get("thrust_sag")
                if sag:
                    meta["thrust_sag"] = {**sag, "t0_us": int(seg_t * 1e6), "dur_s": sag["ramp_s"], "steps": []}
                    for i in range(int(round(sag["ramp_s"] / 0.5)) + 1):
                        v = round(1.0 - min(1.0, i * 0.5 / sag["ramp_s"]) * (1.0 - sag["scale"]), 4)
                        actions.append((seg_t + i * 0.5, lambda v=v: (sim.set_param("SIM_GZ_THR_SC", v, kind="sag"),
                                                                       meta["thrust_sag"]["steps"].append((int(sim.t * 1e6), v)))))
                mf = ov.get("motor_fault")
                if mf:
                    ents = [mf] if isinstance(mf, dict) else list(mf)
                    fm = sorted({m for x in ents for m in (x.get("motors") or [x["motor"]])})
                    nom_all = {m: {k: sim.get_param(f"SIM_GZ_EC_{k}{m + 1}") for k in ("MIN", "MAX")} for m in fm}
                    cum = {m: 1.0 for m in fm}

                    def do_fault(ents=ents, fm=fm, nom_all=nom_all, cum=cum):
                        new = rs.fault_apply(cum, ents, nom_all)
                        t_req = sim.t
                        if set(fm) == {0, 1, 2, 3} and len({cum[m] for m in fm}) == 1:
                            sim.set_param("SIM_GZ_THR_SC", cum[fm[0]], kind="motor_fault")
                        else:
                            for m in fm:
                                for k, v in new[m].items():
                                    sim.set_param(f"SIM_GZ_EC_{k}{m + 1}", v)
                        meta["motor_fault"] = {"motors": fm, "thrust_scale": ents[0]["thrust_scale"], "entries": ents, "nominal_all": nom_all,
                                               "event_us": int(t_req * 1e6), "event_done_us": int(sim.t * 1e6)}
                    actions.append((seg_t, do_fault))
                for key, pa in (("erpm_loss", "SIM_GZ_ERPM_LOSS"), ("erpm_frozen", "SIM_GZ_ERPM_FRZ")):
                    x = ov.get(key)
                    if x:
                        bit = 1 << int(x["motor"])
                        meta[key] = dict(x)
                        actions.append((seg_t + x["start_offset_s"], lambda pa=pa, bit=bit, key=key: (
                            sim.set_param(pa, bit), meta[key].__setitem__("on_us", int(sim.t * 1e6)))))
                        actions.append((seg_t + x["start_offset_s"] + x["duration_s"], lambda pa=pa, key=key: (
                            sim.set_param(pa, 0), meta[key].__setitem__("off_us", int(sim.t * 1e6)))))
                actions.sort(key=lambda z: z[0])
            elif name == "traj":
                traj = p["traj"]
                meta["trajectory"] = {**traj, "t0_us": int(seg_t * 1e6), "dur_s": dur}

                def sp(seg_t=seg_t, traj=traj):
                    pp, vv, acc = rs.traj_pva(traj, sim.t - seg_t)
                    sim.send_pva([hold_pos[i] + pp[i] for i in range(3)], vv, acc, hold_yaw)
            sim.run(None, sp=sp, until=lambda: (sim.t - seg_t >= dur) or stop(), wall_timeout=300, what=name)
            note(f"seg {name} done pos={sim.pos} main={sim.main_mode} sub={sim.sub_mode}")
            if stop():
                meta["ended_after_exit"] = True
                break
        meta["t_end_us"] = int(sim.t * 1e6)
        if state["exit_t"] is None:
            state["entered"] = False      # the commanded return to POSCTL below is not a firmware exit
        for pa in ("SIM_GZ_ERPM_LOSS", "SIM_GZ_ERPM_FRZ"):
            sim.set_param(pa, 0)
        if ov.get("thrust_sag") or ov.get("motor_fault"):
            sim.set_param("SIM_GZ_THR_SC", 1.0)
        if state["exit_t"] is None:
            sim.run(2.0, sp=pos_sp, what="sp_back")
            note(f"back posctl ack {sim.cmd(176, 1, 3, 0)}")
            sim.run(6.0, what="exit_hover")
        meta["t_land_cmd_us"] = int(sim.t * 1e6)
        sim.cmd(21, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
        sim.run(None, until=lambda: not sim.armed, wall_timeout=120, what="land")
        note("disarmed")
        sim.run(2.0, what="post")
        note("OK")
        meta["exit_status"] = "ok"
    except BaseException as ex:  # noqa: BLE001
        note(f"FAILED {type(ex).__name__}: {ex}")
        meta["exit_status"] = "failed"
        meta["error"] = f"{type(ex).__name__}: {ex}"
    finally:
        sim.cleanup()
        try:
            import glob
            import shutil
            ul = sorted(glob.glob(os.path.join(sim.rootfs, "**", "*.ulg"), recursive=True), key=os.path.getmtime)[-1]
            shutil.copy(ul, os.path.join(out_dir, oname + ".ulg"))
        except BaseException as ex2:  # noqa: BLE001
            print("ulg copy FAILED", type(ex2).__name__, ex2, flush=True)
        seg = {e["name"]: e["t_us"] for e in meta["events"]}
        if {"event", "traj", "hold"} <= set(seg) and meta["exit_status"] == "ok" and "ended_after_exit" not in meta:
            sg = meta.get("thrust_sag")
            meta["g3_timeline"] = g3_run.timeline(SCENARIO, seg, meta.get("motor_fault"), meta.get("disturbance"),
                                                  sg["t0_us"] if sg else None, sg["dur_s"] if sg else None)
        elif "event" in seg and meta.get("ended_after_exit") and meta["exit_status"] == "ok":
            # INDI left by the firmware (rpm telemetry loss / frozen, designed exit to stock): record the segments actually flown and the
            # exit; segments never reached are None. Items 2-5 are "not reached" for them; item 1 runs over fault onset to exit + 5 s.
            t0 = int(seg["event"])
            ev_dur = dict((n, d) for n, d, _ in p["segments"])["event"]
            meta["g3_timeline"] = {"version": 1, "time_base": g3_run.TIMELINE_BASE, "scenario": SCENARIO, "early_exit": True,
                                   "exit_t_us": meta["exit_t_us"], "exit_reason": "firmware left INDI mode on rpm telemetry fault (exit to stock)",
                                   "segments_flown_us": dict(seg), "fault_on": bool(meta.get("motor_fault")),
                                   "wind_on": bool(meta.get("disturbance")), "event_t0_us": t0, "event_end_us": t0 + int(round(ev_dur * 1e6)),
                                   "main_start_us": None, "main_end_us": None, "hold_start_us": None, "hold_end_us": None,
                                   "gust_us": None, "sag_ramp_start_us": None, "sag_ramp_end_us": None,
                                   "items_not_reached": ["item2_rate_hold", "item3_hold", "item4_tracking", "item5_recovery"]}
        meta["driver_log"] = log
        json.dump(meta, open(os.path.join(out_dir, oname + ".json"), "w"), indent=1, default=str)
        for f in ("disturbance.csv",):
            if os.path.exists(os.path.join(OUT, f)):
                os.replace(os.path.join(OUT, f), os.path.join(out_dir, oname + "." + f))
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--samples", required=True, help="directory written by g3p6_sample.py")
    ap.add_argument("--index", type=int, required=True)
    ap.add_argument("--out-dir", default=os.path.join(REPO, "build/g3p6/run"))
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--stack", choices=("indi", "pid"), default="indi", help="pid: same draw/stream flown by the stock controllers in OFFBOARD, MC_INDI_EN=0")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    d = json.load(open(os.path.join(a.samples, f"run_{a.index:03d}.json")))
    p = plan(d, os.path.join(a.out_dir, "_plan"))
    name = f"run_{a.index:03d}_{tag_of(d)}"
    if a.dry_run:
        print(json.dumps({"name": name, "kind": d["kind"], "env": p["env"], "boot_params": p["boot_params"], "params": p["params"],
                          "model_variant": p["variant"], "overrides": p["overrides"], "wind_flags": p["wind_flags"],
                          "not_applied": p["not_applied"]}, default=str))
        return 0
    if a.stack == "pid":
        p["env"]["MC_INDI_EN"] = 0
    meta = fly(d, p, a.out_dir, name, a.speed, a.stack)
    return 0 if meta["exit_status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())

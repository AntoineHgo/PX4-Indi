#!/usr/bin/env python3
"""P15 flight driver (runs inside px4-indi-sim): gz_x500 headless, stock take-off, INDI mode, hold, x step, land.
Pattern of bench/t3_fly.py, INDI mode numbers of bench/g3p6_run.py. Stores one ulg: <out>.ulg."""
import argparse, glob, json, math, os, shutil, subprocess, sys, tempfile, time

INDI_MAIN, INDI_SUB, INDI_NAV = 4, 11, 23  # AUTO / EXTERNAL1
# docs/en/flight_modes_mc/indi.md "Simulation Example", plus no-RC/no-GCS-failsafe settings for SITL
PARAMS = {"MC_INDI_EN": 1, "MC_INDI_W_MAX": 1000, "THR_MDL_FAC": 1, "SIM_GZ_EC_MIN1": 0, "SIM_GZ_EC_MIN2": 0,
          "SIM_GZ_EC_MIN3": 0, "SIM_GZ_EC_MIN4": 0, "MPC_THR_HOVER": 0.592,
          "NAV_DLL_ACT": 0, "COM_RC_IN_MODE": 4, "MIS_TAKEOFF_ALT": 2.5}


def smoke(f):
    f.run(dur=f.a.hover, sp=f.sp)
    f.tgt["p"] = (f.p0[0] + f.a.step, f.p0[1], f.p0[2])
    f.run(dur=12, sp=f.sp)
    end = f.st["pos"]
    stayed = f.st["mode"] == f.indi
    f.land()
    err = math.dist(end, f.tgt["p"])
    return stayed and err < 0.3, {"stayed_in_indi": stayed, "p0": f.p0, "target": f.tgt["p"], "end": end,
                                  "end_error_m": err}


def touchdown(f):
    """z ramp at 0.5 m/s (position + matching vz) to 1 m below ground, held 15 s; no Land, no climb command."""
    f.run(dur=5, sp=f.sp)
    z0, z1, t0, rate = f.p0[2], f.ground_z + 1.0, f.st["t"], 0.5
    disarmed = []

    def ramp():
        z = min(z1, z0 + rate * (f.st["t"] - t0))
        f.tgt["p"] = (f.p0[0], f.p0[1], z)
        f.tgt["v"] = (0.0, 0.0, rate if z < z1 else 0.0)
        if not f.st["armed"] and not disarmed:
            disarmed.append(f.st["t"] - t0)
        f.sp()

    f.run(dur=(z1 - z0) / rate + 15, sp=ramp)
    auto = not f.st["armed"]
    forced = None
    if not auto:
        f.cli("commander", "disarm")
        forced = not f.run(until=lambda: not f.st["armed"], sp=ramp, wall=10)
        if forced:
            f.cli("commander", "disarm", "-f")
            f.run(until=lambda: not f.st["armed"], sp=ramp, wall=10)
    f.run(dur=3, sp=ramp)
    return auto, {"ground_z": f.ground_z, "z_target": z1, "auto_disarmed": auto,
                  "disarm_s_after_ramp_start": disarmed[0] if disarmed else None,
                  "disarm_sent_at_end": not auto, "force_disarm_needed": forced, "end": f.st["pos"]}


def yaw_step(f):
    f.run(dur=5, sp=f.sp)
    f.tgt["yaw"] = math.remainder(f.yaw + math.radians(120), 2 * math.pi)
    f.tgt["p"] = (f.p0[0], f.p0[1] + 3.0, f.p0[2])
    f.run(dur=12, sp=f.sp)
    end, stayed = f.st["pos"], f.st["mode"] == f.indi
    yaw_err = math.degrees(math.remainder(f.st["yaw"] - f.tgt["yaw"], 2 * math.pi))
    f.land()
    err = math.dist(end, f.tgt["p"])
    return stayed and err < 0.3 and abs(yaw_err) < 10, {"stayed_in_indi": stayed, "end_error_m": err,
                                                       "end_yaw_error_deg": yaw_err}


def fast_entry(f):
    """OFFBOARD +20 m x step, request INDI once when tilt > 30 deg (entry limit 20 deg, kMaxEntryTilt_rad)."""
    st = f.st
    f.mav.mav.command_long_send(f.sysid, 1, 511, 0, 30, 1e6 / 50, 0, 0, 0, 0, 0)  # ATTITUDE
    f.mav.mav.command_long_send(f.sysid, 1, 176, 0, 1, 6, 0, 0, 0, 0, 0)  # OFFBOARD
    if not f.run(until=lambda: (st["mode"] >> 16) & 255 == 6, sp=f.sp, wall=15):
        raise RuntimeError("OFFBOARD not entered")
    f.run(dur=1, sp=f.sp)
    f.tgt["p"] = (f.p0[0] + 20.0, f.p0[1], f.p0[2])
    if not f.run(until=lambda: st["tilt"] > 30, sp=f.sp, wall=20):
        raise RuntimeError("tilt above 30 deg not reached")
    tilt_req, st["ack"] = st["tilt"], None
    f.mav.mav.command_long_send(f.sysid, 1, 176, 0, 1, INDI_MAIN, INDI_SUB, 0, 0, 0, 0)
    seen = []

    def watch():
        if st["mode"] == f.indi and not seen:
            seen.append(True)
        f.sp()

    f.run(dur=10, sp=watch)
    res = {"tilt_at_request_deg": tilt_req, "ack_result": st["ack"], "entered_indi": bool(seen),
           "mode_after_10s": hex(st["mode"]), "armed_after_10s": st["armed"], "pos_after_10s": st["pos"]}
    f.tgt["p"] = (st["pos"][0], st["pos"][1], f.p0[2])
    f.run(dur=8, sp=f.sp)
    res["mode_after_hold"], res["hold_error_m"] = hex(st["mode"]), math.dist(st["pos"], f.tgt["p"])
    f.land()
    return res["armed_after_10s"], res


def watch_modes(f, dur, sp):
    """run for dur s of sim time, return [[t, custom_mode, armed], ...] on change"""
    seen, t0 = [], f.st["t"]

    def tick():
        cur = [hex(f.st["mode"]), f.st["armed"]]
        if not seen or seen[-1][1:] != cur:
            seen.append([round(f.st["t"] - t0, 1), *cur])
        if sp:
            sp()

    if sp:
        f.run(dur=dur, sp=tick)
    else:
        f.run(dur=dur, until=lambda: tick())
    return seen


def request_indi(f):
    """one INDI request, True if the mode is INDI 3 s later"""
    f.cli("commander", "mode", "ext1")
    f.run(dur=3, sp=f.sp)
    return f.st["mode"] == f.indi


def rpm_loss(f):
    """`failure esc off -i 1` (needs SYS_FAILURE_EN=1): motor 1 rpm is blanked in esc_status, the motor keeps turning"""
    f.run(dur=5, sp=f.sp)
    f.cli("failure", "esc", "off", "-i", "1")
    res = {"modes_after_failure": watch_modes(f, 3, f.sp)}  # short: re-entry is tried before Return lands
    if f.st["armed"]:
        res["reentry_rpm_lost"] = None if f.st["mode"] == f.indi else request_indi(f)
        f.cli("failure", "esc", "ok", "-i", "1")
        f.run(dur=3, sp=f.sp)
        res["mode_3s_after_rpm_back"] = hex(f.st["mode"])
        if f.st["mode"] != f.indi:
            res["reentry_rpm_back_same_selection"] = request_indi(f)
            if f.st["mode"] != f.indi:
                f.cli("commander", "mode", "auto:loiter")
                f.run(dur=3, sp=f.sp)
                res["other_mode"] = hex(f.st["mode"])
                res["reentry_after_other_mode"] = request_indi(f)
        res["mode_before_land"] = hex(f.st["mode"])
        f.land()
    return True, res


def sp_stop(f):
    f.run(dur=5, sp=f.sp)
    f.tgt["p"] = (f.p0[0] + 3.0, f.p0[1], f.p0[2])
    f.run(dur=1, sp=f.sp)
    at_stop = f.st["pos"]
    modes = watch_modes(f, 3, None)
    after = f.st["pos"]
    f.run(dur=8, sp=f.sp)
    end = f.st["pos"]
    f.land()
    return True, {"pos_at_stop": at_stop, "pos_after_3s_silence": after, "modes_during_silence": modes,
                  "end_error_after_resume_m": math.dist(end, f.tgt["p"])}


SCENARIOS = {"rpm_loss": rpm_loss, "sp_stop": sp_stop, "smoke": smoke, "touchdown": touchdown, "yaw_step": yaw_step, "fast_entry": fast_entry}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--out", required=True, help="path without extension")
    ap.add_argument("--hover", type=float, default=10.0)
    ap.add_argument("--step", type=float, default=3.0)
    ap.add_argument("--scenario", default="smoke", choices=list(SCENARIOS))
    ap.add_argument("--param", action="append", default=[], metavar="NAME=VALUE", help="extra PX4 parameter, repeatable")
    ap.add_argument("--entry", default="mavlink", choices=["mavlink", "cli"], help="cli: `commander mode ext1`")
    a = ap.parse_args()
    build = f"{a.tree}/build/px4_sitl_indi"
    work = tempfile.mkdtemp(prefix="p15_")
    os.makedirs(work + "/rootfs")
    src = subprocess.run(["bash", "-c", f"source {build}/rootfs/gz_env.sh 2>/dev/null || source {build}/gz_env.sh; env -0"],
                         capture_output=True, check=True).stdout
    env = dict(kv.split("=", 1) for kv in src.decode().split("\0") if "=" in kv)
    env.update(HEADLESS="1", PX4_SIM_MODEL="gz_x500", GZ_IP="127.0.0.1", GZ_PARTITION=f"p15_{os.getpid()}")
    env.update({f"PX4_PARAM_{k}": str(v) for k, v in PARAMS.items()})
    env.update({f"PX4_PARAM_{k}": v for k, v in (p.split("=", 1) for p in a.param)})
    procs = []

    def spawn(argv, log):
        p = subprocess.Popen(argv, env=env, stdout=open(f"{work}/{log}", "w"), stderr=subprocess.STDOUT,
                             start_new_session=True, cwd=work)
        procs.append(p)
        return p

    def cli(tool, *args):
        return subprocess.run([f"{build}/bin/px4-{tool}", *args], capture_output=True, text=True, timeout=30, env=env).stdout

    def console():
        return open(f"{work}/px4.log", errors="replace").read()

    def wait(cond, timeout, what):
        t0 = time.time()
        while not cond():
            if time.time() - t0 > timeout:
                raise RuntimeError(f"timeout: {what}")
            time.sleep(1)

    ok = False
    try:
        spawn(["gz", "sim", "-r", "-s", f"{env['PX4_GZ_WORLDS']}/default.sdf"], "gz.log")
        wait(lambda: "/world/default/clock" in subprocess.run(["gz", "topic", "-l"], capture_output=True, text=True,
                                                              env=env).stdout, 120, "gz start")
        spawn([f"{build}/bin/px4", "-d", "-w", work + "/rootfs", f"{build}/etc"], "px4.log")
        wait(lambda: "Startup script returned successfully" in console(), 180, "px4 startup")
        from pymavlink import mavutil
        mav = mavutil.mavlink_connection("udpin:0.0.0.0:14540", source_system=255)
        if not mav.wait_heartbeat(timeout=60):
            raise RuntimeError("no heartbeat")
        sysid = mav.target_system
        for mid, hz in ((32, 50), (245, 5)):  # LOCAL_POSITION_NED, EXTENDED_SYS_STATE
            mav.mav.command_long_send(sysid, 1, 511, 0, mid, 1e6 / hz, 0, 0, 0, 0, 0)
        st = {"t": 0.0, "pos": None, "armed": False, "mode": 0, "yaw": 0.0, "hb": 0.0, "tilt": 0.0, "ack": None}

        def pump():
            if time.time() - st["hb"] > 0.5:
                mav.mav.heartbeat_send(6, 8, 0, 0, 0)
                st["hb"] = time.time()
            m = mav.recv_match(blocking=True, timeout=0.2)
            if m is None:
                return
            ty = m.get_type()
            if ty == "LOCAL_POSITION_NED":
                st["t"], st["pos"] = m.time_boot_ms * 1e-3, (m.x, m.y, m.z)
            elif ty == "ATTITUDE":
                st["yaw"] = m.yaw
                st["tilt"] = math.degrees(math.acos(max(-1.0, min(1.0, math.cos(m.roll) * math.cos(m.pitch)))))
            elif ty == "COMMAND_ACK" and m.command == 176:
                st["ack"] = m.result
            elif ty == "HEARTBEAT" and m.get_srcSystem() == sysid and m.type != 6:
                st["armed"], st["mode"] = bool(m.base_mode & 128), m.custom_mode

        def run(dur=None, until=None, sp=None, wall=180):
            w0, t0, nxt = time.time(), None, 0.0
            while time.time() - w0 < wall:
                pump()
                if t0 is None and st["pos"]:
                    t0 = st["t"]
                if until and until():
                    return True
                if dur is not None and t0 is not None and st["t"] - t0 >= dur:
                    return True
                if sp and st["t"] >= nxt:
                    sp()
                    nxt = st["t"] + 0.02
            if until:
                return False
            raise RuntimeError("wall timeout")

        wait(lambda: "Ready for takeoff" in console(), 180, "ready for takeoff")
        run(dur=2)
        ground_z = st["pos"][2]
        for _ in range(5):
            cli("commander", "takeoff")
            if run(until=lambda: st["armed"], wall=5):
                break
        if not st["armed"]:
            raise RuntimeError("not armed")
        if not run(until=lambda: st["pos"] and -st["pos"][2] > PARAMS["MIS_TAKEOFF_ALT"] - 0.2, wall=90):
            raise RuntimeError("take-off altitude not reached")
        run(dur=8)
        p0, yaw = st["pos"], st["yaw"]
        indi = (INDI_MAIN << 16) | (INDI_SUB << 24)
        f = argparse.Namespace(a=a, mav=mav, sysid=sysid, st=st, run=run, cli=cli, indi=indi, p0=p0, yaw=yaw,
                               ground_z=ground_z, tgt={"p": p0, "yaw": yaw, "v": None})

        def sp():  # position + yaw (+ velocity if set); PX4 publishes it as trajectory_setpoint in modes that accept it
            v = f.tgt["v"]
            mav.mav.set_position_target_local_ned_send(int(st["t"] * 1e3), sysid, 1, 1,
                                                       0b100111111000 if v is None else 0b100111000000,
                                                       *f.tgt["p"], *(v or (0, 0, 0)), 0, 0, 0, f.tgt["yaw"], 0)

        def land():
            cli("commander", "land")
            if not run(until=lambda: not st["armed"], wall=120):
                raise RuntimeError("no disarm after land")

        def enter_indi():
            if a.entry == "cli":
                cli("commander", "mode", "ext1")
            else:
                mav.mav.command_long_send(sysid, 1, 176, 0, 1, INDI_MAIN, INDI_SUB, 0, 0, 0, 0)
            if not run(until=lambda: st["mode"] == indi, sp=sp, wall=15):
                raise RuntimeError(f"INDI mode not entered, custom_mode {st['mode']:#x}")

        f.sp, f.land, f.enter_indi = sp, land, enter_indi
        run(dur=1, sp=sp)
        if a.scenario != "fast_entry":
            enter_indi()
        ok, res = SCENARIOS[a.scenario](f)
        print(json.dumps({"scenario": a.scenario, "params": a.param, **res}))
    except Exception as e:
        print("FAIL:", e)
        print("\n".join(console().splitlines()[-30:]) if os.path.exists(f"{work}/px4.log") else "no px4.log")
    finally:
        try:
            cli("shutdown")
        except Exception:
            pass
        time.sleep(3)
        for p in procs:
            try:
                os.killpg(p.pid, 9)
            except Exception:
                pass
        ul = sorted(glob.glob(f"{work}/rootfs/**/*.ulg", recursive=True))
        if ul:
            shutil.copy(ul[-1], a.out + ".ulg")
            summarize(a.out + ".ulg", a.scenario)
        else:
            print("no ulg")
            ok = False
    sys.exit(0 if ok else 1)


def summarize(path, scenario):
    import numpy as np
    from pyulog import ULog
    u = ULog(path)
    d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
    vs, att = d["vehicle_status"], d["vehicle_attitude"]
    nav = vs["nav_state"]
    seq = [int(nav[0])] + [int(n) for p, n in zip(nav, nav[1:]) if p != n]
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (att["q[1]"] ** 2 + att["q[2]"] ** 2), -1, 1)))
    ti = vs["timestamp"][nav == INDI_NAV]
    res = {"ulg": path, "nav_states": seq, "max_tilt_deg": round(float(tilt.max()), 1)}
    lpt = d["vehicle_local_position"]["timestamp"].astype(float) * 1e-6
    gaps = np.diff(lpt)
    res["local_position_log_hz"] = round(float(1 / np.median(gaps)), 1)  # as logged, not the estimator output rate if the logger limits it
    res["local_position_max_gap_s"] = round(float(gaps.max()), 3)
    if ti.size:
        lp = d["vehicle_local_position"]
        hold = (lp["timestamp"] > ti[0] + 3e6) & (lp["timestamp"] < ti[0] + 9.5e6)
        inm = (att["timestamp"] >= ti[0]) & (att["timestamp"] <= ti[-1])
        res["indi_s"] = round(float(ti[-1] - ti[0]) * 1e-6, 1)
        res["indi_max_tilt_deg"] = round(float(tilt[inm].max()), 1)
        res["hover_std_xyz_m"] = [round(float(np.std(lp[k][hold])), 3) for k in ("x", "y", "z")]
    if scenario == "touchdown" and ti.size:
        res["touchdown"] = touchdown_summary(d, tilt, ti[0])
    if scenario in ("rpm_loss", "sp_stop"):
        t0 = float(att["timestamp"][0])
        res["messages"] = [[round((m.timestamp - ti[0]) * 1e-6, 1), m.message.split("\t")[0][:90]]
                           for m in u.logged_messages if ti.size and m.timestamp >= ti[0]][:25]
        res["nav_changes_s_after_indi"] = [[round((int(t) - int(ti[0])) * 1e-6, 2), int(n)] for p, t, n in
                                           zip(nav, vs["timestamp"][1:], nav[1:]) if p != n and ti.size]
        fs = vs["timestamp"][vs["failsafe"] > 0]
        res["failsafe_s_after_indi"] = round((int(fs[0]) - int(ti[0])) * 1e-6, 2) if fs.size else None
    if scenario == "rpm_loss" and ti.size:
        c = d["vehicle_command"]
        inj = c["timestamp"][c["command"] == 420]
        if inj.size:
            lp = d["vehicle_local_position"]
            tf = int(inj[0])
            w = (lp["timestamp"] >= tf) & (lp["timestamp"] <= tf + 10000000)
            ta = att["timestamp"]
            z0 = float(np.interp(tf, lp["timestamp"].astype(float), lp["z"]))
            fs = vs["timestamp"][(vs["failsafe"] > 0) & (vs["timestamp"] >= tf)]
            res["after_failure"] = {
                "t_failure_s_after_indi": round((tf - int(ti[0])) * 1e-6, 2),
                "max_tilt_10s_deg": round(float(tilt[(ta >= tf) & (ta <= tf + 10000000)].max()), 1),
                "max_altitude_loss_m": round(float(lp["z"][w].max() - z0), 2),
                "max_altitude_gain_m": round(float(z0 - lp["z"][w].min()), 2),
                "failsafe_s": round((int(fs[0]) - tf) * 1e-6, 2) if fs.size else None}
    if scenario == "fast_entry":
        c = d["vehicle_command"]
        req = c["timestamp"][(c["command"] == 176) & (c["param2"] == INDI_MAIN) & (c["param3"] == INDI_SUB)]
        if req.size:
            t = att["timestamp"].astype(float)
            w = (t >= float(req[0])) & (t <= float(req[0]) + 10e6)
            lp = d["vehicle_local_position"]
            wl = (lp["timestamp"] >= req[0]) & (lp["timestamp"] <= req[0] + 10000000)
            res["after_request"] = {
                "tilt_at_request_deg": round(float(np.interp(float(req[0]), t, tilt)), 1),
                "max_tilt_10s_deg": round(float(tilt[w].max()), 1),
                "max_speed_10s_m_s": round(float(np.sqrt(lp["vx"][wl] ** 2 + lp["vy"][wl] ** 2).max()), 2),
                "z_range_10s_m": [round(float(lp["z"][wl].min()), 2), round(float(lp["z"][wl].max()), 2)]}
    print(json.dumps(res))


def touchdown_summary(d, tilt, t_indi):
    import numpy as np
    ld, vs, lp, am = (d[k] for k in ("vehicle_land_detected", "vehicle_status", "vehicle_local_position",
                                     "actuator_motors"))

    def first(data, mask, t0):
        t = data["timestamp"][mask & (data["timestamp"] >= t0)]
        return int(t[0]) if t.size else None

    gc = first(ld, ld["ground_contact"] > 0, t_indi)
    if gc is None:
        return {"ground_contact": None}
    rel = lambda t: None if t is None else round((t - gc) * 1e-6, 2)
    disarm = first(vs, vs["arming_state"] != 2, gc)
    end = disarm if disarm is not None else int(lp["timestamp"][-1])
    w = (am["timestamp"] >= gc) & (am["timestamp"] < end)
    m = np.stack([am[f"control[{i}]"][w] for i in range(4)], axis=1)
    mt = (am["timestamp"][w].astype(float) - gc) * 1e-6
    att = d["vehicle_attitude"]["timestamp"]
    changes = []
    for flag in ("ground_contact", "maybe_landed", "landed"):
        v = ld[flag]
        changes += [(rel(int(ld["timestamp"][i])), flag, int(v[i])) for i in range(1, len(v))
                    if v[i] != v[i - 1] and ld["timestamp"][i] >= t_indi]
    return {"ground_contact_s_after_indi": round((gc - t_indi) * 1e-6, 2),
            "maybe_landed_s": rel(first(ld, ld["maybe_landed"] > 0, gc)), "landed_s": rel(first(ld, ld["landed"] > 0, gc)),
            "disarm_s": rel(disarm), "flag_changes": sorted(changes),
            "motor_mean_every_0.5s": [[round(float(x), 1), round(float(np.nanmean(m[(mt >= x) & (mt < x + 0.5)])), 3)]
                                      for x in np.arange(0, (end - gc) * 1e-6, 0.5)
                                      if ((mt >= x) & (mt < x + 0.5)).any()][:40],
            "motor_min_max": [round(float(np.nanmin(m)), 3), round(float(np.nanmax(m)), 3)],
            "max_tilt_contact_to_disarm_deg": round(float(tilt[(att >= gc) & (att <= end)].max()), 2),
            "max_up_speed_after_contact_m_s": round(float(max(0.0, -lp["vz"][lp["timestamp"] >= gc].min())), 3)}


if __name__ == "__main__":
    main()

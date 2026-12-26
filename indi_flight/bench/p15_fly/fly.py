#!/usr/bin/env python3
"""P15 flight driver (runs inside px4-indi-sim): gz_x500 headless, stock take-off, INDI mode, hold, x step, land.
Pattern of bench/t3_fly.py, INDI mode numbers of bench/g3p6_run.py. Stores one ulg: <out>.ulg."""
import argparse, glob, json, math, os, shutil, subprocess, sys, tempfile, time

INDI_MAIN, INDI_SUB, INDI_NAV = 4, 11, 23  # AUTO / EXTERNAL1
# docs/en/flight_modes_mc/indi.md "Simulation Example", plus no-RC/no-GCS-failsafe settings for SITL
PARAMS = {"MC_INDI_EN": 1, "MC_INDI_W_MAX": 1000, "THR_MDL_FAC": 1, "SIM_GZ_EC_MIN1": 0, "SIM_GZ_EC_MIN2": 0,
          "SIM_GZ_EC_MIN3": 0, "SIM_GZ_EC_MIN4": 0, "MPC_THR_HOVER": 0.592,
          "NAV_DLL_ACT": 0, "COM_RC_IN_MODE": 4, "MIS_TAKEOFF_ALT": 2.5}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--out", required=True, help="path without extension")
    ap.add_argument("--hover", type=float, default=10.0)
    ap.add_argument("--step", type=float, default=3.0)
    a = ap.parse_args()
    build = f"{a.tree}/build/px4_sitl_indi"
    work = tempfile.mkdtemp(prefix="p15_")
    os.makedirs(work + "/rootfs")
    src = subprocess.run(["bash", "-c", f"source {build}/rootfs/gz_env.sh 2>/dev/null || source {build}/gz_env.sh; env -0"],
                         capture_output=True, check=True).stdout
    env = dict(kv.split("=", 1) for kv in src.decode().split("\0") if "=" in kv)
    env.update(HEADLESS="1", PX4_SIM_MODEL="gz_x500", GZ_IP="127.0.0.1", GZ_PARTITION=f"p15_{os.getpid()}")
    env.update({f"PX4_PARAM_{k}": str(v) for k, v in PARAMS.items()})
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
        st = {"t": 0.0, "pos": None, "armed": False, "mode": 0, "yaw": 0.0, "hb": 0.0}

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
        tgt = {"p": p0}

        def sp():  # position + yaw only; PX4 publishes it as trajectory_setpoint once the mode accepts setpoints
            mav.mav.set_position_target_local_ned_send(int(st["t"] * 1e3), sysid, 1, 1, 0b100111111000,
                                                       *tgt["p"], 0, 0, 0, 0, 0, 0, yaw, 0)

        run(dur=1, sp=sp)
        indi = (INDI_MAIN << 16) | (INDI_SUB << 24)
        mav.mav.command_long_send(sysid, 1, 176, 0, 1, INDI_MAIN, INDI_SUB, 0, 0, 0, 0)
        if not run(until=lambda: st["mode"] == indi, sp=sp, wall=15):
            raise RuntimeError(f"INDI mode not entered, custom_mode {st['mode']:#x}")
        run(dur=a.hover, sp=sp)
        tgt["p"] = (p0[0] + a.step, p0[1], p0[2])
        run(dur=12, sp=sp)
        end = st["pos"]
        stayed = st["mode"] == indi
        cli("commander", "land")
        if not run(until=lambda: not st["armed"], wall=120):
            raise RuntimeError("no disarm after land")
        err = math.dist(end, tgt["p"])
        ok = stayed and err < 0.3
        print(json.dumps({"stayed_in_indi": stayed, "p0": p0, "target": tgt["p"], "end": end, "end_error_m": err}))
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
            summarize(a.out + ".ulg")
        else:
            print("no ulg")
            ok = False
    sys.exit(0 if ok else 1)


def summarize(path):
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
    if ti.size:
        lp = d["vehicle_local_position"]
        hold = (lp["timestamp"] > ti[0] + 3e6) & (lp["timestamp"] < ti[0] + 9.5e6)
        inm = (att["timestamp"] >= ti[0]) & (att["timestamp"] <= ti[-1])
        res["indi_s"] = round(float(ti[-1] - ti[0]) * 1e-6, 1)
        res["indi_max_tilt_deg"] = round(float(tilt[inm].max()), 1)
        res["hover_std_xyz_m"] = [round(float(np.std(lp[k][hold])), 3) for k in ("x", "y", "z")]
    print(json.dumps(res))


if __name__ == "__main__":
    main()

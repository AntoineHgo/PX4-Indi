"""G3 B150 per-draw tracking-error cache for report v3 figures F01, F02, F03, F15.

Run: /usr/bin/python3 indi_flight/bench/report_figs_v3/g3_cache.py [--jobs 8] [--only N]
Writes build/figcache_g3/g3_{indi,pid}.npz (not in git) and prints the pairing check.

Per log: truth = vehicle_local_position_groundtruth (x, y, z NED, stamps timestamp_sample, same samples as sim_ground_truth);
setpoint = trajectory_setpoint position, linearly interpolated onto the truth stamps (np.interp, never a zero-order hold; NaN-bracketed and
out-of-range samples excluded) exactly as bench/g3_checks.py item4_tracking does. Window = the scored item-4 window = run.json
g3_timeline [main_start_us, main_end_us] (the `traj` segment, not the event hover). Error = truth - setpoint; ez = -(z - z_rest) + z_sp
(height, up positive, z_rest = median truth z in the first 1 s, same as the scorer D-G3-ZREF)."""
import glob
import json
import os
import re
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))  # repo root
# v4 default: INDI = freeze 84a82071 b150 (build/q67_b150, ulg.zst decompressed into build/figsrc_q67_b150), PID = p98 reference (unchanged).
# v3 inputs stay selectable: G3_INDI_SRC=build/g3p6/p98_b150 G3_CACHE=build/figcache_g3 (paths relative to the repo root).
SRC = {"indi": os.path.join(ROOT, os.environ.get("G3_INDI_SRC", os.path.join("build", "figsrc_q67_b150"))),
       "pid": os.path.join(ROOT, "build", "g3p6", "p98_pid")}
CACHE = os.path.join(ROOT, os.environ.get("G3_CACHE", os.path.join("build", "figcache_g3_q67")))
SP_MIN_HZ = 50.0          # below this the setpoint is a decimated topic: linear interpolation, flagged
LOC_EXCURSION_M = 5.0     # horizontal error above this anywhere in the window marks the draw "diverged"
MIN_COVERAGE = 0.9        # fraction of truth samples in the window with a usable setpoint


def err_in_window(tt, pos, tsp, sp, win):
    """Pure core. tt (n,), pos (n,3) truth NED; tsp (k,), sp (k,3) setpoint NED; win [t_a, t_b] on the same clock.
    Returns (t_from_start, ex, ey, ez, coverage). Linear interpolation of the setpoint onto tt; unusable samples dropped from the
    arrays, counted in coverage."""
    tt, pos, tsp, sp = (np.asarray(a, float) for a in (tt, pos, tsp, sp))
    o = np.argsort(tt, kind="stable"); tt, pos = tt[o], pos[o]
    z_rest = float(np.nanmedian(pos[tt <= tt[0] + 1.0, 2]))
    o = np.argsort(tsp, kind="stable"); tsp, sp = tsp[o], sp[o]
    m = (tt >= win[0]) & (tt <= win[1])
    n = int(m.sum())
    if n == 0 or len(tsp) == 0:
        return np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0), 0.0
    s = np.stack([np.interp(tt[m], tsp, sp[:, j]) for j in range(3)], axis=1)
    p = pos[m]
    ok = (tt[m] >= tsp[0]) & (tt[m] <= tsp[-1]) & np.isfinite(s).all(1) & np.isfinite(p).all(1)
    ex, ey = p[ok, 0] - s[ok, 0], p[ok, 1] - s[ok, 1]
    ez = -(p[ok, 2] - z_rest) + s[ok, 2]
    return tt[m][ok] - win[0], ex, ey, ez, float(ok.sum()) / n


def flags(rj):
    """Fault / wind descriptors of one run json (draw factors)."""
    df = rj.get("draw_factors", {})
    on = lambda k: bool(df.get(k, {}).get("on", False))  # noqa: E731
    tl = rj.get("g3_timeline", {})
    w = df.get("wind", {})
    return {"fault": bool(tl.get("fault_on", False)),
            "weak_motor": on("weak_motor"), "tel_loss": on("tel_loss"), "tel_frozen": on("tel_frozen"), "tel_dropout": on("tel_dropout"),
            "saturation": on("saturation"), "wind_steady": float(w.get("steady_ms", np.nan)),
            "wind_peak": float(w.get("gust_peak_total_ms", np.nan)), "wind_on": bool(tl.get("wind_on", False))}


class NoWindow(Exception):
    pass


def extract(args):
    stack, stem = args
    idx = int(re.match(r"run_(\d+)_", stem).group(1))
    base = os.path.join(SRC[stack], stem)
    r = {"idx": idx, "stem": stem, "kind": stem.split("_", 2)[2], "stack": stack, "status": "ok", "note": ""}
    try:
        rj = json.load(open(base + ".json"))
        r["json"] = rj
        r.update(flags(rj))
        tl = rj.get("g3_timeline") or {}
        if rj.get("exit_status") != "ok" or rj.get("error"):
            r["status"] = "failed"; r["note"] = f"exit_status={rj.get('exit_status')} error={str(rj.get('error'))[:90]}"
        if tl.get("main_start_us") is None:   # the scored window was never flown: record, do not score
            if r["status"] == "ok":
                r["status"] = "early_exit"; r["note"] = str(tl.get("exit_reason", "no traj window"))
            raise NoWindow(r["note"])
        from pyulog import ULog
        u = ULog(base + ".ulg", ["vehicle_local_position_groundtruth", "trajectory_setpoint"])
        ts = u.start_timestamp
        g = u.get_dataset("vehicle_local_position_groundtruth").data
        k = "timestamp_sample" if "timestamp_sample" in g else "timestamp"
        tt = (g[k].astype(np.int64) - ts) * 1e-6
        pos = np.stack([g[c] for c in "xyz"], axis=1).astype(float)
        sd = u.get_dataset("trajectory_setpoint").data
        tsp = (sd["timestamp"].astype(np.int64) - ts) * 1e-6
        sp = np.stack([sd[f"position[{i}]"] for i in range(3)], axis=1).astype(float)
        win = [tl["main_start_us"] * 1e-6 - ts * 1e-6, tl["main_end_us"] * 1e-6 - ts * 1e-6]
        # setpoint rate inside the window
        mw = (tsp >= win[0]) & (tsp <= win[1])
        r["sp_hz"] = float((mw.sum() - 1) / (tsp[mw][-1] - tsp[mw][0])) if mw.sum() > 2 else float("nan")
        r["truth_hz"] = float(len(tt) / (tt[-1] - tt[0]))
        t, ex, ey, ez, cov = err_in_window(tt, pos, tsp, sp, win)
        r.update(t=t, ex=ex, ey=ey, ez=ez, coverage=cov, win_dur=win[1] - win[0])
        if len(t) == 0 or cov < MIN_COVERAGE:
            r["status"] = "invalid"; r["note"] += f" coverage={cov:.2f}"
        elif np.hypot(ex, ey).max() > LOC_EXCURSION_M:
            r["status"] = "diverged"; r["note"] += f" max horiz err {np.hypot(ex, ey).max():.1f} m"
    except NoWindow:
        for kk in ("t", "ex", "ey", "ez"):
            r.setdefault(kk, np.zeros(0))
        r.setdefault("coverage", 0.0); r.setdefault("sp_hz", float("nan")); r.setdefault("win_dur", float("nan"))
    except Exception as e:  # never drop a draw silently: an unreadable log is recorded as invalid
        r["status"] = "invalid"; r["note"] += f" {type(e).__name__}: {e}"
        for kk in ("t", "ex", "ey", "ez"):
            r.setdefault(kk, np.zeros(0))
        r.setdefault("coverage", 0.0); r.setdefault("sp_hz", float("nan")); r.setdefault("win_dur", float("nan"))
    return r


def pairing_check(ja, jb, ia, ib):
    """Pure. ja, jb: run jsons of INDI / PID for the same index. Returns list of mismatch strings (empty = paired)."""
    bad = []
    if ia != ib: bad.append("file index")
    for k in ("run_index", "sampler_seed", "master_seed", "gz_seed", "kind", "scenario"):
        if ja.get(k) != jb.get(k): bad.append(k)
    if ja.get("draw_factors") != jb.get("draw_factors"): bad.append("draw_factors")
    if ja.get("stack") == jb.get("stack"): bad.append("stack labels identical")
    return bad


def main():
    jobs = 8
    only = None
    a = sys.argv[1:]
    if "--jobs" in a: jobs = min(8, int(a[a.index("--jobs") + 1]))
    if "--only" in a: only = int(a[a.index("--only") + 1])
    idx = {s: sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(d, "run_*.ulg"))) for s, d in SRC.items()}
    print("draw ids equal on both sides:", idx["indi"] == idx["pid"], len(idx["indi"]), len(idx["pid"]))
    ids = sorted(set(idx["indi"]) | set(idx["pid"]))
    if only: ids = ids[:only]
    os.makedirs(CACHE, exist_ok=True)
    tasks = [(s, i) for s in ("indi", "pid") for i in ids]
    with Pool(jobs) as p:
        res = p.map(extract, tasks, chunksize=1)
    for s in ("indi", "pid"):
        rs = sorted([r for r in res if r["stack"] == s], key=lambda r: r["idx"])
        out = {"idx": np.array([r["idx"] for r in rs]), "kind": np.array([r["kind"] for r in rs]), "status": np.array([r["status"] for r in rs]), "note": np.array([r["note"] for r in rs]),
               "coverage": np.array([r["coverage"] for r in rs]), "sp_hz": np.array([r["sp_hz"] for r in rs]),
               "truth_hz": np.array([r.get("truth_hz", np.nan) for r in rs]), "win_dur": np.array([r["win_dur"] for r in rs])}
        for k in ("wind_steady", "wind_peak", "fault", "weak_motor", "tel_loss", "tel_frozen", "tel_dropout", "saturation", "wind_on"):
            out[k] = np.array([r.get(k, np.nan) for r in rs])
        for k in ("t", "ex", "ey", "ez"):
            out[k] = np.array([r[k] for r in rs], dtype=object)
        np.savez_compressed(os.path.join(CACHE, f"g3_{s}.npz"), allow_pickle=True, **out)
    # pairing check on the jsons
    bad = {}
    for i in ids:
        ja = json.load(open(os.path.join(SRC["indi"], i + ".json")))
        jb = json.load(open(os.path.join(SRC["pid"], i + ".json")))
        m = pairing_check(ja, jb, i, i)
        if ja.get("run_index") != int(re.match(r"run_(\d+)_", i).group(1)): m.append("json run_index vs file name")
        if m: bad[i] = m
    print("pairing mismatches:", bad if bad else "none", "over", len(ids), "draws")
    for s in ("indi", "pid"):
        st = [(r["idx"], r["status"], r["note"]) for r in res if r["stack"] == s and r["status"] != "ok"]
        print(s, "non-ok draws:", len(st), [(a, b, c[:60]) for a, b, c in st])
        print(s, "setpoint Hz in window: median %.1f min %.1f max %.1f" % tuple(np.nanpercentile([r["sp_hz"] for r in res if r["stack"] == s], [50, 0, 100])))


# ---- extra per-draw scalars for F05 (effort), F06 (attitude/rate error), F07 (fault flag from draw_factors) ----
def euler_from_q(q):
    """(n,4) w,x,y,z unit quaternions (body FRD -> NED) -> (n,3) roll, pitch, yaw [rad], ZYX convention."""
    q = np.asarray(q, float)
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    w, x, y, z = q.T
    return np.stack([np.arctan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)), np.arcsin(np.clip(2 * (w * y - z * x), -1, 1)),
                     np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))], axis=1)


def wrap(a):
    return (np.asarray(a, float) + np.pi) % (2 * np.pi) - np.pi


def lin_onto(tt, tsp, v):
    """Linear interpolation of the (possibly decimated) series v(tsp) onto tt, columns independent; never a zero-order hold.
    Returns (values, ok) with ok False outside [tsp[0], tsp[-1]]."""
    o = np.argsort(tsp, kind="stable"); tsp, v = np.asarray(tsp, float)[o], np.asarray(v, float)[o]
    out = np.stack([np.interp(tt, tsp, v[:, j]) for j in range(v.shape[1])], axis=1)
    return out, (tt >= tsp[0]) & (tt <= tsp[-1]) & np.isfinite(out).all(1)


def att_err(tt, q_truth, tsp, q_sp):
    """Attitude error per axis (n,3) [rad] = euler(truth) - euler(setpoint), setpoint Euler angles unwrapped in yaw then linearly
    interpolated onto tt, error wrapped to (-pi, pi]. Returns (err, ok)."""
    es = euler_from_q(q_sp)
    es[:, 2] = np.unwrap(es[:, 2])
    esi, ok = lin_onto(tt, tsp, es)
    return wrap(euler_from_q(q_truth) - esi), ok


def tilt_from_accsp(a_ned, yaw):
    """Roll, pitch [rad] of the attitude whose thrust axis realises the NED acceleration setpoint a (gravity excluded), at heading yaw.
    Specific force f = a - g, g = (0,0,9.81) NED; body z (down) = -f/|f|; in the heading frame z_b = (sin th cos ph, -sin ph, cos th cos ph)."""
    f = np.asarray(a_ned, float) - np.array([0.0, 0.0, 9.80665])
    zb = -f / np.linalg.norm(f, axis=1, keepdims=True)
    c, s_ = np.cos(yaw), np.sin(yaw)
    zx, zy = c * zb[:, 0] + s_ * zb[:, 1], -s_ * zb[:, 0] + c * zb[:, 1]
    return np.stack([np.arcsin(np.clip(-zy, -1, 1)), np.arctan2(zx, zb[:, 2])], axis=1)


def rms_cols(e):
    e = np.asarray(e, float)
    return np.sqrt(np.mean(e ** 2, axis=0)) if len(e) else np.full(e.shape[1] if e.ndim == 2 else 1, np.nan)


def extract2(args):
    stack, stem = args
    base = os.path.join(SRC[stack], stem)
    idx = int(re.match(r"run_(\d+)_", stem).group(1))
    nan3 = [np.nan] * 3
    r = {"idx": idx, "ok": False, "motor_std": np.nan, "motor_peak": np.nan, "att_rms": nan3, "rate_rms": nan3, "motor_hz": np.nan,
         "attsp_hz": np.nan, "ratesp_hz": np.nan, "n_attsp": 0, "n_ratesp": 0, "tilt_rms": [np.nan] * 2, "fault": False, "n_win": 0}
    try:
        rj = json.load(open(base + ".json"))
        r["fault"] = bool(rj.get("draw_factors", {}).get("weak_motor", {}).get("on", False))   # fault flag from draw_factors
        tl = rj.get("g3_timeline") or {}
        if tl.get("main_start_us") is None or rj.get("exit_status") != "ok" or rj.get("error"):
            return r
        from pyulog import ULog
        u = ULog(base + ".ulg", ["actuator_motors", "vehicle_attitude_groundtruth", "vehicle_attitude_setpoint",
                                 "vehicle_angular_velocity", "vehicle_rates_setpoint", "indi_control_status"])
        ts = u.start_timestamp
        win = [tl["main_start_us"] * 1e-6 - ts * 1e-6, tl["main_end_us"] * 1e-6 - ts * 1e-6]

        def ds(n):
            d = u.get_dataset(n).data
            k = "timestamp_sample" if "timestamp_sample" in d else "timestamp"
            return d, (d[k].astype(np.int64) - ts) * 1e-6, (d["timestamp"].astype(np.int64) - ts) * 1e-6

        def hz(t):
            m = (t >= win[0]) & (t <= win[1])
            return float((m.sum() - 1) / (t[m][-1] - t[m][0])) if m.sum() > 2 else float("nan")
        d, t, _ = ds("actuator_motors")
        m = (t >= win[0]) & (t <= win[1])
        c = np.stack([d[f"control[{i}]"][m] for i in range(4)], 1).astype(float)
        r["motor_std"] = float(np.mean(np.std(c, axis=0))); r["motor_peak"] = float(np.max(c)); r["motor_hz"] = hz(t); r["n_win"] = int(m.sum())
        dq, tq, _ = ds("vehicle_attitude_groundtruth")
        mq = (tq >= win[0]) & (tq <= win[1])
        qt = np.stack([dq[f"q[{i}]"] for i in range(4)], 1).astype(float)[mq]
        da, _, tas = ds("vehicle_attitude_setpoint")
        qs = np.stack([da[f"q_d[{i}]"] for i in range(4)], 1).astype(float)
        r["n_attsp"] = int(((tas >= win[0]) & (tas <= win[1])).sum())
        r["attsp_hz"] = hz(tas)
        e, ok = att_err(tq[mq], qt, tas, qs)
        ok_a = ok & (r["n_attsp"] >= 3)   # setpoint topic absent inside the window (INDI mode): no interpolation across the gap
        if ok_a.any():
            r["att_rms"] = list(rms_cols(e[ok_a]))
        if any(n.name == "indi_control_status" for n in u.data_list):   # derived tilt reference for the INDI mode (flagged in the figure)
            di, ti, _ = ds("indi_control_status")
            mi = (ti >= win[0]) & (ti <= win[1])
            if mi.sum() > 10:
                a = np.stack([di[f"acceleration_setpoint[{i}]"] for i in range(3)], 1).astype(float)[mi]
                ai, oki = lin_onto(tq[mq], ti[mi], a)
                yaw = euler_from_q(qt)[:, 2]
                tl_ = tilt_from_accsp(ai, yaw)
                et = wrap(euler_from_q(qt)[:, :2] - tl_)
                r["tilt_rms"] = list(rms_cols(et[oki]))
        dw, tw, _ = ds("vehicle_angular_velocity")
        mw = (tw >= win[0]) & (tw <= win[1])
        w = np.stack([dw[f"xyz[{i}]"] for i in range(3)], 1).astype(float)[mw]
        dr, _, trs = ds("vehicle_rates_setpoint")
        rs = np.stack([dr["roll"], dr["pitch"], dr["yaw"]], 1).astype(float)
        ri, ok2 = lin_onto(tw[mw], trs, rs)
        r["n_ratesp"] = int(((trs >= win[0]) & (trs <= win[1])).sum()); r["ratesp_hz"] = hz(trs)
        ok2 = ok2 & (r["n_ratesp"] >= 3)
        if ok2.any():
            r["rate_rms"] = list(rms_cols((w - ri)[ok2]))
        r["ok"] = True
    except Exception as ex:
        r["note"] = f"{type(ex).__name__}: {ex}"
    return r


def main2():
    jobs = 8
    ids = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(SRC["pid"], "run_*.ulg")))
    with Pool(jobs) as p:
        res = p.map(extract2, [(s, i) for s in ("indi", "pid") for i in ids], chunksize=1)
    for s in ("indi", "pid"):
        n = len(ids); rs = res[:n] if s == "indi" else res[n:]
        np.savez_compressed(os.path.join(CACHE, f"g3x_{s}.npz"), idx=np.array([r["idx"] for r in rs]), ok=np.array([r["ok"] for r in rs]),
                            fault=np.array([r["fault"] for r in rs]), motor_std=np.array([r["motor_std"] for r in rs]),
                            motor_peak=np.array([r["motor_peak"] for r in rs]), att_rms=np.array([r["att_rms"] for r in rs]),
                            rate_rms=np.array([r["rate_rms"] for r in rs]), motor_hz=np.array([r["motor_hz"] for r in rs]),
                            attsp_hz=np.array([r["attsp_hz"] for r in rs]), n_attsp=np.array([r["n_attsp"] for r in rs]),
                            n_ratesp=np.array([r["n_ratesp"] for r in rs]), tilt_rms=np.array([r["tilt_rms"] for r in rs]), ratesp_hz=np.array([r["ratesp_hz"] for r in rs]))
        print(s, "ok", sum(r["ok"] for r in rs), "of", n, "notes", [r.get("note") for r in rs if r.get("note")][:3],
              "Hz motor/attsp/ratesp median", [float(np.nanmedian([r[k] for r in rs])) if np.isfinite([r[k] for r in rs]).any() else None for k in ("motor_hz", "attsp_hz", "ratesp_hz")],
              "n_attsp/n_ratesp in window (min, max)", (min(r["n_attsp"] for r in rs), max(r["n_attsp"] for r in rs)), (min(r["n_ratesp"] for r in rs), max(r["n_ratesp"] for r in rs)))


if __name__ == "__main__":
    main2() if "--extra" in sys.argv else main()

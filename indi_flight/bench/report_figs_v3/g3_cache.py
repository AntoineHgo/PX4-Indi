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
SRC = {"indi": os.path.join(ROOT, "build", "g3p6", "p98_b150"), "pid": os.path.join(ROOT, "build", "g3p6", "p98_pid")}
CACHE = os.path.join(ROOT, "build", "figcache_g3")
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


if __name__ == "__main__":
    main()

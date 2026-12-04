#!/usr/bin/env python3
"""G5.3 waypoint-mission scorer, second key (written from the test text only).

Test text: every waypoint reached = min truth horizontal distance to it <= 1.0 m;
max truth horizontal speed over the mission legs <= 1.1 x cruise speed. In the INDI
mode the waypoints are flown as a trajectory_setpoint sequence while nav_state == 23
over all legs (else INVALID).

Usage: g53_mission_key2.py [--nav-state N] RUN_DIR...   (default N = 23)
Each RUN_DIR holds flight.ulg and waypoints.json (driver layout):
  {"waypoints_ne_m": [[n,e],...] (local NED m), "legs": [{"wp","start_s","end_s"},...]
   (seconds, ULog timestamp * 1e-6), "cruise_mps": v, "nav_state": N, "window": [..]}
Always exits 0; the verdict is printed.
"""
import json
import os
import sys

import numpy as np

ACCEPT_M = 1.0
SPEED_FACTOR = 1.1
MIN_RATE_HZ = 50.0
NAV_INDI = 23
GT = "vehicle_local_position_groundtruth"


def in_legs(t, legs):
    """Boolean mask of samples with t_start <= t <= t_end for any leg (inclusive)."""
    t = np.asarray(t, dtype=np.int64)
    m = np.zeros(t.shape, dtype=bool)
    for a, b in legs:
        m |= (t >= a) & (t <= b)
    return m


def nav_state_ok(vt, nav, legs, want):
    """True if nav_state == want at every instant of every leg: the last value published
    at or before t_start, and every value published inside (t_start, t_end]."""
    vt = np.asarray(vt, dtype=np.int64)
    nav = np.asarray(nav, dtype=np.int64)
    order = np.argsort(vt, kind="stable")
    vt, nav = vt[order], nav[order]
    for a, b in legs:
        i = np.searchsorted(vt, a, side="right") - 1
        if i < 0 or nav[i] != want:
            return False
        inside = (vt > a) & (vt <= b)
        if np.any(nav[inside] != want):
            return False
    return True


def truth_rate_hz(t, legs):
    """Truth rate over the legs = 1 / mean sample interval, intervals taken between
    consecutive samples inside the same leg (a dropout lowers it; exactly 50 Hz gives 50.0)."""
    t = np.asarray(t, dtype=np.int64)
    n_int, span = 0, 0
    for a, b in legs:
        tt = np.sort(t[(t >= a) & (t <= b)])
        if len(tt) > 1:
            n_int += len(tt) - 1
            span += int(tt[-1] - tt[0])
    if span <= 0:
        return 0.0
    return n_int / (span / 1e6)


def waypoint_min_dists(t, xy, waypoints, legs):
    """Min horizontal truth distance to each waypoint over the mission span
    [first leg start, last leg end]. Returns array (n_wp,); inf if no samples."""
    a = min(l[0] for l in legs)
    b = max(l[1] for l in legs)
    t = np.asarray(t, dtype=np.int64)
    m = (t >= a) & (t <= b)
    out = []
    for w in waypoints:
        if not m.any():
            out.append(np.inf)
            continue
        d = np.hypot(xy[m, 0] - w[0], xy[m, 1] - w[1])
        out.append(float(d.min()))
    return np.array(out)


def max_hspeed(t, vx, vy, legs):
    """Max horizontal truth speed sqrt(vx^2+vy^2) over samples inside any leg."""
    m = in_legs(t, legs)
    if not m.any():
        return float("nan")
    return float(np.hypot(np.asarray(vx)[m], np.asarray(vy)[m]).max())


def score(t, xy, vx, vy, vt, nav, waypoints, legs, cruise, want=NAV_INDI):
    """Pure scoring. Returns dict with verdict and numbers."""
    r = {"verdict": None, "reason": "", "worst_wp_m": float("nan"),
         "vmax": float("nan"), "limit": SPEED_FACTOR * cruise, "rate_hz": float("nan")}
    if not legs or not len(waypoints):
        r.update(verdict="INVALID", reason="no legs or waypoints")
        return r
    r["rate_hz"] = truth_rate_hz(t, legs)
    r["worst_wp_m"] = float(waypoint_min_dists(t, xy, waypoints, legs).max())
    r["vmax"] = max_hspeed(t, vx, vy, legs)
    if not nav_state_ok(vt, nav, legs, want):
        r.update(verdict="INVALID", reason=f"nav_state != {want} somewhere over the legs")
    elif not r["rate_hz"] >= MIN_RATE_HZ - 1e-6:
        r.update(verdict="INVALID", reason=f"truth rate {r['rate_hz']:.1f} Hz < {MIN_RATE_HZ:.0f}")
    elif not np.isfinite(r["vmax"]) or not np.isfinite(r["worst_wp_m"]):
        r.update(verdict="INVALID", reason="no truth samples over the legs")
    else:
        ok = r["worst_wp_m"] <= ACCEPT_M and r["vmax"] <= r["limit"]
        r["verdict"] = "PASS" if ok else "FAIL"
        bad = []
        if r["worst_wp_m"] > ACCEPT_M:
            bad.append("waypoint missed")
        if r["vmax"] > r["limit"]:
            bad.append("speed over limit")
        r["reason"] = ", ".join(bad)
    return r


def load_ulg(path):
    from pyulog import ULog
    u = ULog(path, message_name_filter_list=["vehicle_status", GT])
    out = {}
    for d in u.data_list:
        if d.name in ("vehicle_status", GT) and d.multi_id == 0:
            out[d.name] = d.data
    return out


def truth_time(gt):
    base = np.asarray(gt["timestamp"], dtype=np.int64)
    if "timestamp_sample" in gt:
        ts = np.asarray(gt["timestamp_sample"], dtype=np.int64)
        return np.where(ts > 0, ts, base)
    return base


def parse_waypoints(wp):
    """Driver layout -> (waypoints [[n,e],...], legs [(t0_us,t1_us)], cruise m/s)."""
    legs = [(int(round(l["start_s"] * 1e6)), int(round(l["end_s"] * 1e6))) for l in wp["legs"]]
    return [list(w) for w in wp["waypoints_ne_m"]], legs, float(wp["cruise_mps"])


def run(run_dir, want):
    wp = json.load(open(os.path.join(run_dir, "waypoints.json")))
    wps, legs, cruise = parse_waypoints(wp)
    d = load_ulg(os.path.join(run_dir, "flight.ulg"))
    gt, vs = d[GT], d["vehicle_status"]
    t = truth_time(gt)
    xy = np.stack([np.asarray(gt["x"]), np.asarray(gt["y"])], axis=1)
    return score(t, xy, gt["vx"], gt["vy"], vs["timestamp"], vs["nav_state"],
                 wps, legs, cruise, want)


def main():
    args = sys.argv[1:]
    want = NAV_INDI
    if args[:1] == ["--nav-state"]:
        want, args = int(args[1]), args[2:]
    if not args:
        print(__doc__)
        return 0
    for rd in args:
        name = os.path.basename(os.path.normpath(rd))
        try:
            r = run(rd, want)
        except Exception as e:  # missing file/topic: cannot score
            print(f"{name}: INVALID (cannot read run: {type(e).__name__}: {e})")
            continue
        extra = f" ({r['reason']})" if r["reason"] else ""
        print(f"{name}: worst waypoint min distance {r['worst_wp_m']:.3f} m (limit {ACCEPT_M:.1f}), "
              f"max horizontal speed {r['vmax']:.3f} m/s (limit {r['limit']:.3f}), "
              f"truth rate {r['rate_hz']:.1f} Hz, {r['verdict']}{extra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

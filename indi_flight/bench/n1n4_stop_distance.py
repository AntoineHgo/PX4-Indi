#!/usr/bin/env python3
"""Stopping distance after an INDI moving entry (N1 move flights).

Definitions (horizontal, truth position when logged, else the estimate):
  entry edge e = first vehicle_status.nav_state change into the INDI mode id (as n1n4_edges.py).
  speed(t)     = |d(x,y)/dt| of the position, np.gradient.
  stop_dist_m  = |p(t_stop) - p(e)|, t_stop = first t >= e with speed < V_STOP (0.1 m/s) for the rest of a HOLD_S (0.5 s) window.
  max_along_m  = max over [e, e+WIN] of the displacement from p(e) projected on the entry velocity direction.
  overshoot_m  = max_along_m - along(t_stop)  (>= 0: travel beyond the point where the vehicle first came to rest, i.e. coasting back).
  first_below_* = same distance/time at the first instant speed < V_STOP, no hold window.
  t_stop_s     = t_stop - e.
Usage: python3 n1n4_stop_distance.py [--json] LOG.ulg [LOG.ulg ...]   (pyulog needed, Docker only)
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

V_STOP, HOLD_S, WIN = 0.1, 0.5, 15.0


def stop_distance(t, p, te):
    """t [s] (N), p (N x 2 horizontal position), te entry time. -> dict (NaN fields if no stop is found)."""
    keep = np.concatenate([[True], np.diff(t) > 0])
    t, p = t[keep], p[keep]
    v = np.gradient(p, t, axis=0)
    sp = np.hypot(v[:, 0], v[:, 1])
    p0 = np.array([np.interp(te, t, p[:, 0]), np.interp(te, t, p[:, 1])])
    v0 = np.array([np.interp(te, t, v[:, 0]), np.interp(te, t, v[:, 1])])
    n0 = float(np.hypot(*v0))
    nan = float("nan")
    out = {"entry_speed_mps": n0, "stop_dist_m": nan, "t_stop_s": nan, "max_along_m": nan, "overshoot_m": nan,
           "first_below_dist_m": nan, "first_below_t_s": nan}
    if n0 < 0.5:
        return out
    u = v0 / n0
    along = (p - p0) @ u
    m = (t >= te) & (t <= te + WIN)
    out["max_along_m"] = float(along[m].max())
    idx = np.where(m)[0]
    fb = [i for i in idx if sp[i] < V_STOP]
    if fb:                                          # first instant below V_STOP, no hold window (may be the turning point of an overshoot)
        out["first_below_dist_m"] = float(np.hypot(*(p[fb[0]] - p0)))
        out["first_below_t_s"] = float(t[fb[0]] - te)
    for i in idx:
        w = (t >= t[i]) & (t <= t[i] + HOLD_S)
        if t[i] + HOLD_S <= t[-1] and np.all(sp[w] < V_STOP):
            out["t_stop_s"] = float(t[i] - te)
            out["stop_dist_m"] = float(np.hypot(*(p[i] - p0)))
            out["overshoot_m"] = max(0.0, out["max_along_m"] - float(along[i]))
            break
    return out


def from_ulog(path):
    from pyulog import ULog
    import n1n4_edges as E
    d = E.load_ulog(path)
    mode_id, _ = E.find_mode_id(d["status"], d["indi"])
    edges, _ = E.find_edges(d["status"], mode_id, d["indi"])
    ent = [e for e in edges if e[3] == "entry"]
    if not ent:
        return {"log": path, "error": "no entry edge"}
    r = stop_distance(d["pos"]["t"], d["pos"]["p"][:, :2], ent[0][0])
    r.update(log=path, truth=bool(d["truth"]), t_edge_s=ent[0][0])
    return r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("logs", nargs="+")
    a = ap.parse_args(argv)
    for p in a.logs:
        print(json.dumps(from_ulog(p)))


if __name__ == "__main__":
    main()

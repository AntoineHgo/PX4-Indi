#!/usr/bin/env python3
"""G5.3 mission part (GATES.md 5b, S139): every mission waypoint reached and cruise speed respected.

  python3 indi_flight/bench/g53_mission_check.py RUN_DIR [--json OUT.json] [--waypoints waypoints.json [--nav-state N]]

S300 option --waypoints (player-flown mission, nav_state N default 23): waypoints, cruise speed, legs and window come from
RUN_DIR/waypoints.json (the mission topic / auto_phases are not used); vehicle_status.nav_state must be N over the whole window,
else invalid. Waypoint i counts as reached when the truth comes within WP_TOL of it from the start of leg i on (so the start
point = last waypoint does not count as reached by sitting there); the whole-window minimum (v1 definition) is reported as well.
Without --waypoints the behaviour is the v1 one (AUTO mission, auto_phases, MPC_XY_CRUISE).

Per waypoint: min truth horizontal distance over the mission window <= WP_TOL (1.0 m). Max truth horizontal speed over
the mission window <= 1.1 x MPC_XY_CRUISE (ULog initial parameters; the item speed is not set by the runner).
Frame: truth = vehicle_local_position_groundtruth (NED, origin at home/spawn: truth at rest on the ground is ~0,0),
run.json mission.wps_ne_m are metres north/east of home, so x=N, y=E with no offset (frame check printed as 'origin').
"""
import argparse
import json
import os
import sys

import numpy as np

WP_TOL = 1.0
SPD_FACTOR = 1.1


def check(t, x, y, vx, vy, wps, t0, t1, cruise, tol=WP_TOL, fac=SPD_FACTOR):
    m = (t >= t0) & (t <= t1)
    d = [float(np.min(np.hypot(x[m] - w[0], y[m] - w[1]))) for w in wps]
    vmax = float(np.max(np.hypot(vx[m], vy[m])))
    lim = fac * cruise
    ok_wp = [v <= tol for v in d]
    return {"wp_min_dist_m": d, "wp_ok": ok_wp, "vmax_mps": vmax, "vmax_limit_mps": lim, "speed_ok": vmax <= lim,
            "pass": all(ok_wp) and vmax <= lim}


def check_legs(t, x, y, vx, vy, legs, t0, t1, cruise, nav_t=None, nav=None, nav_state=23, tol=WP_TOL, fac=SPD_FACTOR):
    """waypoints.json variant: legs = [{wp:[n,e], start_s, end_s}], waypoint i scored from start_s of leg i to the next leg start (last: t1)."""
    wps = [l["wp"] for l in legs]
    r = check(t, x, y, vx, vy, wps, t0, t1, cruise, tol, fac)
    r["wp_min_dist_whole_window_m"] = r["wp_min_dist_m"]
    d = []
    for i, l in enumerate(legs):
        e = legs[i + 1]["start_s"] if i + 1 < len(legs) else t1
        m = (t >= l["start_s"]) & (t <= e)
        d.append(float(np.min(np.hypot(x[m] - l["wp"][0], y[m] - l["wp"][1]))))
    r["wp_min_dist_m"], r["wp_ok"] = d, [v <= tol for v in d]
    r["pass"] = all(r["wp_ok"]) and r["speed_ok"]
    if nav is not None:
        k = (nav_t >= t0) & (nav_t <= t1)
        r["nav_state_ok"] = bool(k.any() and np.all(nav[k] == nav_state))
        r["nav_state_values"] = sorted({int(v) for v in nav[k]})
        if not r["nav_state_ok"]:
            r["invalid_reason"] = "nav_state not %d over the whole window" % nav_state
            r["pass"] = False
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--json", default=None)
    ap.add_argument("--waypoints", default=None, help="waypoints.json name inside RUN_DIR (player-flown mission)")
    ap.add_argument("--nav-state", type=int, default=23, help="with --waypoints: required nav_state (default 23 = INDI)")
    a = ap.parse_args()
    from pyulog import ULog
    u = ULog(os.path.join(a.run_dir, "flight.ulg"))
    if a.waypoints:
        W = json.load(open(os.path.join(a.run_dir, a.waypoints)))
        ds = {d.name: d.data for d in u.data_list if d.multi_id == 0}
        g, vs = ds["vehicle_local_position_groundtruth"], ds["vehicle_status"]
        t = g["timestamp"] * 1e-6
        r = check_legs(t, g["x"], g["y"], g["vx"], g["vy"], W["legs"], W["window"][0], W["window"][1], float(W["cruise_mps"]),
                       vs["timestamp"] * 1e-6, vs["nav_state"], a.nav_state)
        mp = float(u.initial_parameters["MPC_XY_CRUISE"])
        r.update(run=a.run_dir, wps=W["waypoints_ne_m"], cruise=float(W["cruise_mps"]), mpc_xy_cruise_ulog=mp, window=W["window"],
                 truth_rate_hz=float(((t >= W["window"][0]) & (t <= W["window"][1])).sum() / (W["window"][1] - W["window"][0])))
        if abs(mp - float(W["cruise_mps"])) > 1e-6:
            r["pass"] = False; r["invalid_reason"] = "player cruise != MPC_XY_CRUISE"
        print(json.dumps(r))
        if a.json:
            json.dump(r, open(a.json, "w"), indent=1)
        return 0 if r["pass"] else 1
    meta = json.load(open(os.path.join(a.run_dir, "run.json")))
    g = [d for d in u.data_list if d.name == "vehicle_local_position_groundtruth"][0].data
    pt = {p["name"]: p["t_us"] * 1e-6 for p in meta["auto_phases"]}
    t = g["timestamp"] * 1e-6
    r = check(t, g["x"], g["y"], g["vx"], g["vy"], meta["mission"]["wps_ne_m"], pt["mission_start"], pt["mission_end"],
              float(u.initial_parameters["MPC_XY_CRUISE"]))
    r.update(run=a.run_dir, wps=meta["mission"]["wps_ne_m"], cruise=float(u.initial_parameters["MPC_XY_CRUISE"]),
             nav_acc_rad=float(u.initial_parameters.get("NAV_ACC_RAD", -1)),
             origin=[float(g["x"][t < pt["takeoff_cmd"]][-1]), float(g["y"][t < pt["takeoff_cmd"]][-1])],
             window=[pt["mission_start"], pt["mission_end"]])
    print(json.dumps(r))
    if a.json:
        json.dump(r, open(a.json, "w"), indent=1)
    return 0 if r["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

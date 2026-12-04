import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from g53_mission_key2 import score

WPS = [[10, 0, -5], [10, 10, -5], [0, 10, -5], [0, 0, -5]]
CRUISE = 5.0
LEGS = [(int((1 + 4 * i) * 1e6), int((1 + 4 * i + 3.5) * 1e6)) for i in range(4)]
# build a piecewise-linear path through the waypoints, one leg per segment, 100 Hz truth


def make(miss=None, vscale=1.0, hz=100.0, v=CRUISE):
    pts = [[0.0, -6.0]] + [[w[0], w[1]] for w in WPS]
    t = np.arange(0, 18e6, 1e6 / hz).astype(np.int64)
    xy = np.zeros((len(t), 2)); vel = np.zeros((len(t), 2))
    for i, (a, b) in enumerate(LEGS):
        p0, p1 = np.array(pts[i]), np.array(pts[i + 1])
        if miss is not None and i == miss[0]:
            p1 = p1 + np.array(miss[1])  # end the leg short/off by this offset
        m = (t >= a) & (t <= b)
        f = (t[m] - a) / (b - a)
        xy[m] = p0 + np.outer(f, p1 - p0)
        d = (p1 - p0) / ((b - a) / 1e6)
        vel[m] = d / np.linalg.norm(d) * v * vscale if np.linalg.norm(d) else 0
        # remaining legs start from the real end point
        if miss is not None and i == miss[0]:
            pts[i + 1] = list(p1)
        # hold after leg
        later = t > b
        xy[later] = p1
    return t, xy, vel


def nav(t, change_at=None):
    vt = np.array([0, 2_000_000, 20_000_000], dtype=np.int64)
    n = np.array([4, 23, 23])
    if change_at is not None:
        vt = np.append(vt, change_at); n = np.append(n, 4)
    return vt, n


def run(**kw):
    ch = kw.pop("change_at", None)
    t, xy, vel = make(**kw)
    vt, n = nav(t, ch)
    # nav_state 23 must start before the first leg start (1 s)
    vt = np.where(vt == 2_000_000, 500_000, vt)
    return score(t, xy, vel[:, 0], vel[:, 1], vt, n, WPS, LEGS, CRUISE)


def test_pass():
    r = run()
    assert r["verdict"] == "PASS", r
    assert r["worst_wp_m"] < 0.05
    assert abs(r["vmax"] - CRUISE) < 1e-6, r


def test_waypoint_missed_1p2():
    r = run(miss=(3, (1.2, 0.0)))  # last leg ends 1.2 m short of the last waypoint, never closer
    assert r["verdict"] == "FAIL", r
    assert abs(r["worst_wp_m"] - 1.2) < 0.05, r


def test_waypoint_missed_0p9_passes():
    assert run(miss=(3, (0.9, 0.0)))["verdict"] == "PASS"


def test_speed_1p15():
    r = run(vscale=1.15)
    assert r["verdict"] == "FAIL", r
    assert abs(r["vmax"] - 1.15 * CRUISE) < 1e-6


def test_speed_1p05_passes():
    assert run(vscale=1.05)["verdict"] == "PASS"


def test_speed_outside_legs_ignored():
    t, xy, vel = make()
    vel[t > LEGS[-1][1] + 100_000] = [9.0, 0.0]
    vt, n = nav(t); vt = np.where(vt == 2_000_000, 500_000, vt)
    assert score(t, xy, vel[:, 0], vel[:, 1], vt, n, WPS, LEGS, CRUISE)["verdict"] == "PASS"


def test_nav_change_inside_leg_invalid():
    r = run(change_at=int(LEGS[2][0] + 1_000_000))
    assert r["verdict"] == "INVALID" and "nav_state" in r["reason"], r


def test_nav_not_23_at_leg_start_invalid():
    t, xy, vel = make()
    vt = np.array([0, 1_500_000], dtype=np.int64); n = np.array([4, 23])  # 23 only after leg 0 starts
    assert score(t, xy, vel[:, 0], vel[:, 1], vt, n, WPS, LEGS, CRUISE)["verdict"] == "INVALID"


def test_low_truth_rate_invalid():
    r = run(hz=40.0)
    assert r["verdict"] == "INVALID" and "rate" in r["reason"], r


def test_rate_exactly_50hz_valid():
    assert run(hz=50.0)["verdict"] == "PASS"


def test_rate_60hz_valid():
    assert run(hz=60.0)["verdict"] == "PASS"




REAL = {"mode": "indi", "nav_state": 23, "cruise_mps": 5.0, "window": [64.11125, 92.11125],
        "waypoints_ne_m": [[20.0, 0.0], [20.0, 20.0], [0.0, 20.0], [0.0, 0.0]],
        "legs": [{"wp": [20.0, 0.0], "start_s": 64.11125, "end_s": 68.11125},
                 {"wp": [20.0, 20.0], "start_s": 71.11125, "end_s": 75.11125}]}


def test_parse_real_layout():
    from g53_mission_key2 import parse_waypoints
    w, legs, c = parse_waypoints(REAL)
    assert w == [[20.0, 0.0], [20.0, 20.0], [0.0, 20.0], [0.0, 0.0]] and c == 5.0
    assert legs == [(64111250, 68111250), (71111250, 75111250)], legs


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)

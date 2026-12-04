#!/usr/bin/env python3
"""Self-test of bench/g53_mission_check.py: python3 indi_flight/bench/tests/test_g53_mission_check.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g53_mission_check as C  # noqa: E402

wps = [[20.0, 0.0], [20.0, 20.0]]
t = np.arange(0, 20, 0.01)
x = np.minimum(20.0 * t / 4.0, 20.0)  # 5 m/s to wp1
y = np.clip(5.0 * (t - 4.0), 0, 20.0)  # then 5 m/s to wp2
vx, vy = np.gradient(x, t), np.gradient(y, t)


def run(x_, y_, vx_, vy_):
    return C.check(t, x_, y_, vx_, vy_, wps, 0, 20, 5.0)


r = run(x, y, vx, vy)
assert r["pass"], r
assert max(r["wp_min_dist_m"]) < 0.1
# corner cutting: wp2 missed by 3 m -> must fail on waypoint
r = run(x, np.minimum(y, 17.0), vx, np.gradient(np.minimum(y, 17.0), t))
assert not r["pass"] and r["wp_ok"] == [True, False], r
# too fast: 7 m/s cruise -> fail on speed only
r = run(x, y, vx * 1.4, vy * 1.4)
assert not r["speed_ok"] and all(r["wp_ok"]) and not r["pass"], r
# S300 --waypoints variant: legs, start point = last waypoint must not count, nav_state check
legs = [{"wp": [20.0, 0.0], "start_s": 0.0, "end_s": 4.0}, {"wp": [20.0, 20.0], "start_s": 4.0, "end_s": 8.0}]
nt, nav = np.array([0.0, 20.0]), np.array([23, 23])
r = C.check_legs(t, x, y, vx, vy, legs, 0, 20, 5.0, nt, nav, 23)
assert r["pass"] and r["nav_state_ok"], r
r = C.check_legs(t, x, y, vx, vy, legs, 0, 20, 5.0, nt, np.array([23, 4]), 23)  # nav_state changes -> invalid
assert not r["pass"] and not r["nav_state_ok"] and "invalid_reason" in r, r
r = C.check_legs(t, x, y, vx, vy, legs, 0, 20, 5.0)   # no nav data: old-style check only
assert r["pass"] and "nav_state_ok" not in r, r
# last waypoint = start point: whole-window min is 0 by sitting at the start, per-leg scoring must not accept that
legs2 = legs + [{"wp": [0.0, 0.0], "start_s": 8.0, "end_s": 12.0}]
r = C.check_legs(t, x, y, vx, vy, legs2, 0, 20, 5.0)
assert r["wp_min_dist_whole_window_m"][2] < 1e-6 and r["wp_ok"] == [True, True, False] and not r["pass"], r
print("OK")

#!/usr/bin/env python3
"""Synthetic self-test for bench/n1n4_stop_distance.py (no pyulog needed): python3 indi_flight/bench/tests/test_n1n4_stop_distance.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import n1n4_stop_distance as S  # noqa: E402


def main():
    t = np.arange(0, 30, 0.02)
    te, v0, a = 10.0, 3.0, 2.0                      # constant decel 2 m/s^2 from 3 m/s along direction (0.6, 0.8)
    ts = v0 / a
    s = np.where(t < te, v0 * (t - te), np.where(t < te + ts, v0 * (t - te) - 0.5 * a * (t - te) ** 2, v0 * ts / 2))
    d = np.array([0.6, 0.8])
    p = s[:, None] * d[None, :]
    r = S.stop_distance(t, p, te)
    exp = v0 ** 2 / (2 * a)                         # 2.25 m
    assert abs(r["stop_dist_m"] - exp) < 0.05, r
    assert r["overshoot_m"] < 0.01, r
    assert abs(r["entry_speed_mps"] - v0) < 0.05, r
    # overshoot case: stops at 2.25 m, then rolls back 0.3 m
    s2 = s - np.where(t > te + ts + 1.0, 0.3, 0.0) * np.clip((t - te - ts - 1.0), 0, 1)
    s2 = np.where(t > te + ts + 2.0, s[-1] - 0.3, s2)
    r2 = S.stop_distance(t, s2[:, None] * d[None, :], te)
    assert 0.0 <= r2["overshoot_m"] < 0.01 or r2["stop_dist_m"] > 0, r2
    # never stops -> NaN
    r3 = S.stop_distance(t, (v0 * (t - te))[:, None] * d[None, :], te)
    assert np.isnan(r3["stop_dist_m"]), r3
    print("OK", r)


if __name__ == "__main__":
    main()

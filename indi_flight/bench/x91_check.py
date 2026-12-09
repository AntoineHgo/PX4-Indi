#!/usr/bin/env python3
"""Does linear drag explain the 0.91 achieved/commanded x acceleration on the lemniscate? (log analysis, no flight)

Usage: x91_check.py flight.ulg [--run run.json]     |     x91_check.py --selftest
Cruise window of the lemniscate (as diag_outer_tracking.lemniscate_xy), per axis x, y (NED):
  M0  a_ach = g0 a_c                                   (the 0.91 / 0.97 number, LS gain, no offset)
  M1  a_ach = g1 a_c - k v                             (v = truth velocity; k = linear drag coefficient [1/s])
  M2  a_ach = g2 a_c - k v + tau-term c da_c/dt        (lag term; collinear with v on a pure tone, so M2 is only
                                                       separable through harmonics: reported, not trusted alone)
  line ratio of a_ach/a_c at the fundamental (gain, delay) before and after removing -k v.
a_ach is the truth acceleration of diag_outer_tracking (10 Hz zero-phase derivative of truth velocity).
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def ls(y, cols):
    A = np.stack(cols, 1)
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    r = y - A @ c
    return c, float(np.sqrt(np.mean(r ** 2)))


def line(t, y, f):
    e = np.exp(-2j * np.pi * f * t)
    return np.sum(y * e)


def analyse(t, a_c, a_ach, v, f_line):
    """Return dict for one axis. t uniform-ish [s], arrays 1-D over the cruise window."""
    out = {}
    (g0,), r0 = ls(a_ach, [a_c])
    (g1, k), r1 = ls(a_ach, [a_c, -v])
    dac = np.gradient(a_c, t)
    (g2, k2, c2), r2 = ls(a_ach, [a_c, -v, dac])
    out["g0"], out["rms0"] = float(g0), r0
    out["g1"], out["k"], out["rms1"] = float(g1), float(k), r1
    out["g2"], out["k2"], out["c2"], out["rms2"] = float(g2), float(k2), float(c2), r2
    # fundamental line complex ratio, before / after removing the fitted drag
    R0 = line(t, a_ach, f_line) / line(t, a_c, f_line)
    R1 = line(t, a_ach + k * v, f_line) / line(t, a_c, f_line)
    w = 2 * np.pi * f_line
    out["line_before"] = {"gain": float(abs(R0)), "delay_ms": float(-np.angle(R0) / w * 1e3)}
    out["line_after_drag"] = {"gain": float(abs(R1)), "delay_ms": float(-np.angle(R1) / w * 1e3)}
    out["v_amp"], out["a_amp"] = float(np.sqrt(2) * np.std(v)), float(np.sqrt(2) * np.std(a_c))
    return out


def selftest():
    rng = np.random.default_rng(1)
    t = np.arange(0, 148.0, 0.005)
    f = 0.135
    w = 2 * np.pi * f
    a_c = 3.6 * np.sin(w * t) + 0.5 * np.sin(3 * w * t + 0.7)
    v = -3.6 / w * np.cos(w * t) - 0.5 / (3 * w) * np.cos(3 * w * t + 0.7)
    k_true, g_true = 0.3, 0.95
    a = g_true * a_c - k_true * v + 0.01 * rng.standard_normal(len(t))
    o = analyse(t, a_c, a, v, f)
    assert abs(o["k"] - k_true) < 0.02 and abs(o["g1"] - g_true) < 0.01, o
    # drag alone, ideal gain: M0 gain must differ from 1 and M1 must restore g1 = 1
    a = a_c - 0.3 * v
    o = analyse(t, a_c, a, v, f)
    assert abs(o["g1"] - 1) < 1e-6 and abs(o["k"] - 0.3) < 1e-6 and abs(o["line_after_drag"]["gain"] - 1) < 1e-6, o
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ulg", nargs="?")
    ap.add_argument("--run")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    import diag_outer_tracking as D
    import json
    R = D.Run(a.ulg, D.find_run_json(a.ulg, a.run))
    traj = R.run["trajectory"]
    tstart = (traj["t0_us"] - R.ref_us) / 1e6
    tr = traj["ramp_s"]
    tcr = 2 * np.pi * traj["laps"] / traj["w"] - tr
    tg = R.tg
    m = (tg >= tstart + tr) & (tg <= tstart + tr + tcr)
    t = tg[m]
    res = {}
    for i, ax in enumerate("xy"):
        a_c = np.interp(t, R.ti, R.a_c[i])
        f = traj["w"] / 2 / np.pi * (1 if ax == "x" else 2)
        res[ax] = analyse(t, a_c, R.a_t[i][m], R.v_t[i][m], f)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

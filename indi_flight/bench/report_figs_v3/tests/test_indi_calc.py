"""Synthetic self-test of indi_calc: 2nd-order step trace overshoot, numpy hf_rms vs known sine RMS, Welch PSD parseval."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import indi_calc as c  # noqa: E402


def _second(zeta, wn, t):
    """Unit-step response of a 2nd-order system (underdamped)."""
    wd = wn * np.sqrt(1 - zeta ** 2)
    return 1 - np.exp(-zeta * wn * t) * (np.cos(wd * t) + zeta / np.sqrt(1 - zeta ** 2) * np.sin(wd * t))


def test_step_overshoot():
    zeta = 0.5  # exact overshoot exp(-pi zeta / sqrt(1-zeta^2)) = 16.3 %
    t_us = np.arange(0, 6e6, 1250.0)
    ts = t_us * 1e-6
    # setpoint: 2 m/s^2 along x, ramp 0 -> 2 over 0.5 s from t=1 s, hold, release at 4 s (20 ms period)
    tsp = np.arange(0, 6e6, 20e3)
    sp = np.clip((tsp * 1e-6 - 1.0) / 0.5, 0, 1) * 2.0
    sp[tsp * 1e-6 >= 4.0] = 0.0
    gx = 2.0 * _second(zeta, 2 * np.pi * 1.5, np.clip(ts - 1.5, 0, None))  # step of the response starts at ramp end
    res = c.sc.score_arrays_shaped(tsp, sp, np.zeros_like(sp), t_us, gx, np.zeros_like(gx))
    t, y, trs = c.step_trace(res, t_us, gx, np.zeros_like(gx))
    os_trace = c.overshoot_pct(t, y, trs)
    assert abs(os_trace - res["os_filt_pct"]) < 1e-6, (os_trace, res["os_filt_pct"])
    assert abs(trs + 0.5) < 0.03
    assert abs(os_trace - 16.3) < 0.3  # exp(-pi*0.5/sqrt(0.75)) = 16.30 %, 10 Hz filter barely touches a 1.5 Hz mode


def test_hf_rms():
    fs = 800.0
    t = np.arange(0, 20, 1 / fs)
    x = 0.5 + 0.01 * np.sin(2 * np.pi * 50 * t) + 0.1 * np.sin(2 * np.pi * 3 * t)
    assert abs(c.hf_rms(x, fs, 20.0) - 0.01 / np.sqrt(2)) < 0.03 * 0.01 / np.sqrt(2)
    # break-check partner: a 200 Hz cutoff passes the 50 Hz line into the low-pass, so the same call must NOT give 0.01/sqrt(2)
    assert abs(c.hf_rms(x, fs, 200.0) - 0.01 / np.sqrt(2)) > 0.1 * 0.01 / np.sqrt(2)


def test_psd():
    fs = 800.0
    t = np.arange(0, 40, 1 / fs)
    x = 0.02 * np.sin(2 * np.pi * 70 * t)
    f, p = c.psd(x, fs)
    var = np.sum(p) * (f[1] - f[0])
    assert abs(var - 0.02 ** 2 / 2) < 0.05 * 0.02 ** 2 / 2
    assert abs(f[np.argmax(p)] - 70) < 0.5


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print(n, "OK")

"""Synthetic self-test of the helpers of diag_outer_tracking.py (known answers). Run: python3 test_diag_outer_tracking.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import diag_outer_tracking as D


def test_split_ff_fb_known():
    # 33 Hz feed-forward stream (stairs), status at 100 Hz: a_c = ff_held + fb exactly
    t_sp = np.arange(0, 10, 0.03)
    ff_sp = 3.0 * np.sin(2 * np.pi * 0.2 * t_sp)
    t_c = np.arange(0.5, 9.5, 0.01)
    fb_true = 0.4 * np.cos(2 * np.pi * 0.1 * t_c)
    ff_true = ff_sp[np.searchsorted(t_sp, t_c, side="right") - 1]
    ff, fb = D.split_ff_fb(t_c, ff_true + fb_true, t_sp, ff_sp)
    assert np.allclose(ff, ff_true) and np.allclose(fb, fb_true)
    # NaN feed-forward (not sent) counts as zero feed-forward, everything is feedback
    ff, fb = D.split_ff_fb(t_c, fb_true, t_sp, np.full_like(t_sp, np.nan))
    assert np.allclose(ff, 0) and np.allclose(fb, fb_true)


def test_lag_xcorr_known_0p25():
    fs = 100.0
    t = np.arange(0, 10 / 0.27, 1 / fs)  # integer number of periods of both lines (a partial period biases the estimate by a few ms)
    rng = np.random.default_rng(3)
    ref = 0.3 * np.sin(2 * np.pi * 0.54 * t) + 0.2 * np.sin(2 * np.pi * 0.27 * t + 1.0)
    for lag in (0.25, -0.1, 0.0372):
        sig = 0.3 * np.sin(2 * np.pi * 0.54 * (t - lag)) + 0.2 * np.sin(2 * np.pi * 0.27 * (t - lag) + 1.0)
        got = D.lag_xcorr(t, ref, sig + 0.01 * rng.standard_normal(len(t)), 0.45)
        assert abs(got - lag) < 0.004, (lag, got)


def test_harmonic_line_delay_and_gain():
    phi = np.linspace(0, 8 * np.pi, 4000)
    w = 0.85
    tau, g = 0.033, 0.9
    ref = 5 * np.sin(phi) + 1.0
    sig = g * 5 * np.sin(phi - w * tau) + 1.0   # delayed copy: phase shift of w*tau at line k = 1
    r = D.harmonic_coef(phi, sig, (1, 2))[1] / D.harmonic_coef(phi, ref, (1, 2))[1]
    assert abs(abs(r) - g) < 1e-6 and abs(D.line_delay_s(r, w) - tau) < 1e-6


def test_closed_loop_T_unity_and_delay():
    w = 2 * np.pi * np.array([0.1, 0.27, 0.6])
    assert np.allclose(D.closed_loop_T(w, 1.0, 1.2, 2.4), 1.0)            # ideal plant: no overshoot at any frequency
    G = np.exp(-1j * w * 0.213)                                              # delay plant peaks near crossover
    T = np.abs(D.closed_loop_T(w, G, 1.2, 2.4))
    assert T[1] > 1.2 and T[2] > 1.8
    # T - 1 = (G - 1) S with S = 1 / (1 + L)
    Gm = 0.97 * np.exp(-1j * w * 0.038)
    lhs = D.closed_loop_T(w, Gm, 1.2, 2.4) - 1
    rhs = (Gm - 1) / (1 + D.loop_L(w, Gm, 1.2, 2.4))
    assert np.allclose(lhs, rhs)


def test_zero_phase_lowpass_no_lag_keeps_low_freq():
    fs = 800.0
    t = np.arange(0, 20, 1 / fs)
    x = np.sin(2 * np.pi * 0.27 * t)
    y = D.zp_lowpass(x, fs, 10)
    assert np.max(np.abs(y[2000:-2000] - x[2000:-2000])) < 2e-3


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")

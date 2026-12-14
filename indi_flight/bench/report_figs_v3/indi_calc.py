"""Computations for F13 (step trace) and F14 (command spectrum, numpy-only C20 cross-check).

The step trace reuses the G2.STEP_RP scorer (bench/g2_step_rp_accel.py) helpers, so signal, filter and window are the scorer's.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g2_step_rp_accel as sc  # noqa: E402


def step_trace(res, t_gt, gx, gy):
    """Filtered truth acceleration along the setpoint direction, normalised by a_sp, time from ramp end (s).

    res: dict from sc.score_arrays_shaped (t_rs_us, t_re_us, a_sp, dir_ned). Returns (t_s, y_norm, t_ramp_start_s)."""
    d = res["dir_ned"]
    t_end = res["t_re_us"] + sc.HOLD_AFTER_S * 1e6
    proj = np.asarray(gx, float) * d[0] + np.asarray(gy, float) * d[1]
    tg, y_raw = sc._uniform(np.asarray(t_gt, float), proj, res["t_rs_us"] - 1e6, t_end + 1e6)
    b, a = sc._butter2(sc.FC_HZ, sc.FS)
    y = sc.filtfilt(b, a, y_raw)
    return (tg - res["t_re_us"]) * 1e-6, y / res["a_sp"], (res["t_rs_us"] - res["t_re_us"]) * 1e-6


def overshoot_pct(t_s, y_norm, t_rs_s, hold_s=None):
    """Overshoot % of a normalised trace over [t_rs, t_re + hold] (t_re = 0), as the scorer."""
    hold = sc.HOLD_AFTER_S if hold_s is None else hold_s
    m = (t_s >= t_rs_s) & (t_s < hold)
    return max(0.0, (float(np.max(y_norm[m])) - 1.0) * 100.0)


def butter4_lp(fc, fs):
    """4th-order Butterworth low-pass (b, a) by bilinear transform, numpy only."""
    k = 2 * fs
    w = 2 * fs * np.tan(np.pi * fc / fs)
    s = w * np.exp(1j * np.pi * (2 * np.arange(1, 5) + 4 - 1) / 8)  # left-half-plane poles
    z = (k + s) / (k - s)
    a = np.real(np.poly(z))
    b = np.array([1, 4, 6, 4, 1], float)
    b *= np.sum(a) / np.sum(b)
    return b, a


def _lfilter(b, a, x):
    y = np.zeros_like(x)
    for i in range(len(x)):
        acc = 0.0
        for j in range(5):
            if i - j >= 0:
                acc += b[j] * x[i - j]
        for j in range(1, 5):
            if i - j >= 0:
                acc -= a[j] * y[i - j]
        y[i] = acc
    return y


def hf_rms(x, fs, fc, edge_s=2.0):
    """RMS of x - lowpass(x) (zero-phase), edges dropped after filtering, as g4_metrics.hf_rms (numpy filter)."""
    b, a = butter4_lp(fc, fs)
    pad = int(3 * fs / fc)
    xp = np.concatenate([2 * x[0] - x[pad:0:-1], x, 2 * x[-1] - x[-2:-pad - 2:-1]])
    lp = _lfilter(b, a, xp)[::-1]
    lp = _lfilter(b, a, lp)[::-1][pad:-pad]
    k = int(round(edge_s * fs))
    return float(np.sqrt(np.mean((x - lp)[k:-k] ** 2)))


def psd(x, fs, nseg=4096):
    """One-sided Welch PSD (Hann, 50 % overlap) of a 1-D signal, mean removed. Returns (f_hz, psd_unit2_per_hz)."""
    x = np.asarray(x, float) - np.mean(x)
    w = np.hanning(nseg)
    step = nseg // 2
    acc, n = 0.0, 0
    for i in range(0, len(x) - nseg + 1, step):
        acc = acc + np.abs(np.fft.rfft(w * x[i:i + nseg])) ** 2
        n += 1
    p = acc / n / (fs * np.sum(w ** 2))
    p[1:-1] *= 2
    return np.fft.rfftfreq(nseg, 1 / fs), p

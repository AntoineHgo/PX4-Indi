#!/usr/bin/env python3
"""Does a spectral line in actuator_motors come from the trajectory_setpoint stream rate?

usage: setpoint_line_check.py FLIGHT.ulg --t0 S --t1 S [--band 25 45] [--topic actuator_motors]
t0/t1 are log seconds (same time base as g4_metrics). Needs pyulog + numpy only.
Reports: setpoint rate/jitter/step fraction, strongest line in band, and whether it is
k*f_sp or an alias |k*f_sp - m*fs| of the setpoint rate at the logged motor rate.
"""
import argparse, sys
import numpy as np

def sp_stats(t, fields):
    """t: seconds (sorted). fields: dict name->array. Returns dict."""
    d = np.diff(t)
    out = {"n": len(t), "rate_hz": 1.0 / np.median(d), "mean_rate_hz": (len(t) - 1) / (t[-1] - t[0]),
           "dt_med_ms": 1e3 * np.median(d), "dt_std_ms": 1e3 * d.std(), "dt_p01_ms": 1e3 * np.percentile(d, 1),
           "dt_p99_ms": 1e3 * np.percentile(d, 99), "dt_max_ms": 1e3 * d.max()}
    # fraction of consecutive samples where the field changed (finite values only); steps = held between updates
    ch = {}
    for k, v in fields.items():
        v = np.asarray(v, float)
        if v.ndim != 1 or not np.isfinite(v).any():
            continue
        dv = np.diff(v)
        ch[k] = float(np.mean(np.nan_to_num(dv) != 0))
    out["changed_frac"] = ch
    return out

def line_peak(t, x, band, nseg_s=4.0):
    """Welch-like averaged PSD of demeaned columns of x (N x M), resampled-free (uses median dt).
    Returns (freqs, psd, f_peak, amp_peak, fs)."""
    fs = 1.0 / np.median(np.diff(t))
    n = int(round(nseg_s * fs)); n = min(n, len(t))
    w = np.hanning(n); hop = n // 2
    acc = 0; k = 0
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    for c in range(x.shape[1]):
        col = np.nan_to_num(x[:, c]); col = col - col.mean()
        for s in range(0, len(col) - n + 1, hop):
            seg = col[s:s + n]; seg = seg - seg.mean()
            acc = acc + np.abs(np.fft.rfft(seg * w)) ** 2; k += 1
    psd = 2 * acc / k / (fs * (w ** 2).sum())
    f = np.fft.rfftfreq(n, 1 / fs)
    m = (f >= band[0]) & (f <= band[1])
    i = np.argmax(psd[m]); fp = f[m][i]
    # amplitude (rms of the line) from the integrated power over +-1 Hz
    mm = np.abs(f - fp) <= 1.0
    rms = float(np.sqrt(psd[mm].sum() * (f[1] - f[0])))
    return f, psd, float(fp), rms, float(fs)

def relate(fl, fsp, fs, tol=0.35, kmax=6):
    """Return list of strings describing how fl relates to fsp (harmonic / alias at fs)."""
    res = []
    for k in range(1, kmax + 1):
        h = k * fsp
        if abs(h - fl) <= tol: res.append(f"{k}*f_sp={h:.2f}")
        for m in range(1, 4):
            a = abs(h - m * fs)
            if abs(a - fl) <= tol and m * fs - h > 0: res.append(f"alias {k}*f_sp vs {m}*fs={a:.2f}")
    return res

def main(a):
    from pyulog import ULog
    u = ULog(a.ulg, message_name_filter_list=["trajectory_setpoint", a.topic])
    ds = {d.name: d.data for d in u.data_list}
    ts = ds["trajectory_setpoint"]; t = ts["timestamp"] * 1e-6
    m = (t >= a.t0) & (t <= a.t1)
    fields = {k: v[m] for k, v in ts.items() if k != "timestamp"}
    flat = {}
    for k, v in fields.items():
        if v.ndim == 1: flat[k] = v
    for k in [c for c in ts if c.startswith(("position[", "velocity[", "acceleration["))]:
        flat[k] = ts[k][m]
    st = sp_stats(t[m], flat)
    md = ds[a.topic]; tm = md["timestamp"] * 1e-6
    mm = (tm >= a.t0) & (tm <= a.t1)
    cols = sorted(c for c in md if c.startswith("control["))[:a.nmotors]
    x = np.stack([md[c][mm] for c in cols], 1)
    f, psd, fp, rms, fs = line_peak(tm[mm], x, a.band)
    rel = relate(fp, st["rate_hz"], fs)
    print(f"file {a.ulg} window {a.t0}-{a.t1}")
    print(f"setpoint n={st['n']} rate_med={st['rate_hz']:.3f} Hz mean={st['mean_rate_hz']:.3f} dt med/std/p1/p99/max ms="
          f"{st['dt_med_ms']:.2f}/{st['dt_std_ms']:.2f}/{st['dt_p01_ms']:.2f}/{st['dt_p99_ms']:.2f}/{st['dt_max_ms']:.2f}")
    print("changed fraction between successive setpoints: " + ", ".join(f"{k}={v:.2f}" for k, v in st["changed_frac"].items()
          if k.split("[")[0] in ("position", "velocity", "acceleration")))
    print(f"{a.topic} fs={fs:.1f} Hz peak in {a.band}: {fp:.2f} Hz line rms(+-1Hz)={rms:.2e}")
    # also report spectral level at k*f_sp even if not the peak
    for k in (1, 2, 3):
        h = k * st["rate_hz"]
        if h < fs / 2:
            mk = np.abs(f - h) <= 1.0
            print(f"  level at {k}*f_sp={h:.2f}: rms {np.sqrt(psd[mk].sum()*(f[1]-f[0])):.2e}")
    print("relation of peak to f_sp: " + (", ".join(rel) if rel else "none within 0.35 Hz"))
    return st, fp, rel

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ulg"); p.add_argument("--t0", type=float, required=True); p.add_argument("--t1", type=float, required=True)
    p.add_argument("--band", type=float, nargs=2, default=[25, 45]); p.add_argument("--topic", default="actuator_motors")
    p.add_argument("--nmotors", type=int, default=4)
    main(p.parse_args())

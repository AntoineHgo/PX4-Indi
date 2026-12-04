#!/usr/bin/env python3
"""Time-origin check of the G2 z-force injection vs the ulog (S296 follow-up). Python on existing logs only, no scorer code.

Convention: lag > 0 = the response lags the commanded d(t)/m on the csv px4_time_s axis (a csv-vs-ulog offset error shows up as
extra lag; ideal plant = the wrench of tick t_k is first seen in the sample stamped t_k + 1 tick, i.e. +1.25 ms).

  B  onset/offset steps: the first csv row is a nonzero force (step from 0) and the profile ends with a step to 0; both are located
     in the sim-time-stamped truth (sim_ground_truth dvz/dt) and in the raw sensor_accel z at 800 Hz, before any loop reaction.
  C  feedthrough regression: a_truth(t) = g - R33*T(t)/m + d(t - tau)/m, unit gain on d known. T = k1*LP(sum u) + k2*LP(sum u)^2 +
     const from actuator_motors through the gz motor first-order lag (quad5in timeConstantUp/Down 0.033 s, SIM_GZ_DLY_ACT 0).
     tau = argmin of the residual RMS (parabolic); also per 10 s period (spread) and for model variants (systematic).
  D  ulog internal path: sensor_accel vs truth and vehicle_acceleration vs sensor_accel (vs the IMU_ACCEL_CUTOFF 2nd-order LP delay).
  A' phase slope of A/D + band-passed cross-correlation of d vs a (3-8 Hz) are kept as functions (selftested) but are NOT evidence
     here: the accel loop is active over the whole 0.2-8 Hz band (|A/D| 0.3-4.8, not 1), so that phase is the closed-loop S(f).

  time_origin.py selftest
  time_origin.py run <name> <ulg> <disturbance.csv> [--mass 0.61] [--shift-csv OUT.csv --shift-s X]
"""
import argparse
import sys

import numpy as np

TICK = 1.25e-3
BINS = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 15, 17, 20, 22, 25, 29, 33, 37, 42, 48, 55, 62, 70, 80])


def uniform(t, x, t0, n, h=TICK):
    tg = t0 + h * np.arange(n)
    return tg, np.interp(tg, t, x)


def bin_dft(tg, x, freqs, Tw):
    h = tg[1] - tg[0]
    return (np.exp(-2j * np.pi * np.outer(freqs, tg - tg[0])) @ x) * h / Tw


def lag_phase(tg, d, a, freqs, band, Tw):
    """A': lag [s] of a behind d from the phase of A/D over band (LS through the origin)."""
    H = bin_dft(tg, a, freqs, Tw) / bin_dft(tg, d, freqs, Tw)
    m = (freqs >= band[0]) & (freqs <= band[1])
    w, ph = 2 * np.pi * freqs[m], np.unwrap(np.angle(H[m]))
    return float(-np.sum(w * ph) / np.sum(w * w)), np.abs(H[m])


def bandpass(x, h, f1, f2):
    X = np.fft.rfft(x - x.mean())
    f = np.fft.rfftfreq(len(x), h)
    X[(f < f1) | (f > f2)] = 0
    return np.fft.irfft(X, len(x))


def parab(y, k):
    y0, y1, y2 = y[k - 1], y[k], y[k + 1]
    return 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)


def lag_xcorr(d, a, h, band, maxlag_s=0.1):
    """A'/D: lag [s] of a behind d, peak of the circular cross-correlation of the band-passed signals, parabolic interpolation."""
    cc = np.fft.fftshift(np.fft.irfft(np.fft.rfft(bandpass(a, h, *band)) * np.conj(np.fft.rfft(bandpass(d, h, *band))), len(d)))
    K, k0 = int(maxlag_s / h), len(d) // 2
    seg = cc[k0 - K:k0 + K + 1]
    k = int(np.argmax(seg))
    return (k - K + parab(seg, k)) * h


def lp1(x, tau, h=TICK):
    a = np.exp(-h / tau)
    kk = (1 - a) * a ** np.arange(int(12 * tau / h))
    L = len(x) + len(kk)
    return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(kk, L), L)[:len(x)]


def lp2_group_delay(fc, f=5.0, df=0.01):
    """Group delay [s] of the 2nd-order low-pass used by the scorer's filter_response (1/(1-x^2+j sqrt2 x))."""
    x = np.array([f - df, f + df]) / fc
    ph = np.unwrap(np.angle(1.0 / (1 - x * x + 1j * np.sqrt(2.0) * x)))
    return -(ph[1] - ph[0]) / (2 * np.pi * 2 * df)


# ---------------------------------------------------------------- method C
def feedthrough_tau(tg, a, d_fun, usum, R33, taum, delay, taus, sl):
    """Residual RMS vs tau of  a - d(t-tau) = k1 LP(u) + k2 LP(u)^2 + c  (R33-weighted).  Returns (taus, rms, tau* [s])."""
    ud = np.interp(tg - delay, tg, usum)
    w = lp1(ud, taum)
    A = np.column_stack([w * R33, (w * w) * R33, np.ones_like(w)])
    out = []
    for t in taus:
        y = a - d_fun(tg - t)
        co = np.linalg.lstsq(A[sl], y[sl], rcond=None)[0]
        out.append(np.sqrt(np.mean((y[sl] - A[sl] @ co) ** 2)))
    out = np.array(out)
    i = int(np.argmin(out))
    fr = parab(out, i) if 0 < i < len(taus) - 1 else 0.0
    return out, float(taus[i] + fr * (taus[1] - taus[0]))


# ---------------------------------------------------------------- method B
def step_position(ts, x, t_e, J, h=TICK):
    """Step of size J in the trace x stamped ts. First differences within [-6,+8] ticks of t_e, background drift per tick = median
    of the others. The step centre is the centroid of the background-free differences around the largest one, minus h (a diff
    stamped t_j covers (t_j - h, t_j]); a wrench held over one step (t_e, t_e + h] gives exactly t_e.
    Returns (ticks from t_e of the largest-jump sample, frac in it, summed frac, background per tick, centre - t_e [s])."""
    dx = np.diff(x)
    td = ts[1:]
    jj = np.arange(np.searchsorted(td, t_e - 6.5 * h), np.searchsorted(td, t_e + 8.5 * h))
    kk = jj[np.argmax(dx[jj] * np.sign(J))]
    rest = np.array([j for j in jj if abs(j - kk) > 2])
    bg = np.median(dx[rest])
    nb = np.arange(kk - 1, kk + 2)
    f = (dx[nb] - bg) / J
    centre = float(np.sum(f * td[nb]) / np.sum(f) - h - t_e)
    return float((td[kk] - t_e) / h), float(f[1]), float(f.sum()), float(bg), centre


# ---------------------------------------------------------------- selftest
def selftest():
    rng = np.random.default_rng(1)
    Tp, npd, h = 10.0, 5, TICK
    n = int(Tp * npd / h)
    tg = np.arange(n) * h
    fr = BINS / Tp
    ph = rng.uniform(0, 2 * np.pi, len(BINS))
    d0 = sum(np.cos(2 * np.pi * f * tg + p) for f, p in zip(fr, ph)) / 3.0
    ok = True
    for lag in (0.0, 0.0073, -0.021, 0.050):
        Ds = bin_dft(tg, d0, fr, Tp * npd)
        dl = sum(np.real(2 * Dk * np.exp(-2j * np.pi * f * lag) * np.exp(2j * np.pi * f * tg)) for f, Dk in zip(fr, Ds))
        a = dl + 0.4 * np.cos(2 * np.pi * 0.5 * tg) + 0.05 * rng.standard_normal(n)
        keep = np.sort(rng.choice(n, int(0.8 * n), replace=False))
        _, a2 = uniform(tg[keep], a[keep], 0.0, n)
        pa, _ = lag_phase(tg, d0, a2, fr, (3.0, 8.0), Tp * npd)
        xc = lag_xcorr(d0, a2, h, (3.0, 8.0))
        e = max(abs(pa - lag), abs(xc - lag))
        print(f"A' selftest lag {lag*1e3:+7.2f} ms: phase {pa*1e3:+8.3f}, xcorr {xc*1e3:+8.3f} ms")
        ok &= e < 0.5e-3
    # C: synthetic plant a = g - (k LP(u))/m + d(t-tau)/m with u a loop-like response to the lagged disturbance (unrelated gain)
    for tau_true in (0.0, 0.0125, -0.02):
        tt = np.arange(n) * h
        u = lp1(0.3 * np.interp(tt - 0.003, tt, d0) + 0.5 * rng.standard_normal(n) * 0 + 0.2 * np.sin(2 * np.pi * 0.7 * tt), 0.02)
        u += 0.3 * lp1(rng.standard_normal(n), 0.05)                       # independent actuator activity
        wthr = lp1(np.interp(tt - 0.0, tt, u), 0.033)
        dfun = lambda t, d0=d0, tt=tt: np.interp(t, tt, d0, period=tt[-1] + h)
        a = 9.8 - 4.0 * wthr + dfun(tt - tau_true) + 0.01 * rng.standard_normal(n)
        sl = slice(400, n - 400)
        taus = np.arange(-0.03, 0.0301, 0.00125)
        _, tau_hat = feedthrough_tau(tt, a, dfun, u, np.ones(n), 0.033, 0.0, taus, sl)
        print(f"C selftest tau {tau_true*1e3:+6.2f} ms: recovered {tau_hat*1e3:+7.3f} ms")
        ok &= abs(tau_hat - tau_true) < 0.5e-3
    # B: step of known size/position inside a tick on an 800 Hz trace
    t = np.arange(0, 0.2, h)
    for s_true in (0.1000, 0.10040, 0.10080):
        x = np.where(t > s_true, 1.04, 0.0) + 0.002 * rng.standard_normal(len(t))
        # sample k carries the fraction of the step that lies inside (t_{k-1}, t_k]
        x = np.interp(t, np.concatenate([[0, s_true, s_true + h, 0.2]]), [0, 0, 1.04, 1.04]) + 0.002 * rng.standard_normal(len(t))
        kt, f0, f1, bg, sh = step_position(t, x, 0.1000, 1.04)
        print(f"B selftest step at +{(s_true-0.1)*1e3:.2f} ms: sample +{kt:.1f} ticks, frac {f0:.2f}/sum {f1:.2f}, s_hat {sh*1e3:+.3f} ms")
        ok &= abs(sh - (s_true - 0.1)) < 0.2e-3
    print("selftest", "PASS" if ok else "FAIL")
    return 0 if ok else 1


# ---------------------------------------------------------------- real logs
def run(name, ulg, csvp, mass, shift_out=None, shift_s=0.0):
    from pyulog import ULog
    u = ULog(ulg, ["sim_ground_truth", "sensor_accel", "vehicle_acceleration", "actuator_motors"])
    d = {x.name: x.data for x in u.data_list}
    c = np.loadtxt(csvp, delimiter=",", skiprows=1)
    tc, fz = c[:, 1], c[:, 4]
    dm = -fz / mass                                   # csv force is gz ENU (z up) -> NED z accel, m/s2
    nz = np.flatnonzero(np.abs(fz) > 1e-9)
    t_on, t_off = tc[nz[0]], tc[nz[-1] + 1]
    n = int(round((t_off - t_on) / TICK))
    o = {"name": name, "t_on": t_on, "t_off": t_off, "n": n}
    # ---- B
    g = d["sim_ground_truth"]
    tgt = g["timestamp"] * 1e-6
    ug = np.arange(tgt[0], tgt[-1], TICK)
    vz = np.interp(ug, tgt, g["vz"])
    ag = np.diff(vz) / TICK                            # accel over (t_k, t_k+1], stamped at the interval end
    sa = d["sensor_accel"]
    tsa, zsa = sa["timestamp_sample"] * 1e-6, np.asarray(sa["z"], float)
    for lab, ts, x in (("truth", ug[1:], ag), ("sensor_accel", tsa, zsa)):
        # truth/sensor: a trace of acceleration -> step in the trace; use value-diff form directly
        for ev, te, J in (("onset", t_on, dm[nz[0]]), ("offset", t_off, -dm[nz[-1]])):
            if lab == "truth":
                kt, f0, f1, bg, sh = step_position(np.concatenate([[ts[0] - TICK], ts]), np.concatenate([[x[0]], x]), te, J)
            else:
                kt, f0, f1, bg, sh = step_position(ts, x, te, J)
            o[f"B_{lab}_{ev}"] = (kt, f0, f1, bg, sh)
    # ---- C
    pad = int(1.5 / TICK)
    N = n + 2 * pad
    t0p = t_on - pad * TICK
    tg = t0p + TICK * np.arange(N)
    az = np.gradient(np.interp(tg, tgt, g["vz"]), TICK)
    q = np.column_stack([np.interp(tg, tgt, g[f"q[{i}]"]) for i in range(4)])
    q /= np.linalg.norm(q, axis=1)[:, None]
    R33 = 1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2)
    am = d["actuator_motors"]
    usum = sum(np.interp(tg, am["timestamp"] * 1e-6, am[f"control[{i}]"]) for i in range(4))
    dfun = lambda t: np.interp(t, tc, dm, left=0.0, right=0.0)
    taus = np.arange(-0.02, 0.0201, 0.00125)
    sl_all = slice(pad + 400, pad + n - 400)
    _, o["C_main"] = feedthrough_tau(tg, az, dfun, usum, R33, 0.033, 0.0, taus, sl_all)
    per = []
    for p in range(5):
        s = slice(pad + p * n // 5 + 100, pad + (p + 1) * n // 5 - 100)
        per.append(feedthrough_tau(tg, az, dfun, usum, R33, 0.033, 0.0, taus, s)[1])
    o["C_per"] = per
    var = {}
    for tm, dl in ((0.026, 0.0), (0.040, 0.0), (0.033, 0.00125), (0.033, 0.0025)):
        var[(tm, dl)] = feedthrough_tau(tg, az, dfun, usum, R33, tm, dl, taus, sl_all)[1]
    o["C_var"] = var
    rms_curve, _ = feedthrough_tau(tg, az, dfun, usum, R33, 0.033, 0.0, taus, sl_all)
    o["C_rms"] = (float(rms_curve.min()), float(rms_curve[16]), float(rms_curve.max()))
    # ---- D
    tz = tg
    _, a_sa = uniform(tsa, zsa, t_on, n)
    va = d["vehicle_acceleration"]
    _, a_va = uniform(va["timestamp_sample"] * 1e-6, va["xyz[2]"], t_on, n)
    _, a_gt = uniform(tg, az, t_on, n)
    o["D_sa_vs_gt"] = lag_xcorr(a_gt, a_sa, TICK, (0.3, 20.0))
    o["D_va_vs_sa"] = lag_xcorr(a_sa, a_va, TICK, (0.3, 8.0))
    o["cut"] = float(u.initial_parameters.get("IMU_ACCEL_CUTOFF", 0))
    o["gd_lp2"] = lp2_group_delay(o["cut"], 3.0) if o["cut"] else 0.0
    # ---- A' (reported as not identifiable)
    tgn, dg = uniform(tc, dm, t_on, n)
    fr = BINS / 10.0
    pa, mag = lag_phase(tgn, dg, a_sa, fr, (3.0, 8.0), n * TICK)
    o["A_phase_sa"], o["A_mag"] = pa, (float(mag.min()), float(mag.max()))
    if shift_out:
        c2 = c.copy()
        c2[:, 1] += shift_s
        with open(csvp) as f:
            hdr = f.readline().strip()
        np.savetxt(shift_out, c2, delimiter=",", header=hdr, comments="", fmt=["%.4f", "%.4f"] + ["%.5f"] * 6)
    return o


def report(o):
    ms = 1e3
    print(f"== {o['name']}: csv window {o['t_on']:.4f} .. {o['t_off']:.4f} s")
    for k in sorted(x for x in o if x.startswith("B_")):
        kt, f0, f1, bg, sh = o[k]
        print(f"  {k:24s} first jump sample +{kt:.1f} tick, fraction in it {f0:.2f} (sum {f1:.2f}), step centre - csv {sh*ms:+.2f} ms")
    print(f"  C feedthrough regression: tau* {o['C_main']*ms:+.2f} ms; per 10 s period "
          + " ".join(f"{x*ms:+.2f}" for x in o["C_per"]) + f" (mean {np.mean(o['C_per'])*ms:+.2f}, sd {np.std(o['C_per'], ddof=1)*ms:.2f}); "
          f"variants {', '.join(f'taum {a:.3f}/dly {b*ms:.2f}ms: {v*ms:+.2f}' for (a, b), v in o['C_var'].items())}; "
          f"rms min/at0/max {o['C_rms'][0]:.3f}/{o['C_rms'][1]:.3f}/{o['C_rms'][2]:.3f} m/s2")
    print(f"  D sensor_accel vs truth lag {o['D_sa_vs_gt']*ms:+.2f} ms; vehicle_acceleration vs sensor_accel lag {o['D_va_vs_sa']*ms:+.2f} ms "
          f"(2nd-order LP {o['cut']} Hz group delay {o['gd_lp2']*ms:.2f} ms)")
    print(f"  A' (not evidence) sensor_accel 3-8 Hz phase-slope lag {o['A_phase_sa']*ms:+.1f} ms with |A/D| {o['A_mag'][0]:.2f}-{o['A_mag'][1]:.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("selftest", "run"))
    ap.add_argument("name", nargs="?")
    ap.add_argument("ulg", nargs="?")
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--mass", type=float, default=0.61)
    ap.add_argument("--shift-csv", default=None)
    ap.add_argument("--shift-s", type=float, default=0.0)
    a = ap.parse_args()
    if a.cmd == "selftest":
        return selftest()
    report(run(a.name, a.ulg, a.csv, a.mass, a.shift_csv, a.shift_s))
    return 0


if __name__ == "__main__":
    sys.exit(main())

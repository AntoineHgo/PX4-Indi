#!/usr/bin/env python3
"""A-69: fit the G2.RATE yaw plant from a raw log, with and without the rotor spin-up term.

Per excited line (multisine lines of disturbance_summary.json, window = periods 2..np after the injection onset):
    j w Omega(f) / G1 = a D(f) + b U(f) + c j w U(f)          (model M1)
    j w Omega(f) / G1 = a D(f) + b U(f)                        (model M0, what the key-1/key-2 plant check used)
Omega = body rate of the axis (sensor_gyro), D = injected torque / (I_total G1) (same as key 2), U = delivered
normalised torque (esc rpm path of g2_rate_key2_cli). a, b, c real, least squares over real and imaginary parts.
Expected from the firmware plant model (yaw: a = G1 (u + d) + G2 du/dt): a = 1, b = G1_true/G1, c = G2/G1.
Residual = ||Y - fit|| / ||Y|| over the band. Also prints the loop gain L = -U/(U+D) (as scored) and the
corrected L_eff = -Ue/(Ue+D), Ue = (1 + j w c) U (plant-input torque including the spin-up term).
Usage: python3 yaw_plant_fit.py <cell dir> [--axis yaw] [--band 10 30]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FS = 1000.0


def fit_plant(f, Y, D, U, band, with_g2=True, fix_b=None):
    """Real-coefficient LS of Y = a D + b U (+ c j w U) on the lines in band. Returns dict.
    fix_b: if given, b is not fitted (Y - fix_b U is fitted with a D (+ c j w U))."""
    f = np.asarray(f, float)
    m = (f >= band[0]) & (f <= band[1])
    w = 2 * np.pi * f[m]
    y = Y[m] - (fix_b * U[m] if fix_b is not None else 0)
    cols = [D[m]] + ([U[m]] if fix_b is None else []) + ([1j * w * U[m]] if with_g2 else [])
    A = np.stack(cols, 1)
    Ar = np.vstack([A.real, A.imag])
    yr = np.r_[y.real, y.imag]
    x, *_ = np.linalg.lstsq(Ar, yr, rcond=None)
    # residual relative to the full Y (not to Y - b U)
    full = np.r_[Y[m].real, Y[m].imag]
    res = float(np.linalg.norm(yr - Ar @ x) / np.linalg.norm(full))
    out = dict(a=float(x[0]), residual=res, n_lines=int(m.sum()))
    k = 1
    if fix_b is None:
        out["b"] = float(x[k]); k += 1
    else:
        out["b"] = fix_b
    if with_g2:
        out["c"] = float(x[k])
    return out


def effective_loop(f, U, D, tau):
    """Return (L_scored, L_eff): L = -U/(U+D) and with the plant-input torque Ue = (1 + j w tau) U."""
    s = 1j * 2 * np.pi * np.asarray(f, float)
    Ue = (1 + s * tau) * U
    return -U / (U + D), -Ue / (Ue + D)


def signals(cell, axis):
    import g2_rate_key2_cli as K
    from pyulog import ULog
    s = K.build_signals(cell, axis, "esc", "truth")
    ulg = ULog(K.find_ulg(cell))
    g = ulg.get_dataset("sensor_gyro").data
    tg = g["timestamp_sample"] / 1e6
    om = g["xyz"[K.AXES[axis]]].astype(float)
    keep = np.r_[True, np.diff(tg) > 0]
    om = np.interp(s["tg"], tg[keep], om[keep])
    n = len(om)
    bins = np.array([int(round(f * s["win_s"])) for f in s["lines"]])
    _, Om = K.window_phasors(om, FS, bins)
    _, U = K.window_phasors(s["u"], FS, bins)
    _, D = K.window_phasors(s["d"], FS, bins)
    f = np.asarray(s["lines"], float)
    Y = 1j * 2 * np.pi * f * Om / s["g1"]
    return dict(f=f, Y=Y, U=U, D=D, g1=s["g1"], P=ULog(K.find_ulg(cell)).initial_parameters)


def fixed_residual(f, Y, D, U, band, tau):
    """Residual of the zero-free-parameter model Y = D + U + tau j w U (a = b = 1, tau = G2/G1)."""
    f = np.asarray(f, float)
    m = (f >= band[0]) & (f <= band[1])
    pred = D[m] + (1 + 1j * 2 * np.pi * f[m] * tau) * U[m]
    return float(np.linalg.norm(Y[m] - pred) / np.linalg.norm(Y[m]))


def margins_both(f, U, D, tau, fmax=25.2):
    """Key-2 margin routine on the scored L and on L_eff (lines up to fmax: coherent per G2_RATE_KEY2)."""
    import g2_rate_key2_cli as K
    Ls, Le = effective_loop(f, U, D, tau)
    k = np.asarray(f) <= fmax
    return K.margins(np.asarray(f)[k], Ls[k]), K.margins(np.asarray(f)[k], Le[k])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cell")
    ap.add_argument("--axis", default="yaw")
    ap.add_argument("--band", type=float, nargs=2, default=[10, 30])
    ap.add_argument("--lines", action="store_true", help="print L per line")
    a = ap.parse_args(argv)
    S = signals(a.cell, a.axis)
    g1 = S["g1"]
    g2 = S["P"].get("MC_INDI_G2_Y", 0.0) if a.axis == "yaw" else 0.0
    tau = g2 / g1
    print(f"cell {a.cell} axis {a.axis} G1 {g1} G2 {g2} (G2/G1 {tau:.4f} s)")
    for band in (a.band, (3, 12), (1, 30)):
        m0 = fit_plant(S["f"], S["Y"], S["D"], S["U"], band, False)
        m1 = fit_plant(S["f"], S["Y"], S["D"], S["U"], band, True)
        m2 = fit_plant(S["f"], S["Y"], S["D"], S["U"], band, True, fix_b=1.0)
        r3 = fixed_residual(S["f"], S["Y"], S["D"], S["U"], band, tau)
        print(f"band {band[0]}-{band[1]} Hz\n  M0 {m0}\n  M1 {m1}\n  M1 b=1 {m2}\n  a=b=1 c=G2/G1 residual {r3:.4f}")
    ms, me = margins_both(S["f"], S["U"], S["D"], tau)
    for name, m in (("scored L", ms), ("L_eff (tau = G2/G1)", me)):
        print(f"{name}: PM {m['pm']} deg at {m['fc_hz']} Hz, DM {m['dm_ms']} ms, GM {m['gm']} dB (phase cross {m['phase_cross_hz']})")
    if a.lines:
        Ls, Le = effective_loop(S["f"], S["U"], S["D"], tau)
        for f, x, y in zip(S["f"], Ls, Le):
            print(f"  f {f:6.2f}  |L| {20 * np.log10(abs(x)):7.2f} dB arg {np.degrees(np.angle(x)):8.1f} | "
                  f"L_eff {20 * np.log10(abs(y)):7.2f} dB arg {np.degrees(np.angle(y)):8.1f}")


if __name__ == "__main__":
    main()

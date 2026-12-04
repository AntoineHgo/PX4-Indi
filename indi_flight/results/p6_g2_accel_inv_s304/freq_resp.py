#!/usr/bin/env python3
"""S304 G2 accel inversion check: c -> a frequency response of the z acceleration loop with d = 0.

Excitation: sum of sines added to trajectory_setpoint.acceleration[2] (drive.py, excitation.json in the run dir), no force disturbance.
Per excited frequency f (integer multiples of 1/Tp) a lock-in (complex amplitude over whole periods, first period dropped) is taken of
  c   = indi_control_status.acceleration_setpoint[2], all status samples (the position loop updates c at ~89 Hz, the status repeats it
        at 100 Hz: a held staircase read at 100 Hz, images fold onto 11 +- f Hz, ~6 % at 5 Hz, see README; --c-changes = changed samples only),
  sp  = trajectory_setpoint.acceleration[2] (the injected feed-forward, 50 Hz stream, ideal sine at the stream instants),
  a   = vehicle_acceleration rotated to NED (g2_accel_cell.accel_ned_from_log), 2nd-order Butterworth IMU_ACCEL_CUTOFF divided out,
  at  = ground truth: j 2 pi f * V(f) of sim_ground_truth.vz (gz, 800 Hz, no sensor model).
Outputs |a/c| and phase for a (measured) and at (truth), also a/sp (injected set-point) and sp/c. Error = std of the magnitude over the single periods.
Usage: freq_resp.py run.ulg [--tp 10 --np 5 --freqs 1,2,... ] [--json OUT --md OUT]   |   freq_resp.py --selftest
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "bench"))


def lockin(t, x, f, t0, T):
    """Complex amplitude of x at f over [t0, t0+T) (nonuniform samples, trapezoid weights), x = Re(X e^{j w t})."""
    m = (t >= t0) & (t < t0 + T)
    tt, xx = t[m], x[m]
    if tt.size < 8:
        return np.nan + 0j
    w = np.gradient(tt)
    return 2.0 / T * np.sum(xx * np.exp(-2j * np.pi * f * tt) * w)


def bw2(f, fc):
    """2nd-order Butterworth low-pass (analog), as g2_accel_cell.filter_response."""
    if not fc:
        return np.ones_like(np.asarray(f, float), complex)
    x = np.asarray(f, float) / fc
    return 1.0 / (1 - x * x + 1j * np.sqrt(2.0) * x)


def estimate(sig, freqs, t_start, Tp, nper, a_cut=None, skip=1, wins=None):
    """sig: dict name -> (t, x, kind) with kind 'acc' (value is acceleration) or 'vel' (velocity -> j w V).
    -> rows [{f, H_<name>: complex, std_<name>: |.| spread over periods, noise ...}]. c is the reference."""
    out = []
    for f in freqs:
        row = {"f": f}
        if wins:
            t_start, Tp, nper, skip = wins[f]
        X = {}
        for name, (t, x, kind) in sig.items():
            Xp = np.array([lockin(t, x, f, t_start + p * Tp, Tp) for p in range(skip, nper)])
            if kind == "vel":
                Xp = Xp * 2j * np.pi * f
            if name == "a":
                Xp = Xp / bw2(f, a_cut)
            X[name] = Xp
        for name in X:
            if name == "c":
                continue
            Hs = X[name] / X["c"]                                   # per period
            row["H_" + name] = np.sum(X[name]) / np.sum(X["c"])    # ratio of the period-summed amplitudes
            row["std_" + name] = float(np.std(np.abs(Hs)))
        row["H_asp"] = np.sum(X["a"]) / np.sum(X["sp"])
        row["H_sp"] = np.sum(X["sp"]) / np.sum(X["c"])             # injected set-point acceleration over c (c = sp + position feedback)
        row["c_amp"] = float(np.abs(np.mean(X["c"])))
        row["a_amp"] = float(np.abs(np.mean(X["a"]))) if "a" in X else float("nan")
        out.append(row)
    return out


def floor_amp(sig, name, freqs_ex, t_start, Tp, nper, skip=1):
    """Median lock-in amplitude of a signal at unexcited integer multiples of 1/Tp (1..20 Hz): noise + distortion floor."""
    t, x, kind = sig[name]
    fr = [k / Tp for k in range(int(1 * Tp), int(20 * Tp) + 1) if min(abs(k / Tp - e) for e in freqs_ex) > 0.25 / Tp]
    v = []
    for f in fr:
        Xp = np.array([lockin(t, x, f, t_start + p * Tp, Tp) for p in range(skip, nper)])
        if kind == "vel":
            Xp = Xp * 2j * np.pi * f
        v.append(abs(np.mean(Xp)))
    return float(np.median(v)), len(v)


# ------------------------------------------------------------------ real log
def load_run(ulg, a_cut_override=None, c_changes=False):
    from pyulog import ULog
    import g2_accel_cell as G
    names = ["indi_control_status", "trajectory_setpoint", "vehicle_acceleration", "vehicle_attitude", "sim_ground_truth",
             "vehicle_local_position", "sim_schedule_applied"]
    ul = ULog(ulg, names)
    dd = {d.name: d.data for d in ul.data_list if d.multi_id == 0}
    params = dict(ul.initial_parameters)
    st = dd["indi_control_status"]
    tc = np.asarray(st["timestamp"], float) * 1e-6
    c = np.asarray(st["acceleration_setpoint[2]"], float)
    keep = np.concatenate([[True], np.diff(c) != 0]) if c_changes else np.ones(c.size, bool)
    tsp = np.asarray(dd["trajectory_setpoint"]["timestamp"], float) * 1e-6
    sp = np.asarray(dd["trajectory_setpoint"]["acceleration[2]"], float)
    ta, a_ned, ainfo = G.accel_ned_from_log(dd)
    gt = dd["sim_ground_truth"]
    tg = np.asarray(gt.get("timestamp_sample", gt["timestamp"]), float) * 1e-6
    vz = np.asarray(gt["vz"], float)
    cut = a_cut_override if a_cut_override is not None else params.get("IMU_ACCEL_CUTOFF")
    info = {"c_rate_hz": float(1 / np.median(np.diff(tc))), "c_update_hz": float(np.sum(np.diff(c) != 0) / (tc[-1] - tc[0])), "c_samples": "changes only" if c_changes else "all status samples (100 Hz, held)",
            "sp_rate_hz": float(1 / np.median(np.diff(tsp))), "a_rate_hz": ainfo["a_rate_hz"],
            "truth_rate_hz": float(1 / np.median(np.diff(tg))), "IMU_ACCEL_CUTOFF": cut}
    info["anchor_s"] = float(np.asarray(dd["sim_schedule_applied"]["anchor_us"])[-1]) * 1e-6
    sig = {"c": (tc[keep], c[keep], "acc"), "sp": (tsp, np.nan_to_num(sp), "acc"), "a": (ta, a_ned[:, 2], "acc"), "at": (tg, vz, "vel")}
    return sig, info, params


def find_window(info, ex):
    """Excitation start = anchor of the sim_schedule_applied log (INDI entry, nav_state 23) + the onset of the rows (excitation.json)."""
    return info["anchor_s"] + ex["onset_rel_anchor_s"]


# ------------------------------------------------------------------ selftest
def selftest(stair=False):
    """Synthetic second-order c -> a system H = 1/(1 - (f/fn)^2 + 2j zeta f/fn), fn 8 Hz, zeta 0.1 (analytic peak 5.03 at 7.92 Hz).
    Steady-state response of each excited sine is formed exactly (the first period is dropped anyway), logged at the real rates
    (c 100 Hz sampled-and-held at 89 Hz updates, a 266.7 Hz through the analytic 30 Hz Butterworth with noise, truth 800 Hz velocity)."""
    fn, zeta, cut = 8.0, 0.1, 30.0
    Tp, nper = 10.0, 5
    freqs = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16]
    ph = [-math.pi * k * (k + 1) / len(freqs) for k in range(len(freqs))]
    Hs = lambda f: 1 / (1 - (f / fn) ** 2 + 2j * zeta * f / fn)
    comp = lambda t, G: sum(0.05 * np.real(G(f) * np.exp(1j * (2 * np.pi * f * t + p))) for f, p in zip(freqs, ph))
    rng = np.random.default_rng(1)
    tu = np.arange(0, nper * Tp, 1 / 89.0)                       # c updates at 89 Hz, status repeats them at 100 Hz
    cu = comp(tu, lambda f: 1.0)
    tc = np.arange(0, nper * Tp, 0.01)
    cs = cu[np.searchsorted(tu, tc, side="right") - 1]
    if not stair:
        cs = comp(tc, lambda f: 1.0)     # c logged as the ideal sine at 100 Hz: tests the estimator, the filter division and the truth derivative
    keep = np.ones(tc.size, bool)
    tA, tG = np.arange(0, nper * Tp, 1 / 266.7), np.arange(0, nper * Tp, 1 / 800.0)
    a_f = comp(tA, lambda f: Hs(f) * bw2(f, cut))
    a_f = a_f + 0.02 * rng.standard_normal(tA.size)
    v = comp(tG, lambda f: Hs(f) / (2j * np.pi * f))
    sig = {"c": (tc[keep], cs[keep], "acc"), "sp": (tc, comp(tc, lambda f: 1.0), "acc"), "a": (tA, a_f, "acc"), "at": (tG, v, "vel")}
    rows = estimate(sig, freqs, 0.0, Tp, nper, a_cut=cut)
    ok = True
    for r in rows:
        Ht = Hs(r["f"])
        for k in ("a", "at"):
            e_m = abs(abs(r["H_" + k]) / abs(Ht) - 1)
            e_p = abs(np.degrees(np.angle(r["H_" + k] / Ht)))
            ok = ok and (stair or (e_m <= 0.03 and e_p <= 3.0))
            print(f"f={r['f']:5.1f} {k:2s} |H|={abs(r['H_' + k]):6.3f} true {abs(Ht):6.3f}  err {100 * e_m:5.2f} %  phase err {e_p:6.2f} deg")
    pk = rows[int(np.argmax([abs(r["H_a"]) for r in rows]))]
    ok = ok and (stair or pk["f"] == 8) and abs(abs(pk["H_a"]) - abs(Hs(8.0))) < 0.5
    print(f"peak found at {pk['f']} Hz |H| {abs(pk['H_a']):.2f} (analytic {abs(Hs(8.0)):.2f} at 8 Hz, 5.03 at 7.92 Hz)")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ulg", nargs="?")
    ap.add_argument("--selftest", action="store_true", help="synthetic 8 Hz second-order system; with --stair c is the 89 Hz staircase read at 100 Hz (informational)")
    ap.add_argument("--stair", action="store_true")
    ap.add_argument("--tp", type=float, default=None)
    ap.add_argument("--np", type=int, default=None)
    ap.add_argument("--freqs", default=None)
    ap.add_argument("--a-cutoff", type=float, default=None, help="override IMU_ACCEL_CUTOFF [Hz]")
    ap.add_argument("--c-changes", action="store_true", help="c: only samples where the value changed (status stamp, not update time)")
    ap.add_argument("--json", default=None)
    ap.add_argument("--md", default=None)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest(a.stair))
    rd = os.path.dirname(os.path.abspath(a.ulg))
    ex = json.load(open(os.path.join(rd, "excitation.json")))
    Tp, nper = a.tp or ex["Tp"], a.np or ex["np"]   # stepped: Tp = total length of the run / NP = 1 in drive.py args, see excitation.json
    freqs = [float(x) for x in a.freqs.split(",")] if a.freqs else ex["freqs_hz"]
    sig, info, params = load_run(a.ulg, a.a_cutoff, a.c_changes)
    t0 = find_window(info, ex)
    wins = None
    if ex.get("seg_s", 0) > 0:   # stepped sine: step i runs freqs[i] from t0 + i seg; the first ramp + 1 s is dropped, then 3 windows of 2 s
        seg = ex["seg_s"]
        wins = {fq: (t0 + i * seg + 2.0 + 0.0, 2.0, int((seg - 2.0) // 2.0), 0) for i, fq in enumerate(ex["freqs_hz"])}
    rows = estimate(sig, freqs, t0, Tp, nper, a_cut=info["IMU_ACCEL_CUTOFF"], wins=wins)
    fl, nfl = (0.0, 0) if wins else floor_amp(sig, "a", freqs, t0, Tp, nper)
    out = {"ulg": a.ulg, "t_window_start": t0, "Tp": Tp, "np": nper, "info": info, "a_floor_amp_unexcited": fl, "n_floor_bins": nfl, "rows": []}
    lines = ["f_hz c_amp a_amp |a/c| ph_deg +-std | truth |at/c| ph_deg +-std | |a/sp| ph_deg | |sp/c|"]
    for r in rows:
        d = {"f": r["f"], "c_amp": r["c_amp"], "a_amp": r["a_amp"]}
        for k in ("a", "at", "asp", "sp"):
            d[f"mag_{k}"] = float(abs(r["H_" + k])); d[f"ph_{k}"] = float(np.degrees(np.angle(r["H_" + k]))); d[f"std_{k}"] = r.get("std_" + k, float("nan"))
        out["rows"].append(d)
        lines.append(f"{r['f']:5.1f} {r['c_amp']:.3f} {r['a_amp']:.3f} {d['mag_a']:.3f} {d['ph_a']:7.1f} +-{d['std_a']:.3f} | {d['mag_at']:.3f} {d['ph_at']:7.1f} +-{d['std_at']:.3f} | {d['mag_asp']:.3f} {d['ph_asp']:7.1f} | {d['mag_sp']:.3f}")
    print(json.dumps(info)); print(f"window start {t0:.3f} s, Tp {Tp}, np {nper}; floor |a| at unexcited bins {fl:.4f} m/s^2 ({nfl} bins)")
    print("\n".join(lines))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    if a.md:
        open(a.md, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()

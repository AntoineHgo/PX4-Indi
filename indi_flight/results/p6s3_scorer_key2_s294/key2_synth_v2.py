#!/usr/bin/env python3
"""Key 2 RECHECK (S295) of bench/g2_accel_cell.py @ 2e41bc2c81 with the NEW API. Own code, independent of tests/test_g2_accel_cell.py.
Run: python3 -I indi_flight/results/p6s3_scorer_key2_s294/key2_synth_v2.py   (writes key2_synth_v2_output.txt)
Structure B in the frequency domain (exact steady state of a continuous-time loop on the real Schroeder bins):
  F = kv (kp + s)/s^2, T = e^{-s tau}/(1 + s/(2 pi fT)), a = (1-T)/(1+F T) d, c = -F a, logged a = H_butter2(fc) a, own timestamps,
  d at 1 kHz csv (gz ENU, force = mass * d), c 100 Hz jittered status, a 266.7 Hz timestamp_sample through accel_ned_from_log
  (identity attitude, specific force = a_ned - g). True L = F T on a dense grid. The path csv -> load_disturbance ->
  commanded_accel(status) -> accel_ned_from_log -> score_cell is the real one."""
import os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "bench"))
import g2_accel_cell as G
import g2_key2_outer_s164 as K

MASS, T0, TP = 0.7, 100.0003, 10.0
FC_IMU = 30.0


def margins_true(L, f):
    w = 2 * np.pi * f; lm = np.log(np.abs(L)); ph = np.degrees(np.unwrap(np.angle(L)))
    pms, dms, gms = [], [], []
    for i in range(len(f) - 1):
        if (lm[i] < 0) != (lm[i + 1] < 0):
            s = -lm[i] / (lm[i + 1] - lm[i]); phc = ph[i] + s * (ph[i + 1] - ph[i]); wc = w[i] + s * (w[i + 1] - w[i])
            p = (phc + 180 + 180) % 360 - 180; pms.append(p); dms.append(np.radians(p) / wc)
        k0, k1 = (ph[i] + 180) / 360, (ph[i + 1] + 180) / 360
        for k in range(int(np.ceil(min(k0, k1))), int(np.floor(max(k0, k1))) + 1):
            if k1 != k0:
                s = (k - k0) / (k1 - k0)
                if 0 <= s <= 1:
                    gms.append(-20 * np.log10(np.exp(lm[i] + s * (lm[i + 1] - lm[i]))))
    return (min(pms) if pms else np.nan, min(gms) if gms else np.nan, min(dms) if dms else np.nan)


def Hbut(f, fc=FC_IMU):
    x = f / fc
    return 1.0 / (1 - x * x + 1j * np.sqrt(2.0) * x)


def run(kp, kv, fT, tau=0.02, noise_a=0.003, noise_c=0.001, seed=1, c_shift=0.0, a_shift=0.0, d_shift=0.0, d_scale=1.0,
        c_dt=0.01, np_=5, amp=0.08, with_gains=True):
    rng = np.random.default_rng(seed)
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a1 = K.schroeder(TP, amp=amp)
    w = 2 * np.pi * fk; s = 1j * w
    F = kv * (kp + s) / s ** 2
    T = np.exp(-s * tau) / (1 + s / (2 * np.pi * fT))
    Gad = (1 - T) / (1 + F * T); Gcd = -F * Gad
    Gam = Gad * Hbut(fk)
    def sig(t, Gx, sh=0.0):
        return sum(a1 * abs(g) * np.cos(wi * (t - sh - T0) + p + np.angle(g)) for wi, p, g in zip(w, ph, Gx))
    tcsv = T0 + np.arange(0, np_ * TP, 0.001)
    dcsv = a1 * sum(np.cos(wi * (tcsv - d_shift - T0) + p) for wi, p in zip(w, ph))
    tc = np.sort(T0 - 2.0 + np.arange(0, np_ * TP + 4.0, c_dt) + 0.0004 * rng.standard_normal(int((np_ * TP + 4.0) / c_dt)))
    c = sig(tc, Gcd, c_shift) + noise_c * rng.standard_normal(len(tc))
    ta = T0 - 2.0 + np.arange(0, np_ * TP + 4.0, 1 / 266.7)
    am = sig(ta, Gam, a_shift) + noise_a * rng.standard_normal(len(ta))
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "disturbance.csv")
        with open(p, "w") as fh:
            fh.write("sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz\n")
            for t, d in zip(tcsv, dcsv):
                fh.write(f"{t:.5f},{t:.5f},0,0,{-MASS * d:.6f},0,0,0\n")
        t_d, d_ned = G.load_disturbance(p, MASS / d_scale)      # d_scale 2 = mass assumed half the flown one
    st = {"timestamp": tc * 1e6}
    for i in range(3):
        st[f"acceleration_setpoint[{i}]"] = c if i == 2 else np.zeros_like(c)
    q = np.zeros((len(ta), 4)); q[:, 0] = 1.0
    va = {"timestamp": ta * 1e6, "timestamp_sample": ta * 1e6, "xyz[0]": np.zeros_like(ta), "xyz[1]": np.zeros_like(ta), "xyz[2]": am - 9.80665}
    at = {"timestamp": ta * 1e6, "timestamp_sample": ta * 1e6, **{f"q[{i}]": q[:, i] for i in range(4)}}
    dd = {"indi_control_status": st, "vehicle_acceleration": va, "vehicle_attitude": at}
    t_c, c_ned, _ = G.commanded_accel(dd, {}, "status", None)
    t_a, a_ned, _ = G.accel_ned_from_log(dd)
    r = G.score_cell(t_c, c_ned[:, 2], t_d, d_ned[:, 2], t_a, a_ned[:, 2], TP, np_, 800.0, 0.0, 0.2, 8.0,
                     (kp, kv) if with_gains else None, (2, FC_IMU))
    fg = np.geomspace(0.05, 20, 40000); sg = 2j * np.pi * fg
    Fg = kv * (kp + sg) / sg ** 2; Tg = np.exp(-sg * tau) / (1 + sg / (2 * np.pi * fT))
    return r, margins_true(Fg * Tg, fg)


def line(r, tr):
    x = r.get("xcheck") or {}
    return (f"PM {r['pm_deg']:6.2f}/{tr[0]:6.2f} ({r['pm_deg']-tr[0]:+5.2f})  GM {r['gm_db']:6.2f}/{tr[1]:6.2f} pl {r['plateau_gm_db']:6.2f} "
            f"DM {r['dm_s']*1e3:6.1f}/{tr[2]*1e3:6.1f} ms  xchk {x.get('worst_mag_db', float('nan')):5.2f}dB {x.get('worst_phase_deg', float('nan')):5.1f}deg "
            f"Tpk {r['T_peak']:.2f} valid {r['valid']} pass {r['pass']}")


def main():
    out = []
    P = out.append
    P("A. Structure B, defaults and variants; scorer/true margins (error).  tolerance 0.5 deg / 1 dB on PM / GM (where GM exists)")
    worst_pm = worst_gm = 0.0
    for name, kp, kv in (("z", 1.0, 4.0), ("xy", 1.2, 2.4), ("z hi", 1.0, 8.0), ("z lo", 0.6, 2.0)):
        for fT in (3.0, 5.0, 10.0, 20.0):
            for seed in (1, 2, 3):
                r, tr = run(kp, kv, fT, seed=seed)
                if np.isfinite(r["pm_deg"]) and np.isfinite(tr[0]):
                    worst_pm = max(worst_pm, abs(r["pm_deg"] - tr[0]))
                if np.isfinite(r["gm_db"]) and np.isfinite(tr[1]):
                    worst_gm = max(worst_gm, abs(r["gm_db"] - tr[1]))
                P(f"  {name:5s} kp{kp} kv{kv} fT{fT:4.0f} s{seed}: " + line(r, tr) + ("  FLAGS " + str(r["flags"]) if r["flags"] else ""))
    P(f"  WORST |dPM| {worst_pm:.2f} deg, |dGM| {worst_gm:.2f} dB (excluding plateau-GM)")
    P("")
    P("B. High gain (kp 1, fT 10 Hz, tau 20 ms): kv 8..40, two a-noise levels; the xcheck and the flags")
    for kv in (4, 8, 12, 20, 30, 40):
        for na in (0.003, 0.03):
            r, tr = run(1.0, kv, 10.0, noise_a=na)
            x = r["xcheck"]
            P(f"  kv {kv:3d} noise_a {na}: PM {r['pm_deg']:6.1f}/{tr[0]:6.1f} fc {['%.2f'%v for v in r['crossover_hz']]} xchk all-bins {x['worst_mag_db_all_bins']:.2f} dB/{x['worst_phase_deg_all_bins']:.1f} deg, "
              f"<=3 Hz {x['worst_mag_db']:.2f}/{x['worst_phase_deg']:.1f} ({x['bins']} bins) coh_min_kept {r['coherence']['min_kept']:.2f} valid {r['valid']} pass {r['pass']} {[f[:60] for f in r['flags']]}")
    P("")
    P("C. Time base (defaults z kp1 kv4 fT5): c / a / d stamped late (value older than its stamp)")
    for lab, kw in (("none", {}), ("c 5 ms", dict(c_shift=0.005)), ("c 20 ms", dict(c_shift=0.02)), ("a 5 ms", dict(a_shift=0.005)),
                    ("a 20 ms", dict(a_shift=0.02)), ("d 5 ms", dict(d_shift=0.005)), ("d 20 ms", dict(d_shift=0.02)),
                    ("d 50 ms", dict(d_shift=0.05)), ("d 100 ms", dict(d_shift=0.1)), ("c+a 50 ms (both)", dict(c_shift=0.05, a_shift=0.05))):
        r, tr = run(1.0, 4.0, 5.0, **kw)
        P(f"  {lab:18s}: " + line(r, tr) + ("  FLAGS " + str([f[:50] for f in r["flags"]]) if r["flags"] else ""))
    P("")
    P("D. Scale of d (mass assumed = flown/k  ->  d_scorer = k d_true), defaults z and xy, fT 5")
    for name, kp, kv in (("z", 1.0, 4.0), ("xy", 1.2, 2.4)):
        for k in (0.8, 1.0, 1.1, 1.3, 1.5, 2.0, 3.0):
            r, tr = run(kp, kv, 5.0, d_scale=k)
            P(f"  {name:3s} k {k:3.1f}: " + line(r, tr) + ("  FLAGS " + str([f[:40] for f in r["flags"]]) if r["flags"] else ""))
    P("")
    P("E. Refusals: gains missing -> INVALID; no a rate")
    r, tr = run(1.0, 4.0, 5.0, with_gains=False)
    P(f"  gains None: valid {r['valid']} pass {r['pass']} {r['flags']}")
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(HERE, "key2_synth_v2_output.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()

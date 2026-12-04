#!/usr/bin/env python3
"""Key 2 synthetic test of bench/g2_accel_cell.py (S294). Does not edit the script under review.
Run: python3 indi_flight/results/p6s3_scorer_key2_s294/key2_synth.py

Signals are synthesised in the frequency domain (exact steady state of a continuous-time closed loop driven by the
force multisine on the real 0.2..8 Hz Schroeder bins), written as a gz-ENU disturbance.csv (1 kHz, mass scaled), a
status-like c stream (100 Hz, jittered own timestamps, field names as pyulog gives them) and pushed through
g2_accel_cell.load_disturbance -> commanded_accel(status) -> score_cell.  The true margins come from a dense grid of
the analytic loop.

Plant structures (c = commanded acceleration, d = disturbance acceleration, a = true acceleration, c = -F a):
  A  d enters where c enters:       a = T (c + d)      loop L = F T       (what x = c + d assumes)
  B  INDI, d at the plant output:   a = T c + (1-T) d  (incremental law t_c = t_f + a_c - a_f rejects d); true L = F T
  C  open-loop thrust, d at output: a = T c + d                          true L = F T
"""
import os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "bench"))
import g2_accel_cell as G
import g2_key2_outer_s164 as K

MASS = 0.7
T0 = 100.0003


def margins_true(L, f):
    w = 2 * np.pi * f
    lm = np.log(np.abs(L)); ph = np.degrees(np.unwrap(np.angle(L)))
    pm = dm = gm = np.nan; pms = []; dms = []; gms = []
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


def run(Gcd, Tp=10.0, noise=0.003, c_dt=0.01, axis="z", c_delay=0.0, seed=1, zoh_hz=None, amp=0.08):
    """Gcd(jw): complex d->c transfer. Returns score_cell result for axis 'z' via the real status/csv code path."""
    rng = np.random.default_rng(seed)
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a1 = K.schroeder(Tp, amp=amp)
    w = 2 * np.pi * fk
    def d_of(t): return sum(a1 * np.cos(wi * (t - T0) + p) for wi, p in zip(w, ph))
    def c_of(t): return sum(a1 * np.abs(Gcd(1j * wi)) * np.cos(wi * (t - T0) + p + np.angle(Gcd(1j * wi))) for wi, p in zip(w, ph))
    tcsv = T0 + np.arange(0, 5 * Tp, 0.001)
    dcsv = d_of(tcsv)
    tc = T0 - 2.0 + np.arange(0, 5 * Tp + 4.0, c_dt) + 0.0004 * rng.standard_normal(int((5 * Tp + 4.0) / c_dt) + 1)[:int(round((5 * Tp + 4.0) / c_dt))]
    tc = np.sort(tc)
    ts = tc if zoh_hz is None else np.floor((tc - T0) * zoh_hz) / zoh_hz + T0   # position loop ZOH: c computed at ts, sampled at tc
    c = c_of(ts - c_delay) + noise * rng.standard_normal(len(tc))
    # csv in gz ENU: D (down) acceleration a -> fz = -m a ; here axis z only
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "disturbance.csv")
        with open(p, "w") as fh:
            fh.write("sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz\n")
            for t, d in zip(tcsv, dcsv):
                fh.write(f"{t:.4f},{t:.4f},0,0,{-MASS * d:.5f},0,0,0\n")
        t_d, d_ned = G.load_disturbance(p, MASS)
    st = {"timestamp": tc * 1e6}
    for i in range(3):
        st[f"acceleration_setpoint[{i}]"] = c if i == 2 else np.zeros_like(c)
    t_c, c_ned, info = G.commanded_accel({"indi_control_status": st}, {}, "status", None)
    assert info["c_source"] == "status"
    return G.score_cell(t_c, c_ned[:, 2], t_d, d_ned[:, 2], Tp=Tp, np_=5, rate_hz=800.0)


def fmt(r):
    return f"PM {r['pm_deg']:7.2f}  GM {r['gm_db']:6.2f}  plGM {r['plateau_gm_db']:6.2f}  DM {r['dm_s']*1e3:7.1f} ms  fc {r['crossover_hz']}  valid {r['valid']} pass {r['pass']}"


def main():
    fg = np.geomspace(0.01, 50, 40000); sg = 2j * np.pi * fg
    out = []
    # ---- Test 1: textbook loop L = K e^{-sT}/s, d at the command input (structure A): known PM 54, DM 150 ms, GM 7.96 dB
    Kc, Td = 2 * np.pi * 1.0, 0.10
    Lf = lambda s: Kc * np.exp(-s * Td) / s
    r = run(lambda s: -Lf(s) / (1 + Lf(s)))
    pm_t, gm_t, dm_t = margins_true(Lf(sg), fg)
    out.append("TEST 1  L = K e^{-sT}/s, K = 2 pi, T = 0.1 s, structure A (d at command input)")
    out.append(f"  analytic: PM {np.degrees(np.pi/2 - Kc*Td):.2f}  GM {20*np.log10(2*np.pi*(1/(4*Td))/Kc):.2f}  DM {(np.pi/2-Kc*Td)/Kc*1e3:.1f} ms; dense grid: PM {pm_t:.2f} GM {gm_t:.2f} DM {dm_t*1e3:.1f} ms")
    out.append("  scorer  : " + fmt(r))
    out.append(f"  error   : PM {r['pm_deg']-pm_t:+.2f} deg, GM {r['gm_db']-gm_t:+.2f} dB, DM {(r['dm_s']-dm_t)*1e3:+.1f} ms")
    out.append("")
    # ---- Test 2: the real structure F*T, three plant structures, several inner bandwidths
    for (name, Kp, Kv) in (("z", 1.0, 4.0), ("xy", 1.2, 2.4)):
        out.append(f"TEST 2 ({name}: Kp {Kp}, Kv {Kv})  F = Kv (Kp + s)/s^2, T = e^{{-s tau}}/(1 + s/(2 pi fT)), tau = 20 ms")
        out.append("  struct fT[Hz] | true PM/GM/DM(ms)          | scorer PM/GM/plGM/DM(ms)           | dPM    dGM    valid pass")
        for fT in (2.0, 5.0, 10.0, 20.0):
            F = lambda s: Kv * (Kp + s) / s ** 2
            T = lambda s: np.exp(-s * 0.02) / (1 + s / (2 * np.pi * fT))
            Ltrue = lambda s: F(s) * T(s)
            pm_t, gm_t, dm_t = margins_true(Ltrue(sg), fg)
            for sname, Gcd in (("A", lambda s: -F(s) * T(s) / (1 + F(s) * T(s))),
                               ("B", lambda s: -F(s) * (1 - T(s)) / (1 + F(s) * T(s))),
                               ("C", lambda s: -F(s) / (1 + F(s) * T(s)))):
                r = run(Gcd)
                out.append(f"   {sname}   {fT:5.1f}   | {pm_t:6.1f} {gm_t:6.2f} {dm_t*1e3:7.1f}  | "
                           f"{r['pm_deg']:6.1f} {r['gm_db']:6.2f} {r['plateau_gm_db']:6.2f} {r['dm_s']*1e3:7.1f} | {r['pm_deg']-pm_t:+6.1f} {r['gm_db']-gm_t:+6.2f}  {r['valid']} {r['pass']}")
        out.append("")
    # ---- Test 3: time-base errors on structure A, Test-1 loop: c timestamps late by 5 ms / 10 ms (sampled ZOH of a 100 Hz or 50 Hz position loop)
    Lf = lambda s: Kc * np.exp(-s * Td) / s
    G1 = lambda s: -Lf(s) / (1 + Lf(s))
    out.append("TEST 3  time base on TEST 1 loop (true PM 54.0): c value is older than its timestamp")
    for lab, kw in (("c delay 0 ms", dict()), ("c delay 5 ms", dict(c_delay=0.005)), ("c delay 10 ms", dict(c_delay=0.010)),
                    ("c ZOH 50 Hz (mean 10 ms stale)", dict(zoh_hz=50.0)), ("c ZOH 100 Hz", dict(zoh_hz=100.0))):
        r = run(G1, **kw); out.append(f"  {lab:34s}: " + fmt(r))
    out.append("")
    # ---- Test 4: c rate 20 Hz (debug-profile logging) and NaN c in the window
    r = run(G1, c_dt=0.05); out.append("TEST 4a c at 20 Hz (logger debug profile): valid=%s flags=%s" % (r['valid'], r['flags']))
    out.append("")
    print("\n".join(out))
    open(os.path.join(HERE, "key2_synth_output.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------------------------------------------------------
# TEST 5 (appended): what the scorer's L looks like on structure B, and a recovery that uses the true acceleration a.
def test5():
    out = []
    Kp, Kv, fT = 1.0, 4.0, 5.0
    F = lambda s: Kv * (Kp + s) / s ** 2
    T = lambda s: np.exp(-s * 0.02) / (1 + s / (2 * np.pi * fT))
    Tp = 10.0; K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a1 = K.schroeder(Tp, amp=0.08)
    s = 2j * np.pi * fk
    Gc = -F(s) * (1 - T(s)) / (1 + F(s) * T(s))          # d -> c   (structure B)
    Ga = (1 - T(s)) / (1 + F(s) * T(s))                  # d -> a
    Lscore = -Gc / (1 + Gc)                              # what -G_yd/G_xd gives, x = c + d, y = c
    Ltrue = F(s) * T(s)
    Lrec = -Gc * (1 - Ga) / (Ga * (1 - Gc))              # = -c (a-d) / (a (c-d))
    out.append("TEST 5  structure B, z loop Kp 1 Kv 4, fT 5 Hz: |L| of the scorer formula vs the true loop (analytic, per excited bin)")
    out.append("  f[Hz]   |L_true| dB  arg  | |L_scorer| dB  arg  | |L_rec| dB arg (recovery with true a)")
    for i in range(0, len(fk), 3):
        out.append(f"  {fk[i]:6.2f}  {20*np.log10(abs(Ltrue[i])):8.1f} {np.degrees(np.angle(Ltrue[i])):7.1f} | {20*np.log10(abs(Lscore[i])):8.1f} {np.degrees(np.angle(Lscore[i])):7.1f} | "
                   f"{20*np.log10(abs(Lrec[i])):8.1f} {np.degrees(np.angle(Lrec[i])):7.1f}")
    out.append(f"  recovery L = -c (a - d)/(a (c - d)) equals F T exactly (max err {np.max(np.abs(Lrec-Ltrue)):.1e})")
    return out


if __name__ == "__main__":
    o = test5()
    print("\n".join(o))
    open(os.path.join(HERE, "key2_synth_output.txt"), "a").write("\n".join(o) + "\n")

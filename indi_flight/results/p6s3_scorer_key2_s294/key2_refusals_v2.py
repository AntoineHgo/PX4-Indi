#!/usr/bin/env python3
"""Key 2 RECHECK: refusal / validity paths and the Q13 plateau rule of bench/g2_accel_cell.py @ 2e41bc2c81, new API
(score_cell(t_c, c, t_d, d, t_a, a, Tp, ..., gains)). Same R0-R12 cases as key2_refusals.py on structure-B data (the
real firmware structure), plus new ones for the fix. Writes key2_refusals_v2_output.txt only.
Run: python3 -I indi_flight/results/p6s3_scorer_key2_s294/key2_refusals_v2.py"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "bench"))
import g2_accel_cell as G
import g2_key2_outer_s164 as K
import key2_synth_v2 as S

out = []
KP, KV, FT, TAU = 1.0, 4.0, 10.0, 0.02
GAINS = (KP, KV)

def say(s): out.append(s); print(s)

def series(Tp=10.0, nc=0.001, na=0.001, trunc=None, seed=1, a_dt=1 / 266.7, c_dt=0.01):
    """structure B, z defaults: t_c, c, t_d, d, t_a, a (unfiltered a)."""
    rng = np.random.default_rng(seed)
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a1 = K.schroeder(Tp, amp=0.08); w = 2 * np.pi * fk; s = 1j * w
    F = KV * (KP + s) / s ** 2; T = np.exp(-s * TAU) / (1 + s / (2 * np.pi * FT)); Gad = (1 - T) / (1 + F * T); Gcd = -F * Gad
    sig = lambda t, Gx: sum(a1 * abs(g) * np.cos(wi * (t - S.T0) + p + np.angle(g)) for wi, p, g in zip(w, ph, Gx))
    td = S.T0 + np.arange(0, 5 * Tp, 0.001)
    d = a1 * sum(np.cos(wi * (td - S.T0) + p) for wi, p in zip(w, ph))
    if trunc is not None:
        d = np.where(td - S.T0 < trunc, d, 0.0)
    tc = S.T0 - 2 + np.arange(0, 5 * Tp + 4, c_dt); ta = S.T0 - 2 + np.arange(0, 5 * Tp + 4, a_dt)
    return tc, sig(tc, Gcd) + nc * rng.standard_normal(len(tc)), td, d, ta, sig(ta, Gad) + na * rng.standard_normal(len(ta))

def tryit(label, f):
    try:
        r = f()
        say(f"{label}: valid={r['valid']} pass={r.get('pass')} PM={None if r.get('pm_deg') is None else round(r['pm_deg'], 2)} "
            f"flags={[x[:70] for x in r['flags']]}")
    except SystemExit as e:
        say(f"{label}: clean refusal (SystemExit): {str(e)[:100]}")
    except Exception as e:
        say(f"{label}: CRASH {type(e).__name__}: {e}")

def sc(tc, c, td, d, ta, a, Tp=10.0, np_=5, gains=GAINS, **kw):
    return lambda: G.score_cell(tc, c, td, d, ta, a, Tp, np_, gains=gains, **kw)

tc, c, td, d, ta, a = series()
tryit("R0 baseline (Tp=10, correct, structure B)", sc(tc, c, td, d, ta, a))
tryit("R1 wrong Tp = 9.5 (user error)", sc(tc, c, td, d, ta, a, Tp=9.5))
tryit("R2 wrong Tp = 10.4", sc(tc, c, td, d, ta, a, Tp=10.4))
tc2, c2, td2, d2, ta2, a2 = series(trunc=32.0)
tryit("R3 injection truncated at 32 s, Tp default (None)", sc(tc2, c2, td2, d2, ta2, a2, Tp=None))
tryit("R4 injection truncated at 32 s, Tp=10 given", sc(tc2, c2, td2, d2, ta2, a2))
tryit("R5 np_=1", sc(tc, c, td, d, ta, a, np_=1))
tryit("R6 np_=2 (one scored period)", sc(tc, c, td, d, ta, a, np_=2))
cn = c.copy(); cn[(tc > S.T0 + 12) & (tc < S.T0 + 14)] = np.nan
tryit("R7 NaN c for 2 s inside the window", sc(tc, cn, td, d, ta, a))
tryit("R8 c sign flipped (positive feedback)", sc(tc, -c, td, d, ta, a))
idx = np.flatnonzero((tc > S.T0 + 20) & (tc < S.T0 + 20.4))
tryit("R9 400 ms gap in c", sc(np.delete(tc, idx), np.delete(c, idx), td, d, ta, a))
tryit("R10 c time shifted +50 ms", sc(tc + 0.05, c, td, d, ta, a))
tryit("R11 c time shifted +200 ms", sc(tc + 0.2, c, td, d, ta, a))
tryit("R12a d x2 (mass assumed half the flown one)", sc(tc, c, td, 2 * d, ta, a))
tryit("R12b d x0.5 (mass assumed double)", sc(tc, c, td, 0.5 * d, ta, a))
tryit("R12c d x1.3 (flown mass +30 %, SDF base mass used: the G6 corner case)", sc(tc, c, td, 1.3 * d, ta, a))
tryit("R12d d sign flipped", sc(tc, c, td, -d, ta, a))
tryit("R13 gains not given", sc(tc, c, td, d, ta, a, gains=None))
tryit("R14 gains 1.5x wrong (kv law mismatch)", sc(tc, c, td, d, ta, a, gains=(KP, 1.5 * KV)))
t20, c20, _, _, _, _ = series(c_dt=0.05)
tryit("R15 c at 20 Hz (debug logger profile)", sc(t20, c20, td, d, ta, a))
t20a, _, _, _, a20t, a20 = series(a_dt=0.05)
tryit("R16 a at 20 Hz", sc(tc, c, td, d, a20t, a20))
tryit("R17 a all NaN? (a = 0 : accelerometer dead)", sc(tc, c, td, d, ta, 0 * a))
tryit("R18 run_flags (allocator saturated)", sc(tc, c, td, d, ta, a, run_flags=["allocator saturated share 0.2"]))
tryit("R19 c NaN everywhere", sc(tc, np.full_like(c, np.nan), td, d, ta, a))
tryit("R20 a time shifted +50 ms vs c", sc(tc, c, td, d, ta + 0.05, a))
tryit("R21 no force on axis", sc(tc, c, td, 0 * d, ta, a))

f = np.geomspace(0.2, 8, 30)
L = 0.5 * np.exp(1j * np.radians(-120)) * (f / 1.0) ** -1.0
L[:3] = 3.0 * np.exp(1j * np.radians(-176.0))
mg = K.margins(f, L)
say(f"Q13 case: |L|=9.5 dB at -176 deg below crossover: gm={mg['gm']:.2f} dB, plateau gm={mg['pgm']:.2f} dB "
    f"(Q13 A wants +9.5 dB -> pass; value negative -> fails; K.margins unchanged, old m4 still open)")
open(os.path.join(HERE, "key2_refusals_v2_output.txt"), "w").write("\n".join(out) + "\n")

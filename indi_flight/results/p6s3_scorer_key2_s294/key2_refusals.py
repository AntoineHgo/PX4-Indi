#!/usr/bin/env python3
"""Key 2: refusal / validity paths and the Q13 plateau rule of bench/g2_accel_cell.py (S294). No edits to the script.
Run: python3 -I indi_flight/results/p6s3_scorer_key2_s294/key2_refusals.py"""
import os, sys, traceback
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "bench"))
import g2_accel_cell as G
import g2_key2_outer_s164 as K
import key2_synth as S   # run(), margins_true()

out = []
Kc, Td = 2 * np.pi, 0.10
Lf = lambda s: Kc * np.exp(-s * Td) / s
G1 = lambda s: -Lf(s) / (1 + Lf(s))

def say(s): out.append(s); print(s)

def series(Tp=10.0, noise=0.003, trunc=None, seed=1):
    """returns t_c, c, t_d, d for the TEST 1 loop (structure A), optionally with the csv/injection cut at `trunc` s."""
    rng = np.random.default_rng(seed)
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a1 = K.schroeder(Tp, amp=0.08); w = 2 * np.pi * fk
    d_of = lambda t: sum(a1 * np.cos(wi * (t - S.T0) + p) for wi, p in zip(w, ph))
    c_of = lambda t: sum(a1 * abs(G1(1j * wi)) * np.cos(wi * (t - S.T0) + p + np.angle(G1(1j * wi))) for wi, p in zip(w, ph))
    td = S.T0 + np.arange(0, 5 * Tp, 0.001)
    d = d_of(td)
    if trunc is not None:
        d = np.where(td - S.T0 < trunc, d, 0.0)
    tc = S.T0 - 2 + np.arange(0, 5 * Tp + 4, 0.01)
    c = c_of(tc) + noise * rng.standard_normal(len(tc))
    return tc, c, td, d

def tryit(label, f):
    try:
        r = f()
        say(f"{label}: valid={r['valid']} pass={r.get('pass')} PM={r.get('pm_deg')} flags={r['flags']}")
    except SystemExit as e:
        say(f"{label}: clean refusal (SystemExit): {e}")
    except Exception as e:
        say(f"{label}: CRASH {type(e).__name__}: {e}")

tc, c, td, d = series()
tryit("R0 baseline (Tp=10, correct)", lambda: G.score_cell(tc, c, td, d, Tp=10.0, np_=5))
tryit("R1 wrong Tp = 9.5 (user error)", lambda: G.score_cell(tc, c, td, d, Tp=9.5, np_=5))
tryit("R2 wrong Tp = 10.4", lambda: G.score_cell(tc, c, td, d, Tp=10.4, np_=5))
tc2, c2, td2, d2 = series(trunc=32.0)
tryit("R3 injection truncated at 32 s (3.2 periods), Tp default", lambda: G.score_cell(tc2, c2, td2, d2, Tp=None, np_=5))
tryit("R4 injection truncated at 32 s, Tp=10 given", lambda: G.score_cell(tc2, c2, td2, d2, Tp=10.0, np_=5))
tryit("R5 np_=1", lambda: G.score_cell(tc, c, td, d, Tp=10.0, np_=1))
tryit("R6 np_=2 (one scored period)", lambda: G.score_cell(tc, c, td, d, Tp=10.0, np_=2))
cn = c.copy(); cn[(tc > S.T0 + 12) & (tc < S.T0 + 14)] = np.nan
tryit("R7 NaN c for 2 s inside the window", lambda: G.score_cell(tc, cn, td, d, Tp=10.0, np_=5))
tryit("R8 c sign flipped (positive feedback)", lambda: G.score_cell(tc, -c, td, d, Tp=10.0, np_=5))
cg = c.copy(); idx = np.flatnonzero((tc > S.T0 + 20) & (tc < S.T0 + 20.4)); cg = np.delete(cg, idx); tg = np.delete(tc, idx)
tryit("R9 400 ms gap in c (40 samples dropped)", lambda: G.score_cell(tg, cg, td, d, Tp=10.0, np_=5))
tryit("R10 c time shifted +50 ms (clock offset error)", lambda: G.score_cell(tc + 0.05, c, td, d, Tp=10.0, np_=5))
tryit("R11 c time shifted +200 ms", lambda: G.score_cell(tc + 0.2, c, td, d, Tp=10.0, np_=5))
tryit("R12 d uses mass x2 (wrong mass): scales d only", lambda: G.score_cell(tc, c, td, 2 * d, Tp=10.0, np_=5))

# Q13 A: bins with |L| > 1 within 10 deg of -180 deg must be judged by the gain-reduction margin 20 log10|L| >= 6 dB.
f = np.geomspace(0.2, 8, 30)
L = 0.5 * np.exp(1j * np.radians(-120)) * (f / 1.0) ** -1.0          # crosses |L|=1 once, phase -120: robust
L[:3] = 3.0 * np.exp(1j * np.radians(-176.0))                         # low bins: |L| = 3 (9.5 dB) at -176 deg
mg = K.margins(f, L)
say(f"Q13 case: |L|=9.5 dB at -176 deg below crossover: gm={mg['gm']:.2f} dB, plateau gm={mg['pgm']:.2f} dB "
    f"(Q13 A wants gain-reduction margin +9.5 dB -> pass; script value is negative -> fails)")
open(os.path.join(HERE, "key2_refusals_output.txt"), "w").write("\n".join(out) + "\n")

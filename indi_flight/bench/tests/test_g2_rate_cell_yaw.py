#!/usr/bin/env python3
"""Self-test of the yaw loop break Ue = (1 + j w tau) U in bench/g2_rate_cell.py (A-69, S336).
Run: python3 indi_flight/bench/tests/test_g2_rate_cell_yaw.py [test_name ...]
Synthetic yaw loop with a KNOWN plant-input loop Le(s) = wc/s exp(-s Td) (wc = 2 pi 6 Hz, Td = 19 ms: PM 48.96 deg, DM 22.7 ms,
phase crossing 13.2 Hz, GM 6.85 dB, all analytic). The INDI yaw law adds the rotor spin-up term, so the plant input is Ue = (1 + j w tau) U,
tau = G2/G1 = 27/205 s (the P6 values), while the measured torque is U (rpm path) and d enters after the rotor. Per excited line
    Ue = -Le/(1 + Le) D,   U = Ue/(1 + j w tau),
synthesised as an exactly periodic multisine (3 periods, Tp = 10 s, 800 Hz samples, window at 50.5 s) and scored through the real
score_cell / frf_rate. Checks: tau = G2/G1 recovers the analytic loop (L to 1e-6 without noise; margins within 0.5 deg / 0.1 dB with noise),
the old break (tau = 0) is off by > 20 deg PM (the A-69 artefact), roll/pitch (tau = 0) leave frf_rate untouched, find_g2 refuses a yaw log
without MC_INDI_G2_Y and returns 0 for roll/pitch."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import g2_key2_outer_s164 as K  # noqa: E402
import g2_rate_cell as G  # noqa: E402

FS, TP, NP, T0 = 800.0, 10.0, 3, 50.5
WC, TD = 2 * np.pi * 6.0, 0.019
G1, G2 = 205.0, 27.0
TAU = G2 / G1
LINES = np.array([1.0, 1.3, 1.6, 2.0, 2.5, 3.2, 4.0, 5.0, 6.3, 8.0, 10.0, 12.6, 16.0, 20.0, 25.1, 31.6, 39.8, 50.1])
LINES = np.round(LINES * TP) / TP      # on the 1/Tp grid


def Le(f):
    s = 2j * np.pi * np.asarray(f, float)
    return WC / s * np.exp(-s * TD)


def truth_margins():
    """Analytic PM [deg], DM [s], GM [dB] of Le on a dense grid."""
    f = np.logspace(-1, 2.3, 200001)
    L = Le(f)
    i = np.argmax(np.abs(L) < 1)
    pm = 180.0 + np.degrees(np.angle(L[i]))
    dm = np.radians(pm) / (2 * np.pi * f[i])
    j = np.argmax(np.unwrap(np.angle(L)) < -np.pi)
    return pm, dm, -20 * np.log10(abs(L[j])), f[i], f[j]


def synth(tau_plant=TAU, noise=0.0, seed=1, amp=0.01):
    """-> t_c, u, t_d, d (the csv ticks, same 800 Hz grid, window T0 .. T0 + NP Tp) for the known loop."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * np.pi, LINES.size)
    t_c = np.arange(0, T0 + NP * TP + 1.0, 1.0 / FS)
    t_d = t_c.copy()      # same ticks as c: no interpolation error
    win = (t_d >= T0) & (t_d < T0 + NP * TP)
    d = np.zeros_like(t_d)
    u = np.zeros_like(t_c)
    wc = (t_c >= T0) & (t_c < T0 + NP * TP)
    Dk = amp * np.exp(1j * ph)
    Ue = -Le(LINES) / (1 + Le(LINES)) * Dk
    U = Ue / (1 + 2j * np.pi * LINES * tau_plant)
    for f, dk, uk in zip(LINES, Dk, U):
        d[win] += np.real(dk * np.exp(2j * np.pi * f * (t_d[win] - T0)))
        u[wc] += np.real(uk * np.exp(2j * np.pi * f * (t_c[wc] - T0)))
    if noise:
        u[wc] += rng.normal(0, noise, wc.sum())
    return t_c, u, t_d, d


def test_truth_values():
    pm, dm, gm, fc, fp = truth_margins()
    assert abs(pm - 48.96) < 0.1 and abs(dm - 0.0227) < 3e-4 and 6.7 < gm < 7.0 and abs(fc - 6.0) < 0.01, (pm, dm, gm, fc, fp)


def test_frf_recovers_exact_loop_with_tau():
    t_c, u, t_d, d = synth()
    f = LINES
    m = (t_c >= T0) & (t_c < T0 + NP * TP)
    dd = np.interp(t_c[m], t_d, d)
    Gm, cc, cv, _ = G.frf_rate(t_c[m], dd, u[m], f, TP, NP, T0, TAU)
    L = G.loop_gain(Gm)
    err = np.max(np.abs(L - Le(f)))
    assert err < 1e-6, err
    assert cc.min() > 0.999999 and cv.min() > 0.999999, (cc.min(), cv.min())
    # the old break (tau = 0) does not give Le
    G0, _, _, _ = G.frf_rate(t_c[m], dd, u[m], f, TP, NP, T0, 0.0)
    assert np.max(np.abs(G.loop_gain(G0) - Le(f))) > 0.3


def test_score_cell_margins_match_analytic_and_old_break_is_wrong():
    pm_t, dm_t, gm_t, fc_t, fp_t = truth_margins()
    t_c, u, t_d, d = synth(noise=2e-4)
    r = G.score_cell(t_c, u, t_d, d, TP, NP, 800.0, 0.0, tau=TAU)
    assert r["valid"], r["flags"]
    # (a) same routine on the exact Le at the same 18 lines: the scorer must reproduce it (noise only)
    mg = K.margins(LINES, Le(LINES))
    gm = G.PK.analyse(LINES, 20 * np.log10(np.abs(Le(LINES))), np.degrees(np.angle(Le(LINES))))["worst"]
    assert abs(r["pm_deg"] - mg["pm"]) < 0.1 and abs(r["gm_db"] - gm) < 0.05 and abs(r["dm_s"] - mg["dm"]) < 5e-4, (r["pm_deg"], r["gm_db"], r["dm_s"], mg["pm"], gm)
    # (b) against the dense analytic margins: the line interpolation (18 log-spaced lines) limits PM to 0.5 deg, GM to 0.6 dB
    assert abs(r["pm_deg"] - pm_t) < 0.5 and abs(r["gm_db"] - gm_t) < 0.6 and abs(r["dm_s"] - dm_t) < 1e-3, (r["pm_deg"], r["gm_db"], r["dm_s"])
    assert r["coherence"]["min_kept"] > 0.9, r["coherence"]      # noise limits the weakest (50 Hz) line; noise-free coherence is checked above
    assert r["tau_spinup_s"] == TAU
    r0 = G.score_cell(t_c, u, t_d, d, TP, NP, 800.0, 0.0, tau=0.0)      # what both keys did before (A-69)
    assert abs(r0["pm_deg"] - pm_t) > 20.0, r0["pm_deg"]


def test_roll_pitch_path_unchanged():
    """tau = 0 (default): same call as before the change, identical numbers (frf_rate with and without the argument)."""
    t_c, u, t_d, d = synth(tau_plant=0.0)
    m = (t_c >= T0) & (t_c < T0 + NP * TP)
    dd = np.interp(t_c[m], t_d, d)
    a = G.frf_rate(t_c[m], dd, u[m], LINES, TP, NP, T0)
    b = G.frf_rate(t_c[m], dd, u[m], LINES, TP, NP, T0, 0.0)
    for x, y in zip(a, b):
        assert np.array_equal(x, y)
    r1 = G.score_cell(t_c, u, t_d, d, TP, NP, 800.0, 0.0)
    r2 = G.score_cell(t_c, u, t_d, d, TP, NP, 800.0, 0.0, tau=0.0)
    assert r1["pm_deg"] == r2["pm_deg"] and r1["gm_db"] == r2["gm_db"]


def test_find_g2():
    assert G.find_g2({}, "roll")[0] == 0.0 and G.find_g2({"MC_INDI_G2_Y": 27.0}, "pitch")[0] == 0.0
    assert G.find_g2({"MC_INDI_G2_Y": 27.0, "MC_INDI_G1_Y": 205.0}, "yaw")[0] == 27.0
    assert G.find_g2({}, "yaw", 27.0)[0] == 27.0
    for bad in ({}, {"MC_INDI_G2_Y": 0.0}):
        try:
            G.find_g2(bad, "yaw")
        except G.Refuse:
            continue
        raise AssertionError("find_g2 must refuse a yaw log without MC_INDI_G2_Y > 0")


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    only = sys.argv[1:]
    if only:
        tests = [t for t in tests if t.__name__ in only]
    bad = 0
    for fn in tests:
        try:
            fn()
            print(f"PASS {fn.__name__}")
        except Exception as e:  # noqa: BLE001
            bad += 1
            import traceback
            traceback.print_exc()
            print(f"FAIL {fn.__name__}: {type(e).__name__}: {e}")
    print(f"{len(tests) - bad}/{len(tests)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

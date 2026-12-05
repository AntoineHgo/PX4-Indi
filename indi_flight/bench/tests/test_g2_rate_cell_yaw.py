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


def Le(f, wc=WC):
    s = 2j * np.pi * np.asarray(f, float)
    return wc / s * np.exp(-s * TD)


def truth_margins():
    """Analytic PM [deg], DM [s], GM [dB] of Le on a dense grid."""
    f = np.logspace(-1, 2.3, 200001)
    L = Le(f)
    i = np.argmax(np.abs(L) < 1)
    pm = 180.0 + np.degrees(np.angle(L[i]))
    dm = np.radians(pm) / (2 * np.pi * f[i])
    j = np.argmax(np.unwrap(np.angle(L)) < -np.pi)
    return pm, dm, -20 * np.log10(abs(L[j])), f[i], f[j]


def synth(tau_plant=TAU, noise=0.0, seed=1, amp=0.01, wloop=WC, lines=LINES):
    """-> t_c, u, t_d, d (the csv ticks, same 800 Hz grid, window T0 .. T0 + NP Tp) for the known loop."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * np.pi, lines.size)
    t_c = np.arange(0, T0 + NP * TP + 1.0, 1.0 / FS)
    t_d = t_c.copy()      # same ticks as c: no interpolation error
    win = (t_d >= T0) & (t_d < T0 + NP * TP)
    d = np.zeros_like(t_d)
    u = np.zeros_like(t_c)
    wc = (t_c >= T0) & (t_c < T0 + NP * TP)
    Dk = amp * np.exp(1j * ph)
    Ue = -Le(lines, wloop) / (1 + Le(lines, wloop)) * Dk
    U = Ue / (1 + 2j * np.pi * lines * tau_plant)
    for f, dk, uk in zip(lines, Dk, U):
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


def corrupt(sim, lines_hz, amp, seed):
    """Add to the logged c a sinusoid at each given excited line whose phase changes per period (seed None: rotating by 2 pi/3 per period,
    coherence ~ 0 for a dominant amp; else random): the coherence across periods of that line drops, the other lines are untouched
    (known answer: the exact loop at the remaining lines)."""
    t_c, u, t_d, d = sim
    rng = np.random.default_rng(seed)
    u = u.copy()
    per = np.floor((t_c - T0) / TP).astype(int)
    for fl in lines_hz:
        ph = rng.uniform(0, 2 * np.pi, size=per.max() + 2) if seed is not None else 2 * np.pi / 3 * np.arange(per.max() + 2)
        u += amp * np.cos(2 * np.pi * fl * (t_c - T0) + ph[np.clip(per, 0, None)])
    return t_c, u, t_d, d


def _line(f):
    return int(np.argmin(np.abs(LINES - f)))


def _score(sim):
    return G.score_cell(*sim[:2], sim[2], sim[3], TP, NP, 800.0, 0.0, tau=TAU)


def _check_known_answer(r, kept):
    """Margins on the kept lines equal the same routine on the exact loop at those lines (noise-free synthesis)."""
    mg = K.margins(LINES[kept], Le(LINES[kept]))
    assert abs(r["pm_deg"] - mg["pm"]) < 0.05 and abs(r["dm_s"] - mg["dm"]) < 5e-4, (r["pm_deg"], mg["pm"], r["dm_s"], mg["dm"])


def test_low_coherence_line_in_decade_is_dropped_run_valid():
    """GATES G2 estimator / D-AUTO-B-G2ACCELZ: a line with 0.8 <= coherence < 0.9 within one decade of crossover (6 Hz) is DROPPED, the run
    stays valid and the margins are those of the kept lines. Case 1: 5 Hz (inside fc/sqrt10..fc sqrt10). Case 2: 31.6 Hz (inside the decade,
    outside the half decade: the yaw-cell situation of S336)."""
    for fl, amp, seed in ((5.0, 0.001, 8), (31.6, 0.004, 7)):
        i = _line(fl)
        r = _score(corrupt(synth(), [LINES[i]], amp, seed))
        co = r["coherence"]
        print(f"  {fl} Hz coh {r['coh_bins'][i]:.3f} dropped {co['dropped_hz']} kept {r['n_kept']}/{r['n_excited']} valid {r['valid']} PM {r['pm_deg']:.2f}")
        assert 0.8 <= r["coh_bins"][i] < 0.9, r["coh_bins"][i]
        assert co["n_dropped_near_crossover"] == 1 and abs(co["dropped_hz"][0] - LINES[i]) < 1e-6, co
        assert r["n_kept"] == LINES.size - 1 and r["valid"] and r["pass"], r["flags"]
        assert any("dropped" in f for f in r["flags"])
        kept = np.arange(LINES.size) != i
        _check_known_answer(r, kept)


def test_low_coherence_line_outside_decade_is_kept():
    """A line farther than one decade from every crossover is not touched by the 0.9 rule (kept with 0.8 <= coherence < 0.9). The delay loop
    crosses -180 deg every 1/(2 Td) = 26 Hz (Td 19 ms) and every crossing has its own decade, so a loop with Td = 1 ms is used (gain crossover
    6 Hz, decade 0.6..60 Hz, no phase crossing in the band) and the corrupted line sits at 0.3 Hz: outside the decade."""
    old = globals()["TD"]
    try:
        globals()["TD"] = 0.001
        lines = np.concatenate([[0.3], LINES])
        i = 0
        sim = synth(lines=lines)
        r = G.score_cell(*corrupt(sim, [0.3], 0.01, 7)[:2], sim[2], sim[3], TP, NP, 800.0, 0.0, fmin=0.2, tau=TAU)
        print(f"  0.3 Hz coh {r['coh_bins'][i]:.3f} crossovers {r['crossover_hz']} {r['phase_crossing_hz']} dropped {r['coherence']['dropped_hz']} "
              f"kept {r['n_kept']}/{r['n_excited']} valid {r['valid']} {r['flags']}")
        assert 0.8 <= r["coh_bins"][i] < 0.9, r["coh_bins"][i]
        assert r["coherence"]["n_dropped_near_crossover"] == 0 and r["n_kept"] == lines.size and r["valid"], (r["coherence"], r["flags"])
        j = int(np.argmin(np.abs(lines - 31.6)))                   # the same corruption inside the gain-crossover decade is dropped
        r = G.score_cell(*corrupt(sim, [lines[j]], 0.01, 7)[:2], sim[2], sim[3], TP, NP, 800.0, 0.0, fmin=0.2, tau=TAU)
        assert 0.8 <= r["coh_bins"][j] < 0.9 and r["coherence"]["n_dropped_near_crossover"] == 1 and r["valid"], (r["coh_bins"][j], r["coherence"], r["flags"])
    finally:
        globals()["TD"] = old


def test_fewer_than_two_lines_on_a_side_is_invalid():
    """Crossover 6 Hz, window 1.9..19 Hz: lines below it are 2, 2.5, 3.2, 4, 5 Hz. Corrupt four of them (coherence < 0.8, excluded) so one
    kept line is left below the crossover -> INVALID (re-fly) with the count flag, never a number. Same for the upper side."""
    for corr in ([2.5, 3.2, 4.0, 5.0], [8.0, 10.0, 12.6, 16.0]):
        idx = [_line(x) for x in corr]
        r = _score(corrupt(synth(), LINES[idx], 0.05, None))
        print(f"  corrupted {corr}: coh {np.round(np.array(r['coh_bins'])[idx], 2).tolist()} kept {r['n_kept']} valid {r['valid']} {r['flags']}")
        assert max(np.array(r["coh_bins"])[idx]) < 0.8
        assert not r["valid"] and not r["pass"]
        assert any("fewer than 2 coherent lines" in f for f in r["flags"]), r["flags"]


def test_roll_pitch_path_unchanged():
    """tau = 0 (roll / pitch): frf_rate with and without the argument gives identical numbers; score_cell requires tau explicitly."""
    t_c, u, t_d, d = synth(tau_plant=0.0)
    m = (t_c >= T0) & (t_c < T0 + NP * TP)
    dd = np.interp(t_c[m], t_d, d)
    a = G.frf_rate(t_c[m], dd, u[m], LINES, TP, NP, T0)
    b = G.frf_rate(t_c[m], dd, u[m], LINES, TP, NP, T0, 0.0)
    for x, y in zip(a, b):
        assert np.array_equal(x, y)
    r2 = G.score_cell(t_c, u, t_d, d, TP, NP, 800.0, 0.0, tau=0.0)
    assert r2["valid"] and r2["tau_spinup_s"] == 0.0
    try:                                                         # tau is required: no silent tau = 0 default
        G.score_cell(t_c, u, t_d, d, TP, NP, 800.0, 0.0)
    except TypeError:
        pass
    else:
        raise AssertionError("score_cell without tau must be a TypeError")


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


def test_g2_override_not_positive_refuses_for_yaw():
    """Key-2 MINOR (S336): --g2 <= 0 (or NaN) for yaw is refused (INVALID), never a silent score at U; score_run refuses g2 = 0 for yaw."""
    for bad in (0.0, -27.0, float("nan")):
        try:
            G.find_g2({"MC_INDI_G2_Y": 27.0}, "yaw", bad)
        except G.Refuse:
            continue
        raise AssertionError(f"find_g2 must refuse --g2 {bad} for yaw")
    assert G.find_g2({}, "roll", 0.0)[0] == 0.0 and G.find_g2({}, "yaw", 27.0)[0] == 27.0
    try:
        G.score_run({}, {}, None, None, "yaw", np.ones(3), 205.0, TP, NP, 800.0, 0.0, G.FMIN, G.FMAX, g2=0.0)
    except G.Refuse:
        pass
    else:
        raise AssertionError("score_run must refuse g2 = 0 for yaw")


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

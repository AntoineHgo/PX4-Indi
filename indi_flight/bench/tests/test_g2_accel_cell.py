#!/usr/bin/env python3
"""Self-test of bench/g2_accel_cell.py (S291, rewritten S295 for estimator D-G2ACC-EST). Run: python3 indi_flight/bench/tests/test_g2_accel_cell.py
Synthetic closed loops with the firmware structure B (a = T c + (1 - T) d, c = -F a, known L = F T), simulated on the 800 Hz
csv grid; d enters as a gz-world (ENU) force on disturbance.csv, c is logged at 100 Hz, a at 266.7 Hz (own timestamps, first-order
measurement filter on the logged a), so csv -> NED acceleration -> interpolation -> FRF -> L = -c (a - d)/(a (c - d)) -> margins
is exercised. Break-check record: results/p6s3_scorer_key2_s294/break_check.py (one textual mutation per test)."""
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import g2_accel_cell as G  # noqa: E402
import g2_key2_outer_s164 as K  # noqa: E402

TS = 1.0 / 800.0
MASS = 0.7            # kg, scales the csv force
T0 = 50.5             # window start [s]
NP = 5
TP = 20.0
FM = 30.0             # measurement filter on the logged a (first order), Hz
T_G = np.arange(T0 - 3.0, T0 + NP * TP + 6.0, TS)


def d_fun(t, Tp, amp, seed_ph=0.0):
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a = K.schroeder(Tp, amp=amp)
    out = np.zeros_like(t)
    for fi, p_ in zip(fk, ph):
        out += a * np.cos(2 * np.pi * fi * (t - T0) + p_ + seed_ph)
    return np.where((t >= T0) & (t < T0 + NP * Tp), out, 0.0)


def plant_T(f, f_in, m):
    """Discrete T(z) of the simulator: one-sample + m-sample delay, first-order lag f_in."""
    z = np.exp(2j * np.pi * np.asarray(f) * TS)
    al = np.exp(-2 * np.pi * f_in * TS)
    return (1 - al) * z ** (-1 - m) / (1 - al / z)


def law_F(f, kp, kv):
    """Discrete outer law of the simulator: c_k = -kv (kp p_k + v_k), p, v Euler-integrated from a."""
    z = np.exp(2j * np.pi * np.asarray(f) * TS)
    V = TS / z / (1 - 1 / z)
    return kv * (kp * V * V + V)


def true_margins(kp, kv, f_in, m, fg=None):
    fg = np.geomspace(0.2, 8.0, 20000) if fg is None else fg
    return K.margins(fg, law_F(fg, kp, kv) * plant_T(fg, f_in, m))


def simulate(kp, kv, f_in, m=16, amp=0.5, seed=1, noise_c=0.001, noise_a=0.003, proc=0.002, kv_law=None):
    """Structure B on the 800 Hz grid T_G: a = d + T (c - d) + w, c = -F a. Returns t_c, c (100 Hz), t_a, a_meas (266.7 Hz,
    first-order filtered at FM, noisy), d on T_G. kv_law != kv makes the logged c follow a different law than the gains say."""
    rng = np.random.default_rng(seed)
    N = len(T_G)
    d = d_fun(T_G, TP, amp)
    al = np.exp(-2 * np.pi * f_in * TS)
    be = np.exp(-2 * np.pi * FM * TS)
    e = np.zeros(N); y = np.zeros(N); a = np.zeros(N); c = np.zeros(N); am = np.zeros(N)
    p = v = 0.0
    kvl = kv if kv_law is None else kv_law
    w = proc * rng.standard_normal(N)
    for k in range(N):
        c[k] = -kvl * (kp * p + v)
        e[k] = c[k] - d[k]
        y[k] = al * (y[k - 1] if k else 0.0) + (1 - al) * (e[k - 1 - m] if k - 1 - m >= 0 else 0.0)
        a[k] = d[k] + y[k] + w[k]
        am[k] = be * (am[k - 1] if k else 0.0) + (1 - be) * a[k]
        p, v = p + TS * v, v + TS * a[k]
    ic, ia = np.arange(3, N, 8), np.arange(1, N, 3)
    return (T_G[ic], c[ic] + noise_c * rng.standard_normal(len(ic)), T_G[ia], am[ia] + noise_a * rng.standard_normal(len(ia)), d)


def csv_ned(d_ned_by_axis):
    """NED acceleration (per axis, on T_G) -> gz ENU force csv (fx = East = y, fy = North = x, fz = Up = -z) -> load_disturbance."""
    f_enu = np.column_stack([MASS * d_ned_by_axis["y"], MASS * d_ned_by_axis["x"], -MASS * d_ned_by_axis["z"]])
    with tempfile.TemporaryDirectory() as td:
        pth = os.path.join(td, "disturbance.csv")
        with open(pth, "w") as f:
            f.write("sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz\n")
            for ti, (fx, fy, fz) in zip(T_G, f_enu):
                f.write(f"{ti:.4f},{ti:.4f},{fx:.5f},{fy:.5f},{fz:.5f},0,0,0\n")
        return G.load_disturbance(pth, MASS)


def score(sim, kp, kv, scale=1.0, np_=NP, tp=TP, a_filter=(1, FM), run_flags=None, gains=True):
    t_c, c, t_a, a, d = sim
    t_d, d_ned = csv_ned({"x": np.zeros_like(d), "y": np.zeros_like(d), "z": d})
    return G.score_cell(t_c, c, t_d, scale * d_ned[:, 2], t_a, a, tp, np_, 800.0, gains=(kp, kv) if gains else None,
                        a_filter=a_filter, run_flags=run_flags)


PLANTS = [  # (name, kp, kv, inner lag Hz)
    ("z  inner  5 Hz", 1.0, 4.0, 5.0), ("z  inner 20 Hz", 1.0, 4.0, 20.0),
    ("xy inner  2 Hz", 1.2, 2.4, 2.0), ("xy inner 10 Hz", 1.2, 2.4, 10.0),
]


def test_frame_mapping():
    """gz ENU force -> NED: +fx(East) -> E, +fy(North) -> N, +fz(Up) -> -D."""
    ned = G.force_enu_to_ned(np.array([1., 0, 0]), np.array([0, 1., 0]), np.array([0, 0, 1.]))
    assert np.allclose(ned, [[0, 1, 0], [1, 0, 0], [0, 0, -1]]), ned


def test_status_field_absent_refused():
    try:
        G.commanded_accel({"indi_control_status": {"timestamp": np.array([1, 2])}}, {}, "status")
    except SystemExit as e:
        assert "no acceleration_setpoint" in str(e)
        return
    raise AssertionError("status source must refuse a log without the field")


def test_recon_law():
    p = np.array([[1., 0, -2]]); v = np.array([[0.5, 0, 0.1]])
    c = G.recon_accel(None, p, v, np.array([0., 0, -3]), np.zeros(3), np.zeros(3), [1.2, 1.2, 1.0], [2.4, 2.4, 4.0])
    # x: 2.4*(1.2*(0-1) - 0.5) = -4.08 ; z: 4*(1*(-3+2) - 0.1) = -4.4
    assert np.allclose(c, [[-4.08, 0.0, -4.4]]), c


# ---------------------------------------------------------------------------------------------- tests (S295)
DPM_MAX, DGM_MAX, DDM_REL = 0.5, 1.0, 0.05      # stated bounds: PM [deg], GM [dB], DM relative error


def test_structure_B_known_margins():
    """B1: a = T c + (1 - T) d with a first-order measurement filter on the logged a; the scorer returns the known PM / GM / DM
    (z and xy gains, inner lag 2-20 Hz, noise on c and a, process noise) within 0.5 deg / 1 dB / 5 % DM, valid, cross-check inside."""
    for name, kp, kv, fi in PLANTS:
        ra = true_margins(kp, kv, fi, 16)
        for seed in (1, 2):
            r = score(simulate(kp, kv, fi, seed=seed), kp, kv)
            assert r["valid"] and r["pass"], (name, seed, r["flags"])
            dpm, ddm = abs(r["pm_deg"] - ra["pm"]), abs(r["dm_s"] / ra["dm"] - 1)
            dgm = abs(r["plateau_gm_db"] - ra["pgm"])                       # plateau GM on the excited bins is the defined value here
            if not np.isnan(r["gm_db"]) and not np.isnan(ra["gm"]):
                dgm = max(dgm, abs(r["gm_db"] - ra["gm"]))
            print(f"  {name} seed {seed}: PM {r['pm_deg']:.2f} ({ra['pm']:.2f}) GM/pl {r['gm_db']:.2f}/{r['plateau_gm_db']:.2f} "
                  f"({ra['gm']:.2f}/{ra['pgm']:.2f}) DM {r['dm_s'] * 1e3:.1f} ({ra['dm'] * 1e3:.1f}) ms, xcheck {r['xcheck']['worst_mag_db']:.2f} dB "
                  f"{r['xcheck']['worst_phase_deg']:.1f} deg")
            assert dpm <= DPM_MAX and dgm <= DGM_MAX and ddm <= DDM_REL, (name, seed, dpm, dgm, ddm)


def test_old_key1_formula_would_fail():
    """The key 1 estimator L = -c/(c + d) on the same structure-B data finds no crossover (key 2 B1): documents why a is needed."""
    kp, kv, fi = 1.0, 4.0, 5.0
    t_c, c, t_a, a, d = simulate(kp, kv, fi)
    t_d, d_ned = csv_ned({"x": 0 * d, "y": 0 * d, "z": d})
    dc = np.interp(t_c, t_d, d_ned[:, 2])
    f, L, cx, cy = K.frf(t_c, dc, c + dc, c, TP)
    assert np.isnan(K.margins(f, L)["pm"]), "key 1 formula should not see a gain crossover on structure B"


def test_wrong_mass_or_force_scale_not_pass():
    """B2: the good loop scored with d x0.5 or sign flipped (mass too large by 2, wrong sign) must not PASS: the implied c -> a
    response exceeds |T| = 1.25. LIMIT (G2ACC_FIX.md): d x2 (mass too small by 2) is NOT detectable from c, a, d alone
    (c = -F a closes the loop identically for any scale); it is printed here, not asserted. The mass comes from disturbance.log."""
    kp, kv, fi = 1.0, 4.0, 5.0
    sim = simulate(kp, kv, fi)
    assert score(sim, kp, kv)["pass"]
    for scale in (0.5, -1.0, 0.25):
        r = score(sim, kp, kv, scale=scale)
        print(f"  scale {scale}: valid {r['valid']} pass {r['pass']} PM {r['pm_deg']:.1f} T_peak {r['T_peak']:.2f} {r['flags'][:1]}")
        assert not r["pass"] and not r["valid"], scale
    r2 = score(sim, kp, kv, scale=2.0)
    print(f"  scale 2.0 (documented limit): valid {r2['valid']} pass {r2['pass']} PM {r2['pm_deg']:.1f} vs true 63.9")


def test_no_gain_crossover_is_invalid():
    """B2: a loop whose |L| never exceeds 1 in the band has no gain crossover: INVALID with its flag, never a pass."""
    kp, kv, fi = 0.1, 0.1, 5.0
    r = score(simulate(kp, kv, fi, amp=1.5), kp, kv)
    assert np.isnan(r["pm_deg"]) and not r["valid"] and not r["pass"], r["flags"]
    assert any("no gain crossover" in f for f in r["flags"]), r["flags"]


def test_no_phase_crossover_rule():
    """B2: no phase crossover in band: GM reported '> X dB', accepted only with PM and DM and X >= 6 dB; X < 6 -> INVALID."""
    kp, kv, fi = 1.0, 4.0, 20.0                      # |L(8 Hz)| small, phase stays above -180: no phase crossing in 0.2-8 Hz
    sim = simulate(kp, kv, fi, m=0)
    ra = true_margins(kp, kv, fi, 0)
    assert np.isnan(ra["gm"])
    r = score(sim, kp, kv)
    assert np.isnan(r["gm_db"]) and r["gm_lower_bound_db"] >= 6.0 and not np.isnan(r["pm_deg"]), r
    assert r["valid"] and r["pass"] and any("no phase crossover" in f for f in r["flags"]), r["flags"]
    kv2 = 40.0                                         # |L(8 Hz)| about -2 dB: GM > 2 dB only, not established
    r2 = score(simulate(kp, kv2, fi, m=0), kp, kv2)
    assert np.isnan(r2["gm_db"]) and r2["gm_lower_bound_db"] < 6.0, r2["gm_lower_bound_db"]
    assert not r2["valid"] and not r2["pass"], r2["flags"]
    # the bound rule itself (not another flag of this high-gain run) must be what refuses it and sets the gm check False
    assert any("GM not established" in f for f in r2["flags"]) and r2["checks"]["gm"] is False, (r2["flags"], r2["checks"])
    assert r["checks"]["gm"] is True and r["checks"]["no_phase_crossover"] is True, r["checks"]


def test_fewer_than_three_periods_refused():
    """M1: np < 3 is refused (one scored period makes the cross-period coherence identically 1)."""
    sim = simulate(1.0, 4.0, 5.0)
    for n in (1, 2):
        try:
            score(sim, 1.0, 4.0, np_=n)
        except SystemExit as e:
            assert "NP" in str(e)
            continue
        raise AssertionError(f"np={n} must be refused")
    assert "pass" in score(sim, 1.0, 4.0, np_=3)                    # three periods are accepted by the rule (verdict decided by data)


def test_crosscheck_breach_is_invalid():
    """B1: logged c follows another law than the logged gains say (kv x1.5): -c/a departs from F -> INVALID, never a pass."""
    kp, kv, fi = 1.0, 4.0, 5.0
    sim = simulate(kp, kv, fi, kv_law=1.5 * kv)
    r = score(sim, kp, kv)
    assert not r["valid"] and not r["pass"] and any("cross-check" in f for f in r["flags"]), r["flags"]
    assert r["xcheck"]["worst_mag_db"] > 3.0                                  # 20 log10(1.5) = 3.5 dB
    r0 = score(sim, kp, 1.5 * kv)                                              # gains matching the data: valid
    assert r0["valid"], r0["flags"]
    assert not score(sim, kp, kv, gains=False)["valid"]                        # no gains -> cross-check impossible -> INVALID


def test_perbin_breach_with_margins_in_tolerance_is_valid_and_reported():
    """Q61 A: per-bin breach of 1.5 dB / 10 deg, but |dPM| <= 10 deg and |dGM| <= 3 dB -> valid, breach listed in flags and xcheck."""
    kp, kv, ki, kd = 1.2, 2.4, 0.4, 0.2
    t_c, c, t_a, a, d = simulate_pid(kp, kv, ki, kd, 2.0)
    t_d, d_ned = csv_ned({"x": np.zeros_like(d), "y": np.zeros_like(d), "z": d})
    r = G.score_cell(t_c, c, t_d, d_ned[:, 2], t_a, a, TP, NP, 800.0, gains=(kp, kv), a_filter=(1, FM))   # P-PI law vs PID data
    x = r["xcheck"]
    assert x["per_bin_breach"] and x["per_bin_breach_bins"] and x["worst_mag_db"] > G.XCHK_MAG_DB, x
    assert x["d_pm_deg"] <= 10.0 and x["d_gm_db"] <= 3.0, x
    assert r["valid"], r["flags"]
    assert any("per-bin breach: must be explained in ANOMALIES.md" in f for f in r["flags"]), r["flags"]


def test_margin_level_pm_difference_fails_crosscheck():
    """Q61 A: model law with kp x2 differs from the logged c by > 10 deg PM (GM within 3 dB) -> cross-check fails, INVALID."""
    sim = simulate(2.0, 4.0, 5.0)
    r = score(sim, 1.0, 4.0)
    x = r["xcheck"]
    assert x["d_pm_deg"] > 10.0 and x["d_gm_db"] <= 3.0, x
    assert not r["valid"] and any("margin level" in f for f in r["flags"]), r["flags"]


def _status(n=200, **over):
    t = 60.0 + np.arange(n) * 0.01
    st = {"timestamp": (t * 1e6).astype(np.uint64), "mode_active": np.ones(n, np.uint8), "setpoint_hold": np.zeros(n, np.uint8),
          "allocator_valid": np.ones(n, np.uint8), "saturated": np.zeros(n, np.uint8), "thrust_unachieved": np.zeros(n, np.uint8),
          "motor_rpm_stale_mask": np.zeros(n, np.uint8), "motor_rpm_frozen_mask": np.zeros(n, np.uint8)}
    st.update(over)
    ld = {"timestamp": np.array([1e6], np.uint64), "landed": np.array([0], np.uint8)}
    return {"indi_control_status": st, "vehicle_land_detected": ld}


def test_run_validity_conditions():
    """M2: each GATES G2 run-validity condition on the log makes run_validity() fail on its own; the clean log has none."""
    assert G.run_validity(_status(), 60.5, 61.5) == []
    n = 200
    half = np.r_[np.ones(n // 2, np.uint8), np.zeros(n - n // 2, np.uint8)]
    cases = {"mode_active": dict(mode_active=half), "setpoint_hold": dict(setpoint_hold=half), "allocator_valid": dict(allocator_valid=half),
             "saturated": dict(saturated=half), "thrust_unachieved": dict(thrust_unachieved=half),
             "motor_rpm_stale_mask": dict(motor_rpm_stale_mask=half), "motor_rpm_frozen_mask": dict(motor_rpm_frozen_mask=half)}
    for key, over in cases.items():
        bad = G.run_validity(_status(**over), 60.5, 61.5)
        assert any(key in b or key.replace("_", " ") in b for b in bad), (key, bad)
    dd = _status(); dd["vehicle_land_detected"] = {"timestamp": np.array([1e6, 60.9e6], np.uint64), "landed": np.array([0, 1], np.uint8)}
    assert any("landed" in b for b in G.run_validity(dd, 60.5, 61.5))                 # landed during the window
    dd["vehicle_land_detected"] = {"timestamp": np.array([1e6], np.uint64), "landed": np.array([1], np.uint8)}
    assert any("landed" in b for b in G.run_validity(dd, 60.5, 61.5))                 # landed held since before the window
    for missing in ("indi_control_status", "vehicle_land_detected"):
        dd = _status(); del dd[missing]
        assert G.run_validity(dd, 60.5, 61.5), missing                                # not checkable -> failure, not a silent pass
    # a sub-1 % saturation share is tolerated, a 5 % share is not
    sat = np.zeros(n, np.uint8); sat[:1] = 1
    assert G.run_validity(_status(saturated=sat), 60.0, 62.0) == []
    sat[:10] = 1
    assert G.run_validity(_status(saturated=sat), 60.0, 62.0)


def test_run_flags_and_periodicity_make_invalid():
    """M2: failures from run_validity() and a wrong Tp (periodicity residual) invalidate the score, whatever the margins say."""
    kp, kv, fi = 1.0, 4.0, 5.0
    sim = simulate(kp, kv, fi)
    r = score(sim, kp, kv, run_flags=["setpoint_hold true on 3/200 status samples in the window"])
    assert not r["valid"] and not r["pass"] and any("run validity" in f for f in r["flags"])
    r = score(sim, kp, kv, tp=TP * 0.93)
    assert r["periodicity_resid"] > 0.05 and not r["valid"] and not r["pass"], r["flags"]
    # a Tp wrong by 4 ms (0.02 %, about 3 csv ticks) is seen by the periodicity residual alone: all other checks still pass
    r = score(sim, kp, kv, tp=TP - 0.004)
    assert r["periodicity_resid"] > 0.05 and len(r["flags"]) == 1 and "not periodic" in r["flags"][0], r["flags"]
    assert not r["valid"] and not r["pass"], r["flags"]
    assert score(sim, kp, kv, tp=TP - 0.002)["valid"]                          # 2 ms (residual 0.04) is inside the 0.05 limit
    # c gap > 3 periods inside the window
    t_c, c, t_a, a, d = sim
    keep = ~((t_c > T0 + 30) & (t_c < T0 + 30.1))
    r = score((t_c[keep], c[keep], t_a, a, d), kp, kv)
    assert not r["valid"] and any("gap" in f for f in r["flags"]), r["flags"]


def test_accel_pipeline_rotation_and_filter():
    """a source: body specific force rotated with q (+ gravity) gives NED acceleration; yaw 90 deg and a tilt are handled."""
    n = 50
    t = (np.arange(n) * 3750 + 1000).astype(np.uint64)
    for q, f_b, want in (([1, 0, 0, 0], [0.0, 0.0, -9.80665], [0, 0, 0]),                    # hover, level
                         ([np.sqrt(.5), 0, 0, np.sqrt(.5)], [1.0, 0.0, -9.80665], [0, 1.0, 0]),  # yaw +90 deg: body x -> East
                         ([np.cos(.1), np.sin(.1), 0, 0], [0.0, 0.0, -9.80665 / np.cos(.2)], None)):  # roll 0.2 rad, thrust only
        dd = {"vehicle_acceleration": {"timestamp": t, "timestamp_sample": t, **{f"xyz[{i}]": np.full(n, f_b[i]) for i in range(3)}},
              "vehicle_attitude": {"timestamp": t, "timestamp_sample": t, **{f"q[{i}]": np.full(n, q[i]) for i in range(4)}}}
        _, a, info = G.accel_ned_from_log(dd)
        if want is not None:
            assert np.allclose(a[0], want, atol=1e-6), (q, a[0])
        else:
            assert abs(a[0][0]) < 1e-6 and abs(a[0][1] - 9.80665 * np.tan(0.2)) < 1e-4 and abs(a[0][2]) < 1e-6, a[0]   # roll right -> East
        assert 250 < info["a_rate_hz"] < 280
    r1 = G.filter_response(np.array([0.0, 30.0]), (1, 30.0)); r2 = G.filter_response(np.array([0.0, 30.0]), (2, 30.0))
    assert np.allclose(np.abs(r1), [1, 1 / np.sqrt(2)]) and np.allclose(np.abs(r2), [1, 1 / np.sqrt(2)])
    assert np.allclose(np.degrees(np.angle(r1)), [0, -45]) and np.allclose(np.degrees(np.angle(r2)), [0, -90]), (r1, r2)   # order 1 vs 2
    assert np.all(G.filter_response(np.array([1.0]), None) == 1.0)


def _run_dir(meta=None, log="mass 1.5 kg\n"):
    import json
    d = tempfile.mkdtemp()
    if meta is not None:
        json.dump(meta, open(os.path.join(d, "run.json"), "w"))
    if log is not None:
        open(os.path.join(d, "disturbance.log"), "w").write(log)
    return d


def test_flown_mass_guard():
    """Key-2 F1: a mass variant, a mass mismatch > 1 % or missing metadata make the cell INVALID; nominal is unchanged."""
    assert G.flown_mass_check(_run_dir({"model_variant": None}), 1.5) is None            # nominal, no variant
    assert G.flown_mass_check(_run_dir({}), 1.5) is None
    assert G.flown_mass_check(_run_dir({"model_variant": {"scale": {"tau": 2.0}}}), 1.5) is None   # other variant key
    assert "INVALID" in G.flown_mass_check(_run_dir({"model_variant": {"scale": {"mass": 1.3}}}), 1.5)
    assert "INVALID" in G.flown_mass_check(_run_dir({"model_variant": {"scale": {"mass": 1.3}}}), 1.95)  # never rescaled by the user either
    assert "INVALID" in G.flown_mass_check(_run_dir({}), 1.7)                            # --mass override off by > 1 %
    assert "INVALID" in G.flown_mass_check(_run_dir(None), 1.5)                          # run.json missing
    assert "INVALID" in G.flown_mass_check(_run_dir({}, log=None), 1.5)                  # disturbance.log missing
    assert "INVALID" in G.flown_mass_check(_run_dir({}, log="no mass here"), 1.5)


def _excited_hz():
    K.FMIN, K.FMAX = 0.2, 8.0
    return np.asarray(K.schroeder(TP, amp=0.5)[0])


def corrupt(sim, lines_hz, amp, seed=7):
    """Add to the logged a a sinusoid at each given excited bin whose phase is random per period: coherence across periods of
    that line drops, the other lines are untouched (known answer: the clean margins, minus that line)."""
    t_c, c, t_a, a, d = sim
    rng = np.random.default_rng(seed)
    a = a.copy()
    per = np.floor((t_a - T0) / TP).astype(int)
    for fl in lines_hz:
        ph = rng.uniform(0, 2 * np.pi, size=per.max() + 2)
        a += amp * np.cos(2 * np.pi * fl * (t_a - T0) + ph[np.clip(per, 0, None)])
    return t_c, c, t_a, a, d


def test_low_coherence_line_in_decade_is_dropped():
    """D-AUTO-B-G2ACCELZ / GATES G2 estimator: one excited line in the crossover decade with coherence < 0.9 is dropped, the run
    stays valid and the margins equal the known ones (kp 1, kv 4, inner 5 Hz: crossover ~0.7 Hz) within the stated bounds."""
    kp, kv, fi = 1.0, 4.0, 5.0
    ra = true_margins(kp, kv, fi, 16)
    clean = score(simulate(kp, kv, fi), kp, kv)
    fx = _excited_hz()
    fc = clean["crossover_hz"][0]
    fl = float(fx[np.argmin(np.abs(fx - 1.3 * fc))])             # one line just above the crossover
    r = score(corrupt(simulate(kp, kv, fi), [fl], 0.015), kp, kv)
    co = r["coherence"]
    print(f"  dropped {co['dropped_hz']} (coh {np.round(co['dropped_coherence'], 3).tolist()}), kept {r['n_kept']}/{r['n_excited']}, "
          f"PM {r['pm_deg']:.2f} ({ra['pm']:.2f}) GM {r['gm_db']:.2f} ({ra['gm']:.2f}) DM {r['dm_s'] * 1e3:.1f} ({ra['dm'] * 1e3:.1f}) ms")
    assert co["n_dropped_near_crossover"] == 1 and abs(co["dropped_hz"][0] - fl) < 1e-6 and co["dropped_coherence"][0] < 0.9, co
    assert r["n_kept"] == clean["n_kept"] - 1
    assert r["valid"] and r["pass"], r["flags"]
    assert abs(r["pm_deg"] - ra["pm"]) <= DPM_MAX and abs(r["gm_db"] - ra["gm"]) <= DGM_MAX
    assert abs(r["dm_s"] / ra["dm"] - 1) <= DDM_REL


def test_one_coherent_line_on_a_side_is_invalid():
    """Only 1 coherent line left below the crossover inside fc/sqrt10..fc*sqrt10 -> INVALID (re-fly), with the count flag."""
    kp, kv, fi = 1.0, 4.0, 5.0
    clean = score(simulate(kp, kv, fi), kp, kv)
    fx = _excited_hz()
    fc = clean["crossover_hz"][0]
    below = fx[(fx < fc) & (fx >= fc / 10 ** 0.5)]
    assert len(below) >= 3, below
    r = score(corrupt(simulate(kp, kv, fi), below[1:], 0.015), kp, kv)
    print(f"  corrupted {np.round(below[1:], 2).tolist()}, kept {r['n_kept']}/{r['n_excited']}, valid {r['valid']}, flags {r['flags']}")
    assert not r["valid"] and not r["pass"]
    assert any("fewer than 2 coherent lines" in f for f in r["flags"]), r["flags"]


# ---------------------------------------------------------------------------------------------- PID c source (S415)
FD = 5.0                                         # MPC_VELD_LP [Hz]


def simulate_pid(kp, kv, ki, kd, f_in, m=16, amp=0.5, seed=1, noise_c=0.001, noise_a=0.003, proc=0.002):
    """simulate() with the stock PID acceleration output c = -(kv (kp p + v) + ki int(kp p + v) + kd LP_fd(a))."""
    rng = np.random.default_rng(seed)
    N = len(T_G)
    d = d_fun(T_G, TP, 0.5 if amp is None else amp)
    al, be, ad = np.exp(-2 * np.pi * f_in * TS), np.exp(-2 * np.pi * FM * TS), np.exp(-2 * np.pi * FD * TS)
    y = np.zeros(N); a = np.zeros(N); c = np.zeros(N); e = np.zeros(N); am = np.zeros(N)
    p = v = ii = dl = 0.0
    w = proc * rng.standard_normal(N)
    for k in range(N):
        c[k] = -(kv * (kp * p + v) + ki * ii + kd * dl)
        e[k] = c[k] - d[k]
        y[k] = al * (y[k - 1] if k else 0.0) + (1 - al) * (e[k - 1 - m] if k - 1 - m >= 0 else 0.0)
        a[k] = d[k] + y[k] + w[k]
        am[k] = be * (am[k - 1] if k else 0.0) + (1 - be) * a[k]
        ii += TS * (kp * p + v)
        dl = ad * dl + (1 - ad) * a[k]
        p, v = p + TS * v, v + TS * a[k]
    ic, ia = np.arange(3, N, 8), np.arange(1, N, 3)
    return (T_G[ic], c[ic] + noise_c * rng.standard_normal(len(ic)), T_G[ia], am[ia] + noise_a * rng.standard_normal(len(ia)), d)


def law_F_pid(f, kp, kv, ki, kd):
    """Discrete PID law of simulate_pid (c = -F a), same Euler integrals as law_F."""
    z = np.exp(2j * np.pi * np.asarray(f) * TS)
    V = TS / z / (1 - 1 / z)
    ad = np.exp(-2 * np.pi * FD * TS)
    return kv * (kp * V * V + V) + ki * V * (kp * V * V + V) + kd * (1 - ad) / z / (1 - ad / z)


XCHK_TOL = 1.5


def test_pid_c_source_known_margins():
    """PID c source: a synthetic closed loop with c = the stock PID output (P, I, D with the 5 Hz D filter) has a known L = F_pid T;
    the scorer (c = vehicle_local_position_setpoint.acceleration) returns its PM / GM within the stated bounds, valid, cross-check
    against the PID law inside; the same log checked against the P-PI law (I, D left out) breaches the cross-check (INVALID)."""
    kp, kv, ki, kd = 1.2, 2.4, 0.4, 0.2
    for fi in (2.0, 10.0):
        fg = np.geomspace(0.2, 8.0, 20000)
        ra = K.margins(fg, law_F_pid(fg, kp, kv, ki, kd) * plant_T(fg, fi, 16))
        t_c, c, t_a, a, d = simulate_pid(kp, kv, ki, kd, fi)
        t_d, d_ned = csv_ned({"x": np.zeros_like(d), "y": np.zeros_like(d), "z": d})
        r = G.score_cell(t_c, c, t_d, d_ned[:, 2], t_a, a, TP, NP, 800.0, gains=(kp, kv, ki, kd, FD), a_filter=(1, FM))
        assert r["valid"], (fi, r["flags"])
        assert abs(r["pm_deg"] - ra["pm"]) < DPM_MAX, (fi, r["pm_deg"], ra["pm"])
        assert abs(r["gm_db"] - ra["gm"]) < DGM_MAX or np.isnan(ra["gm"]), (fi, r["gm_db"], ra["gm"])
        assert r["xcheck"]["worst_mag_db"] < XCHK_TOL and r["xcheck"]["worst_phase_deg"] < 10.0, r["xcheck"]
        bad = G.score_cell(t_c, c, t_d, d_ned[:, 2], t_a, a, TP, NP, 800.0, gains=(kp, kv), a_filter=(1, FM))
        # Q61 A: the P-PI-vs-PID mismatch is a per-bin breach (reported, must be explained); it is INVALID only if the margins differ
        assert bad["xcheck"]["per_bin_breach"] and any("per-bin breach" in x for x in bad["flags"]), bad["flags"]



def _pid_sp(n=1000, t_start=59.0, rate=100.0, sat_share=0.0, hover=0.137, drop=None, seed=3):
    """Synthetic vehicle_local_position_setpoint of a stock PID log: thrust = (acc - g e_z) hover / g (unsaturated PositionControl);
    the last sat_share of the samples have the thrust cut by 20 % (tilt / thrust limiting acting)."""
    g = 9.80665
    rng = np.random.default_rng(seed)
    acc = 0.5 * rng.standard_normal((n, 3))
    thr = (acc - np.array([0.0, 0.0, g])) * hover / g
    k = int(round(sat_share * n))
    if k:
        thr[n - k:] *= 0.8
    sp = {"timestamp": ((t_start + np.arange(n) / rate) * 1e6).astype(np.uint64)}
    for i in range(3):
        sp[f"acceleration[{i}]"], sp[f"thrust[{i}]"] = acc[:, i], thr[:, i]
    if drop:
        del sp[drop]
    return sp


def test_pid_saturation_check():
    """The PID path applies a saturation validity check equivalent to the INDI one (share <= SAT_SHARE_MAX in the window), from
    vehicle_local_position_setpoint thrust vs acceleration; a missing signal makes the cell invalid (never silently valid)."""
    def dd(sp):
        d = {"vehicle_status": {"timestamp": np.array([1e6], np.uint64), "nav_state": np.array([14], np.uint8)},
             "vehicle_land_detected": {"timestamp": np.array([1e6], np.uint64), "landed": np.array([0], np.uint8)}}
        if sp is not None:
            d["vehicle_local_position_setpoint"] = sp
        return d
    t0, t1 = 60.0, 65.0                                              # inside the 59 .. 69 s synthetic stream
    assert G.run_validity(dd(_pid_sp()), t0, t1, pid=True) == []
    assert G.run_validity(dd(_pid_sp(hover=0.2)), t0, t1, pid=True) == []                  # any hover thrust: ratio is hover free
    assert G.run_validity(dd(_pid_sp(sat_share=0.005)), t0, t1, pid=True) == []            # below SAT_SHARE_MAX in the window
    bad = G.run_validity(dd(_pid_sp(sat_share=0.4)), 65.5, 68.0, pid=True)                 # saturated throughout the window (from 65 s on)
    assert any("saturation share" in b for b in bad), bad
    for drop in ("thrust[2]", "acceleration[0]"):
        assert any("saturation not checkable" in b for b in G.run_validity(dd(_pid_sp(drop=drop)), t0, t1, pid=True)), drop
    assert any("saturation not checkable" in b for b in G.run_validity(dd(None), t0, t1, pid=True))
    assert any("saturation not checkable" in b for b in G.run_validity(dd(_pid_sp()), 100.0, 101.0, pid=True))   # no sample in window
    sp = _pid_sp(); sp["thrust[0]"][::50] = np.nan                                         # non-finite samples count as saturated
    assert any("saturation share" in b for b in G.run_validity(dd(sp), t0, t1, pid=True))
    # INDI path unchanged: no vehicle_local_position_setpoint needed
    assert G.run_validity(_status(), 60.5, 61.5, pid=False) == []


def test_pid_gain_mapping():
    """pid_gains() picks MPC_XY_* for x, y and MPC_Z_* for z, as (kp, kv, ki, kd, fd); a missing parameter gives None."""
    par = {"MPC_XY_P": 0.95, "MPC_Z_P": 1.1, "MPC_XY_VEL_P_ACC": 1.8, "MPC_Z_VEL_P_ACC": 4.0, "MPC_XY_VEL_I_ACC": 0.4,
           "MPC_Z_VEL_I_ACC": 2.0, "MPC_XY_VEL_D_ACC": 0.2, "MPC_Z_VEL_D_ACC": 0.0, "MPC_VELD_LP": 5.0}
    for ax in "xy":
        assert G.pid_gains(par, ax) == (0.95, 1.8, 0.4, 0.2, 5.0), ax
    assert G.pid_gains(par, "z") == (1.1, 4.0, 2.0, 0.0, 5.0)
    del par["MPC_XY_VEL_D_ACC"]
    assert G.pid_gains(par, "x") is None and G.pid_gains(par, "z") is not None


def test_pid_integral_term_is_scored():
    """A ki-dominant PID loop (leaving the I term out is 2.7 dB / 48 deg off in the 0.2..3 Hz cross-check, above the 1.5 dB / 10 deg tolerance):
    the cross-check with the right ki passes, with the I term left out it breaches; outer_law carries the I term exactly."""
    kp, kv, ki, kd, fi = 1.2, 2.4, 3.0, 0.2, 10.0
    t_c, c, t_a, a, d = simulate_pid(kp, kv, ki, kd, fi)
    t_d, d_ned = csv_ned({"x": np.zeros_like(d), "y": np.zeros_like(d), "z": d})
    r = G.score_cell(t_c, c, t_d, d_ned[:, 2], t_a, a, TP, NP, 800.0, gains=(kp, kv, ki, kd, FD), a_filter=(1, FM))
    assert r["xcheck"]["worst_mag_db"] < XCHK_TOL and r["xcheck"]["worst_phase_deg"] < 10.0, r["xcheck"]
    noi = G.score_cell(t_c, c, t_d, d_ned[:, 2], t_a, a, TP, NP, 800.0, gains=(kp, kv, 0.0, kd, FD), a_filter=(1, FM))
    assert not noi["valid"] and any("cross-check" in x for x in noi["flags"]), noi["flags"]
    f = np.array([0.1, 0.3, 1.0])
    s = 2j * np.pi * f
    assert np.allclose(G.outer_law(f, kp, kv, 0.0, ki, kd, FD), (kv + ki / s) * (kp + s) / s ** 2 + kd / (1 + s / (2 * np.pi * FD)))


def test_outer_law_veld_lp_guard():
    """MPC_VELD_LP <= 0 is the stock 'unfiltered D' (alpha = 1): F = (kv + ki/s)(kp + s)/s^2 + kd, finite; NaN fails loudly."""
    f = np.array([0.2, 1.0, 3.0])
    s = 2j * np.pi * f
    for fd in (0.0, -1.0):
        F = G.outer_law(f, 1.2, 2.4, 0.0, 0.4, 0.2, fd)
        assert np.all(np.isfinite(F)) and np.allclose(F, (2.4 + 0.4 / s) * (1.2 + s) / s ** 2 + 0.2), fd
    for bad in ({"fd": float("nan")}, {"ki": float("nan"), "fd": 5.0}):
        kw = {"ki": 0.4, "kd": 0.2, "fd": 5.0}; kw.update(bad)
        try:
            G.outer_law(f, 1.2, 2.4, 0.0, **kw)
        except SystemExit:
            continue
        raise AssertionError(f"NaN {bad} must fail loudly")


def test_pid_c_source_log_paths():
    """commanded_accel(pid) reads vehicle_local_position_setpoint.acceleration and refuses a log without it; run_validity(pid=True)
    needs nav_state 14 over the whole window (state in force at the start included), keeps the landed check, and does not need
    indi_control_status."""
    n = 50
    sp = {"timestamp": (np.arange(n) * 1e4).astype(np.uint64)}
    for i in range(3):
        sp[f"acceleration[{i}]"] = np.full(n, float(i + 1))
    t, c, info = G.commanded_accel({"vehicle_local_position_setpoint": sp}, {}, "pid")
    assert np.allclose(c, [[1, 2, 3]] * n) and info["c_source"] == "pid" and np.allclose(t, np.arange(n) * 0.01)
    try:
        G.commanded_accel({}, {}, "pid")
    except SystemExit as e:
        assert "vehicle_local_position_setpoint" in str(e)
    else:
        raise AssertionError("pid source must refuse a log without vehicle_local_position_setpoint")

    def dd(nav_t, nav):
        d = {"vehicle_local_position_setpoint": _pid_sp(), "vehicle_status": {"timestamp": np.array(nav_t, np.uint64), "nav_state": np.array(nav, np.uint8)},
             "vehicle_land_detected": {"timestamp": np.array([1e6], np.uint64), "landed": np.array([0], np.uint8)}}
        return d
    assert G.run_validity(dd([1e6], [14]), 60.5, 61.5, pid=True) == []                      # held since before the window
    assert G.run_validity(dd([1e6, 60.0e6], [4, 14]), 60.5, 61.5, pid=True) == []           # entered before the window
    assert G.run_validity(dd([1e6, 60.9e6], [14, 4]), 60.5, 61.5, pid=True)                 # left inside the window
    assert G.run_validity(dd([1e6, 61.0e6], [4, 14]), 60.5, 61.5, pid=True)                 # entered inside (state at start is 4)
    assert G.run_validity(dd([1e6], [23]), 60.5, 61.5, pid=True)                            # INDI mode is not the PID cell
    assert G.run_validity({"vehicle_land_detected": dd([1e6], [14])["vehicle_land_detected"]}, 60.5, 61.5, pid=True)  # no vehicle_status
    d = dd([1e6], [14]); d["vehicle_land_detected"] = {"timestamp": np.array([1e6], np.uint64), "landed": np.array([1], np.uint8)}
    assert any("landed" in b for b in G.run_validity(d, 60.5, 61.5, pid=True))
    assert G.run_validity(_status(), 60.5, 61.5, pid=False) == []                           # INDI path unchanged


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
            print(f"FAIL {fn.__name__}: {type(e).__name__}: {e}")
    print(f"{len(tests) - bad}/{len(tests)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Self-test (pure python + numpy, no gz) of the force_multisine profile of bench/disturbance.py (S293).
Run: python3 indi_flight/bench/tests/test_disturbance_multisine.py

What it checks: (1) the bins, phases and amplitudes equal the v1 outer-loop convention (g2_key2_outer_s164.schroeder);
(2) the generated force has energy only on the intended bins of an FFT over NP x Tp, per NED axis, with the amplitude and the
mass scaling right, and no force on the other two axes and no torque; (3) the NED -> gz ENU mapping (N = +y, E = +x,
D = -z) is the inverse of what g2_accel_cell.force_enu_to_ned applies, checked with a literal reference and through the
csv text format the injector writes; (4) the scorer g2_accel_cell.score_cell, fed the csv of this profile as d and a c from
a known loop, recovers the analytic margins on x, y and z; (5) the other profiles are untouched."""
import math
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import disturbance as D  # noqa: E402
import g2_accel_cell as G  # noqa: E402
import g2_key2_outer_s164 as K  # noqa: E402
import test_g2_accel_cell as T  # noqa: E402  (lagint, analytic_margins, FS: the synthetic loops of the scorer's own test)


class AF:                    # the profile only reads .mass
    def __init__(self, mass):
        self.mass = mass


def csv_rows(fn, af, dur, dt=1e-3):
    """What the injector writes: one row per clock tick while tp < dur, force with 5 decimals, then one zero row."""
    n = int(round(dur / dt))
    rows = [(k * dt, fn(k * dt, af)) for k in range(n)]
    rows = [(t, tuple(round(x, 5) for x in w)) for t, w in rows]
    rows.append((n * dt, (0.0,) * 6))
    return rows


def write_csv(path, rows, t0):
    with open(path, "w") as f:
        f.write("sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz\n")
        for tp, w in rows:
            f.write(f"{t0 + tp:.4f},{t0 + tp:.4f}," + ",".join(f"{x:.5f}" for x in w) + "\n")


def ref_accel(t, Tp, amp):
    """independent reference: the v1 function itself (K.schroeder), amp = rms."""
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a = K.schroeder(Tp, amp=amp)
    return sum(a * np.cos(2 * np.pi * fi * t + p_) for fi, p_ in zip(fk, ph))


# ---------------------------------------------------------------------------------------------- tests
def test_bins_phases_amplitude_equal_v1():
    for Tp in (10.0, 20.0, 15.0, 7.0):
        K.FMIN, K.FMAX = 0.2, 8.0
        fk, ph, a = K.schroeder(Tp, amp=1.0)
        m, f, p2, a1 = D.multisine_bins(Tp)
        assert np.allclose(f, fk) and np.allclose(p2, ph) and abs(a1 - a) < 1e-12, Tp
        # v1 rounds the log grid to integer bins, so the edge bins can sit up to half a bin outside 0.2..8 Hz unless Tp is a
        # multiple of 5 s (0.2 Tp, 8 Tp integer); the scorer keeps only 0.2..8 Hz
        assert 0.2 - 0.5 / Tp - 1e-9 <= min(f) and max(f) <= 8.0 + 0.5 / Tp + 1e-9 and np.allclose(np.array(m) / Tp, f)
        if Tp % 5 == 0:
            assert 0.2 - 1e-9 <= min(f) and max(f) <= 8.0 + 1e-9
    m10 = D.multisine_bins(10.0)[0]
    print(f"  Tp 10: {len(m10)} bins, {m10[0]}..{m10[-1]} (x 0.1 Hz); Tp 20: {len(D.multisine_bins(20.0)[0])} bins")


def test_spectrum_amplitude_and_axis_mapping():
    """FFT over NP x Tp of the generated force per axis: energy only on bins m*NP, amplitude amp*a1 per bin, force only on the
    right gz-world component, converted back to NED by the scorer's own mapping."""
    for axis in "xyz":
        for Tp, np_, amp, mass in ((D.MS_TP[axis], 5, 0.08, 2.0), (12.0, 4, 0.2, 0.7)):
            fn, dur, info = D.make_force_multisine(axis, Tp, np_, amp)
            assert abs(dur - np_ * Tp) < 1e-12
            fs = 100.0
            n = int(round(np_ * Tp * fs))
            t = np.arange(n) / fs
            w = np.array([fn(ti, AF(mass)) for ti in t])                      # [n, 6], gz world
            assert np.all(w[:, 3:] == 0.0), "torque must be zero"
            ned = G.force_enu_to_ned(w[:, 0], w[:, 1], w[:, 2]) / mass       # the scorer's mapping
            i = G.AXES[axis]
            others = [j for j in range(3) if j != i]
            assert np.max(np.abs(ned[:, others])) == 0.0, "force on an axis that was not asked"
            a = ned[:, i]
            assert np.allclose(a, ref_accel(t, Tp, amp), atol=1e-12), axis    # = the v1 multisine, same axis, same sign
            S = np.fft.rfft(a) / n * 2                                        # single-sided amplitude per FFT bin
            m, f, ph, a1 = D.multisine_bins(Tp)
            on = np.array(m) * np_                                            # bin spacing is 1/(np Tp)
            mask = np.zeros(len(S), bool); mask[on] = True
            assert np.allclose(np.abs(S[on]), amp * a1, rtol=1e-9), (axis, np.abs(S[on])[:3], amp * a1)
            assert np.max(np.abs(S[~mask])) < 1e-10 * amp, (axis, np.max(np.abs(S[~mask])))
            rms = float(np.sqrt(np.mean(a ** 2)))
            assert abs(rms - amp) < 1e-9 * amp + 1e-12, (axis, rms, amp)
            frc = float(np.sqrt(np.mean(w[:, :3] ** 2) * 3))                  # force rms over the one active component
            assert abs(frc - amp * mass) < 1e-9, (axis, frc, amp * mass)
            print(f"  axis {axis} Tp {Tp:g} np {np_} amp {amp} mass {mass}: {len(m)} bins x {np_} = FFT bins {on[0]}..{on[-1]}, "
                  f"a rms {rms:.5f}, crest {np.max(np.abs(a)) / rms:.2f}, off-bin max {np.max(np.abs(S[~mask])):.1e}")
            assert np.max(np.abs(a)) / rms < 4.5, "crest factor not bounded"


def test_enu_literal_mapping():
    """Literal reference, independent of g2_accel_cell: +North accel -> +fy, +East -> +fx, +Down -> -fz (gz Up positive)."""
    af = AF(1.5)
    for axis, comp, sgn in (("x", 1, 1.0), ("y", 0, 1.0), ("z", 2, -1.0)):
        fn, _, _ = D.make_force_multisine(axis, 10.0, 5, 0.08)
        t = 0.0
        a_ned = float(ref_accel(np.array([t]), 10.0, 0.08)[0])               # NED acceleration at t (non-zero at t = 0)
        assert abs(a_ned) > 1e-3
        w = fn(t, af)
        assert abs(w[comp] - sgn * af.mass * a_ned) < 1e-12, (axis, w, a_ned)
        assert all(w[j] == 0.0 for j in range(6) if j != comp), (axis, w)


def test_periodic_duration_and_defaults():
    af = AF(2.0)
    fn, dur, info = D.make_force_multisine("z")
    assert dur == 50.0 and info["Tp"] == 10.0 and info["np"] == 5 and info["amp_rms"] == 0.08
    assert D.make_force_multisine("x")[1] == 100.0 and D.make_force_multisine("y")[2]["Tp"] == 20.0
    assert D.PROFILES["force_multisine"][1] == 50.0
    for t in (0.0, 1.234, 7.0, 33.3):
        assert np.allclose(fn(t, af), fn(t + 10.0, af), atol=1e-9), t        # period Tp
    fn15, dur15, info15 = D.make_force_multisine("z", Tp=15.0, np_=4)
    assert dur15 == 60.0 and info15["bins"] != info["bins"]
    for bad in (dict(axis="w"), dict(Tp=0.0), dict(Tp=-1.0), dict(np_=1), dict(amp=0.0), dict(amp=float("nan"))):
        try:
            D.make_force_multisine(**{"axis": "z", **bad})
        except ValueError:
            continue
        raise AssertionError(f"{bad} must be refused")


def test_csv_text_has_the_applied_force():
    """The csv the injector writes (5 decimals) is the applied force; its spectrum is still on the intended bins and the
    5-decimal rounding noise is far below the excited amplitudes."""
    af = AF(2.0)
    fn, dur, info = D.make_force_multisine("y", 10.0, 3, 0.08)               # y: force on gz fx
    rows = csv_rows(fn, af, dur)
    with tempfile.TemporaryDirectory() as td:
        pth = os.path.join(td, "disturbance.csv")
        write_csv(pth, rows, 100.0)
        t_d, d_ned = G.load_disturbance(pth, af.mass)
        arr = np.loadtxt(pth, delimiter=",", skiprows=1)
    assert np.allclose(arr[:, 2], [r[1][0] for r in rows], atol=1e-9) and np.all(arr[:, 3:] == 0.0)
    assert np.all(d_ned[:, [0, 2]] == 0.0)
    n = int(round(dur / 1e-3))
    a = d_ned[:n, 1]
    S = np.abs(np.fft.rfft(a) / n * 2)
    m, f, ph, a1 = D.multisine_bins(10.0)
    on = np.array(m) * 3
    mask = np.zeros(len(S), bool); mask[on] = True
    assert S[on].min() > 0.9 * 0.08 * a1 and S[~mask].max() < 1e-4, (S[on].min(), S[~mask].max())
    print(f"  csv: on-bin min {S[on].min():.4f}, off-bin max {S[~mask].max():.1e} m/s^2 (5-decimal rounding)")


def run_loop(num, den, md, t, d, seed, noise=0.003, procnoise=0.01):
    """closed loop on the c grid: x = c + d + w, c = -L x (as test_g2_accel_cell.simulate, d given)."""
    rng = np.random.default_rng(seed)
    N = len(t)
    x = np.zeros(N); Lo = np.zeros(N); c = np.zeros(N)
    for k in range(N):
        s = 0.0
        for i, b in enumerate(num):
            if k - i - md >= 0:
                s += b * x[k - i - md]
        for j in range(1, len(den)):
            if k - j >= 0:
                s -= den[j] * Lo[k - j]
        Lo[k] = s; c[k] = -s
        x[k] = c[k] + d[k] + procnoise * rng.standard_normal()
    return c + noise * rng.standard_normal(N)


def end_to_end(axis, Tp, loop, scorer_tp):
    """profile -> csv text -> g2_accel_cell.load_disturbance -> known loop -> score_cell. Returns (est, analytic) margins."""
    mass, np_, amp, t0 = 1.9, 5, D.MS_AMP, 50.5
    fn, dur, _ = D.make_force_multisine(axis, Tp, np_, amp)
    with tempfile.TemporaryDirectory() as td:
        pth = os.path.join(td, "disturbance.csv")
        write_csv(pth, csv_rows(fn, AF(mass), dur), t0)
        t_d, d_ned = G.load_disturbance(pth, mass)
    i = G.AXES[axis]
    num, den, md = loop
    t = t0 - 2.0 + np.arange(int(round((np_ * Tp + 4.0) * T.FS))) / T.FS + 0.0037   # c grid, off the csv grid
    d = np.interp(t, t_d, d_ned[:, i], left=0.0, right=0.0)
    rs = [G.score_cell(t, run_loop(num, den, md, t, d, sd), t_d, d_ned[:, i], Tp=Tp if scorer_tp else None, np_=np_, rate_hz=800.0)
          for sd in (1, 2, 3)]
    med = lambda k: float(np.median([r[k] for r in rs]))  # noqa: E731
    est = {"pm": med("pm_deg"), "gm": med("gm_db"), "pgm": med("plateau_gm_db"), "dm": med("dm_s"), "valid": all(r["valid"] for r in rs),
           "flags": [f for r in rs for f in r["flags"]], "resid": max(r["periodicity_resid"] for r in rs)}
    return est, T.analytic_margins(num, den, md)


def check_margins(axis, Tp, loop, scorer_tp=True):
    est, ra = end_to_end(axis, Tp, loop, scorer_tp)
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, _, _ = K.schroeder(Tp)
    rb = K.margins(fk, K.analytic(loop[0], loop[1], loop[2], T.FS, fk))
    e_g = np.nanmin([est["gm"], est["pgm"]]) if not (np.isnan(est["gm"]) and np.isnan(est["pgm"])) else np.nan
    a_g = np.nanmin([ra["gm"], rb["pgm"]]) if not (np.isnan(ra["gm"]) and np.isnan(rb["pgm"])) else np.nan
    dpm = abs(est["pm"] - ra["pm"])
    dgm = 0 if (np.isnan(a_g) and (np.isnan(e_g) or e_g >= 20)) else abs(e_g - a_g)
    ddm = abs(est["dm"] - ra["dm"]) / ra["dm"]
    print(f"  axis {axis} Tp {Tp:g} (scorer Tp {'given' if scorer_tp else 'default'}): PM est {est['pm']:.2f} ana {ra['pm']:.2f} | "
          f"GM est {e_g:.2f} ana {a_g:.2f} | DM est {est['dm'] * 1e3:.1f} ana {ra['dm'] * 1e3:.1f} ms | resid {est['resid']:.3f} | "
          f"valid {est['valid']} {est['flags']}")
    # tolerance = the scorer's own self-test (test_g2_accel_cell): PM 1 deg, GM 0.5 dB, DM 5 %
    assert est["valid"] and dpm <= 1.0 and dgm <= 0.5 and ddm <= 0.05, (axis, dpm, dgm, ddm)


def test_scorer_recovers_known_margin_per_axis():
    check_margins("x", 20.0, T.lagint(6.0, 6.0, 4))
    check_margins("y", 20.0, T.lagint(3.0, 30.0, 1))
    check_margins("z", 10.0, T.lagint(8.0, 5.0, 3))


def test_scorer_default_tp_recovers_margin():
    """g2_accel_cell with no --Tp takes Tp = (last - first nonzero d)/NP: must still be accepted for this profile."""
    check_margins("z", 10.0, T.lagint(8.0, 5.0, 3), scorer_tp=False)


def test_other_profiles_untouched():
    af = D.load_airframe("quad5in")
    assert D.PROFILES["torque_steps"][0] is D.torque_steps and D.PROFILES["gust_x"][0] is D.gust_x
    assert D.PROFILES["payload_add"][0] is D.payload_add and D.PROFILES["gust_diag"][0] is D.gust_diag
    assert D.PROFILES["com_shift"][0] is D.com_shift
    assert D.PROFILES["torque_steps"][1] == D.TQ_DURATION and D.PROFILES["gust_x"][1] == D.GUST_DURATION
    assert D.payload_add(1.0, af)[2] == -D.PAYLOAD_FRAC * af.mass * D.GRAVITY
    assert sorted(D.PROFILES) == ["com_shift", "force_multisine", "gust_diag", "gust_x", "payload_add", "torque_multisine", "torque_steps"]


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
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

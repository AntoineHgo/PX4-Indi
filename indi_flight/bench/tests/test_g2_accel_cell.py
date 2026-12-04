#!/usr/bin/env python3
"""Self-test of bench/g2_accel_cell.py (S291). Run: python3 indi_flight/bench/tests/test_g2_accel_cell.py
Synthetic closed loops with known analytic margins; d enters as a gz-world (ENU) force on disturbance.csv, c is the
controller response on its own timestamps, so the whole path (csv -> NED acceleration -> interpolation -> FRF -> margins)
is exercised, including axis mapping (fx -> East, fy -> North, fz -> -Down), the mass scaling and the sign of c + d."""
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import g2_accel_cell as G  # noqa: E402
import g2_key2_outer_s164 as K  # noqa: E402

FS = 100.0            # c rate of the synthetic status stream
MASS = 0.7            # kg, scales the csv force
T0 = 50.5             # window start [s], deliberately off the 800 Hz csv grid
NP = 5


def lagint(Kg, p_hz, mdel):
    """L(z) = Kg Ts/(1-z^-1) * (1-a)/(1-a z^-1) z^-m  (integrator times unity-DC-gain lag), as in g2_key2_outer_s164."""
    Ts = 1 / FS
    a = np.exp(-2 * np.pi * p_hz * Ts)
    return [Kg * Ts * (1 - a)], np.convolve([1, -1], [1, -a]), mdel


def d_fun(t, Tp, amp, seed_ph=0):
    K.FMIN, K.FMAX = 0.2, 8.0
    fk, ph, a = K.schroeder(Tp, amp=amp)
    out = np.zeros_like(t)
    for fi, p_ in zip(fk, ph):
        out += a * np.cos(2 * np.pi * fi * (t - T0) + p_ + seed_ph)
    return np.where((t >= T0) & (t < T0 + NP * Tp), out, 0.0)


def simulate(num, den, md, Tp, amp, seed, noise=0.003, procnoise=0.01, ph0=0.0):
    """closed loop on the c grid: x = c + d + w, c = -L x. Returns t_c (own, jittery-free but off-grid), c (noisy), d at t_c."""
    rng = np.random.default_rng(seed)
    N = int(round((NP * Tp + 4.0) * FS))
    t = T0 - 2.0 + np.arange(N) / FS + 0.0037        # not aligned with the csv grid
    d = d_fun(t, Tp, amp, ph0)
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
    return t, c + noise * rng.standard_normal(N), x


def analytic_margins(num, den, md):
    fg = np.geomspace(0.2, 8.0, 20000)
    return K.margins(fg, K.analytic(num, den, md, FS, fg))


def write_csv(path, tg, f_enu):
    with open(path, "w") as f:
        f.write("sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz\n")
        for ti, (fx, fy, fz) in zip(tg, f_enu):
            f.write(f"{ti:.4f},{ti:.4f},{fx:.5f},{fy:.5f},{fz:.5f},0,0,0\n")


# ---------------------------------------------------------------------------------------------- tests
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


def test_three_axis_closed_loop():
    """Three independent loops with different known margins on N, E, D; csv force in gz ENU with a mass; each axis must come
    back with its own analytic PM/GM/DM (a swapped or sign-flipped axis fails)."""
    loops = {"x": (lagint(6.0, 6.0, 4), 20.0, 0.08),   # North  <- fy
             "y": (lagint(3.0, 30.0, 1), 20.0, 0.05),  # East   <- fx (different amplitude and phase per axis: a swapped axis is visible)
             "z": (lagint(8.0, 5.0, 3), 10.0, 0.08)}   # Down   <- -fz
    # per axis the window must not overlap the others' scoring: all share T0 but each axis is scored on its own nonzero d
    t_g = np.arange(T0 - 3.0, T0 + 100.0 + 6.0, 1 / 800.0)
    force = {}
    sims = {}
    for k, ((num, den, md), Tp, amp) in loops.items():
        PH = {"x": 0.0, "y": 1.3, "z": 2.1}
        sims[k] = [simulate(num, den, md, Tp, amp, seed=sd, ph0=PH[k]) for sd in (1, 2, 3)]   # 3 noise seeds, median compared
        t = sims[k][0][0]
        force[k] = MASS * d_fun(t_g, Tp, amp, PH[k])              # N [csv grid] along the NED axis
    # NED -> gz ENU csv: fx = East = y, fy = North = x, fz = Up = -z
    f_enu = np.column_stack([force["y"], force["x"], -force["z"]])
    with tempfile.TemporaryDirectory() as td:
        pth = os.path.join(td, "disturbance.csv")
        write_csv(pth, t_g, f_enu)
        t_d, d_ned = G.load_disturbance(pth, MASS)
    ok = True
    for k, ((num, den, md), Tp, amp) in loops.items():
        i = G.AXES[k]
        ra = analytic_margins(num, den, md)
        rs = [G.score_cell(t, c, t_d, d_ned[:, i], Tp=Tp, np_=NP, rate_hz=800.0, gt=(t_g, np.interp(t_g, t, x)))
              for (t, c, x) in sims[k]]   # gt: true acceleration = c + d
        med = lambda key: float(np.median([r[key] for r in rs]))  # noqa: E731
        r = {"pm_deg": med("pm_deg"), "gm_db": med("gm_db"), "plateau_gm_db": med("plateau_gm_db"), "dm_s": med("dm_s"),
             "valid": all(q["valid"] for q in rs), "flags": [f for q in rs for f in q["flags"]],
             "frame_check": {"median_re_a_over_x_below_1Hz": float(np.median([q["frame_check"]["median_re_a_over_x_below_1Hz"] for q in rs]))}}
        dpm = abs(r["pm_deg"] - ra["pm"]) if not (np.isnan(ra["pm"]) or np.isnan(r["pm_deg"])) else (0 if np.isnan(ra["pm"]) == np.isnan(r["pm_deg"]) else 99)
        e_g = np.nanmin([r["gm_db"], r["plateau_gm_db"]]) if not (np.isnan(r["gm_db"]) and np.isnan(r["plateau_gm_db"])) else np.nan
        fk, _, _ = K.schroeder(Tp)                            # plateau GM is defined on the excited bins (as in the key-2 self-test)
        rb = K.margins(fk, K.analytic(num, den, md, FS, fk))
        a_g = np.nanmin([ra["gm"], rb["pgm"]]) if not (np.isnan(ra["gm"]) and np.isnan(rb["pgm"])) else np.nan
        dgm = 0 if (np.isnan(a_g) and (np.isnan(e_g) or e_g >= 20)) else abs(e_g - a_g)
        ddm = abs(r["dm_s"] - ra["dm"]) / ra["dm"] if not np.isnan(ra["dm"]) else 0
        fc = r["frame_check"]["median_re_a_over_x_below_1Hz"]
        good = r["valid"] and dpm <= 1.0 and dgm <= 0.5 and ddm <= 0.05 and abs(fc - 1.0) < 0.2
        ok &= good
        print(f"  axis {k}: PM est {r['pm_deg']:.2f} ana {ra['pm']:.2f} | GM/pl est {e_g:.2f} ana {a_g:.2f} | "
              f"DM est {r['dm_s'] * 1e3:.1f} ana {ra['dm'] * 1e3:.1f} ms | frame {fc:.2f} | valid {r['valid']} {r['flags']} -> {'ok' if good else 'FAIL'}")
    assert ok, "a synthetic axis does not reproduce its analytic margins"


def test_mass_and_sign_matter():
    """The same series scored with the wrong mass (x2) or with d sign flipped must NOT reproduce the margins."""
    (num, den, md), Tp, amp = lagint(6.0, 6.0, 4), 20.0, 0.08
    t, c, x = simulate(num, den, md, Tp, amp, seed=5)
    t_g = np.arange(T0 - 3.0, T0 + 100.0 + 6.0, 1 / 800.0)
    d = d_fun(t_g, Tp, amp)
    ra = analytic_margins(num, den, md)
    good = G.score_cell(t, c, t_g, d, Tp=Tp, np_=NP)
    assert abs(good["pm_deg"] - ra["pm"]) <= 1.0
    for name, dd_ in (("mass x2", 2 * d), ("sign flipped", -d)):
        r = G.score_cell(t, c, t_g, dd_, Tp=Tp, np_=NP)
        if name == "mass x2":
            assert abs(r["pm_deg"] - ra["pm"]) > 3.0 or abs(np.nanmin([r["gm_db"], r["plateau_gm_db"]]) - ra["gm"]) > 1.0, name
        else:  # x = c + d' with d' = -d is not the plant input: the estimate must move
            assert abs(r["pm_deg"] - ra["pm"]) > 3.0 or abs(np.nanmin([r["gm_db"], r["plateau_gm_db"]]) - ra["gm"]) > 1.0, name


def test_decimated_c_not_scored():
    (num, den, md), Tp, amp = lagint(6.0, 6.0, 4), 20.0, 0.08
    t, c, x = simulate(num, den, md, Tp, amp, seed=5)
    t_g = np.arange(T0 - 3.0, T0 + 100.0 + 6.0, 1 / 800.0)
    r = G.score_cell(t[::10], c[::10], t_g, d_fun(t_g, Tp, amp), Tp=Tp, np_=NP)   # 10 Hz < 8 x 8 Hz
    assert not r["valid"] and not r["pass"]


def test_verdict_thresholds():
    """A loop with PM below 45 deg must not pass; a robust one must."""
    t_g = np.arange(T0 - 3.0, T0 + 100.0 + 6.0, 1 / 800.0)
    for (K_, p_, m_), want in ((lagint(3.0, 30.0, 1), True), (lagint(12.0, 6.0, 6), False)):
        t, c, x = simulate(K_, p_, m_, 20.0, 0.08, seed=2)
        r = G.score_cell(t, c, t_g, d_fun(t_g, 20.0, 0.08), Tp=20.0, np_=NP, rate_hz=800.0)
        ra = analytic_margins(K_, p_, m_)
        print(f"  verdict case PM ana {ra['pm']:.1f} est {r['pm_deg']:.1f} pass {r['pass']} valid {r['valid']} {r['flags']}")
        if want:
            assert r["pass"], r
        else:
            assert not r["pass"] and r["pm_deg"] < 45.0, r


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

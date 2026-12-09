"""Self-test of g2accel_plant.py (known plant -> known PM, known fit). Run: python3 test_g2accel_plant.py"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import g2accel_plant as P


def test_known_first_order_plant_pm():
    # L = Kv (Kp + s)/s^2 / (1 + s tau): PM = atan(wc/Kp) - atan(wc tau) at the root of |L| = 1
    Kp, Kv, tau = 1.2, 2.4, 0.25
    Lf = lambda w: P.outer_F(w, Kp, Kv) / (1 + 1j * w * tau)  # noqa: E731
    wg = np.geomspace(0.05, 200, 400000)
    wc = wg[np.flatnonzero(np.diff(np.sign(np.abs(Lf(wg)) - 1.0)))[0]]
    pm_ref = math.degrees(math.atan2(wc, Kp)) - math.degrees(math.atan(wc * tau))
    m = P.dense_margins(Lf)
    assert abs(m["pm"] - pm_ref) < 0.3 and abs(2 * np.pi * m["fc"] - wc) / wc < 0.01


def test_pure_delay_plant_dm():
    # T = exp(-s td): delay margin = PM / wc must come back as td * (PM/(wc td))... check PM = atan(wc/Kp) - wc td in degrees
    Kp, Kv, td = 1.2, 2.4, 0.1
    m = P.dense_margins(lambda w: P.outer_F(w, Kp, Kv) * np.exp(-1j * w * td))
    wc = 2 * np.pi * m["fc"]
    assert abs(m["pm"] - (math.degrees(math.atan2(wc, Kp)) - math.degrees(wc * td))) < 0.3


def test_first_order_fit_recovers_plant():
    f = np.geomspace(0.2, 3.0, 20)
    w = 2 * np.pi * f
    fit = P.fit_first_order(f, 0.93 * np.exp(-1j * w * 0.04) / (1 + 1j * w * 0.2))
    assert abs(fit["g"] - 0.93) < 0.01 and abs(fit["tau"] - 0.2) < 0.005 and abs(fit["td"] - 0.04) < 0.003


def test_extra_delay_fit_recovers_delay():
    f = np.geomspace(0.2, 3.0, 20)
    w = 2 * np.pi * f
    base = lambda ww: P.plant_T(ww, 6.5, 8.5, 0.033, inner=False)  # noqa: E731
    fe = P.fit_extra_delay(f, 0.97 * base(w) * np.exp(-1j * w * 0.03), base)
    assert abs(fe["delay"] - 0.03) < 0.002 and abs(fe["g"] - 0.97) < 0.005


def test_scorer_algebra_recovers_T_and_loop():
    # a = T c + (1 - T) d, c = -F a: the scorer's T_est and L must return T and F T
    w = 2 * np.pi * np.geomspace(0.2, 5, 25)
    T = 1 / (1 + 1j * w * 0.2)
    F = P.outer_F(w, 1.2, 2.4)
    Gad = (1 - T) / (1 + F * T)
    Gcd = -F * Gad
    assert np.allclose((Gad - 1) / (Gcd - 1), T) and np.allclose(P.G.loop_gain(Gcd, Gad), F * T) and np.allclose(-Gcd / Gad, F)


def test_structural_plant_properties():
    assert abs(abs(P.plant_T(np.array([0.06]), 6.5, 8.5, 0.033, inner=False)[0]) - 1.0) < 1e-3     # unit DC gain
    w = np.array([2 * np.pi * 0.4])
    fb = np.angle(P.plant_T(w, 6.5, 8.5, 0.033, ff=False, inner=False)[0])
    ff = np.angle(P.plant_T(w, 6.5, 8.5, 0.033, ff=True, inner=False)[0])
    assert fb < ff <= 0.0                       # the rate feed-forward removes most of the attitude-P lag
    # a faster attitude P (same K) lowers the feedback lag
    fb12 = np.angle(P.plant_T(w, 12.0, 8.5, 0.033, ff=False, inner=False)[0])
    assert fb12 > fb


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")

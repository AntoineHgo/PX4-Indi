"""Self-test of pid_outer_model.py: synthetic loops with known answers, then the model's own blocks vs closed forms.
Run: python3 test_pid_outer_model.py   (or pytest)"""
import math
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pid_outer_model as M


def _root(f, lo, hi):
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if (f(lo) > 0) == (f(mid) > 0):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def test_integrator_with_delay():
    # L = wc/s e^(-s d): |L| = 1 at wc, PM = 90 - wc d (deg), phase -180 at w = pi/(2 d) -> GM = 20 log10(pi/(2 d wc))
    wc, d = 10.0, 0.05
    m = M.margins(lambda w: wc / (1j * w) * np.exp(-1j * w * d), 0.01, 100.0, 8000)
    assert abs(m["pm"] - (90.0 - math.degrees(wc * d))) < 0.1
    assert abs(m["gm"] - 20 * math.log10(math.pi / (2 * d * wc))) < 0.1
    assert abs(m["fc"] - wc / 2 / math.pi) < 0.01
    assert abs(m["dm"] - math.radians(m["pm"]) / wc) < 1e-4


def test_third_order_gm():
    # L = k/(s (s+1)^2): phase -180 at w = 1, |L| = k/2 -> GM = 20 log10(2/k); PM from the |L| = 1 root
    k = 0.5
    Lf = lambda w: k / (1j * w * (1j * w + 1) ** 2)  # noqa: E731
    m = M.margins(Lf, 0.001, 100.0, 8000)
    assert abs(m["gm"] - 20 * math.log10(2 / k)) < 0.05
    wc = _root(lambda w: abs(Lf(w)) - 1, 1e-3, 0.99)
    assert abs(m["pm"] - (90 - 2 * math.degrees(math.atan(wc)))) < 0.1


def test_closed_loop_second_order():
    # L = k/(s(s+1)): T = k/(s^2 + s + k): zeta = 1/(2 sqrt k), peak |T| = 1/(2 zeta sqrt(1 - zeta^2)) at wn sqrt(1 - 2 zeta^2)
    k = 4.0
    z = 1 / (2 * math.sqrt(k))
    w = np.geomspace(0.01, 50, 20000)
    T = np.abs(M.closed_loop(lambda w: k / (1j * w * (1j * w + 1)), w))
    assert abs(T.max() - 1 / (2 * z * math.sqrt(1 - z * z))) < 1e-3
    assert abs(w[T.argmax()] - math.sqrt(k) * math.sqrt(1 - 2 * z * z)) < 0.01
    assert abs(T[0] - 1) < 1e-3


def test_acc_break_closed_forms():
    # Ideal velocity loop Lv = Kv/s: acc break L = Kv (Kp + s)/s^2, PM = atan(wc/Kp), wc^2 = (Kv^2 + sqrt(Kv^4 + 4 Kv^2 Kp^2))/2
    Kv, Kp = 2.0, 0.6
    Lv = lambda w: Kv / (1j * w)  # noqa: E731
    wc = math.sqrt((Kv ** 2 + math.sqrt(Kv ** 4 + 4 * Kv ** 2 * Kp ** 2)) / 2)
    m = M.margins(lambda w: M.L_acc(w, Lv(w), Kp), 0.001, 100.0, 8000)
    assert abs(m["pm"] - math.degrees(math.atan(wc / Kp))) < 0.1
    # position break of the same loop: Kp/s Kv/(s + Kv): PM = 90 - atan(wc/Kv)
    wp = _root(lambda w: abs(Kp / (1j * w) * Lv(w) / (1 + Lv(w))) - 1, 1e-3, 5.0)
    mp = M.margins(lambda w: M.L_pos(w, Lv(w), Kp), 0.001, 100.0, 8000)
    assert abs(mp["pm"] - (90 - math.degrees(math.atan(wp / Kv)))) < 0.1


def test_z_velocity_loop_matches_lag_delay_formula():
    # P-only z velocity loop: L = Kv e^(-s d)/(s (1 + s tau)): PM = 90 - atan(wc tau) - wc d
    p = M.get_params(MPC_Z_VEL_P_ACC=4.0, MPC_Z_VEL_I_ACC=0.0, MPC_Z_VEL_D_ACC=0.0)
    pl = dict(M.PLANT, TAU_R=0.033, EST_DELAY=0.0087)
    wc = _root(lambda w: abs(M.L_zvel(w, p, pl)) - 1, 0.1, 50.0)
    m = M.margins(lambda w: M.L_zvel(w, p, pl), 0.01, 100.0, 8000)
    assert abs(m["pm"] - (90 - math.degrees(math.atan(wc * 0.033) + wc * 0.0087))) < 0.1
    assert abs(m["fc"] - wc / 2 / math.pi) < 0.01
    # hover thrust 30 % too high in the controller scales the loop gain by the same factor
    p2 = dict(p, MPC_THR_HOVER=0.137 * 1.3)
    pl2 = dict(pl, HOVER_TRUE=0.137)
    assert abs(abs(M.L_zvel(np.array([1.0]), p2, pl2)[0]) / abs(M.L_zvel(np.array([1.0]), p, pl)[0]) - 1.3) < 1e-9


def test_rate_loop_and_cascade_sanity():
    p = M.get_params()
    r = M.evaluate(p, "roll")
    assert 40 < r["rate"]["pm"] < 60 and 5 < r["rate"]["fc"] < 9          # stock PID rate loop, as the model validates (+7 deg bias)
    assert r["att"]["fc"] < r["rate"]["fc"] and r["xyvel"]["fc"] < r["att"]["fc"] and r["xypos"]["fc"] < r["xyvel"]["fc"]
    assert abs(r["xyvel"]["fc"] - p["MPC_XY_VEL_P_ACC"] / 2 / math.pi) / (p["MPC_XY_VEL_P_ACC"] / 2 / math.pi) < 0.1  # Kv/s plant
    # closed-loop DC gain of the position loop is 1
    w = np.array([2 * math.pi * 0.001])
    T = M.closed_loop(lambda w: M.L_pos(w, M.L_xyvel(w, p, "roll"), p["MPC_XY_P"]), w)
    assert abs(abs(T[0]) - 1) < 0.01
    # more attitude P raises attitude crossover, rate K scales rate crossover
    assert M.evaluate(M.get_params(MC_ROLL_P=12.0), "roll")["att"]["fc"] > r["att"]["fc"]
    assert M.evaluate(M.get_params(MC_ROLLRATE_K=1.5), "roll")["rate"]["fc"] > r["rate"]["fc"]


def test_params_file():
    with tempfile.NamedTemporaryFile("w", suffix=".params", delete=False) as fh:
        fh.write("# c\nMPC_XY_P 0.6\nparam set MC_ROLL_P 9.5\nMPC_Z_VEL_P_ACC 5 # x\n")
    p = M.get_params(fh.name)
    os.unlink(fh.name)
    assert p["MPC_XY_P"] == 0.6 and p["MC_ROLL_P"] == 9.5 and p["MPC_Z_VEL_P_ACC"] == 5.0 and p["MPC_Z_P"] == 1.0


if __name__ == "__main__":
    n = 0
    for k, v in sorted(globals().items()):
        if k.startswith("test_"):
            v()
            n += 1
            print("ok", k)
    print("%d tests passed" % n)

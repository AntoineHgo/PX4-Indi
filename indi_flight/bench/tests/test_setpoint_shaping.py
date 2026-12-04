"""Self-test of setpoint_shaping (S302): peak |a| <= a_max, |jerk| <= limit, displacement = d (1 mm), end velocity 0,
position = integral of velocity (1 mm). Runs under pytest or `python3 test_setpoint_shaping.py`."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import setpoint_shaping as s  # noqa: E402

CASES = [(2.0, 1.0, 4.0, 4.0), (2.0, 1.0, 3.0, 4.0), (3.0, 3.0, 3.0, 4.0), (20.0, 5.0, 3.0, 4.0)]


def _check(d, V, a_max, jerk):
    p = s.Profile(d, V, a_max, jerk)
    n = int(round(p.duration / 0.0005))
    t = np.linspace(0, p.duration, 2 * n + 1)
    a, v, x = (np.array(c) for c in zip(*(p.at(float(ti)) for ti in t)))
    assert np.max(np.abs(a)) <= a_max + 1e-9, "accel"
    assert np.max(np.abs(np.diff(a) / np.diff(t))) <= jerk + 1e-6, "jerk"
    assert abs(x[-1] - d) < 1e-3, "displacement"
    assert abs(v[-1]) < 1e-9 and abs(p.at(p.duration + 1)[1]) == 0.0, "end velocity"
    assert np.max(v) <= V + 1e-9 and np.min(v) >= -1e-9, "speed"
    h = t[1] - t[0]
    simpson = np.concatenate([[0], np.cumsum((h / 3) * (v[0:-2:2] + 4 * v[1:-1:2] + v[2::2]))])  # at even indices
    assert np.max(np.abs(simpson - x[::2])) < 1e-3, "position != integral of velocity"
    return p


def test_cases():
    for c in CASES:
        _check(*c)


def test_expected_shapes():
    assert abs(_check(*CASES[0]).vp - 1.0) < 1e-9          # z step reaches 1 m/s
    assert _check(*CASES[2]).vp < 3.0                       # 3 m too short for 3 m/s with a 3 m/s^2 limit: peak reduced
    assert abs(_check(*CASES[3]).vp - 5.0) < 1e-9          # 20 m leg reaches 5 m/s


def test_rows():
    r, m = s.g52_rows()
    assert r[0].split()[1] == "pva" and len(r[0].split()) == 11
    r2, m2 = s.g53m_rows()
    assert len(m2["legs"]) == 4 and abs(float(r2[-1].split()[2])) < 1e-3


if __name__ == "__main__":
    test_cases(); test_expected_shapes(); test_rows()
    for c in CASES:
        p = s.Profile(*c); print(c, "peak %.4f duration %.4f s" % (p.vp, p.duration))
    print("OK")

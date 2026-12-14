"""Self-test of g3_cache / g3_figs core functions on constructed signals with known answers."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g3_cache as c  # noqa: E402
import g3_figs as f  # noqa: E402


def test_err_window_and_interp():
    # truth 800 Hz, setpoint 33.3 Hz ramp x = t; truth x = t + 0.1 (constant 0.1 m error) -> linear interp must give exactly 0.1
    tt = np.arange(0, 30, 1 / 800)
    zt = np.where(tt < 5, 0.0, -3.0)   # on the ground (z_rest = 0) for 5 s, then at 3 m
    pos = np.stack([tt + 0.1, np.zeros_like(tt), zt], 1)
    tsp = np.arange(0, 30, 0.03)
    sp = np.stack([tsp, np.zeros_like(tsp), np.full_like(tsp, -3.0)], 1)
    t, ex, ey, ez, cov = c.err_in_window(tt, pos, tsp, sp, [10.0, 20.0])
    assert abs(t[0]) < 1e-3 and abs(t[-1] - 10.0) < 1e-3 and cov == 1.0
    assert np.allclose(ex, 0.1, atol=1e-9) and np.allclose(ey, 0) and np.allclose(ez, 0, atol=1e-12)  # a ZOH would give up to 0.03 error
    # window beyond the setpoint end: truth samples excluded, coverage reflects it
    t, ex, ey, ez, cov = c.err_in_window(tt, pos, tsp[:-100], sp[:-100], [10.0, 29.0])
    assert 0.5 < cov < 0.9 and len(ex) < len(tt[(tt >= 10) & (tt <= 29)])


def _fake(rms_x, n=5, N=400):
    t = np.arange(N) * 0.05
    d = {"idx": np.arange(n), "t": [], "ex": [], "ey": [], "ez": []}
    for i in range(n):
        d["t"].append(t); d["ex"].append(rms_x * np.sqrt(2) * np.sin(2 * np.pi * t / 5 + i)); d["ey"].append(np.zeros(N)); d["ez"].append(np.full(N, 0.01))
    return d


def test_rms_and_band():
    d = _fake(0.3)
    r = f.rms_axes(d)
    assert np.allclose(r[:, 0], 0.3, rtol=0.02) and np.allclose(r[:, 1], 0) and np.allclose(r[:, 2], 0.01) and np.allclose(r[:, 3], 0.3, rtol=0.02)
    # constant-offset draws 0..10: median 5, 5-95 % band = 0.5 .. 9.5
    ts = [np.arange(0, 10, 0.05)] * 11
    es = [np.full(200, float(k)) for k in range(11)]
    g, med, lo, hi = f.band(ts, es)
    assert np.allclose(med, 5) and np.allclose(lo, 0.5) and np.allclose(hi, 9.5)
    x, y = f.ecdf([3, 1, 2, 4])
    assert list(x) == [1, 2, 3, 4] and list(y) == [0.25, 0.5, 0.75, 1.0]
    for k in ("t", "ex", "ey", "ez"):
        d[k][2] = np.zeros(0)
    assert f.scored(d).tolist() == [True, True, False, True, True] and np.isnan(f.rms_axes(d)[2]).all()


def test_pairing():
    a = {"run_index": 3, "sampler_seed": 9, "master_seed": 1, "gz_seed": 5, "kind": "lhs", "scenario": "s", "draw_factors": {"w": 1}, "stack": "indi"}
    b = dict(a, stack="pid")
    assert c.pairing_check(a, b, 3, 3) == []
    assert c.pairing_check(a, dict(b, draw_factors={"w": 2}), 3, 3) == ["draw_factors"]
    assert "sampler_seed" in c.pairing_check(a, dict(b, sampler_seed=8), 3, 3)
    assert c.pairing_check(a, b, 3, 4) == ["file index"]


def test_att_rate_effort_fault():
    # Euler round trip and yaw wrap: truth yaw +179 deg vs setpoint yaw -179 deg -> error +-2 deg, not 358
    def qz(a, ax=2):
        q = np.zeros(4); q[0] = np.cos(a / 2); q[1 + ax] = np.sin(a / 2); return q
    d = np.pi / 180
    n = 200
    tt = np.linspace(0, 1, n)
    qt = np.tile(qz(179 * d), (n, 1)); qs = np.tile(qz(-179 * d), (3, 1)); tsp = np.array([-0.1, 0.5, 1.1])
    e, ok = c.att_err(tt, qt, tsp, qs)
    assert ok.all() and np.allclose(e[:, 2], -2 * d, atol=1e-9) and np.allclose(e[:, :2], 0, atol=1e-9)
    # decimated ramp setpoint: roll truth = t, setpoint roll ramp sampled at 3 points -> linear interp gives zero error (ZOH would not)
    ang = lambda a: np.array([np.cos(a / 2), np.sin(a / 2), 0, 0])
    qt = np.stack([ang(t) for t in tt]); tsp = np.array([-0.1, 0.45, 1.1]); qs = np.stack([ang(t) for t in tsp])
    e, ok = c.att_err(tt, qt, tsp, qs)
    assert np.abs(e[:, 0]).max() < 2e-3, np.abs(e[:, 0]).max()   # chord vs arc only; ZOH would give 0.45 rad
    # rate: linear interp of a ramp setpoint
    v, ok = c.lin_onto(tt, np.array([0.0, 1.0]), np.array([[0.0], [2.0]]))
    assert np.allclose(v[:, 0], 2 * tt)
    # tilt from acceleration setpoint: a_x = g tan(10 deg) forward at yaw 0 -> pitch -10 deg (nose down for forward accel), roll 0
    g = 9.80665
    th = c.tilt_from_accsp(np.array([[g * np.tan(10 * d), 0, 0]]), np.array([0.0]))
    assert abs(th[0, 1] + 10 * d) < 1e-9 and abs(th[0, 0]) < 1e-9, th
    th = c.tilt_from_accsp(np.array([[0, g * np.tan(10 * d), 0]]), np.array([0.0]))   # east accel at yaw 0 -> roll +10 deg
    assert abs(th[0, 0] - 10 * d) < 1e-9
    th = c.tilt_from_accsp(np.array([[g * np.tan(10 * d), 0, 0]]), np.array([np.pi / 2]))   # heading east: north accel is a left-hand accel -> roll -10
    assert abs(th[0, 0] + 10 * d) < 1e-9
    # fault grouping: unscored counted per group
    gc = f.group_counts(np.array([1, 1, 0, 1, 0], bool), np.array([1, 0, 1, 0, 0], bool))
    assert gc[("fault", "n")] == 2 and gc[("fault", "unscored")] == 1 and gc[("nofault", "scored")] == 2 and gc[("nofault", "unscored")] == 1


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v(); print("ok", k)

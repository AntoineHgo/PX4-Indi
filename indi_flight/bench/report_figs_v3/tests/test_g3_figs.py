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


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v(); print("ok", k)

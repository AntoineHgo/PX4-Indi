#!/usr/bin/env python3
"""Self-test: PYTHONPATH=/tmp/f1_pydeps python3 indi_flight/bench/tests/test_f5_diag.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import f5_diag as F

t = np.arange(0, 10.0001, 0.01)
verr = np.tile([0.1, 0.0], (len(t), 1))
# integral = gain * v_err * time, unclamped
i = F.rebuild_integral(t, verr, np.zeros(len(t), bool), clamp=10.0)
assert abs(i[-1, 0] - 0.48 * 0.1 * 10) < 1e-6 and i[-1, 1] == 0
# clamp on the magnitude keeps the direction
i = F.rebuild_integral(t, np.tile([1.0, 1.0], (len(t), 1)), np.zeros(len(t), bool))
assert abs(np.hypot(*i[-1]) - 1.0) < 1e-9 and abs(i[-1, 0] - i[-1, 1]) < 1e-9
# frozen for the second half: state stops growing at the freeze
fr = t >= 5.0
i = F.rebuild_integral(t, verr, fr, clamp=10.0)
assert abs(i[-1, 0] - i[int(5 / 0.01) - 1, 0]) < 1e-9 and abs(i[-1, 0] - 0.24) < 0.01
# step model: clamp binds -> steady error (b - clamp) / (kp*kv); no clamp issue -> error returns to ~0
te, e = F.simulate_step(1.5, clamp=1.0, t_end=30.0, dt=0.004)
assert abs(abs(e[-1]) - 0.5 / (F.XY_P * F.XY_VP)) < 0.01
te, e = F.simulate_step(1.5, clamp=2.0, t_end=60.0, dt=0.004)
assert abs(e[-1]) < 0.01
pk, tp, lo = F.time_in_band(te, np.interp(te, [0, 1, 2, 3, 100], [0, 0.5, 0.2, 0.1, 0.0]))
assert abs(pk - 0.5) < 1e-3 and abs(tp - 1.0) < 0.01 and 1.6 < lo < 1.75
# 2 Hz line of 10 dps in a 4 s window is found with its rms
try:
    import scipy  # noqa: F401
    ts = np.arange(0, 12, 1 / 400)
    rows = F.line_series(ts, 10 * np.sin(2 * np.pi * 2.0 * ts) * 1.0 + 0.01 * np.random.default_rng(1).standard_normal(len(ts)))
    assert all(abs(r[1] - 2.0) < 0.3 and abs(r[3] - 10 / np.sqrt(2)) < 1.5 for r in rows), rows[:2]
except ImportError:
    print("scipy missing: line_series part skipped")
print("OK")

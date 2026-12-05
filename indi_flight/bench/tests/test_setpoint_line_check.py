"""Synthetic self-test: python3 indi_flight/bench/tests/test_setpoint_line_check.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import setpoint_line_check as s

rng = np.random.default_rng(0)
# setpoints at 33.3 Hz with jitter, held values
t = np.cumsum(0.03 + rng.normal(0, 1e-4, 1000)); v = np.repeat(rng.normal(size=500), 2)
st = s.sp_stats(t, {"x": v})
assert abs(st["rate_hz"] - 33.3) < 0.2 and 0.45 < st["changed_frac"]["x"] < 0.55, st
# motors at 800 Hz: 33.3 Hz line + noise, 4 channels
tm = np.arange(0, 20, 1 / 800); x = 0.01 * np.sin(2 * np.pi * 33.3 * tm)[:, None] + 1e-3 * rng.normal(size=(len(tm), 4))
f, psd, fp, rms, fs = s.line_peak(tm, x, (25, 45))
assert abs(fp - 33.3) < 0.3 and abs(rms - 0.01 / 2 ** .5) < 2e-3, (fp, rms)
assert s.relate(fp, 33.3, 800) and s.relate(66.6, 33.3, 800) and not s.relate(20.0, 33.3, 800)
print("OK")

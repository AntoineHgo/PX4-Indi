#!/usr/bin/env python3
"""Self-test of bench/g53_hold_check.py evaluate(): python3 indi_flight/bench/tests/test_g53_hold_check.py
Default nav_state 4 (old behaviour) and the optional nav_state argument (S299, INDI id 23)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g53_hold_check as C  # noqa: E402

t0 = 100.0
t = np.arange(90.0, 140.0, 0.01)
p = np.zeros((len(t), 3))
p[:, 0] = 0.1 * np.sin(2 * np.pi * (t - t0) / 5.0) * (t >= t0)  # amplitude 0.1 m -> rms ~0.07
p2 = p.copy(); p2[:, 0] *= 5.0  # amplitude 0.5 m -> rms ~0.35
pos, pos_bad = {"t": t, "p": p}, {"t": t, "p": p2}
nav4 = {"t": np.array([90.0]), "v": np.array([4])}
nav23 = {"t": np.array([90.0, 99.0]), "v": np.array([4, 23])}
nav_mix = {"t": np.array([90.0, 99.0, 120.0]), "v": np.array([4, 23, 4])}

r = C.evaluate(t0, nav4, pos); assert r["valid"] and r["passed"], r                 # old behaviour
r = C.evaluate(t0, nav4, pos_bad); assert r["valid"] and not r["passed"], r
r = C.evaluate(t0, nav23, pos); assert not r["valid"] and "need only 4" in r["invalid_reason"], r  # default refuses 23
r = C.evaluate(t0, nav23, pos, 23); assert r["valid"] and r["passed"], r             # new argument
r = C.evaluate(t0, nav23, pos_bad, 23); assert r["valid"] and not r["passed"], r
r = C.evaluate(t0, nav_mix, pos, 23); assert not r["valid"] and r["nav_states_in_window"] == [4, 23], r  # leaves INDI mid-window
print("OK")

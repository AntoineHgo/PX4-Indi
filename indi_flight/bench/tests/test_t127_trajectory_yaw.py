"""Synthetic known-answer check of t127_step_metrics_key.py --sp-source trajectory_setpoint (key 2, S343).

No ULog file: pyulog.ULog is replaced by a fake that serves numpy dicts. Run: python3 tests/test_t127_trajectory_yaw.py
(pytest also collects it).
"""
import json
import math
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.environ.get("K2_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import t127_step_metrics_key as K  # noqa: E402

US = 1e6
T0 = 1.0 * US          # t_window_start_us
T_ON = 3.0 * US        # step edge in the setpoint, 50 Hz grid hits it exactly
T_BACK = 7.0 * US
BASE = 160.0           # deg, 160 -> 205 crosses +-180 in the logged radians
ZETA, WN = 0.59, 8.0   # 2nd-order step response, overshoot exp(-pi z / sqrt(1 - z^2))
OS_EXPECT = math.exp(-math.pi * ZETA / math.sqrt(1 - ZETA ** 2)) * 100.0


class FakeData:
    def __init__(self, name, data):
        self.name, self.multi_id, self.data = name, 0, data


def quat_yaw(deg):
    h = np.radians(deg) / 2.0
    return {"q[0]": np.cos(h), "q[1]": 0 * h, "q[2]": 0 * h, "q[3]": np.sin(h)}


def resp(t_s):
    """unit step response (2nd order) from t = 3 s, 0 before."""
    t = np.maximum(t_s - 3.0, 0.0)
    wd = WN * math.sqrt(1 - ZETA ** 2)
    phi = math.acos(ZETA)
    return np.where(t_s < 3.0, 0.0, 1.0 - np.exp(-ZETA * WN * t) / math.sqrt(1 - ZETA ** 2) * np.sin(wd * t + phi))


def build(folder):
    t_sp = np.arange(0, 12.0, 0.02) * US
    sp_deg = BASE + 45.0 * ((t_sp >= T_ON) & (t_sp < T_BACK))
    yaw_rad = np.radians(((sp_deg + 180.0) % 360.0) - 180.0)
    yaw_rad[:25] = np.nan        # unset yaw
    yaw_rad[200:210] = np.nan    # gap inside the hold
    traj = {"timestamp": t_sp.astype(np.uint64), "yaw": yaw_rad}
    t_e = np.arange(0, 12.0, 1 / 400) * US
    y = BASE + 45.0 * resp(t_e / US)          # return step not modelled: window ends 50 ms before 7 s
    att = quat_yaw(y)
    att["timestamp"] = t_e.astype(np.uint64)
    gt = dict(att)
    topics = {"vehicle_attitude": att, "trajectory_setpoint": traj, "vehicle_attitude_groundtruth": gt}
    json.dump({"scenario": "step_yaw", "t_window_start_us": int(T0)}, open(os.path.join(folder, "run.json"), "w"))
    return topics


def test_key2_trajectory_yaw_source():
    with tempfile.TemporaryDirectory() as d:
        topics = build(d)

        class FakeULog:
            def __init__(self, path):
                self.data_list = [FakeData(n, v) for n, v in topics.items()]

        real, old = K.ULog, K.SP_SOURCE
        K.ULog = FakeULog
        try:
            K.SP_SOURCE = "trajectory_setpoint"
            rows, sp_max, axis, amp = K.process(d)
        finally:
            K.ULog, K.SP_SOURCE = real, old
        info = K.G2_INFO[d]
    assert axis == "yaw" and amp == 45.0
    assert info["t_on_us"] == int(T_ON)                                   # first sample at the 3.0 s edge
    assert abs(info["window_ms"] - (T_BACK - T_ON - 50_000) / 1e3) < 25  # return crossing - 50 ms (20 ms grid)
    assert abs(sp_max - 45.0) < 1e-6                                      # setpoint step 45 deg, no wrap jump
    g2 = {r[2]: r for r in rows}
    for lab in ("est_g2", "gt_g2"):
        assert abs(g2[lab][4] - OS_EXPECT) < 0.5, (lab, g2[lab][4], OS_EXPECT)   # overshoot, 400 Hz peak sampling


if __name__ == "__main__":
    test_key2_trajectory_yaw_source()
    print("PASS test_key2_trajectory_yaw_source, expected OS %.2f %%" % OS_EXPECT)

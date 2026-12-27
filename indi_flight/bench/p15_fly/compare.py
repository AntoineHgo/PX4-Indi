#!/usr/bin/env python3
"""Step metrics of P15 smoke ulgs. Usage: compare.py --group old=a.ulg,b.ulg --group new=c.ulg | --self-test
Needs numpy and pyulog. Window: INDI mode (nav_state 23); the step is the first x setpoint change > 1 m."""
import argparse
import numpy as np

KEYS = ["hold_std_x_m", "hold_std_y_m", "hold_std_z_m", "rise90_s", "overshoot_pct", "settle5_s", "end_error_m",
        "max_tilt_deg", "t_max_tilt_after_step_s", "alt_dev_m", "motor_at_limit_pct"]


def step_metrics(t, x, t_step, x0, x1):
    """rise to 90 %, overshoot in % of the step, last time outside +-5 % of the step (None: never reached/settled)"""
    after = t >= t_step
    t, r = t[after] - t_step, (x[after] - x0) / (x1 - x0)
    up = np.nonzero(r >= 0.9)[0]
    out = np.nonzero(np.abs(r - 1) > 0.05)[0]
    settle = 0.0 if not out.size else (None if out[-1] == len(t) - 1 else float(t[out[-1] + 1]))
    return (float(t[up[0]]) if up.size else None), float(max(0.0, r.max() - 1) * 100), settle


def metrics(path):
    from pyulog import ULog
    d = {e.name: e.data for e in ULog(path).data_list if e.multi_id == 0}
    vs, lp, sp, att, am = (d[k] for k in ("vehicle_status", "vehicle_local_position", "trajectory_setpoint",
                                          "vehicle_attitude", "actuator_motors"))
    ti = vs["timestamp"][vs["nav_state"] == 23]
    start = int(ti[0])
    left = vs["timestamp"][(vs["timestamp"] > start) & (vs["nav_state"] != 23)]
    stop = int(left[0]) if left.size else int(lp["timestamp"][-1])
    ins = (sp["timestamp"] >= start) & (sp["timestamp"] < stop)
    xs, ts = sp["position[0]"][ins], sp["timestamp"][ins]
    k = int(np.nonzero(np.abs(xs - xs[0]) > 1)[0][0])
    x0, x1, z1, y1 = float(xs[0]), float(xs[k]), float(sp["position[2]"][ins][k]), float(sp["position[1]"][ins][k])
    t_step = int(ts[k])
    w = (lp["timestamp"] >= start) & (lp["timestamp"] < stop)
    t = lp["timestamp"][w] * 1e-6
    hold = (lp["timestamp"] >= t_step - 7000000) & (lp["timestamp"] < t_step)
    rise, over, settle = step_metrics(t, lp["x"][w], t_step * 1e-6, x0, x1)
    aw = (att["timestamp"] >= start) & (att["timestamp"] < stop)
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (att["q[1]"] ** 2 + att["q[2]"] ** 2), -1, 1)))[aw]
    end = np.array([lp[a][w][-1] for a in ("x", "y", "z")])
    m = np.stack([am[f"control[{i}]"][(am["timestamp"] >= start) & (am["timestamp"] < stop)] for i in range(4)])
    vals = [float(np.std(lp[a][hold])) for a in ("x", "y", "z")] + [
        rise, over, settle, float(np.linalg.norm(end - [x1, y1, z1])), float(tilt.max()),
        float(att["timestamp"][aw][np.argmax(tilt)] - t_step) * 1e-6, float(np.abs(lp["z"][w] - z1).max()),
        float(((m >= 0.999) | (m <= 0.001)).any(axis=0).mean() * 100)]
    return dict(zip(KEYS, vals))


def self_test():
    t = np.arange(0, 10, 0.01)
    x = np.where(t < 1, 0.0, 3 * (1 - np.exp(-(t - 1))))  # first order, tau 1 s
    rise, over, settle = step_metrics(t, x, 1.0, 0.0, 3.0)
    assert abs(rise - np.log(10)) < 0.02 and over == 0 and abs(settle - np.log(20)) < 0.02, (rise, over, settle)
    rise, over, settle = step_metrics(t, np.where(t < 1, 0.0, 3.6), 1.0, 0.0, 3.0)
    assert rise == 0 and abs(over - 20) < 1e-9 and settle is None, (rise, over, settle)
    assert step_metrics(t, np.zeros_like(t), 1.0, 0.0, -3.0) == (None, 0.0, None)
    print("self-test OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", action="append", default=[], metavar="NAME=ulg,ulg")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    groups = {n: [metrics(p) for p in ps.split(",")] for n, ps in (g.split("=", 1) for g in a.group)}
    print("| metric | " + " | ".join(f"{n} (n={len(r)})" for n, r in groups.items()) + " |")
    print("|---" * (len(groups) + 1) + "|")
    for k in KEYS:
        cells = []
        for r in groups.values():
            v = [x[k] for x in r if x[k] is not None]
            miss = f" ({len(r) - len(v)} never)" if len(v) < len(r) else ""
            cells.append(f"{np.mean(v):.3g} [{min(v):.3g}, {max(v):.3g}]{miss}" if v else "never")
        print(f"| {k} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()

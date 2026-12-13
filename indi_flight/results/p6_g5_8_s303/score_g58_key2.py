#!/usr/bin/env python3
"""G5.8 RC / data-link loss metric, independent second key (written without reading key 1).

Usage:
  score_g58_key2.py RUN_DIR --variant rc|link [--fault-time S] [--json OUT]
  score_g58_key2.py --selftest

Definitions (all times are the firmware / ulog clock in seconds; the driver's sim_t is the same lockstep clock):
  fault time Tf       driver.log line "fault <variant>:"  sim_t (first token), unless --fault-time is given.
  pre-condition       last vehicle_status sample at or before Tf has nav_state == 23.
  exit time Te        first vehicle_status sample with t >= Tf and nav_state != 23; the time used is
                      nav_state_timestamp (when the commander changed state), falling back to timestamp.
  deadline (ref)      link: COM_DL_LOSS_T + timestamp of the last telemetry_status sample with
                            heartbeat_type_gcs == 1 before the first hb==0 sample after Tf (any instance that ever shows hb==1).
                      rc  : COM_RC_LOSS_T + timestamp of the last manual_control_setpoint sample with valid == 1 before
                            the first valid == 0 sample after Tf.  (Commander compares hrt_elapsed(setpoint.timestamp),
                            see rcAndDataLinkCheck.cpp, so .timestamp, not .timestamp_sample.)
  PRIMARY             the flag-derived deadline (firmware's own statement); the log-sample deadline is reported as a
                      cross-check because the log decimates its source topics.
  deadline (flag)     rise time of failsafe_flags.gcs_connection_lost / manual_control_signal_lost after Tf (flag rise =
                      reference + timeout as evaluated by the commander).  Native (on-change) rate; immune to the log
                      decimation of telemetry_status (1 s) and manual_control_setpoint (~0.2 s).
  exit lag            Te - deadline.   Criterion 1: lag <= 1.0 s.
  excursion           max over sim_ground_truth samples in [Tf, Te+3] (plus the interpolated end points) of the horizontal
                      distance (x,y) to the position interpolated at Tf.   Criterion 2: <= 1.0 m.
  loss of control     in the same window: max tilt (sim_ground_truth quaternion) > 60 deg, or altitude loss
                      max(z - z(Tf)) > 1.0 m (z is NED down).   Criterion 3: neither.
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np

NAV_INDI = 23
EXIT_LAG_MAX = 1.0
EXC_MAX = 1.0
POST_S = 3.0
TILT_MAX_DEG = 60.0
ALT_LOSS_MAX = 1.0


def rises(t, v, after):
    """Times of 0->1 edges of v at or after `after` (a 1 at the first sample counts as a rise only if t>=after)."""
    out = []
    for i in range(len(t)):
        prev = v[i - 1] if i > 0 else 0
        if v[i] and not prev and t[i] >= after:
            out.append(float(t[i]))
    return out


def last_valid_before_loss(t, ok, tf):
    """timestamp of last sample with ok==1 preceding the first ok==0 sample at t>=tf."""
    idx = np.where((t >= tf) & (~ok.astype(bool)))[0]
    if len(idx) == 0:
        return None
    i = idx[0]
    j = np.where(ok[:i].astype(bool))[0]
    return float(t[j[-1]]) if len(j) else None


def score(d, variant, tf, p):
    """d: dict of numpy arrays (seconds). Returns dict of results."""
    r = {"variant": variant, "t_fault": tf}
    vs = d["vs_t"]
    nav = d["vs_nav"]
    k0 = np.where(vs <= tf)[0]
    r["nav_at_fault"] = int(nav[k0[-1]]) if len(k0) else None
    ex = np.where((vs >= tf) & (nav != NAV_INDI))[0]
    if len(ex) == 0:
        r["t_exit"] = None
    else:
        r["t_exit"] = float(d["vs_nav_t"][ex[0]])
    # deadlines
    if variant == "link":
        timeout = p["dl_loss"]
        last = None
        for t, hb in d["tel"]:
            if hb.max() < 1:
                continue
            c = last_valid_before_loss(t, hb, tf)
            if c is not None:
                last = c if last is None else max(last, c)
        r["last_ref_sample"] = last
        r["deadline_log"] = None if last is None else last + timeout
        fr = rises(d["fs_t"], d["fs_dl"], tf - 1.0)
        r["flag_rise"] = fr[0] if fr else None
    else:
        timeout = p["rc_loss"]
        last = last_valid_before_loss(d["mc_t"], d["mc_valid"], tf)
        r["last_ref_sample"] = last
        r["deadline_log"] = None if last is None else last + timeout
        idx = np.where((d["mc_t"] >= tf) & (d["mc_valid"] == 0))[0]
        if len(idx) and np.any(d["mc_valid"][:idx[0]] == 1):
            j = np.where(d["mc_valid"][:idx[0]] == 1)[0][-1]
            r["last_input_stamp"] = float(d["mc_ts"][j])      # timestamp_sample: the RC input's own stamp
            r["lag_inputstamp"] = None if r["t_exit"] is None else r["t_exit"] - (r["last_input_stamp"] + timeout)
        fr = rises(d["fs_t"], d["fs_rc"], tf - 1.0)
        r["flag_rise"] = fr[0] if fr else None
    r["timeout"] = timeout
    r["deadline_flag"] = r["flag_rise"]   # reference + timeout, by firmware's own evaluation
    r["last_ref_flag"] = None if r["flag_rise"] is None else r["flag_rise"] - timeout
    for k in ("log", "flag"):
        dl = r["deadline_" + k]
        r["lag_" + k] = None if (dl is None or r["t_exit"] is None) else r["t_exit"] - dl
    # window metrics
    if r["t_exit"] is None:
        te = float(d["gt_t"][-1])
        r["exit_missing"] = True
    else:
        te = r["t_exit"] + POST_S
    gt = d["gt_t"]
    m = (gt >= tf) & (gt <= te)
    x0 = float(np.interp(tf, gt, d["gt_x"]))
    y0 = float(np.interp(tf, gt, d["gt_y"]))
    z0 = float(np.interp(tf, gt, d["gt_z"]))
    xs = np.concatenate(([x0], d["gt_x"][m], [np.interp(te, gt, d["gt_x"])]))
    ys = np.concatenate(([y0], d["gt_y"][m], [np.interp(te, gt, d["gt_y"])]))
    zs = np.concatenate(([z0], d["gt_z"][m], [np.interp(te, gt, d["gt_z"])]))
    r["window"] = [tf, te]
    r["excursion"] = float(np.max(np.hypot(xs - x0, ys - y0)))
    q = np.stack([d["gt_q"][i][m] for i in range(4)], 1)
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    # body z axis down component: R33 = 1 - 2(qx^2+qy^2)
    c = np.clip(1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2), -1, 1)
    r["max_tilt_deg"] = float(np.degrees(np.max(np.arccos(c)))) if len(c) else 0.0
    r["alt_loss"] = float(np.max(zs - z0))
    r["c1_pass"] = {k: (r["lag_" + k] is not None and r["lag_" + k] <= EXIT_LAG_MAX) for k in ("log", "flag")}
    r["c2_pass"] = r["excursion"] <= EXC_MAX
    r["c3_pass"] = (r["max_tilt_deg"] <= TILT_MAX_DEG) and (r["alt_loss"] <= ALT_LOSS_MAX)
    r["nav_pre_ok"] = r["nav_at_fault"] == NAV_INDI
    r["verdict_primary"] = "flag"
    r["verdict"] = {k: bool(r["c1_pass"][k] and r["c2_pass"] and r["c3_pass"] and r["nav_pre_ok"]) for k in ("log", "flag")}
    return r


def load(run, variant):
    from pyulog import ULog
    names = ["vehicle_status", "telemetry_status", "failsafe_flags", "manual_control_setpoint", "sim_ground_truth"]
    u = ULog(os.path.join(run, "flight.ulg"), message_name_filter_list=names)
    g = lambda n: [x for x in u.data_list if x.name == n]
    s = 1e-6
    vs = g("vehicle_status")[0].data
    d = {"vs_t": vs["timestamp"] * s, "vs_nav": vs["nav_state"],
         "vs_nav_t": np.where(vs["nav_state_timestamp"] > 0, vs["nav_state_timestamp"], vs["timestamp"]) * s}
    d["tel"] = [(x.data["timestamp"] * s, x.data["heartbeat_type_gcs"].astype(int)) for x in g("telemetry_status")]
    f = g("failsafe_flags")[0].data
    d["fs_t"] = f["timestamp"] * s
    d["fs_dl"] = f["gcs_connection_lost"].astype(int)
    d["fs_rc"] = f["manual_control_signal_lost"].astype(int)
    m = g("manual_control_setpoint")[0].data
    d["mc_t"] = m["timestamp"] * s
    d["mc_valid"] = m["valid"].astype(int)
    d["mc_ts"] = m["timestamp_sample"] * s
    sg = g("sim_ground_truth")[0].data
    d["gt_t"] = sg["timestamp"] * s
    d["gt_x"], d["gt_y"], d["gt_z"] = sg["x"].astype(float), sg["y"].astype(float), sg["z"].astype(float)
    d["gt_q"] = [sg["q[%d]" % i].astype(float) for i in range(4)]
    # parameter values in force at the fault: initial values overridden by in-flight changes (timestamps < tf)
    P = dict(u.initial_parameters)
    chg = [(t * s, n, v) for t, n, v in u.changed_parameters]
    return d, P, chg


def fault_time(run, variant):
    pat = re.compile(r"sim_t=([0-9.]+).*\bfault " + variant + r":")
    with open(os.path.join(run, "driver.log")) as fh:
        for ln in fh:
            mm = pat.search(ln)
            if mm:
                return float(mm.group(1))
    raise SystemExit("no fault line for %s in driver.log" % variant)


# ----------------------------------------------------------------------------------------------------------------
def synth(variant, tf=50.0, exit_lag=0.5, drift=0.0, tilt_deg=0.0, tilt_t=None, sink=0.0, sink_t=None):
    """Synthetic run with a known answer.  Reference sample at tf-0.4 (valid / hb==1), deadline = ref + timeout."""
    timeout = 3.0 if variant == "link" else 0.5
    ref = tf - 0.4
    dead = ref + timeout
    te = dead + exit_lag
    gt = np.arange(0, 100, 0.005)
    x = np.where(gt > tf, drift * (gt - tf), 0.0)       # horizontal drift in m/s from the fault on
    y = np.zeros_like(gt)
    z = -3.0 + np.zeros_like(gt)
    if sink_t is not None:
        z = z + np.where(gt >= sink_t, sink, 0.0)
    ang = np.zeros_like(gt)
    if tilt_t is not None:
        ang = np.where((gt >= tilt_t) & (gt < tilt_t + 0.1), math.radians(tilt_deg), 0.0)
    q = [np.cos(ang / 2), np.sin(ang / 2), 0 * ang, 0 * ang]
    vs_t = np.array([10.0, te, te + 10])
    nav = np.array([NAV_INDI, 4, 4])
    fs_t = np.array([10.0, dead, dead + 20])
    one = np.array([0, 1, 1]); zero = np.zeros(3, int)
    mc_t = np.arange(5.0, 60.0, 0.2)
    mc_valid = (mc_t <= ref + 1e-9).astype(int)
    tt = np.arange(5.0, 60.0, 1.0)
    tt = np.append(tt, ref)
    tt = np.sort(tt)
    hb = (tt <= ref + 1e-9).astype(int)
    d = {"vs_t": vs_t, "vs_nav": nav, "vs_nav_t": vs_t.copy(), "tel": [(tt, hb), (tt, np.zeros_like(hb))],
         "fs_t": fs_t, "fs_dl": one if variant == "link" else zero, "fs_rc": one if variant == "rc" else zero,
         "mc_t": mc_t, "mc_ts": mc_t, "mc_valid": mc_valid,
         "gt_t": gt, "gt_x": x, "gt_y": y, "gt_z": z, "gt_q": q}
    return d, {"dl_loss": 3.0, "rc_loss": 0.5}, dead, te


def selftest():
    n = 0

    def chk(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            print("SELFTEST FAIL:", msg)
            sys.exit(1)

    tf = 50.0
    for var in ("rc", "link"):
        # base pass
        d, p, dead, te = synth(var, tf, exit_lag=0.5)
        r = score(d, var, tf, p)
        chk(abs(r["deadline_log"] - dead) < 1e-9 and abs(r["deadline_flag"] - dead) < 1e-9, var + " deadline")
        chk(abs(r["lag_log"] - 0.5) < 1e-9 and abs(r["t_exit"] - te) < 1e-9, var + " lag/exit")
        chk(r["c1_pass"]["log"] and r["c1_pass"]["flag"] and r["c2_pass"] and r["c3_pass"] and r["verdict"]["log"], var + " base pass")
        chk(r["excursion"] == 0 and r["max_tilt_deg"] < 1e-6 and r["alt_loss"] == 0, var + " base zero metrics")
        # C1: lag exactly at limit passes, above fails, negative passes
        d, p, dead, te = synth(var, tf, exit_lag=1.0)
        chk(score(d, var, tf, p)["c1_pass"]["log"], var + " lag 1.0 passes")
        d, p, dead, te = synth(var, tf, exit_lag=1.2)
        r = score(d, var, tf, p)
        chk((not r["c1_pass"]["log"]) and abs(r["lag_log"] - 1.2) < 1e-9 and not r["verdict"]["log"], var + " lag 1.2 fails")
        d, p, dead, te = synth(var, tf, exit_lag=-0.05)
        chk(score(d, var, tf, p)["c1_pass"]["log"], var + " early exit passes")
        # C2: drift 0.2 m/s; window = tf..te+3 with te = tf-0.4+timeout+0.5
        wl = (3.0 if var == "link" else 0.5) - 0.4 + 0.5 + POST_S      # window length for exit_lag 0.5
        for drift, ok in ((0.8 / wl, True), (1.5 / wl, False)):
            d, p, dead, te = synth(var, tf, exit_lag=0.5, drift=drift)
            r = score(d, var, tf, p)
            want = drift * (te + 3.0 - tf)
            chk(abs(r["excursion"] - want) < 0.01, "%s excursion %.3f vs %.3f" % (var, r["excursion"], want))
            chk(r["c2_pass"] == (want <= 1.0) and r["c2_pass"] == ok, var + " c2 %s" % ok)
        # drift before the fault or after window must not count: x jumps 5 m at te+3.5
        d, p, dead, te = synth(var, tf, exit_lag=0.5)
        d["gt_x"] = d["gt_x"] + np.where(d["gt_t"] > te + 3.5, 5.0, 0.0) + np.where(d["gt_t"] < tf - 5, 9.0, 0.0)
        r = score(d, var, tf, p)
        chk(r["excursion"] < 1e-9 and r["c2_pass"], var + " out-of-window motion ignored")
        # C3 tilt: 70 deg inside the window fails, 50 passes, 70 outside window ignored
        d, p, dead, te = synth(var, tf, tilt_deg=70, tilt_t=te if False else tf + 1.0)
        r = score(d, var, tf, p)
        chk(abs(r["max_tilt_deg"] - 70) < 1e-3 and not r["c3_pass"] and not r["verdict"]["log"], var + " tilt 70 fails")
        d, p, dead, te = synth(var, tf, tilt_deg=50, tilt_t=tf + 1.0)
        r = score(d, var, tf, p)
        chk(abs(r["max_tilt_deg"] - 50) < 1e-3 and r["c3_pass"], var + " tilt 50 passes")
        d, p, dead, te = synth(var, tf, tilt_deg=70, tilt_t=tf + 20.0)
        chk(score(d, var, tf, p)["c3_pass"], var + " tilt outside window ignored")
        # C3 altitude: sink 1.5 m (z increases) fails, 0.5 passes, climb passes
        d, p, dead, te = synth(var, tf, sink=1.5, sink_t=tf + 1.0)
        r = score(d, var, tf, p)
        chk(abs(r["alt_loss"] - 1.5) < 1e-9 and not r["c3_pass"], var + " alt loss 1.5 fails")
        d, p, dead, te = synth(var, tf, sink=0.5, sink_t=tf + 1.0)
        chk(score(d, var, tf, p)["c3_pass"], var + " alt loss 0.5 passes")
        d, p, dead, te = synth(var, tf, sink=-2.0, sink_t=tf + 1.0)
        r = score(d, var, tf, p)
        chk(r["alt_loss"] == 0 and r["c3_pass"], var + " climb is not loss")
        # never leaves mode -> no exit -> fails C1
        d, p, dead, te = synth(var, tf)
        d["vs_nav"] = np.array([NAV_INDI] * 3)
        r = score(d, var, tf, p)
        chk(r["t_exit"] is None and not r["verdict"]["log"], var + " no exit fails")
        # not in INDI mode at the fault -> pre-condition fails
        d, p, dead, te = synth(var, tf)
        d["vs_nav"] = np.array([4, 4, 4])
        chk(not score(d, var, tf, p)["nav_pre_ok"], var + " pre-condition")
    print("selftest OK (%d checks)" % n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run", nargs="?")
    ap.add_argument("--variant", choices=["rc", "link"])
    ap.add_argument("--fault-time", type=float)
    ap.add_argument("--json")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not a.run or not a.variant:
        ap.error("RUN and --variant required")
    d, P, chg = load(a.run, a.variant)
    tf = a.fault_time if a.fault_time is not None else fault_time(a.run, a.variant)
    for t, n, v in sorted(chg):
        if t <= tf:
            P[n] = v
    p = {"dl_loss": float(P["COM_DL_LOSS_T"]), "rc_loss": float(P["COM_RC_LOSS_T"])}
    r = score(d, a.variant, tf, p)
    r["params"] = p
    print(json.dumps(r, indent=1, default=float))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(r, fh, indent=1, default=float)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""N3 stale-setpoint hold scorer for the INDI flight mode (mc_indi_control), P6 row N3 (S291).  Host side, pyulog.

  python3 indi_flight/bench/n3_stale_hold.py run.ulg [--out-json F] [--out-md F]

Definition (MODE_GATE_AMENDMENTS.md row N3, owner answer Q39): when no fresh trajectory_setpoint arrives for 200 ms the mode
holds the position and yaw captured at the stale instant.  Reference = ground-truth position and yaw AT the stale instant
(interpolated on the truth samples, no zero-order hold), never the estimator.  Scored per stale event.

Stale-instant marker (see results/scorers_s291/N3_KEY1.md for the source lines):
  status   rising edge (0 -> 1) of indi_control_status.setpoint_hold, with mode_active = 1.  SetpointHold::select() captures
           the position/yaw on the cycle in which a followed setpoint turns stale, and the status of that cycle carries
           holding() = true.  The status is the primary marker.  A flag that is already 1 at entry (entry capture, no fresh
           setpoint since entry) is not an event.
  sp_gap   fallback when the log has no indi_control_status (or no setpoint_hold field): last trajectory_setpoint timestamp
           + 200 ms (SetpointHold::kSetpointMaxAge_us), for every gap > 200 ms between consecutive setpoints.
  When the status marker is used, the sp_gap time is computed too and reported (marker_minus_expected_s).

Window: [t_stale, end], end = first of: setpoint_hold falls (fresh setpoint again), mode_active falls, nav_state changes away
from its value at t_stale, 15 s, end of the truth log.  Truth = vehicle_local_position_groundtruth (sample time
timestamp_sample, else timestamp, as g53_hold_check) and vehicle_attitude_groundtruth (yaw, tilt).

Limits (imported from the G5 scorers, not re-defined):
  engaged   stale marker - (last setpoint + 200 ms) <= ENTRY_LIMIT_S = 1.0 s            (g58_moving_check, G5.8; N3 "200 ms + 1 s")
  excursion max horizontal truth distance to the captured point over the window <= EXC_LIMIT_M = 1.0 m       (g58_moving_check)
  settled   3-D RMS of the truth distance to the captured point over [t_stale + SETTLE_S, end] <= RMS_LIM = 0.3 m  (g53_hold_check)
  tilt      max truth tilt over the window <= MPC_TILTMAX_AIR + TILT_MARGIN_DEG (5 deg)                      (g510_check)
  yaw       max |truth yaw - captured yaw| over the window <= YAW_LIM_DEG = 5 deg: ANALOGY to G5.11 "yaw 5 deg in hold"; N3 itself
            names no yaw limit (unverified, flagged in the report).
Reported only: speed at the stale instant, time for the horizontal speed to fall below 10 % of it (and below 0.1 m/s),
settled horizontal speed, settled max deviation, vertical deviation.
Verdict per event: PASS, FAIL, or INVALID (any input needed for a check is missing: no truth, truth does not bracket the
stale instant, window shorter than MIN_SETTLED_S after SETTLE_S, no MPC_TILTMAX_AIR).  INVALID is never a pass.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from g58_moving_check import ENTRY_LIMIT_S, EXC_LIMIT_M  # noqa: E402
from g53_hold_check import RMS_LIM  # noqa: E402
from g510_check import TILT_MARGIN_DEG, tilt_limit_from_params  # noqa: E402

STALE_AGE_S = 0.2          # SetpointHold::kSetpointMaxAge_us
WIN_MAX_S = 15.0           # as g58_moving_check.WIN_MAX_S
SETTLE_S = 5.0             # as g510_check LIM back_s: back at the reference within 5 s
MIN_SETTLED_S = 2.0        # shortest settled window that still gives a meaningful RMS
YAW_LIM_DEG = 5.0          # by analogy to G5.11 (unverified)
TRUTH_GAP_MAX_S = 0.05     # truth must bracket the stale instant with samples closer than this
SPEED_DECAY_FRAC = 0.1
SPEED_REST_M_S = 0.1


def _a(d, k):
    return np.asarray(d[k], dtype=float)


def _t_sample(d):
    """sample time [s]: timestamp_sample when present and positive everywhere, else timestamp (g53_hold_check convention)."""
    if "timestamp_sample" in d and np.all(np.asarray(d["timestamp_sample"]) > 0):
        return _a(d, "timestamp_sample") * 1e-6
    return _a(d, "timestamp") * 1e-6


def wrap_pi(x):
    return (np.asarray(x) + np.pi) % (2 * np.pi) - np.pi


def quat_yaw_tilt(q):
    """q (N,4) = w x y z, body to NED.  yaw [rad], tilt [deg] (angle between body z and down)."""
    w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    yaw = np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (x * x + y * y), -1, 1)))
    return yaw, tilt


# ------------------------------------------------------------------ input
def read_ulog(path):
    """-> (topics {name: {field: array}} of multi_id 0, initial params, changed params [(t_us, name, value)])."""
    from pyulog import ULog
    u = ULog(path)
    T = {d.name: d.data for d in u.data_list if d.multi_id == 0}
    return T, dict(u.initial_parameters), list(u.changed_parameters)


def sp_gap_events(sp_t, t_end):
    """stale instants from setpoint gaps: [(t_stale, t_last_sp)] for every gap > STALE_AGE_S (and a trailing gap to t_end)."""
    out = []
    for i in range(len(sp_t) - 1):
        if sp_t[i + 1] - sp_t[i] > STALE_AGE_S:
            out.append((sp_t[i] + STALE_AGE_S, sp_t[i]))
    if len(sp_t) and t_end - sp_t[-1] > STALE_AGE_S:
        out.append((sp_t[-1] + STALE_AGE_S, sp_t[-1]))
    return out


def status_events(st):
    """rising edges of setpoint_hold with mode_active = 1 -> [(t_edge, index)]; the flag must have been 0 on the previous sample."""
    t = _a(st, "timestamp") * 1e-6
    h = np.asarray(st["setpoint_hold"]).astype(int)
    act = np.asarray(st["mode_active"]).astype(int) if "mode_active" in st else np.ones_like(h)
    return [(float(t[i]), i) for i in range(1, len(h)) if h[i] == 1 and h[i - 1] == 0 and act[i] == 1]


# ------------------------------------------------------------------ scoring
def _interp_ref(t, y, t0):
    """truth value at t0 by linear interpolation; None if the samples do not bracket t0 closer than TRUTH_GAP_MAX_S."""
    i = int(np.searchsorted(t, t0))
    if i <= 0 or i >= len(t) or (t[i] - t[i - 1]) > TRUTH_GAP_MAX_S:
        return None
    return np.array([np.interp(t0, t, y[:, k]) for k in range(y.shape[1])])


def score_event(ev, truth, att, params, changed, nav, status):
    """ev: dict(t_stale, t_last_sp, marker, marker_minus_expected_s, t_end, end_why). Returns the result row."""
    r = dict(ev)
    t0, t_end = ev["t_stale"], ev["t_end"]
    r["invalid"] = []
    if truth is None:
        r["invalid"].append("no vehicle_local_position_groundtruth")
    if att is None:
        r["invalid"].append("no vehicle_attitude_groundtruth")
    r["engage_delay_s"] = None if ev["t_last_sp"] is None else float(ev["t_stale"] - (ev["t_last_sp"] + STALE_AGE_S))
    if r["engage_delay_s"] is None:
        r["invalid"].append("no trajectory_setpoint before the stale instant")
    if r["invalid"]:
        return finish(r)
    tt, p, v = truth
    ta, yaw, tilt = att
    t_ref = ev.get("t_ref", t0)             # = the stale instant; only the break-check hook moves it
    pref = _interp_ref(tt, p, t_ref)
    yref = _interp_ref(ta, np.unwrap(yaw)[:, None], t_ref)
    if pref is None or yref is None:
        r["invalid"].append("truth samples do not bracket the stale instant")
        return finish(r)
    yref = float(yref[0])
    m = (tt >= t0) & (tt <= t_end)
    ma = (ta >= t0) & (ta <= t_end)
    r["ref_pos_ned"] = pref.tolist()
    r["ref_yaw_deg"] = float(np.degrees(wrap_pi(yref)))
    r["win_s"] = float(t_end - t0)
    r["n_truth"] = int(m.sum())
    if m.sum() < 5 or ma.sum() < 5:
        r["invalid"].append("fewer than 5 truth samples in the window")
        return finish(r)
    dvec = p[m] - pref
    dh = np.linalg.norm(dvec[:, :2], axis=1)
    d3 = np.linalg.norm(dvec, axis=1)
    r["max_horiz_dev_m"] = float(dh.max())
    r["max_dev_3d_m"] = float(d3.max())
    r["max_vert_dev_m"] = float(np.abs(dvec[:, 2]).max())
    r["t_max_dev_s"] = float(tt[m][int(np.argmax(dh))] - t0)
    yd = np.degrees(wrap_pi(np.unwrap(yaw)[ma] - yref))
    r["max_yaw_dev_deg"] = float(np.abs(yd).max())
    r["tilt_max_deg"] = float(tilt[ma].max())
    # velocity decay (truth, horizontal)
    vh = np.linalg.norm(v[m][:, :2], axis=1)
    vref = _interp_ref(tt, v[:, :2], t0)
    spd0 = float(np.hypot(*vref)) if vref is not None else float(vh[0])
    r["speed_stale_m_s"] = spd0
    tm = tt[m] - t0
    thr = max(SPEED_DECAY_FRAC * spd0, SPEED_REST_M_S)
    k = np.where(vh <= thr)[0]
    r["t_speed_below_s"] = float(tm[k[0]]) if len(k) else None
    r["speed_threshold_m_s"] = float(thr)
    # settled part
    s = tm >= SETTLE_S
    r["settled_s"] = float(tm[-1] - SETTLE_S) if s.any() else 0.0
    if r["settled_s"] < MIN_SETTLED_S:
        r["invalid"].append(f"window after {SETTLE_S:g} s settle is {max(r['settled_s'], 0):.2f} s, need >= {MIN_SETTLED_S:g} s")
    else:
        r["settled_rms_3d_m"] = float(np.sqrt(np.mean(d3[s] ** 2)))
        r["settled_max_dev_m"] = float(d3[s].max())
        r["settled_speed_max_m_s"] = float(vh[s].max())
    tmax, tlim, warn = tilt_limit_from_params(params, changed, t0)
    if tlim is None or tmax is None:
        r["invalid"].append("MPC_TILTMAX_AIR not in the log parameters")
    else:
        r["tilt_limit_deg"] = float(tlim)
    return finish(r)


def finish(r):
    """checks and verdict."""
    chk = {}
    if r.get("engage_delay_s") is not None:
        chk["engaged"] = (r["engage_delay_s"] <= ENTRY_LIMIT_S, r["engage_delay_s"], ENTRY_LIMIT_S)
    if "max_horiz_dev_m" in r:
        chk["excursion"] = (r["max_horiz_dev_m"] <= EXC_LIMIT_M, r["max_horiz_dev_m"], EXC_LIMIT_M)
        chk["yaw"] = (r["max_yaw_dev_deg"] <= YAW_LIM_DEG, r["max_yaw_dev_deg"], YAW_LIM_DEG)
    if "settled_rms_3d_m" in r:
        chk["settled_rms"] = (r["settled_rms_3d_m"] <= RMS_LIM, r["settled_rms_3d_m"], RMS_LIM)
    if "tilt_limit_deg" in r:
        chk["tilt"] = (r["tilt_max_deg"] <= r["tilt_limit_deg"], r["tilt_max_deg"], r["tilt_limit_deg"])
    r["checks"] = {k: {"ok": bool(v[0]), "value": v[1], "limit": v[2]} for k, v in chk.items()}
    if r["invalid"]:
        r["verdict"] = "INVALID"
    else:
        r["verdict"] = "PASS" if all(v[0] for v in chk.values()) else "FAIL"
    return r


def analyse(T, params, changed, ref_at="stale"):
    """T: {topic: {field: array}}.  Returns {'events': [...], 'verdict', 'marker', 'notes'}.  ref_at is for the break-check only."""
    notes = []
    gt = T.get("vehicle_local_position_groundtruth")
    truth = None
    if gt is not None and len(gt.get("timestamp", [])) > 1:
        truth = (_t_sample(gt), np.stack([_a(gt, "x"), _a(gt, "y"), _a(gt, "z")], 1),
                 np.stack([_a(gt, "vx"), _a(gt, "vy"), _a(gt, "vz")], 1))
    ag = T.get("vehicle_attitude_groundtruth")
    att = None
    if ag is not None and len(ag.get("timestamp", [])) > 1:
        yaw, tilt = quat_yaw_tilt(np.stack([_a(ag, f"q[{i}]") for i in range(4)], 1))
        att = (_t_sample(ag), yaw, tilt)
    sp = T.get("trajectory_setpoint")
    sp_t = np.sort(_a(sp, "timestamp") * 1e-6) if sp is not None else np.array([])
    st = T.get("indi_control_status")
    vs = T.get("vehicle_status")
    t_end_log = float(truth[0][-1]) if truth is not None else (float(sp_t[-1]) if len(sp_t) else 0.0)
    nav_t = _a(vs, "timestamp") * 1e-6 if vs is not None and "nav_state" in vs else None
    nav_v = np.asarray(vs["nav_state"]) if nav_t is not None else None

    use_status = st is not None and "setpoint_hold" in st
    raw = []                       # (t_stale, marker, status index)
    if use_status:
        raw = [(t, "status", i) for t, i in status_events(st)]
    else:
        notes.append("no indi_control_status.setpoint_hold in the log: marker = last trajectory_setpoint + 200 ms")
        raw = [(t, "sp_gap", None) for t, _ in sp_gap_events(sp_t, t_end_log)]
    st_t = _a(st, "timestamp") * 1e-6 if use_status else None
    events = []
    for t_stale, marker, idx in raw:
        j = int(np.searchsorted(sp_t, t_stale, side="right")) - 1       # last setpoint stamped at or before the marker
        t_last = float(sp_t[j]) if j >= 0 else None
        ev = {"t_stale": t_stale, "t_last_sp": t_last, "marker": marker, "marker_minus_expected_s": None}
        if t_last is not None:
            ev["marker_minus_expected_s"] = float(t_stale - (t_last + STALE_AGE_S))
        end, why = t_stale + WIN_MAX_S, f"{WIN_MAX_S:g} s"
        if t_end_log < end:
            end, why = t_end_log, "end of truth log"
        if use_status:
            h = np.asarray(st["setpoint_hold"]).astype(int)
            act = np.asarray(st["mode_active"]).astype(int) if "mode_active" in st else np.ones_like(h)
            for i in range(idx + 1, len(h)):
                if st_t[i] >= end:
                    break
                if h[i] == 0 or act[i] == 0:
                    end, why = float(st_t[i]), "setpoint_hold fell" if h[i] == 0 else "mode_active fell"
                    break
        else:
            nxt = sp_t[sp_t > t_stale]
            if len(nxt) and nxt[0] < end:
                end, why = float(nxt[0]), "next trajectory_setpoint"
        if nav_t is not None:
            k0 = max(int(np.searchsorted(nav_t, t_stale, side="right")) - 1, 0)
            for i in range(k0 + 1, len(nav_t)):
                if nav_t[i] >= end:
                    break
                if nav_v[i] != nav_v[k0]:
                    end, why = float(nav_t[i]), f"nav_state {int(nav_v[k0])}->{int(nav_v[i])}"
                    break
            ev["nav_state"] = int(nav_v[k0])
        ev["t_end"], ev["end_why"] = end, why
        if ref_at == "last_sp" and t_last is not None:      # break-check hook: wrong reference instant
            ev = dict(ev, t_ref=t_last)
        events.append(score_event(ev, truth, att, params, changed, None, st))
    res = {"events": events, "marker": "status" if use_status else "sp_gap", "notes": notes}
    if not events:
        res["verdict"] = "INVALID"
        notes.append("no stale event found")
    elif any(e["verdict"] == "INVALID" for e in events):
        res["verdict"] = "INVALID"
    else:
        res["verdict"] = "PASS" if all(e["verdict"] == "PASS" for e in events) else "FAIL"
    return res


# ------------------------------------------------------------------ output
def markdown(name, res):
    L = [f"# N3 stale-setpoint hold: {name}", "", f"Verdict: **{res['verdict']}**  (marker: {res['marker']})", ""]
    L += [f"- {n}" for n in res["notes"]]
    L += ["", "| event | t_stale s | marker-expected ms | speed m/s | max horiz m (<=%g) | settled RMS m (<=%g) | yaw deg (<=%g) | tilt deg (limit) | t speed<thr s | verdict |"
          % (EXC_LIMIT_M, RMS_LIM, YAW_LIM_DEG), "|---|---|---|---|---|---|---|---|---|---|"]

    def f(x, p=3, s=1.0):
        return "n/a" if x is None else f"{x * s:.{p}f}"
    for i, e in enumerate(res["events"]):
        c = e["checks"]
        L.append(f"| {i} | {e['t_stale']:.3f} | {f(e.get('marker_minus_expected_s'), 1, 1e3)} | {f(e.get('speed_stale_m_s'), 2)} | "
                 f"{f(e.get('max_horiz_dev_m'))} | {f(e.get('settled_rms_3d_m'))} | {f(e.get('max_yaw_dev_deg'), 2)} | "
                 f"{f(e.get('tilt_max_deg'), 1)} ({f(e.get('tilt_limit_deg'), 1)}) | {f(e.get('t_speed_below_s'), 2)} | {e['verdict']} |")
    for i, e in enumerate(res["events"]):
        L += ["", f"Event {i}: window {e.get('win_s', float('nan')):.2f} s (end: {e['end_why']}), nav_state {e.get('nav_state')}, "
              f"last setpoint {f(e['t_last_sp'])} s, engaged delay {f(e['engage_delay_s'], 3)} s (<= {ENTRY_LIMIT_S:g}), "
              f"reference NED {e.get('ref_pos_ned')} m, yaw {f(e.get('ref_yaw_deg'), 1)} deg, settled speed max {f(e.get('settled_speed_max_m_s'))} m/s, "
              f"max 3-D dev {f(e.get('max_dev_3d_m'))} m at t+{f(e.get('t_max_dev_s'), 2)} s, max vertical dev {f(e.get('max_vert_dev_m'))} m."]
        if e["invalid"]:
            L.append("INVALID because: " + "; ".join(e["invalid"]))
        bad = [k for k, v in e["checks"].items() if not v["ok"]]
        if bad:
            L.append("Failed checks: " + ", ".join(f"{k} {e['checks'][k]['value']:.3f} > {e['checks'][k]['limit']:.3f}" for k in bad))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ulog")
    ap.add_argument("--out-json")
    ap.add_argument("--out-md")
    a = ap.parse_args(argv)
    T, params, changed = read_ulog(a.ulog)
    res = analyse(T, params, changed)
    md = markdown(os.path.basename(a.ulog), res)
    print(md)
    if a.out_json:
        json.dump(res, open(a.out_json, "w"), indent=1, default=float)
    if a.out_md:
        open(a.out_md, "w").write(md)
    return res


if __name__ == "__main__":
    r = main()
    sys.exit(0 if r["verdict"] == "PASS" else 1)

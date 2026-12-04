#!/usr/bin/env python3
"""N1 (bumpless entry) and N4 (exit silence) scorer for the INDI external flight mode.
Usage: python3 n1n4_edges.py LOG.ulg... [--mode-id N] [--hover X] [--md] [--out FILE.json]
Definition: indi_flight/design/pr_review/MODE_GATE_AMENDMENTS.md "New rows" N1 / N4; limits reused from G5.4 (10 % of hover, dip 0.3 m)
and G5.7 (20 %, 5 deg) as in bench/g57_check.py and bench/g5_rows_check.py (g59d).

Edges: vehicle_status.nav_state changes whose new (entry) or old (exit) value is the INDI mode id. The id is the nav_state value held
while indi_control_status.mode_active is true (most common value; --mode-id overrides). An edge counts only if the module was really
active: entry needs a mode_active sample within 1 s after it, exit one within 1 s before it (the disarm fallback to the user-intended
mode, nav_state 23 with the module idle, is reported as skipped, not scored).

Signals (never zero-order-held across topics; each window uses only the logged samples of its own topic):
  collective = mean of actuator_motors control[0..3] (THR_MDL_FAC matched, thrust linear in the command; the stock vehicle_thrust_setpoint
    is silent while the module flies, so one signal that exists on both sides of the edge is needed). Step = |mean over [e, e+0.1] - mean over
    [e-0.1, e]| as a fraction of hover = MPC_THR_HOVER from the log parameters (g59d convention; --hover overrides).
  altitude / tilt: simulator ground truth (vehicle_local_position_groundtruth, vehicle_attitude_groundtruth), else the estimate (source recorded).
  dip = max(0, mean h over [e-0.1, e) - min h over [e, e+1.0]) (g59d, but with the pre-edge reference so a step at the edge counts). tilt = G5.7 tilt error (see below), gated.
  LOC (N1 only) = truth tilt >= 80 deg or, if airborne (h > 0.5 m) at the edge, h < 0.2 m, over [e, min(e+5, next edge, end of log)].
N4 silence: (a) indi_control_status samples with outputs_published true and timestamp > e + grace (grace default 0, one cycle of slack can be
  given with --grace-ms); (b) module actuator_motors samples cannot be told from control_allocator's in the log (same topic, instance 0, same fields;
  the module publishes only while vehicle_control_mode.flag_control_allocation_enabled is false, and mode_active false stops it), so the proxy
  is the sample rate over [e+0.05, e+1.05]: a second publisher raises it above the nominal rate (median of 1/dt over the whole log) by
  more than RATE_TOL, or shows dt < 0.5 nominal. Both must hold.
Output: one JSON line per edge, then one summary line. Exit code 0 PASS, 1 FAIL, 2 NOT-COMPUTED, 3 a log lacks a required topic.
Tilt = G5.7 tilt error (truth z vs vehicle_attitude_setpoint z, [e+0.3, e+1.0]); no setpoint samples -> NOT-COMPUTED."""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g57_check  # noqa: E402

THR_ENTRY_LIM, DIP_LIM, TILT_LIM = 0.10, 0.3, 5.0      # N1: 10 % hover (G5.4), 0.3 m (G5.4), 5 deg (G5.7)
THR_EXIT_LIM = 0.20                                     # N4: 20 % hover (G5.7)
LOC_TILT, LOC_ALT, AIRBORNE_H, LOC_SPAN = 80.0, 0.2, 0.5, 5.0
THR_WIN, TILT_WIN, DIP_WIN, SILENCE_WIN, SILENCE_SKIP = 0.1, 0.3, 1.0, 1.0, 0.05
RATE_TOL, MIN_WIN_SAMPLES, ACTIVE_NEAR = 1.10, 3, 1.0
TOPICS = ["vehicle_status", "indi_control_status", "actuator_motors", "vehicle_local_position_groundtruth",
          "vehicle_attitude_groundtruth", "vehicle_local_position", "vehicle_attitude", "vehicle_attitude_setpoint"]
TRUNC_TOL = 0.5     # truth may end at most this long before the window end, else the window is unscorable


def zaxis(q):
    """Body z axis (world frame) of quaternions q (N x 4, w x y z), as g57_check.zaxis."""
    w, x, y, z = q.T
    return np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], axis=1)


def _unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def _ang(a, b):
    return np.degrees(np.arccos(np.clip(np.sum(_unit(a) * _unit(b), axis=-1), -1, 1)))


def _t(dd):
    """Sample time [s]: timestamp_sample when present and all > 0, else timestamp (g57_check._t)."""
    if "timestamp_sample" in dd and np.all(np.asarray(dd["timestamp_sample"]) > 0):
        return np.asarray(dd["timestamp_sample"]) * 1e-6
    return np.asarray(dd["timestamp"]) * 1e-6


def mean_in(t, c, a, b):
    m = (t >= a) & (t < b)
    return (float(c[m].mean()), int(m.sum())) if m.any() else (float("nan"), 0)


def find_mode_id(status, indi):
    """nav_state value held while mode_active; (id, warning or None). status/indi: dicts with t [s], nav_state / mode_active."""
    if indi is None or not len(indi["t"]) or not np.any(indi["mode_active"]):
        return None, "no indi_control_status sample with mode_active"
    ta = indi["t"][indi["mode_active"].astype(bool)]
    idx = np.clip(np.searchsorted(status["t"], ta, side="right") - 1, 0, len(status["t"]) - 1)
    vals, cnt = np.unique(status["nav_state"][idx], return_counts=True)
    w = None if len(vals) == 1 else f"mode_active held under several nav_state values {dict(zip(vals.tolist(), cnt.tolist()))}"
    return int(vals[np.argmax(cnt)]), w


def find_edges(status, mode_id, indi):
    """-> (scored edges [(t, from, to, kind)], skipped [dict]). Skipped = nav_state edge without a really active module."""
    t, ns = status["t"], status["nav_state"]
    act = indi["t"][indi["mode_active"].astype(bool)] if indi is not None and len(indi["t"]) else np.array([])
    edges, skipped = [], []
    for i in range(1, len(ns)):
        if ns[i] == ns[i - 1] or mode_id not in (ns[i], ns[i - 1]):
            continue
        kind = "entry" if ns[i] == mode_id else "exit"
        te = float(t[i])
        near = ((act >= te) & (act <= te + ACTIVE_NEAR)) if kind == "entry" else ((act >= te - ACTIVE_NEAR) & (act <= te))
        e = (te, int(ns[i - 1]), int(ns[i]), kind)
        if near.any():
            edges.append(e)
        else:
            arm = status.get("arming")
            disarmed = arm is not None and int(arm[i]) != 2          # arming_state 2 = armed; only the disarm fallback may be skipped
            skipped.append({"t_s": te, "from": e[1], "to": e[2], "kind": kind, "disarm_fallback": bool(disarmed),
                            "reason": "module not active around the edge, vehicle disarmed (disarm fallback)" if disarmed else
                            "module not active around the edge while armed (entry: module did not start; arming unknown counts as armed)"})
    return edges, skipped


def _tilt_metrics(att, asp, te):
    """Tilt error exactly as g57_check.tilt_metrics (same signal, windows): truth z vs attitude setpoint z, gated value = max over
    [te+0.3, te+1.0], reported = peak over [te, te+0.3). NaN when no setpoint samples (the stock setpoint topic must be logged)."""
    if asp is None or len(asp["t"]) < 2 or att["t"][-1] < te + DIP_WIN - TRUNC_TOL or asp["t"][-1] < te + DIP_WIN - TRUNC_TOL:
        return float("nan"), float("nan")
    later, peak, _ = g57_check.tilt_metrics(att, asp, te)
    return later, peak


def _speed(pos, te):
    keep = np.concatenate([[True], np.diff(pos["t"]) > 0])        # duplicate stamps would divide by zero
    t, p = pos["t"][keep], pos["p"][keep]
    if len(t) < 3:
        return float("nan")
    v = np.gradient(p[:, :2], t, axis=0)
    return float(np.interp(te, t, np.hypot(v[:, 0], v[:, 1])))


def _loc(pos, att, te, t_stop):
    zt = zaxis(att["q"])
    m = (att["t"] >= te) & (att["t"] < t_stop)
    tilt = float(np.degrees(np.arccos(np.clip(zt[m][:, 2], -1, 1))).max()) if m.any() else float("nan")
    mp = (pos["t"] >= te) & (pos["t"] < t_stop)
    h = -pos["p"][mp, 2]
    h0 = -float(np.interp(te, pos["t"], pos["p"][:, 2]))
    low = float(h.min()) if h.size else float("nan")
    truncated = (att["t"][-1] < t_stop - TRUNC_TOL) or (pos["t"][-1] < t_stop - TRUNC_TOL)     # truth ends inside the LOC window
    bad = (not np.isfinite(tilt)) or (not np.isfinite(low)) or (not np.isfinite(h0)) or truncated or not np.all(np.isfinite(zt[m]))
    hit = (tilt >= LOC_TILT) or (h0 > AIRBORNE_H and low < LOC_ALT)
    return (True if hit else (None if bad else False)), tilt, low        # a LOC seen in the data stays a LOC; unknown is None


def _dip(pos, te):
    h = -pos["p"][:, 2]
    w = (pos["t"] >= te) & (pos["t"] <= te + DIP_WIN)
    if not w.any():
        return float("nan")
    pre = (pos["t"] >= te - THR_WIN) & (pos["t"] < te)       # reference = height just before the edge (g59d uses the first sample after it)
    ref = float(h[pre].mean()) if pre.any() else float(h[w][0])
    if pos["t"][-1] < te + DIP_WIN - TRUNC_TOL:
        return float("nan")
    d = ref - h[w].min()
    return d if not np.isfinite(d) else float(max(0.0, d))      # max(0.0, nan) would be 0.0


def _thrust(mot, te, hover):
    a, na = mean_in(mot["t"], mot["c"], te, te + THR_WIN)
    b, nb = mean_in(mot["t"], mot["c"], te - THR_WIN, te)
    ok = na >= MIN_WIN_SAMPLES and nb >= MIN_WIN_SAMPLES
    step = abs(a - b) if ok else float("nan")
    return step, 100 * step / hover, na, nb


def _silence(mot, indi, te, grace, nominal_dt):
    """N4 (a) status outputs_published after the edge, (b) actuator_motors rate proxy."""
    res = {}
    if indi is not None and len(indi["t"]) and "outputs_published" in indi:
        res["status_after"] = int(np.sum((indi["t"] > te + grace) & indi["outputs_published"].astype(bool)))
        res["status_any_after"] = int(np.sum(indi["t"] > te + grace))
    else:
        res["status_after"] = None
    lo, hi = te + SILENCE_SKIP, te + SILENCE_SKIP + SILENCE_WIN
    tm = mot["t"]
    m = (tm >= lo) & (tm < hi)
    n = int(m.sum())
    res["motor_n"] = n
    res["motor_rate_ratio"] = float(n * nominal_dt / SILENCE_WIN) if n >= MIN_WIN_SAMPLES else float("nan")
    d = np.diff(tm[m]) if n > 1 else np.array([])
    res["motor_short_dt"] = int(np.sum(d < 0.5 * nominal_dt))
    return res


def score(d, mode_id=None, hover=None, grace=0.0):
    """d: dict with status{t,nav_state}, indi{t,mode_active,outputs_published}|None, motors{t,c(N x 4)}, pos{t,p NED}, att{t,q},
    t_end [s], hover (optional), truth (bool). Returns {mode_id, hover, edges [...], skipped [...], verdict, reasons}."""
    out = {"mode_id": None, "hover": None, "edges": [], "skipped": [], "warnings": [], "reasons": []}
    st, indi = d["status"], d.get("indi")
    if mode_id is None:
        mode_id, w = find_mode_id(st, indi)
        if w:
            out["warnings"].append(w)
    out["mode_id"] = mode_id
    if mode_id is None:
        out.update(verdict="NOT-COMPUTED", reasons=["no INDI mode id (no mode_active sample); pass --mode-id"])
        return out
    hover = hover if hover is not None else d.get("hover")
    out["hover"] = hover
    if not hover or not np.isfinite(hover) or hover <= 0:
        out.update(verdict="NOT-COMPUTED", reasons=["no hover thrust (MPC_THR_HOVER missing from log parameters; pass --hover)"])
        return out
    edges, out["skipped"] = find_edges(st, mode_id, indi)
    if not edges:
        armed_skips = [x for x in out["skipped"] if not x["disarm_fallback"]]
        out.update(verdict="FAIL" if any(x["kind"] == "entry" for x in armed_skips) else "NOT-COMPUTED",
                   reasons=["no scored INDI entry/exit edge"] + [f"{x['kind']} @ {x['t_s']:.3f} s skipped while armed" for x in armed_skips])
        return out
    mot, pos, att, asp = d["motors"], d["pos"], d["att"], d.get("asp")
    dtm = np.diff(mot["t"])
    nominal_dt = float(np.median(dtm[dtm > 0])) if (dtm > 0).any() else float("nan")
    t_end = d.get("t_end", float(mot["t"][-1]))
    all_edge_t = [float(t) for t in st["t"][1:][np.diff(st["nav_state"]) != 0]]
    for (te, a, b, kind) in edges:
        nxt = [x for x in all_edge_t if x > te + 1e-6]
        t_stop = min(te + LOC_SPAN, nxt[0] if nxt else t_end, t_end)
        r = {"t_s": te, "from": a, "to": b, "kind": kind, "check": "N1" if kind == "entry" else "N4",
             "source": "truth" if d.get("truth", True) else "estimate", "speed_mps": _speed(pos, te)}
        step, pct, na, nb = _thrust(mot, te, hover)
        tj, tl = _tilt_metrics(att, asp, te)
        r.update(thrust_step=step, thrust_step_pct_hover=pct, n_thr_after=na, n_thr_before=nb, tilt_jump_deg=tj, tilt_rise_peak_deg=tl)
        lim_thr = THR_ENTRY_LIM if kind == "entry" else THR_EXIT_LIM
        crit = {"thrust": (pct, 100 * lim_thr, pct <= 100 * lim_thr), "tilt": (tj, TILT_LIM, tj <= TILT_LIM)}     # tilt: same signal and windows as G5.7 (g57_check.tilt_metrics), the N1 row cites G5.7
        if kind == "entry":
            dip = _dip(pos, te)
            loc, tmax, hmin = _loc(pos, att, te, t_stop)
            r.update(dip_m=dip, loc=loc, tilt_max_deg=tmax, h_min_m=hmin)
            crit["dip"] = (dip, DIP_LIM, dip <= DIP_LIM)
            crit["no_loc"] = (float("nan") if loc is None else float(loc), 0.0, loc is False)
        else:
            s = _silence(mot, indi, te, grace, nominal_dt)
            r.update(s, dip_m=_dip(pos, te))
            sa = s["status_after"]
            crit["status_silent"] = (float("nan") if sa is None else float(sa), 0.0, sa == 0)
            rr, sd = s["motor_rate_ratio"], s["motor_short_dt"]
            crit["motors_single_publisher"] = (rr, RATE_TOL, bool(np.isfinite(rr) and rr <= RATE_TOL and sd == 0))
        r["criteria"] = {k: {"value": v[0], "limit": v[1], "pass": bool(v[2])} for k, v in crit.items()}
        bad_data = [k for k, v in crit.items() if not np.isfinite(v[0])]
        r["verdict"] = "NOT-COMPUTED" if bad_data else ("PASS" if all(v[2] for v in crit.values()) else "FAIL")
        r["not_computed"] = bad_data
        out["edges"].append(r)
    vs = [e["verdict"] for e in out["edges"]]
    for sk in out["skipped"]:
        if not sk["disarm_fallback"]:       # an armed INDI edge without an active module is never ignored
            vs.append("FAIL" if sk["kind"] == "entry" else "NOT-COMPUTED")
            out["reasons"].append(f"{'N1' if sk['kind'] == 'entry' else 'N4'} @ {sk['t_s']:.3f} s skipped while armed: {sk['reason']}")
    out["verdict"] = "FAIL" if "FAIL" in vs else ("NOT-COMPUTED" if "NOT-COMPUTED" in vs else "PASS")
    out["reasons"] += [f"{e['check']} @ {e['t_s']:.3f} s {k}" for e in out["edges"] if e["verdict"] != "PASS"
                      for k, v in e["criteria"].items() if not v["pass"]]
    return out


def load_ulog(path):
    """-> data dict for score(). Truth topics when logged, else the estimates (truth False)."""
    from pyulog import ULog
    u = ULog(path, message_name_filter_list=TOPICS)
    ds = {x.name: x.data for x in u.data_list if x.multi_id == 0}
    d = {"status": {"t": ds["vehicle_status"]["timestamp"] * 1e-6, "nav_state": ds["vehicle_status"]["nav_state"].astype(int)}}
    if "arming_state" in ds["vehicle_status"]:
        d["status"]["arming"] = ds["vehicle_status"]["arming_state"].astype(int)
    sp = ds.get("vehicle_attitude_setpoint")
    d["asp"] = None if sp is None else {"t": _t(sp), "q": np.stack([sp[f"q_d[{k}]"] for k in range(4)], axis=1)}
    ii = ds.get("indi_control_status")
    d["indi"] = None if ii is None else {"t": ii["timestamp"] * 1e-6, "mode_active": ii["mode_active"],
                                           "outputs_published": ii["outputs_published"]}
    am = ds["actuator_motors"]
    d["motors"] = {"t": _t(am), "c": np.stack([am[f"control[{k}]"] for k in range(4)], axis=1)}
    truth = "vehicle_local_position_groundtruth" in ds and "vehicle_attitude_groundtruth" in ds
    g = ds["vehicle_local_position_groundtruth" if truth else "vehicle_local_position"]
    a = ds["vehicle_attitude_groundtruth" if truth else "vehicle_attitude"]
    d["pos"] = {"t": _t(g), "p": np.stack([g["x"], g["y"], g["z"]], axis=1)}
    d["att"] = {"t": _t(a), "q": np.stack([a[f"q[{k}]"] for k in range(4)], axis=1)}
    d["truth"] = truth
    d["hover"] = float(u.initial_parameters["MPC_THR_HOVER"]) if "MPC_THR_HOVER" in u.initial_parameters else None
    d["t_end"] = float(u.last_timestamp) * 1e-6
    return d


def md_line(r):
    c = "; ".join(f"{k} {v['value']:.3g} (<= {v['limit']:.3g}) {'ok' if v['pass'] else 'FAIL'}" for k, v in r["criteria"].items())
    return f"| {r['check']} | {r['t_s']:.3f} | {r['from']}>{r['to']} | v {r['speed_mps']:.2f} | {c} | {r['verdict']} |"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("logs", nargs="+")
    ap.add_argument("--mode-id", type=int, default=None, help="nav_state of the INDI mode (default: detected from mode_active)")
    ap.add_argument("--hover", type=float, default=None, help="hover thrust (default MPC_THR_HOVER of the log)")
    ap.add_argument("--grace-ms", type=float, default=0.0, help="N4 status samples within this time after the edge are not counted")
    ap.add_argument("--md", action="store_true", help="markdown row per edge instead of JSON")
    ap.add_argument("--out", default=None, help="write all results as JSON to this file")
    a = ap.parse_args(argv)
    results, worst = [], "PASS"
    for p in a.logs:
        try:
            data = load_ulog(p)
        except KeyError as ex:                       # missing topic: not a FAIL, distinct exit code 3
            print(json.dumps({"log": os.path.basename(p), "summary": True, "verdict": "NOT-COMPUTED", "failed": [f"missing topic/field {ex}"]}))
            worst = "MISSING"
            continue
        res = score(data, a.mode_id, a.hover, a.grace_ms * 1e-3)
        res["log"] = p
        results.append(res)
        for e in res["edges"]:
            print(md_line(e) if a.md else json.dumps({"log": os.path.basename(p), **e}))
        for s in res["skipped"]:
            print(json.dumps({"log": os.path.basename(p), "skipped": s}))
        print(json.dumps({"log": os.path.basename(p), "summary": True, "mode_id": res["mode_id"], "hover": res["hover"],
                          "n_edges": len(res["edges"]), "verdict": res["verdict"], "failed": res["reasons"], "warnings": res["warnings"]}))
        if res["verdict"] == "FAIL" or (res["verdict"] == "NOT-COMPUTED" and worst in ("PASS", "MISSING")):
            worst = res["verdict"]
    print(json.dumps({"overall": worst}))
    if a.out:
        json.dump(results, open(a.out, "w"), indent=1)
    return {"PASS": 0, "FAIL": 1, "MISSING": 3}.get(worst, 2)


if __name__ == "__main__":
    sys.exit(main())

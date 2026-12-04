#!/usr/bin/env python3
"""N2 entry-refused scorer (MODE_GATE_AMENDMENTS.md N2), S290. python3 n2_refused_check.py LOG.ulg [--t-req SECONDS] [--indi-nav-state 23]
Request time: --t-req (log seconds, same clock as vehicle_status.timestamp; preferred, the driver knows it), else the first
action_request (action 5 ACTION_SWITCH_MODE, mode == INDI nav_state). `px4-commander mode ext1` (S287 driver) logs no request
topic, so then --t-req is required (exit 2). vehicle_command DO_SET_MODE is not used (its ext-mode encoding is unverified).
Binary PASS = all of, over [t_req, end of log]:
  (a) vehicle_status.nav_state never equals the INDI nav_state;
  (b) 0 actuator_motors samples published by the module: the module's samples are not tagged, so use indi_control_status:
      0 samples with outputs_published true (and 0 with mode_active true);
  (c) a refusal is logged within WIN_S after t_req: event id mc_indi_control_not_ready, or commander_modeswitch_not_avail
      (event topic), or a logged message 'Switching to ... is currently not available'.
Reported (not gated here, prior mode keeps G5.7 limits <= 20 % hover thrust step, <= 5 deg): collective-thrust step (g57 convention:
|mean over [t, t+0.1] - mean over [t-0.1, t]| of -vehicle_thrust_setpoint.xyz[2], % of hover = mean over [t-3, t-1]) and the
tilt change (max angle between the vehicle_attitude z axis at [t-0.1, t+1.0] and its median before t). The thrust/tilt limits
ARE applied in the verdict when the topics exist (FAIL if exceeded), NOT-COMPUTED otherwise."""
import sys

import numpy as np

INDI_NAV_STATE = 23
WIN_S = 2.0
THR_LIM, TILT_LIM = 0.20, 5.0


def eid(name):   # events::ID: 24-bit FNV-1a | autopilot component 1<<24
    v = 2166136261
    for c in name.encode():
        v = ((v ^ c) * 16777619) & 0xffffffff
    return (v & 0xffffff) | (1 << 24)


REFUSAL_IDS = {eid("mc_indi_control_not_ready"): "mc_indi_control_not_ready", eid("commander_modeswitch_not_avail"): "commander_modeswitch_not_avail"}


def _zaxis(q):
    w, x, y, z = q.T
    return np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], 1)


def _mean(t, c, a, b):
    m = (t >= a) & (t < b)
    return float(c[m].mean()) if m.any() else float("nan")


def evaluate(t_req, nav, status, events, msgs, thr=None, att=None, nav_state=INDI_NAV_STATE, t_end=None):
    """nav (t, v), status (t, active, published) or None, events (t, id) lists, msgs [(t, text)], thr (t, c) or None, att (t, q) or None."""
    r = {"t_req": t_req, "checks": {}}
    nt, nv = np.asarray(nav[0], float), np.asarray(nav[1])
    # state at t_req holds; any sample at/after t_req (plus the one holding at t_req) must not be INDI
    hold = np.searchsorted(nt, t_req, side="right") - 1
    after = nv[max(hold, 0):]
    r["checks"]["a_nav_never_indi"] = bool(not (after == nav_state).any())
    r["nav_after"] = sorted({int(x) for x in after})
    if status is None:
        r["checks"]["b_no_module_output"] = False
        r["status_note"] = "no indi_control_status in log: cannot show 0 module outputs (FAIL)"
    else:
        st, act, pub = (np.asarray(x) for x in status)
        m = st >= t_req
        r["n_status_after"], r["n_outputs_published"], r["n_mode_active"] = int(m.sum()), int((pub[m] > 0).sum()), int((act[m] > 0).sum())
        r["checks"]["b_no_module_output"] = bool(r["n_outputs_published"] == 0 and r["n_mode_active"] == 0)
    ev = [(t, REFUSAL_IDS[i]) for t, i in events if i in REFUSAL_IDS and t_req <= t <= t_req + WIN_S]
    mg = [(t, s) for t, s in msgs if t_req <= t <= t_req + WIN_S and "is currently not available" in s]
    r["refusal_logged"] = ev + mg
    r["checks"]["c_refusal_logged"] = bool(ev or mg)
    r["thrust_step_pct_hover"] = r["tilt_change_deg"] = None
    if thr is not None:
        tt, c = np.asarray(thr[0], float), np.asarray(thr[1], float)
        hv = _mean(tt, c, t_req - 3, t_req - 1)
        r["thrust_step_pct_hover"] = 100 * abs(_mean(tt, c, t_req, t_req + 0.1) - _mean(tt, c, t_req - 0.1, t_req)) / hv
        if np.isfinite(r["thrust_step_pct_hover"]):
            r["checks"]["d_thrust_step"] = bool(r["thrust_step_pct_hover"] <= 100 * THR_LIM)
    if att is not None:
        ta, z = np.asarray(att[0], float), _zaxis(np.asarray(att[1], float))
        pre = (ta >= t_req - 1) & (ta < t_req)
        w = (ta >= t_req - 0.1) & (ta <= t_req + 1.0)
        if pre.any() and w.any():
            z0 = np.median(z[pre], 0)
            z0 /= np.linalg.norm(z0)
            r["tilt_change_deg"] = float(np.degrees(np.arccos(np.clip(z[w] @ z0 / np.linalg.norm(z[w], axis=1), -1, 1))).max())
            r["checks"]["e_tilt_change"] = bool(r["tilt_change_deg"] <= TILT_LIM)
    r["passed"] = all(r["checks"].values()) and "d_thrust_step" in r["checks"] and "e_tilt_change" in r["checks"]
    r["not_computed"] = [k for k in ("d_thrust_step", "e_tilt_change") if k not in r["checks"]]
    return r


def check(path, t_req=None, nav_state=INDI_NAV_STATE):
    from pyulog import ULog
    u = ULog(path)
    d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
    vs = d["vehicle_status"]
    how = "argument"
    if t_req is None:
        ar = d.get("action_request")
        if ar is not None:
            k = np.flatnonzero((ar["action"] == 5) & (ar["mode"] == nav_state))
            if k.size:
                t_req, how = float(ar["timestamp"][k[0]] * 1e-6), "action_request"
        if t_req is None:
            raise SystemExit("no switch request in the log (action_request); give --t-req SECONDS")
    st = d.get("indi_control_status")
    ev = d.get("event")
    th, aa = d.get("vehicle_thrust_setpoint"), d.get("vehicle_attitude")
    r = evaluate(t_req, (vs["timestamp"] * 1e-6, vs["nav_state"]),
                 None if st is None else (st["timestamp"] * 1e-6, st["mode_active"], st["outputs_published"]),
                 [] if ev is None else list(zip(ev["timestamp"] * 1e-6, (int(i) for i in ev["id"]))),
                 [(m.timestamp * 1e-6, m.message) for m in u.logged_messages],
                 None if th is None else (th["timestamp"] * 1e-6, -th["xyz[2]"]),
                 None if aa is None else (aa["timestamp"] * 1e-6, np.stack([aa[f"q[{i}]"] for i in range(4)], 1)), nav_state)
    r["t_req_source"] = how
    return r


if __name__ == "__main__":
    a = sys.argv[1:]
    tr, ns = None, INDI_NAV_STATE
    for f in ("--t-req", "--indi-nav-state"):
        if f in a:
            i = a.index(f)
            v = a[i + 1]
            del a[i:i + 2]
            tr, ns = (float(v), ns) if f == "--t-req" else (tr, int(v))
    rc = 0
    for p in a:
        r = check(p, tr, ns)
        print(f"{'PASS' if r['passed'] else 'FAIL'} {p}: t_req {r['t_req']:.2f} ({r['t_req_source']}) checks {r['checks']} thrust_step% {r['thrust_step_pct_hover']} "
              f"tilt_change {r['tilt_change_deg']} refusal {r['refusal_logged']} not_computed {r['not_computed']}")
        rc |= (not r["passed"])
    sys.exit(rc)

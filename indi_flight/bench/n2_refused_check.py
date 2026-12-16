"""N2 entry-refused scorer (MODE_GATE_AMENDMENTS.md N2), S290. python3 n2_refused_check.py LOG.ulg [--t-req SECONDS] [--indi-nav-state 23]
HARNESS REQUIREMENT (P6 driver, review B1): the switch request must reach commander through a path that calls printRejectMode:
  action_request ACTION_SWITCH_MODE (action 5; also puts t_req in the log), or a MAVLink DO_SET_MODE from component 190 (from_external).
  `px4-commander mode ext1` (S287 driver) sends DO_SET_MODE with from_external false: commander then logs NO refusal marker, so
  criterion (c) can never pass with it. Do not use it for N2. A periodic arming-check event (mc_indi_control_not_ready) is NOT a marker.
Request time: --t-req (log seconds, same clock as vehicle_status.timestamp; preferred), else the first action_request (action 5, mode == INDI nav_state).
Binary PASS = all of, over [t_req, end of log]:
  (a) vehicle_status.nav_state never equals the INDI nav_state (needs a vehicle_status sample at or before and at or after t_req);
  (b) no module motor output, shown from the actuator path (not from module status silence): vehicle_control_mode.
      flag_control_allocation_enabled true at every sample from the one holding at t_req (the module disables the stock allocator when
      it drives the motors), and no second actuator_motors publisher (0 timestamp_sample intervals < half the median interval; rule B: an interval whose
      timestamp_sample repeats the previous one while vehicle_torque_setpoint carries that stamp twice is an upstream duplicated IMU
      sample, counted in n_motor_dup_upstream instead, not a failure).
      indi_control_status, if in the log, only adds evidence: any mode_active/outputs_published sample after t_req FAILS, absence is
      not a failure; n_status_after is reported;
  (c) commander refusal for THIS mode within WIN_S after t_req: event commander_modeswitch_not_avail whose mode argument (uint8 at byte 4,
      navigation_mode_t, external1 = 16 = nav_state - 7) is the INDI mode, or a logged message 'Switching to External 1 is currently not
      available' (name from nav_state - 22). mc_indi_control_not_ready (arming-check reply, repeats every 10 s) is listed as supporting
      evidence only, window [t_req - 10.5, t_req + WIN_S], with its reason argument.
Reported and gated when the topics exist (prior mode keeps G5.7 limits <= 20 % hover thrust step, <= 5 deg): collective-thrust step
(|mean over [t, t+0.1] - mean over [t-0.1, t]| of -vehicle_thrust_setpoint.xyz[2], % of hover = mean over [t-3, t-1]; if that hover is
not measurable (landed, no samples) the step is taken against hover_param = MPC_THR_HOVER instead, noted; FAIL if neither) and the tilt change
(max angle between the vehicle_attitude z axis at [t-0.1, t+1.0] and its median before t). NOT-COMPUTED otherwise (not a PASS)."""
import sys

import numpy as np

INDI_NAV_STATE = 23
WIN_S = 2.0
NOT_READY_BACK_S = 10.5   # kNotReadyReportInterval_us = 10 s: the state may have been reported just before the request
THR_LIM, TILT_LIM = 0.20, 5.0


def eid(name):   # events::ID: 24-bit FNV-1a | autopilot component 1<<24
    v = 2166136261
    for c in name.encode():
        v = ((v ^ c) * 16777619) & 0xffffffff
    return (v & 0xffffff) | (1 << 24)


ID_NOT_READY, ID_REJECT = eid("mc_indi_control_not_ready"), eid("commander_modeswitch_not_avail")


def _zaxis(q):
    w, x, y, z = q.T
    return np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], 1)


def _mean(t, c, a, b):
    m = (t >= a) & (t < b)
    return float(c[m].mean()) if m.any() else float("nan")


def evaluate(t_req, nav, status, events, msgs, thr=None, att=None, nav_state=INDI_NAV_STATE, t_end=None, alloc=None, motors_ts=None, hover_param=None, torque_ts=None):
    """nav (t, v), status (t, active, published) or None, events [(t, id, args bytes list)], msgs [(t, text)], thr (t, c) or None,
    att (t, q) or None, alloc (t, flag_control_allocation_enabled) or None, motors_ts = actuator_motors timestamp_sample in s or None,
    torque_ts = vehicle_torque_setpoint timestamp_sample in s or None (rule B: upstream repeated sample, see check b)."""
    r = {"t_req": t_req, "checks": {}, "notes": []}
    nt, nv = np.asarray(nav[0], float), np.asarray(nav[1])
    # state at t_req holds; any sample at/after t_req (plus the one holding at t_req) must not be INDI
    hold = np.searchsorted(nt, t_req, side="right") - 1
    after = nv[max(hold, 0):]
    r["checks"]["a_nav_never_indi"] = bool(nt.size and nt[0] <= t_req and nt[-1] >= t_req and not (after == nav_state).any())
    r["nav_after"] = sorted({int(x) for x in after})
    if not (nt.size and nt[0] <= t_req <= nt[-1]):
        r["notes"].append("no vehicle_status sample at or before and at or after t_req")
    # (b) from the actuator path
    b_ok = True
    if alloc is None or len(alloc[0]) == 0:
        b_ok = False
        r["notes"].append("no vehicle_control_mode: cannot show the stock allocator stayed enabled (FAIL)")
    else:
        at, af = np.asarray(alloc[0], float), np.asarray(alloc[1]).astype(bool)
        h = max(int(np.searchsorted(at, t_req, "right")) - 1, 0)
        r["alloc_enabled_always"] = bool(af[h:].all())
        if at[0] > t_req:
            r["notes"].append("first vehicle_control_mode sample is after t_req")
            b_ok = False
        b_ok &= r["alloc_enabled_always"]
    r["n_motor_dup"] = r["n_motor_dup_upstream"] = None
    if motors_ts is not None:
        mt = np.asarray(motors_ts, float)
        mt = mt[mt >= t_req]
        if mt.size > 3:
            dd = np.diff(mt)
            short = np.flatnonzero(dd < 0.5 * np.median(dd))
            up = 0
            if torque_ts is not None and short.size:
                tq = np.asarray(torque_ts, float)
                for i in short:   # same stamp as the previous record AND two vehicle_torque_setpoint records with it: allocator ran twice on a repeated input
                    if dd[i] == 0 and int((tq == mt[i]).sum()) == 2:
                        up += 1
            r["n_motor_dup_upstream"] = up
            r["n_motor_dup"] = int(short.size) - up
            if up:
                r["notes"].append(f"{up} short actuator_motors interval(s) with a repeated timestamp_sample that vehicle_torque_setpoint also carries twice: "
                                  "upstream duplicated sample (allocator ran twice), not a second publisher, not counted in n_motor_dup")
            b_ok &= r["n_motor_dup"] == 0
    r["n_status_after"] = None
    if status is not None:
        st, act, pub = (np.asarray(x) for x in status)
        m = st >= t_req
        r["n_status_after"], r["n_outputs_published"], r["n_mode_active"] = int(m.sum()), int((pub[m] > 0).sum()), int((act[m] > 0).sum())
        b_ok &= r["n_outputs_published"] == 0 and r["n_mode_active"] == 0
    r["checks"]["b_no_module_output"] = bool(b_ok)
    ext_enum = nav_state - 7
    ev = [(t, "commander_modeswitch_not_avail") for t, i, a in events if i == ID_REJECT and t_req <= t <= t_req + WIN_S and len(a) > 4 and a[4] == ext_enum]
    name = f"External {nav_state - 22}"
    mg = [(t, s) for t, s in msgs if t_req <= t <= t_req + WIN_S and f"Switching to {name} is currently not available" in s]
    r["refusal_logged"] = ev + mg
    r["supporting_not_ready"] = [(t, a[0] if a else None) for t, i, a in events if i == ID_NOT_READY and t_req - NOT_READY_BACK_S <= t <= t_req + WIN_S]
    r["checks"]["c_refusal_logged"] = bool(ev or mg)
    r["thrust_step_pct_hover"] = r["tilt_change_deg"] = None
    if thr is not None:
        tt, c = np.asarray(thr[0], float), np.asarray(thr[1], float)
        hv = _mean(tt, c, t_req - 3, t_req - 1)
        if not (np.isfinite(hv) and hv > 0):
            r["notes"].append(f"hover thrust not measurable ({hv}); step taken against hover_param {hover_param}")
            hv = hover_param if hover_param is not None and np.isfinite(hover_param) and hover_param > 0 else float("nan")
            if not np.isfinite(hv):
                r["checks"]["d_thrust_step"] = False
        r["thrust_step_pct_hover"] = 100 * abs(_mean(tt, c, t_req, t_req + 0.1) - _mean(tt, c, t_req - 0.1, t_req)) / hv if np.isfinite(hv) else None
        if r["thrust_step_pct_hover"] is not None and np.isfinite(r["thrust_step_pct_hover"]):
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
    vc, am = d.get("vehicle_control_mode"), d.get("actuator_motors")
    tqs = d.get("vehicle_torque_setpoint")
    hp = u.initial_parameters.get("MPC_THR_HOVER")
    r = evaluate(t_req, (vs["timestamp"] * 1e-6, vs["nav_state"]),
                 None if st is None else (st["timestamp"] * 1e-6, st["mode_active"], st["outputs_published"]),
                 [] if ev is None else [(ev["timestamp"][k] * 1e-6, int(ev["id"][k]), [int(ev[f"arguments[{j}]"][k]) for j in range(8)]) for k in range(len(ev["id"]))],
                 [(m.timestamp * 1e-6, m.message) for m in u.logged_messages],
                 None if th is None else (th["timestamp"] * 1e-6, -th["xyz[2]"]),
                 None if aa is None else (aa["timestamp"] * 1e-6, np.stack([aa[f"q[{i}]"] for i in range(4)], 1)), nav_state,
                 alloc=None if vc is None else (vc["timestamp"] * 1e-6, vc["flag_control_allocation_enabled"]),
                 motors_ts=None if am is None else am["timestamp_sample"] * 1e-6, hover_param=hp,
                 torque_ts=None if tqs is None else tqs["timestamp_sample"] * 1e-6)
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
              f"tilt_change {r['tilt_change_deg']} refusal {r['refusal_logged']} supporting_not_ready {r['supporting_not_ready']} n_status_after {r['n_status_after']} notes {r['notes']} not_computed {r['not_computed']}")
        rc |= (not r["passed"])
    sys.exit(rc)

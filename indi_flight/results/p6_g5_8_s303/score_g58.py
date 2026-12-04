#!/usr/bin/env python3
"""G5.8 INDI-mode scorer (MODE_GATE_AMENDMENTS row G5.8 rc_loss/link_loss). usage: score_g58.py RUN_DIR   |  --selftest
fault ref   rc: failsafe_flags.manual_control_signal_lost rise - COM_RC_LOSS_T ; link: last telemetry_status gcs heartbeat
            (before the exit) + COM_DL_LOSS_T  (GATES S144 firmware-time definition). Fault time = last override / heartbeat.
exit        first vehicle_status.nav_state change away from 23 at/after the fault; new mode = nav_state after.
limits      exit - timeout <= 1 s ; excursion <= 1 m = max |truth(t) - truth(fault)| (3D, ground truth) over [fault, exit+3 s]
            (reference = hover point at the fault: the INDI setpoint is constant there) ; LOC: tilt > 60 deg or alt loss > 2 m in window."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bench"))
INDI = 23

def first_rise(t, x, t0, thr=0.5):
    prev = None
    for ti, xi in zip(t, x):
        if ti >= t0 and xi > thr and (prev is None or prev <= thr): return int(ti)
        prev = xi

def score(name, t_fault, tmo_s, ref_us, vs_t, vs_nav, gt_t, gt_p, flag_us, tilt=None):
    """pure core. ref_us: firmware time the loss is counted from (last msg); t_fault: injection (last msg) us."""
    timeout = ref_us + tmo_s * 1e6
    ex = next(((int(vs_t[i]), int(vs_nav[i])) for i in range(1, len(vs_t)) if vs_t[i] >= t_fault and vs_nav[i-1] == INDI and vs_nav[i] != INDI), None)
    out = {"row": name, "fault_us": t_fault, "timeout_ref_us": timeout, "flag_us": flag_us}
    if ex is None:
        out.update(exit_us=None, new_nav=None, verdict="FAIL", note="did not leave nav_state 23"); return out
    t_exit, nav = ex
    m = (gt_t >= t_fault) & (gt_t <= t_exit + 3e6)
    i0 = int(np.searchsorted(gt_t, t_fault))
    exc = float(np.linalg.norm(gt_p[m] - gt_p[min(i0, len(gt_p)-1)], axis=1).max())
    dz = float(gt_p[min(i0, len(gt_p)-1), 2] - gt_p[m, 2].min())  # NED z: altitude gain unused; loss = max z increase
    loss_alt = float((gt_p[m, 2] - gt_p[min(i0, len(gt_p)-1), 2]).max())
    dt = (t_exit - timeout) / 1e6
    loc = (tilt is not None and tilt > 60) or loss_alt > 2.0
    ok = dt <= 1.0 and exc <= 1.0 and not loc
    out.update(exit_us=t_exit, new_nav=nav, exit_minus_timeout_s=dt, excursion_m=exc, alt_loss_m=loss_alt, max_tilt_deg=tilt, loc=bool(loc),
               exit_minus_flag_s=None if not flag_us else (t_exit - flag_us) / 1e6, pass_exit=dt <= 1.0, pass_exc=exc <= 1.0, verdict="PASS" if ok else "FAIL")
    return out

def run(d):
    from pyulog import ULog
    meta = json.load(open(d + "/run.json")); ul = ULog(d + "/flight.ulg")
    D = {}
    for x in ul.data_list:
        D.setdefault(x.name, []).append({k: np.asarray(v) for k, v in x.data.items()})
    P = dict(ul.initial_parameters); ch = [(c[0], c[1], c[2]) for c in ul.changed_parameters]
    def par(n, t):
        v = P.get(n)
        for ts, k, val in ch:
            if k == n and ts <= t: v = val
        return v
    ev = {e["name"]: e for e in meta["g5_events"]}
    vs = D["vehicle_status"][0]; gt = D["vehicle_local_position_groundtruth"][0]
    gp = np.stack([gt[k] for k in ("x", "y", "z")], 1)
    att = D.get("vehicle_attitude", [None])[0]
    res = []
    for name in ("rc_loss", "link_loss"):
        if name not in ev: continue
        tap = ev[name]["t_applied_us"]; last = ev[name]["last_msg_us"]
        if name == "rc_loss":
            tmo = par("COM_RC_LOSS_T", tap); ff = D["failsafe_flags"][0]
            flag = first_rise(ff["timestamp"], ff["manual_control_signal_lost"], tap)
            ref = flag - tmo * 1e6 if flag else None
            act = par("NAV_RCL_ACT", tap)
        else:
            tmo = par("COM_DL_LOSS_T", tap); ts = np.sort(np.concatenate([x["timestamp"][x["heartbeat_type_gcs"] > 0] for x in D["telemetry_status"]]))
            vn, vt = vs["nav_state"], vs["timestamp"]
            tex = next((int(vt[i]) for i in range(1, len(vt)) if vt[i] >= tap and vn[i-1] == INDI and vn[i] != INDI), None)
            sel = (ts >= tap - 3e6) & (ts < (tex if tex else 1e18))   # exit bounds the search (stock re-stamps up to ~2.5 s after the last heartbeat)
            ref = int(ts[sel].max()) if sel.any() else None
            vst, gl = vs["timestamp"], vs.get("gcs_connection_lost")
            flag = first_rise(vst, gl, tap) if gl is not None else None
            act = par("NAV_DLL_ACT", tap)
        if ref is None: res.append({"row": name, "verdict": "NOT-COMPUTED", "note": "no flag/heartbeat"}); continue
        tilt = None
        if att is not None:
            q = np.stack([att[f"q[{i}]"] for i in range(4)], 1); m = (att["timestamp"] >= tap)
            tilt = float(np.degrees(np.arccos(np.clip(1 - 2*(q[m,1]**2 + q[m,2]**2), -1, 1))).max())
        r = score(name, tap, tmo, ref, vs["timestamp"], vs["nav_state"], gt["timestamp"], gp, flag, tilt)
        r.update(timeout_s=tmo, configured_action=act, last_msg_us=last, flag_minus_last_msg_s=None if flag is None else (flag - last) / 1e6)
        res.append(r)
    json.dump(res, open(d + "/g58.json", "w"), indent=1); print(json.dumps(res, indent=1))

def selftest():
    t = np.arange(0, 20e6, 1e5); p = np.zeros((len(t), 3)); nav = np.full(len(t), INDI)
    nav[t >= 11.2e6] = 4                          # exits 0.2 s after timeout (fault 10, timeout 1)
    r = score("x", 10e6, 1.0, 10e6, t, nav, t, p, 10.5e6); assert r["verdict"] == "PASS" and abs(r["exit_minus_timeout_s"] - 0.2) < 1e-6, r
    nav2 = np.full(len(t), INDI); nav2[t >= 12.5e6] = 4
    assert score("x", 10e6, 1.0, 10e6, t, nav2, t, p, 0)["verdict"] == "FAIL"   # 1.5 s late
    assert score("x", 10e6, 1.0, 10e6, t, np.full(len(t), INDI), t, p, 0)["verdict"] == "FAIL"  # never leaves
    p2 = p.copy(); p2[t > 12e6, 0] = 1.5
    assert score("x", 10e6, 1.0, 10e6, t, nav, t, p2, 0)["excursion_m"] == 1.5     # inside exit+3 s window
    p3 = p.copy(); p3[t > 14.3e6, 0] = 5       # after exit + 3 s: ignored
    assert score("x", 10e6, 1.0, 10e6, t, nav, t, p3, 0)["verdict"] == "PASS"
    print("selftest OK")
if __name__ == "__main__":
    selftest() if sys.argv[1] == "--selftest" else run(sys.argv[1])

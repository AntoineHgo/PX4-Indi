#!/usr/bin/env python3
"""S311 G5.5 scorer for runs flown by drive.py. usage: score_g55.py RUN_DIR [--nav 23|14]  -> prints a block, one JSON line last.
Key 1 = bench scorers: o1-o7: g55_check.py logic (metrics.trajectory_error_analytic, hold_pos_ned) with the indi_pos_status validity
replaced by the mode-validity below (indi_pos_status does not exist in the INDI mode); offb_vel_step: bench/offb_vel_check.py (S215 fix).
Key 2 = bench/g55_g57_key2.py g55() (independent code, *_groundtruth topics). Limits: o-rows H_lim = max(0.5, 0.125 v_rms) (Q25 B,
g55_traj_limit.run_vrms), V 0.3; vel step rms 0.2, end 0.1, dz 0.3; no LOC. Validity: nav_state == --nav at every vehicle_status sample
of [engage, scenario end] (INDI: 23; PID ref: 14), indi_control_status present (INDI), run.json exit_status ok, trajectory_setpoint /
ground-truth rates reported. Exit 0 PASS both keys, 1 FAIL, 2 INVALID."""
import json, os, subprocess, sys
import numpy as np
B = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench"
sys.path.insert(0, B)
import metrics, g55_check, g55_traj_limit, g55_g57_key2
from pyulog import ULog

d = sys.argv[1].rstrip("/"); nav = int(sys.argv[sys.argv.index("--nav") + 1]) if "--nav" in sys.argv else 23
run = json.load(open(d + "/run.json")); u = ULog(d + "/flight.ulg")
ds = lambda n: next((x.data for x in u.data_list if x.name == n and len(x.data["timestamp"])), None)
ev = {e["name"]: e for e in run["events"]}
out = {"run": os.path.basename(d), "scenario": run["scenario"], "seed": run["seed"], "invalid": []}
if run.get("exit_status") != "ok": out["invalid"].append("exit_status %s: %s" % (run.get("exit_status"), run.get("error")))
t_a = run["t_entry_us"] * 1e-6; t_b = run["t_end_us"] * 1e-6 if "t_end_us" in run else None
vs = ds("vehicle_status")
if vs is None or t_b is None: out["invalid"].append("no vehicle_status / t_end")
else:
    t = vs["timestamp"] * 1e-6; m = (t >= t_a + 0.3) & (t <= t_b)   # first status after the entry edge is 0.16 s after it; +0.3 s margin
    bad = int(np.sum(vs["nav_state"][m] != nav)); out["nav_samples"] = int(m.sum()); out["nav_not_expected"] = bad
    out["nav_hz"] = round(float(m.sum() / (t_b - t_a - 0.3)), 2)
    if m.sum() == 0 or bad: out["invalid"].append("nav_state != %d in %d of %d status samples of the window" % (nav, bad, m.sum()))
ics = ds("indi_control_status")
out["indi_control_status_samples"] = 0 if ics is None else int(len(ics["timestamp"]))
if nav == 23 and ics is None: out["invalid"].append("indi_control_status absent")
sig = {}
for n in ("trajectory_setpoint", "vehicle_local_position_groundtruth", "sim_ground_truth", "indi_control_status", "vehicle_attitude_groundtruth"):
    x = ds(n)
    if x is not None:
        tt = x["timestamp"] * 1e-6; mm = (tt >= t_a) & (tt <= (t_b or tt[-1])); sig[n] = round(float(mm.sum() / max(t_b - t_a, 1e-9)), 1)
out["rate_hz"] = sig
gt, src = metrics.truth_local_position(u); out["truth_source"] = src
if gt is None: out["invalid"].append("no truth")
elif run["scenario"] == "offb_vel_step":
    r = subprocess.run([sys.executable, B + "/offb_vel_check.py", d], capture_output=True, text=True)
    out["key1_text"] = r.stdout.strip().splitlines(); out["k1_exit"] = r.returncode
    for ln in r.stdout.splitlines():
        if ln.startswith("vx RMS err"): out["rms3"] = float(ln.split("last 3 s RMS")[1].split(";")[0])
        if ln.startswith("hold: vx RMS"): out["vend"] = float(ln.split("final |vx|")[1])
        if ln.startswith("z hold:"): out["dz"] = float(ln.split("max |dz|")[1].split(",")[0])
    out["k1"] = {0: "PASS", 1: "FAIL"}.get(r.returncode, "INVALID")
    out["lim"] = {"rms": 0.2, "end": 0.1, "dz": 0.3}
elif run.get("trajectory"):
    t0 = ev["traj"]["t_us"]; t = gt["timestamp"]; m = (t >= t0) & (t < t0 + ev["traj"]["dur_s"] * 1e6)
    pos = np.column_stack([gt[k][m] for k in ("x", "y", "z")])
    st = metrics.trajectory_error_analytic(t[m], pos, run["trajectory"], run["trajectory"]["t0_us"], run["hold_pos_ned"])
    vr = g55_traj_limit.run_vrms(d); hl = g55_traj_limit.h_lim(vr[0] if isinstance(vr, (tuple, list)) else vr)
    out.update(H=st["rms_horizontal_m"], V=st["rms_vertical_m"], v_rms=vr, H_lim=hl, V_lim=0.3)
    out["k1"] = "PASS" if (st["rms_horizontal_m"] <= hl and st["rms_vertical_m"] <= 0.3) else "FAIL"
# key 2
import io, contextlib
try:
    ok2, lines = g55_g57_key2.g55(d); out["key2_text"] = [l.strip() for l in lines]; out["k2"] = "PASS" if ok2 else "FAIL"
    for l in lines:
        if "horizontal RMS" in l: out["H2"] = float(l.split()[2])
        if "vertical RMS" in l: out["V2"] = float(l.split()[2])
    if "H2" in out and "H_lim" in out and out["k2"] == "FAIL" and out["H2"] <= out["H_lim"] and out["V2"] <= 0.3 and "LOC none" in " ".join(lines):
        out["k2"] = "PASS"; out["k2_note"] = "key 2 own H limit 0.5 replaced by Q25 H_lim (as G5_5_RESCORE_Q25)"
except Exception as ex:
    out["k2"] = "INVALID"; out["invalid"].append("key2 %s: %s" % (type(ex).__name__, ex))
out["verdict"] = "INVALID" if out["invalid"] else ("PASS" if out.get("k1") == "PASS" and out.get("k2") == "PASS" else "FAIL")
for l in out.get("key1_text", []): print("  k1|", l)
for l in out.get("key2_text", []): print("  k2|", l)
print(json.dumps({k: v for k, v in out.items() if k not in ("key1_text", "key2_text")}))
sys.exit({"PASS": 0, "FAIL": 1}.get(out["verdict"], 2))

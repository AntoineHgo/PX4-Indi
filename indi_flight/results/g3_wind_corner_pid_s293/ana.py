import sys, glob, os, json, numpy as np
from pyulog import ULog
D = sys.argv[1]
f = sorted(glob.glob(D + "/rootfs/fs/log/*/*.ulg"), key=lambda p: -os.path.getsize(p))[0]
d = {x.name: x.data for x in ULog(f).data_list if x.multi_id == 0}
meta = json.load(open(D + "/meta.json")); on = meta["onset_px4_s"]
g = d["sim_ground_truth"]; t = g["timestamp"] / 1e6
w, x, y, z = [g[f"q[{i}]"] for i in range(4)]
tilt = np.degrees(np.arccos(np.clip(1 - 2 * (x * x + y * y), -1, 1)))
px, py, pz = g["x"], g["y"], g["z"]
m0 = (t >= on - 2) & (t < on)
h0 = (px[m0].mean(), py[m0].mean(), pz[m0].mean())
herr = np.hypot(px - h0[0], py - h0[1]); dz = pz - h0[2]
am = d["actuator_motors"]; ta = am["timestamp"] / 1e6
mot = np.array([am[f"control[{i}]"] for i in range(4)])
dist = np.genfromtxt(D + "/disturbance.csv", delimiter=",", names=True)
out = {"onset": on, "log": f, "hold_truth_xyz": [float(v) for v in h0]}
def win(a, b):
    m = (t >= on + a) & (t < on + b); k = (ta >= on + a) & (ta < on + b)
    dm = (dist["px4_time_s"] >= on + a) & (dist["px4_time_s"] < on + b)
    return {"max_tilt_deg": float(tilt[m].max()), "max_herr_m": float(herr[m].max()), "mean_herr_m": float(herr[m].mean()),
            "alt_min_dev_m": float(np.abs(dz[m]).max()), "max_motor": float(mot[:, k].max()), "min_motor": float(mot[:, k].min()),
            "sat_frac_1.0": float((mot[:, k] >= 0.999).mean()), "max_fx_N": float(dist["fx"][dm].max()), "max_|fy|_N": float(np.abs(dist["fy"][dm]).max()),
            "max_speed_truth": float(np.hypot(g["vx"][m], g["vy"][m]).max())}
out["wind_steady(2-32s)"] = win(2, 32); out["gust(32-35s)"] = win(32, 35); out["calm(35-50s)"] = win(35, 50); out["all(0-50s)"] = win(0, 50)
fl = (t >= on - 8) & (t < on + 52)
out["max_tilt_whole_flight"] = float(tilt[t > on - 10].max()); out["max_alt_loss_m"] = float((-(dz[t > on - 8])).min() * -1) if False else float(np.abs(dz[(t>on-8)&(t<on+52)]).max())
out["LOC"] = bool(out["max_tilt_whole_flight"] > 60 or out["max_alt_loss_m"] > 2)
json.dump(out, open(D + "/metrics.json", "w"), indent=1); print(json.dumps(out, indent=1))

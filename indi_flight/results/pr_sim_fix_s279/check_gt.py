import sys, json, numpy as np
from pyulog import ULog
u = ULog(sys.argv[1]); d = {}
for x in u.data_list: d.setdefault(x.name, []).append(x)
g = d["sim_ground_truth"][0].data
w = d["vehicle_angular_velocity"][0].data
out = {}
ts = g["timestamp_sample"] * 1e-6
dts = np.diff(ts)
out["gt_n"] = int(len(ts)); out["gt_dt_sample_us"] = [float(dts.min()*1e6), float(np.median(dts)*1e6), float(dts.max()*1e6)]
# velocity vs dx/dt of its own x
for ax in "xyz":
    dx = np.diff(g[ax]) / dts
    v = g["v" + ax][1:]
    m = np.abs(dx) < 1e6
    out["v%s_minus_dxdt_maxabs" % ax] = float(np.max(np.abs(v - dx)))
tg = g["timestamp"] * 1e-6
tw = w["timestamp"] * 1e-6
lp = d["vehicle_local_position"][0].data
z = -lp["z"]; tl = lp["timestamp"] * 1e-6
tk = tl[z > 1.0]
t0, t1 = tk[0], tk[-1]
out["flight_window_s"] = [float(t0), float(t1)]
for i, a in enumerate("xyz"):
    gt = g["angular_velocity[%d]" % i]
    gm = (tg > t0) & (tg < t1)
    wm = (tw > t0) & (tw < t1)
    wi = np.interp(tg[gm], tw[wm], w["xyz[%d]" % i][wm])
    gg = gt[gm]
    # gyro-based rate is filtered and delayed: compare after 40 ms moving average of truth
    k = 32
    gs = np.convolve(gg, np.ones(k) / k, mode="same")
    out["w" + a] = {"gt_rms": float(np.sqrt(np.mean(gg**2))), "veh_rms": float(np.sqrt(np.mean(wi**2))),
                    "gt_maxabs": float(np.max(np.abs(gg))), "veh_maxabs": float(np.max(np.abs(wi))),
                    "gt_smoothed_vs_veh_corr": float(np.corrcoef(gs, wi)[0, 1]),
                    "gt_jump_max": float(np.max(np.abs(np.diff(gg))))}
out["yaw_wrap_check_max_abs_wz_over_all"] = float(np.max(np.abs(g["angular_velocity[2]"])))
print(json.dumps(out, indent=1))

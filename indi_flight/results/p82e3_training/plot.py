"""P8.2.e3 plots, seed 1: lemniscate xy path + horizontal error vs time; vx step response. Set B vs baseline (6.5/1.2/2.4)."""
import sys, json
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, metrics
from pyulog import ULog
ROOT = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/"; R = ROOT + "build/p6_refly_frozen_s337/"; B = ROOT + "build/p82e3_training/"; O = ROOT + "indi_flight/results/p82e3_training/"
def load(l, rj):
    run = json.load(open(rj)); u = ULog(l); gt, _ = metrics.truth_local_position(u); return run, gt, {e["name"]: e for e in run["events"]}
runs = {"set B (10/0.6/2.4)": (B + "lem_s1/flight.ulg", B + "lem_s1/run.json", "#257de0"),
        "baseline (6.5/1.2/2.4)": (R + "indi_o1_lemniscate_s1.ulg", R + "work/indi_o1_lemniscate_s1/run.json", "#f47230")}
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for k, (l, rj, c) in runs.items():
    run, gt, ev = load(l, rj); t0 = ev["traj"]["t_us"]; tu = gt["timestamp"].astype(float); m = (tu >= t0) & (tu < t0 + ev["traj"]["dur_s"] * 1e6)
    ref = metrics.analytic_reference(run["trajectory"], run["trajectory"]["t0_us"], run["hold_pos_ned"], tu[m])
    x, y = gt["x"][m], gt["y"][m]; dh = np.hypot(x - ref[:, 0], y - ref[:, 1])
    ax[0].plot(y, x, color=c, lw=1, label=k); ax[1].plot((tu[m] - t0) * 1e-6, dh, color=c, lw=1, label=f"{k}: rms {np.sqrt(np.mean(dh**2)):.3f}, max {dh.max():.3f} m")
ax[0].plot(ref[:, 1], ref[:, 0], "--", color="#7a7a7a", lw=0.8, label="reference"); ax[0].set_xlabel("east y [m]"); ax[0].set_ylabel("north x [m]"); ax[0].set_aspect("equal"); ax[0].legend(fontsize=7); ax[0].set_title("lemniscate path, seed 1")
ax[1].set_xlabel("time in traj segment [s]"); ax[1].set_ylabel("horizontal error [m]"); ax[1].legend(fontsize=7); ax[1].set_title("error vs analytic reference")
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(O + "lemniscate_s1_B_vs_baseline.png", dpi=130)
fig, ax = plt.subplots(figsize=(6, 4))
for k, (l, rj, c) in {"set B": (B + "vstep_s1/flight.ulg", B + "vstep_s1/run.json", "#257de0"), "baseline": (R + "indi_offb_vel_step_s1.ulg", R + "work/indi_offb_vel_step_s1/run.json", "#f47230")}.items():
    run, gt, ev = load(l, rj); t = gt["timestamp"] * 1e-6; i0 = np.argmax(gt["vx"] > 0.1); mm = (t >= t[i0] - 0.3) & (t <= t[i0] + 5)
    ax.plot(t[mm] - t[i0], gt["vx"][mm], color=c, label=k)
ax.axhline(2, color="#7a7a7a", ls="--", lw=.8); ax.set_xlabel("time from vx>0.1 [s]"); ax.set_ylabel("truth vx [m/s]"); ax.legend(); ax.grid(alpha=.3); ax.set_title("2 m/s velocity step, seed 1")
fig.tight_layout(); fig.savefig(O + "vstep_s1_B_vs_baseline.png", dpi=130)

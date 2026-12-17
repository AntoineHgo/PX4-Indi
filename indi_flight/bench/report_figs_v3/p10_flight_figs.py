"""Report v3 figures F08-F11 from the P10 figure flights (build/p10_figflights) plus INDI seeds 1-3 of lem6 / vstep from build/p98_g5.

Run:      /usr/bin/python3 indi_flight/bench/report_figs_v3/p10_flight_figs.py
Self-test: /usr/bin/python3 indi_flight/bench/report_figs_v3/p10_flight_figs.py --selftest
Signal: simulator ground truth (vehicle_local_position_groundtruth), setpoint = trajectory_setpoint linearly interpolated onto the
truth stamps (g3_cache.err_in_window, same as F01-F03). PID flights: MC_INDI_EN=0, PID_PARAMS=none, MPC limits pinned to the INDI values
as drive.py / p83c_pid/pid_cfg.py do (no tuned PID params file)."""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "report_figs_v2"))
sys.path.insert(0, HERE)
import matplotlib.pyplot as plt  # noqa: E402
import style as S  # noqa: E402
from g3_cache import err_in_window  # noqa: E402

S.OUTDIR = os.path.join(S.ROOT, "report", "pdf_v4", "figures")
BUILD = os.path.normpath(os.path.join(S.ROOT, "..", "build"))
COL = {"indi": S.INDIBLUE, "pid": S.INDIGREY}
LAB = {"indi": "INDI", "pid": "PID (stock, PID_PARAMS=none)"}
FOOT = "PID: MC_INDI_EN=0, PID_PARAMS=none, MPC limits pinned to INDI's as in drive.py. Truth = simulator ground truth."
DT = 0.02


R3F_G5 = "r3f_688d/g5"  # final freeze 84a82071, binary 688d81b6; INDI vstep only (no R3F PID vstep exists)


def run_dir(cell, stack, seed, roots=("p10_figflights", "p98_g5")):
    for root in roots:
        d = os.path.join(BUILD, root, f"{cell}_{stack}_s{seed}")
        if os.path.exists(os.path.join(d, "flight.ulg")):
            return d
    return None


def runs(cell, stack, seeds=range(1, 6), roots=("p10_figflights", "p98_g5")):
    return [(s, d) for s in seeds if (d := run_dir(cell, stack, s, roots))]


def load(d):
    """Truth (t abs [s], pos NED, vel NED), setpoint (t, pos), events {name: (t0, dur)} on the log's absolute clock [s]."""
    from pyulog import ULog
    u = ULog(os.path.join(d, "flight.ulg"), ["vehicle_local_position_groundtruth", "trajectory_setpoint"])
    g = u.get_dataset("vehicle_local_position_groundtruth").data
    k = "timestamp_sample" if "timestamp_sample" in g else "timestamp"
    tt = g[k].astype(np.int64) * 1e-6
    pos = np.stack([g[c] for c in "xyz"], 1).astype(float)
    vel = np.stack([g[c] for c in ("vx", "vy", "vz")], 1).astype(float)
    sd = u.get_dataset("trajectory_setpoint").data
    tsp = sd["timestamp"].astype(np.int64) * 1e-6
    sp = np.stack([sd[f"position[{i}]"] for i in range(3)], 1).astype(float)
    rj = json.load(open(os.path.join(d, "run.json")))
    ev = {e["name"]: (e["t_us"] * 1e-6, e["dur_s"]) for e in rj["events"]}
    return dict(tt=tt, pos=pos, vel=vel, tsp=tsp, sp=sp, ev=ev, dir=d)


def traj_err(L):
    t0, dur = L["ev"]["traj"]
    t, ex, ey, ez, cov = err_in_window(L["tt"], L["pos"], L["tsp"], L["sp"], [t0, t0 + dur])
    return t, ex, ey, ez, cov


def rms4(ex, ey, ez):
    return np.array([np.sqrt(np.mean(ex ** 2)), np.sqrt(np.mean(ey ** 2)), np.sqrt(np.mean(ez ** 2)), np.sqrt(np.mean(ex ** 2 + ey ** 2))])


def on_grid(t, v, g):
    return np.interp(g, t, v)


def mean_band(curves, g):
    """curves: list of (t, v). Returns mean, min, max, std on grid g (grid must be inside every curve)."""
    m = np.stack([on_grid(t, v, g) for t, v in curves])
    return m.mean(0), m.min(0), m.max(0), m.std(0)


def common_grid(ts, dt=DT, lo=None):
    a = max(t[0] for t in ts) if lo is None else lo
    return np.arange(a, min(t[-1] for t in ts), dt)


# ---------------------------------------------------------------- figures
def f08(data, name="p10_rms_wind"):
    """data[(cell, stack)] = list of RMS4 arrays (x, y, z, horizontal), one per seed."""
    fig, axs = plt.subplots(1, 4, figsize=(S.FULL, 2.7), sharey=False)
    rng = np.random.default_rng(0)
    for j, (ax, nm) in enumerate(zip(axs, ("x", "y", "z", "horizontal"))):
        for ci, cell in enumerate(("lem6", "wind6")):
            for off, s in ((-0.18, "indi"), (0.18, "pid")):
                r = np.array(data[(cell, s)])[:, j]
                xp = ci + off
                ax.bar(xp, r.mean(), width=0.32, color=COL[s], alpha=0.35)
                ax.vlines(xp, r.min(), r.max(), color=COL[s], lw=1.2)
                ax.plot(xp + rng.uniform(-0.05, 0.05, len(r)), r, ".", ms=3, color=COL[s])
        ax.set_xticks([0, 1]); ax.set_xticklabels(["no wind", "wind 6 m/s"], fontsize=6)
        ax.set_title(nm, fontsize=7)
    axs[0].set_ylabel("RMS tracking error [m]")
    ni = {c: len(data[(c, "indi")]) for c in ("lem6", "wind6")}; npd = {c: len(data[(c, "pid")]) for c in ("lem6", "wind6")}
    h = [plt.Rectangle((0, 0), 1, 1, color=COL[s], alpha=0.5) for s in ("indi", "pid")]
    fig.legend(h, ["INDI: mean bar, min-max line, seed dots", "PID (stock)"], loc="lower center", ncol=2, fontsize=6)
    fig.suptitle(f"Lemniscate, truth vs setpoint. Seeds INDI {ni['lem6']}/{ni['wind6']}, PID {npd['lem6']}/{npd['wind6']} (no wind / wind). " + FOOT[:0], fontsize=7, y=1.0)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); S.save(fig, name)


def f09(data, name="p10_traj_mean"):
    """data[(cell, stack)] = list of (t_from_traj_start, pos(n,3) truth NED, sp(n,3)). Plots x, y, height."""
    fig, axs = plt.subplots(3, 2, figsize=(S.FULL, 5.0), sharex=True)
    for ci, cell in enumerate(("lem6", "wind6")):
        for s in ("pid", "indi"):
            L = data[(cell, s)]
            g = common_grid([c[0] for c in L], lo=0.0)
            for r, (comp, sgn) in enumerate(((0, 1), (1, 1), (2, -1))):
                m, lo, hi, _ = mean_band([(c[0], sgn * c[1][:, comp]) for c in L], g)
                axs[r, ci].fill_between(g, lo, hi, color=COL[s], alpha=0.25, lw=0)
                axs[r, ci].plot(g, m, color=COL[s], lw=0.9, label=LAB[s].split(" (")[0] if (r == 0 and ci == 0) else None)
        sp = data[(cell, "indi")][0]
        for r, (comp, sgn) in enumerate(((0, 1), (1, 1), (2, -1))):
            axs[r, ci].plot(sp[0], sgn * sp[2][:, comp], color=S.INDIORANGE, lw=0.6, ls="--", label="setpoint (INDI seed 1)" if (r == 0 and ci == 0) else None)
        axs[0, ci].set_title("no wind (lem6)" if cell == "lem6" else "steady wind 6 m/s", fontsize=7)
        axs[2, ci].set_xlabel("time from start of trajectory [s]")
    for r, nm in enumerate(("x north [m]", "y east [m]", "height above ground rest [m]")):
        axs[r, 0].set_ylabel(nm)
    n = {k: len(v) for k, v in data.items()}
    fig.suptitle("Seeds INDI/PID: lem6 %d/%d, wind6 %d/%d. Line mean, band min-max over seeds." % (n[("lem6", "indi")], n[("lem6", "pid")], n[("wind6", "indi")], n[("wind6", "pid")]), fontsize=7, y=1.0)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    h, l = axs[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, fontsize=6)
    S.save(fig, name)


def f10(data, name="p10_gust_hover"):
    """data[stack] = list of (t_from_onset, dev(n,3) NED deviation from pre-gust hold)."""
    fig, axs = plt.subplots(3, 1, figsize=(S.FULL, 4.8), sharex=True)
    for s in ("pid", "indi"):
        L = data[s]
        g = common_grid([c[0] for c in L], lo=-2.0)
        for a, (nm, f) in zip(axs, (("horiz. dev. [m]", lambda d: np.hypot(d[:, 0], d[:, 1])),
                                    ("y dev. (gust axis) [m]", lambda d: d[:, 1]),
                                    ("height dev. [m]", lambda d: -d[:, 2]))):
            m, lo, hi, _ = mean_band([(c[0], f(c[1])) for c in L], g)
            a.fill_between(g, lo, hi, color=COL[s], alpha=0.25, lw=0)
            a.plot(g, m, color=COL[s], lw=0.9, label=LAB[s].split(" (")[0])
            a.set_ylabel(nm)
    axs[0].legend(loc="upper right", fontsize=6)
    axs[-1].set_xlabel("time from gust onset [s]")
    fig.suptitle("Hover, gust_y (gust_hover18) 3 -> 18 m/s peak (1-cos). Seeds INDI %d, PID %d. Mean, min-max band." % (len(data["indi"]), len(data["pid"])), fontsize=7, y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.98)); S.save(fig, name)


def f11(data, name="p10_vstep"):
    """data[stack] = list of (t_from_step, vx(n)). Step 0 -> 2 m/s."""
    fig, ax = plt.subplots(figsize=(S.FULL, 2.8))
    for s in ("pid", "indi"):
        L = data[s]
        g = common_grid([c[0] for c in L], lo=-1.0)
        m, lo, hi, _ = mean_band(L, g)
        ax.fill_between(g, lo, hi, color=COL[s], alpha=0.25, lw=0)
        ax.plot(g, m, color=COL[s], lw=0.9, label=f"{LAB[s].split(' (')[0]} (n={len(L)})")
    ax.axhline(2.0, color=S.INDIORANGE, lw=0.6, ls="--", label="commanded 2 m/s")
    ax.set_xlabel("time from velocity step command [s]"); ax.set_ylabel("ground-truth vx [m/s]")
    ax.legend(fontsize=6, loc="lower right"); ax.set_title("Velocity step 0 -> 2 m/s. Mean, min-max band over seeds.", fontsize=7)
    fig.tight_layout(); S.save(fig, name)


# ---------------------------------------------------------------- data + metrics
def step_metrics(t, v, target=2.0):
    """10-90 % rise time, overshoot [%] and time to stay within 5 % of target, from t=0 command."""
    t10 = t[np.argmax(v >= 0.1 * target)] if (v >= 0.1 * target).any() else np.nan
    t90 = t[np.argmax(v >= 0.9 * target)] if (v >= 0.9 * target).any() else np.nan
    os_ = max(0.0, (v.max() - target) / target * 100)
    out = np.nonzero(np.abs(v - target) > 0.05 * target)[0]
    ts = t[out[-1]] if len(out) and out[-1] < len(t) - 1 else np.nan
    return t90 - t10, os_, ts


def vstep_main():
    """p10_vstep only: INDI seeds from R3F g5 (688d81b6), PID seeds from p10_figflights (no R3F PID vstep)."""
    d11, summ = {"indi": [], "pid": []}, []
    for s, roots in (("indi", (R3F_G5,)), ("pid", ("p10_figflights",))):
        for seed, d in runs("vstep", s, range(1, 4), roots):
            L = load(d)
            t0, dur = L["ev"]["vstep"]
            m = (L["tt"] >= t0 - 1.0) & (L["tt"] <= t0 + dur)
            d11[s].append((L["tt"][m] - t0, L["vel"][m][:, 0]))
            mm = (L["tt"] >= t0) & (L["tt"] <= t0 + dur)
            rt, os_, ts = step_metrics(L["tt"][mm] - t0, L["vel"][mm][:, 0])
            summ.append(f"vstep {s} s{seed} [{os.path.relpath(d, BUILD)}]: rise10-90={rt:.2f}s overshoot={os_:.1f}% settle5%={ts:.2f}s |vy|max={np.abs(L['vel'][mm][:, 1]).max():.2f}")
    f11(d11)
    print("\n".join(summ))


def main():
    out = {}
    summ = []
    d8, d9, d10, d11 = {}, {"pid": None}, {"indi": [], "pid": []}, {"indi": [], "pid": []}
    d9 = {}
    for cell in ("lem6", "wind6"):
        for s in ("indi", "pid"):
            R, T = [], []
            for seed, d in runs(cell, s):
                L = load(d)
                t, ex, ey, ez, cov = traj_err(L)
                R.append(rms4(ex, ey, ez))
                t0, dur = L["ev"]["traj"]
                m = (L["tt"] >= t0) & (L["tt"] <= t0 + dur)
                pos = L["pos"][m].copy(); pos[:, :] -= 0  # absolute NED, z up is -z
                z_rest = np.nanmedian(L["pos"][L["tt"] <= L["tt"][0] + 1.0, 2])
                pos[:, 2] -= z_rest
                spm = np.stack([np.interp(L["tt"][m], L["tsp"], L["sp"][:, j]) for j in range(3)], 1)
                T.append((L["tt"][m] - t0, pos, spm))
                summ.append(f"{cell} {s} s{seed} rms x/y/z/h = " + " ".join("%.3f" % v for v in R[-1]) + f" cov={cov:.2f}")
            d8[(cell, s)] = R; d9[(cell, s)] = T
    f08(d8); f09(d9)
    for cell in ("lem6", "wind6"):
        for s in ("indi", "pid"):
            r = np.array(d8[(cell, s)])
            summ.append(f"MEAN {cell} {s} n={len(r)} rms x/y/z/h = " + " ".join("%.3f" % v for v in r.mean(0)) + "  min-max h %.3f-%.3f" % (r[:, 3].min(), r[:, 3].max()))
    # gust
    for s in ("indi", "pid"):
        for seed, d in runs("gust_hover18", s):
            L = load(d)
            on = json.load(open(os.path.join(d, "disturbance_trigger.json")))["onset_px4_s"]
            pre = (L["tt"] >= on - 3.0) & (L["tt"] < on)
            ref = np.nanmedian(L["pos"][pre], 0)
            m = (L["tt"] >= on - 2.0) & (L["tt"] <= on + 25.0)
            dev = L["pos"][m] - ref
            d10[s].append((L["tt"][m] - on, dev))
            with open(os.path.join(d, "disturbance.csv")) as f:
                fx = np.array([float(r["fx"]) for r in csv.DictReader(f)])
            h = np.hypot(dev[:, 0], dev[:, 1])
            summ.append(f"gust {s} s{seed}: peak applied fx={fx.max():.2f} N (min {fx.min():.2f}), max horiz dev={h.max():.3f} m, max |dz|={np.abs(dev[:, 2]).max():.3f} m, max vx={L['vel'][m][:, 0].max():.2f}")
    f10(d10)
    # vstep
    for s in ("indi", "pid"):
        for seed, d in runs("vstep", s, range(1, 4)):
            L = load(d)
            t0, dur = L["ev"]["vstep"]
            m = (L["tt"] >= t0 - 1.0) & (L["tt"] <= t0 + dur)
            d11[s].append((L["tt"][m] - t0, L["vel"][m][:, 0]))
            mm = (L["tt"] >= t0) & (L["tt"] <= t0 + dur)
            rt, os_, ts = step_metrics(L["tt"][mm] - t0, L["vel"][mm][:, 0])
            summ.append(f"vstep {s} s{seed}: rise10-90={rt:.2f}s overshoot={os_:.1f}% settle5%={ts:.2f}s |vy|max={np.abs(L['vel'][mm][:, 1]).max():.2f}")
    f11(d11)
    print("\n".join(summ))


# ---------------------------------------------------------------- self-test
def selftest():
    import tempfile
    # rms4: ex = 0.3*sqrt2*sin, ey = 0, ez = 0.01 const
    t = np.arange(0, 20, 0.01); ex = 0.3 * np.sqrt(2) * np.sin(2 * np.pi * t / 4)
    r = rms4(ex, np.zeros_like(ex), np.full_like(ex, 0.01))
    assert np.allclose(r, [0.3, 0, 0.01, 0.3], atol=2e-3), r
    # mean_band on constant offsets 0..4 -> mean 2, min 0, max 4, std sqrt(2)
    g = np.arange(0, 5, 0.1)
    m, lo, hi, sd = mean_band([(g, np.full_like(g, float(k))) for k in range(5)], g)
    assert np.allclose(m, 2) and np.allclose(lo, 0) and np.allclose(hi, 4) and np.allclose(sd, np.sqrt(2))
    # step_metrics on first-order lag tau 0.5: 10-90 rise = tau*ln(9) = 1.0986, no overshoot, 5 % settle = tau*ln(20) = 1.498
    tt = np.arange(0, 5, 0.001); v = 2 * (1 - np.exp(-tt / 0.5))
    rt, os_, ts = step_metrics(tt, v)
    assert abs(rt - 0.5 * np.log(9)) < 3e-3 and os_ == 0 and abs(ts - 0.5 * np.log(20)) < 3e-3, (rt, os_, ts)
    # figures render from synthetic data
    S.OUTDIR = tempfile.mkdtemp()
    rng = np.random.default_rng(1)
    d8 = {(c, s): [rng.uniform(0.05, 0.2, 4) for _ in range(3)] for c in ("lem6", "wind6") for s in ("indi", "pid")}
    f08(d8, "t08")
    tt = np.arange(0, 17, 0.02)
    d9 = {(c, s): [(tt, np.stack([np.sin(tt), np.cos(tt), np.zeros_like(tt)], 1) + 0.01 * k, np.zeros((len(tt), 3))) for k in range(3)]
          for c in ("lem6", "wind6") for s in ("indi", "pid")}
    f09(d9, "t09")
    tg = np.arange(-2, 25, 0.02)
    d10 = {s: [(tg, np.stack([np.exp(-tg ** 2) * (k + 1), np.zeros_like(tg), np.zeros_like(tg)], 1)) for k in range(3)] for s in ("indi", "pid")}
    f10(d10, "t10")
    d11 = {s: [(np.arange(-1, 5, 0.02), np.clip(2 * (1 - np.exp(-np.arange(-1, 5, 0.02) / 0.5)), 0, 2)) for _ in range(3)] for s in ("indi", "pid")}
    f11(d11, "t11")
    assert all(os.path.exists(os.path.join(S.OUTDIR, f"t{n}.pdf")) for n in ("08", "09", "10", "11"))
    print("selftest OK")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else vstep_main() if "--vstep" in sys.argv else main()

"""Report v3 figures F01 g3_err_bands, F02 g3_rms_axes, F03 g3_err_ecdf, F15 g3_rms_scatter from the g3_cache.py npz files.

Run: /usr/bin/python3 indi_flight/bench/report_figs_v3/g3_figs.py   (needs build/figcache_g3/g3_{indi,pid}.npz from g3_cache.py)
Population: all 150 draws per stack are loaded. A draw enters the curves/RMS of BOTH stacks only if both stacks have a scored
window (the paired set); draws without one (INDI exited to stock or timed out before the traj segment) are never dropped silently:
they are counted on every figure, drawn as x markers in F15, and listed in report/v3/FIGS_G3_S478.md."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "report_figs_v2"))
import matplotlib.pyplot as plt  # noqa: E402
import style as S  # noqa: E402

S.OUTDIR = os.environ.get("G3_OUTDIR", os.path.join(S.ROOT, "report", "pdf_v4", "figures"))
CACHE = os.path.normpath(os.path.join(S.ROOT, "..", os.environ.get("G3_CACHE", os.path.join("build", "figcache_g3_q67"))))  # v3: G3_CACHE=build/figcache_g3
AX = ("x", "y", "z")
GRID_DT = 0.05


def load(stack, cache=CACHE):
    d = np.load(os.path.join(cache, f"g3_{stack}.npz"), allow_pickle=True)
    return {k: d[k] for k in d.files}


def scored(d):
    return np.array([len(t) > 0 for t in d["t"]])


def rms_axes(d):
    """(n,4) RMS of ex, ey, ez and horizontal sqrt(mean(ex^2+ey^2)); NaN rows for draws without samples."""
    out = np.full((len(d["t"]), 4), np.nan)
    for i, (x, y, z) in enumerate(zip(d["ex"], d["ey"], d["ez"])):
        if len(x):
            out[i] = [np.sqrt(np.mean(x ** 2)), np.sqrt(np.mean(y ** 2)), np.sqrt(np.mean(z ** 2)), np.sqrt(np.mean(x ** 2 + y ** 2))]
    return out


def band(ts, es, lo=5, hi=95, dt=GRID_DT):
    """Median and lo-hi percentile band over draws on a common grid (linear interpolation of each draw; grid ends at the shortest draw)."""
    tmax = min(t[-1] for t in ts)
    g = np.arange(0.0, tmax, dt)
    m = np.stack([np.interp(g, t, e) for t, e in zip(ts, es)])
    return g, np.median(m, 0), np.percentile(m, lo, 0), np.percentile(m, hi, 0)


def ecdf(v):
    v = np.sort(np.asarray(v)); return v, np.arange(1, len(v) + 1) / len(v)


def paired(di, dp):
    """Boolean mask of draws scored on both stacks; also checks the idx vectors are identical."""
    assert (di["idx"] == dp["idx"]).all(), "draw index order differs"
    return scored(di) & scored(dp)


def note(di, dp, m):
    n = len(di["idx"])
    return f"{n} draws per stack; {int(m.sum())} paired and scored, {n - int(m.sum())} INDI draws without scored window (early exits and refused entries)"


COL = {"indi": S.INDIBLUE, "pid": S.INDIGREY}
LAB = {"indi": "INDI", "pid": "PID (stock)"}


def f01(di, dp, m):
    fig, axs = plt.subplots(3, 1, figsize=(S.FULL, 5.2), sharex=True)
    for a, k, nm in zip(axs, ("ex", "ey", "ez"), ("x (north)", "y (east)", "z (height, up)")):
        for s, d in (("pid", dp), ("indi", di)):
            ts = [t for t, mm in zip(d["t"], m) if mm]; es = [e for e, mm in zip(d[k], m) if mm]
            g, med, lo, hi = band(ts, es)
            a.fill_between(g, lo, hi, color=COL[s], alpha=0.22, lw=0)
            a.plot(g, med, color=COL[s], label=LAB[s] if k == "ex" else None)
        a.axhline(0, color="#999999", lw=0.5)
        a.set_ylabel(f"error {nm} [m]")
    axs[-1].set_xlabel("time from start of the scored lemniscate segment [s]")
    fig.suptitle(note(di, dp, m), fontsize=7, y=1.0)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, [x + ": median, 5-95 % band" for x in l], loc="lower center", ncol=2)
    S.save(fig, "g3_err_bands")


def f02(di, dp, m):
    ri, rp = rms_axes(di)[m], rms_axes(dp)[m]
    fig, ax = plt.subplots(figsize=(S.FULL, 3.0))
    rng = np.random.default_rng(0)
    for j, nm in enumerate(("x", "y", "z", "horizontal")):
        for off, s, r in ((-0.2, "indi", ri), (0.2, "pid", rp)):
            ax.boxplot(r[:, j], positions=[j + off], widths=0.3, showfliers=False, patch_artist=True,
                       boxprops=dict(facecolor="none", edgecolor=COL[s]), medianprops=dict(color=COL[s], lw=1.5),
                       whiskerprops=dict(color=COL[s]), capprops=dict(color=COL[s]))
            ax.plot(j + off + rng.uniform(-0.07, 0.07, len(r)), r[:, j], ".", ms=2.5, color=COL[s], alpha=0.5, label=LAB[s] if j == 0 else None)
    ax.set_xticks(range(4)); ax.set_xticklabels(["x", "y", "z", "horizontal"])
    ax.set_ylabel("RMS tracking error [m]")
    ax.legend(loc="upper left", markerscale=3)
    ax.set_title(note(di, dp, m), fontsize=7)
    fig.tight_layout(); S.save(fig, "g3_rms_axes")


def f03(di, dp, m):
    fig, axs = plt.subplots(1, 2, figsize=(S.FULL, 2.9))
    for s, d in (("pid", dp), ("indi", di)):
        h = np.concatenate([np.hypot(x, y) for x, y, mm in zip(d["ex"], d["ey"], m) if mm])
        v = np.abs(np.concatenate([z for z, mm in zip(d["ez"], m) if mm]))
        for a, e, ls in ((axs[0], h, "-"), (axs[0], v, "--")):
            xs, ys = ecdf(e)
            sel = np.linspace(0, len(xs) - 1, 2000).astype(int)
            a.plot(xs[sel], ys[sel], ls, color=COL[s])
            axs[1].plot(xs[sel], 1 - ys[sel] + 1.0 / len(xs), ls, color=COL[s])
    axs[0].set_xlabel("absolute error [m]"); axs[0].set_ylabel("ECDF"); axs[0].set_xlim(0, None)
    axs[1].set_yscale("log"); axs[1].set_xlabel("absolute error [m]"); axs[1].set_ylabel("exceedance 1 - ECDF")
    from matplotlib.lines import Line2D
    axs[0].legend(handles=[Line2D([], [], color=COL["indi"], label="INDI"), Line2D([], [], color=COL["pid"], label="PID (stock)"),
                           Line2D([], [], color="k", ls="-", label="horizontal"), Line2D([], [], color="k", ls="--", label="vertical |z|")],
                  loc="lower right")
    fig.suptitle(note(di, dp, m).replace("; ", "\n") + "\nsamples pooled over paired draws", fontsize=7, y=1.04)
    fig.tight_layout(); S.save(fig, "g3_err_ecdf")


def f15(di, dp, m):
    rh_i, rh_p = rms_axes(di)[:, 3], rms_axes(dp)[:, 3]
    fault = dp["fault"].astype(bool); ws = dp["wind_steady"]
    fig, ax = plt.subplots(figsize=(S.FULL * 0.8, 3.6))
    hi = np.nanmax(np.r_[rh_i, rh_p]) * 1.08
    ax.plot([0, hi], [0, hi], color=S.INDIORANGE, lw=0.8, label="y = x (equal)")
    sc = None
    for f, mk, lab in ((False, "o", "no motor fault"), (True, "^", "motor fault draw")):
        s = m & (fault == f)
        sc = ax.scatter(rh_p[s], rh_i[s], c=ws[s], cmap="viridis", vmin=0, vmax=8, marker=mk, s=22, edgecolor="k", linewidths=0.3, label=lab)
    nw = ~scored(di)
    if nw.any():   # draws with no INDI scored window: x markers on a strip above the data, PID RMS on the x axis
        ys = np.full(int(nw.sum()), hi * 1.05)
        ax.scatter(rh_p[nw], ys, c=ws[nw], cmap="viridis", vmin=0, vmax=8, marker="x", s=22, linewidths=0.9, label=f"INDI no scored window ({int(nw.sum())})")
        hi *= 1.1
    ax.set_xlim(0, hi); ax.set_ylim(0, hi)
    cb = fig.colorbar(sc, ax=ax); cb.set_label("steady wind speed factor [m/s]")
    ax.set_xlabel("PID horizontal RMS error [m]"); ax.set_ylabel("INDI horizontal RMS error [m]")
    ax.legend(loc="upper left", fontsize=7)
    ax.set_title(note(di, dp, m), fontsize=6.5)
    fig.tight_layout(); S.save(fig, "g3_rms_scatter")


def loadx(stack, cache=CACHE):
    d = np.load(os.path.join(cache, f"g3x_{stack}.npz"), allow_pickle=True)
    return {k: d[k] for k in d.files}


def group_counts(scored_mask, fault):
    """Pure. Returns {(group, 'n'|'scored'|'unscored'): int} for group in fault / nofault."""
    out = {}
    for g, sel in (("fault", fault), ("nofault", ~fault)):
        out[(g, "n")] = int(sel.sum()); out[(g, "scored")] = int((sel & scored_mask).sum()); out[(g, "unscored")] = int((sel & ~scored_mask).sum())
    return out


def _box(ax, pos, v, col, rng, hatch=None, label=None):
    v = v[np.isfinite(v)]
    if not len(v):
        return
    ax.boxplot(v, positions=[pos], widths=0.3, showfliers=False, patch_artist=True, boxprops=dict(facecolor="none", edgecolor=col, hatch=hatch),
               medianprops=dict(color=col, lw=1.5), whiskerprops=dict(color=col), capprops=dict(color=col))
    ax.plot(pos + rng.uniform(-0.07, 0.07, len(v)), v, ".", ms=2.5, color=col, alpha=0.5, label=label)


def f05(di, dp, m):
    xi, xp = loadx("indi"), loadx("pid")
    assert (xi["idx"] == di["idx"]).all() and (xp["idx"] == dp["idx"]).all()
    rh_i, rh_p = rms_axes(di)[:, 3], rms_axes(dp)[:, 3]
    fig, axs = plt.subplots(1, 2, figsize=(S.FULL, 3.2))
    for a, key, yl in ((axs[0], "motor_std", "motor command std [norm., mean of 4]"), (axs[1], "motor_peak", "peak motor command [norm.]")):
        for s, rh, x in (("pid", rh_p, xp), ("indi", rh_i, xi)):
            a.scatter(rh[m], x[key][m], s=12, color=COL[s], alpha=0.75, edgecolor="k", linewidths=0.2, label=f"{LAB[s]} (n={int(m.sum())})")
        a.set_xlabel("horizontal RMS error [m]"); a.set_ylabel(yl)
    axs[0].legend(loc="best")
    fig.suptitle(note(di, dp, m).replace("; ", "\n") + "\nactuator_motors logged at %.0f Hz, window = traj segment" % np.nanmedian(xi["motor_hz"]), fontsize=6.5, y=1.07)
    fig.tight_layout(); S.save(fig, "g3_effort")
    return {s: (np.nanmedian(x["motor_std"][m]), np.nanmedian(x["motor_peak"][m])) for s, x in (("indi", xi), ("pid", xp))}


def f06(di, dp, m):
    xi, xp = loadx("indi"), loadx("pid")
    rng = np.random.default_rng(0)
    fig, axs = plt.subplots(1, 2, figsize=(S.FULL, 3.3))
    deg = 180 / np.pi
    names = ("roll", "pitch", "yaw")
    for a, key, unit, ttl in ((axs[0], "att_rms", "deg", "attitude error RMS"), (axs[1], "rate_rms", "deg/s", "body-rate error RMS")):
        for j, nm in enumerate(names):
            _box(a, j + 0.2, xp[key][m, j] * deg, COL["pid"], rng, label=f"{LAB['pid']} vs logged setpoint" if j == 0 else None)
            if key == "att_rms" and j < 2:   # INDI: derived reference, hatched
                _box(a, j - 0.2, xi["tilt_rms"][m, j] * deg, COL["indi"], rng, hatch="//", label="INDI vs tilt derived from acceleration_setpoint" if j == 0 else None)
            else:
                a.text(j - 0.2, 0.8, "INDI: no\nsetpoint\nlogged", transform=a.get_xaxis_transform(), ha="center", va="bottom", fontsize=5.5, color=COL["indi"])
        a.set_xticks(range(3)); a.set_xticklabels(names); a.set_ylabel(f"{ttl} [{unit}]"); a.set_title(ttl, fontsize=7)
    axs[0].set_ylim(top=axs[0].get_ylim()[1] * 1.25); axs[0].legend(loc="upper left", fontsize=5.5, markerscale=3)
    fig.suptitle(note(di, dp, m).replace("; ", "\n") + "\nINDI logs no vehicle_attitude_setpoint / vehicle_rates_setpoint in the traj window (0 samples);\nINDI roll/pitch use a derived reference, not the same definition as PID",
                 fontsize=6, y=1.1)
    fig.tight_layout(); S.save(fig, "g3_att_rate")


def f07(di, dp, m):
    xi, xp = loadx("indi"), loadx("pid")
    rng = np.random.default_rng(0)
    fig, axs = plt.subplots(1, 2, figsize=(S.FULL, 3.3))
    cnt = {}
    for s, d, x in (("indi", di, xi), ("pid", dp, xp)):
        sc = scored(d); fl = x["fault"].astype(bool); r = rms_axes(d)
        cnt[s] = group_counts(sc, fl)
        for a, col in ((axs[0], 3), (axs[1], 2)):
            for g, sel, off in ((0, ~fl, 0.0), (1, fl, 1.0)):
                _box(a, g + (-0.18 if s == "indi" else 0.18), r[sel & sc, col], COL[s], rng, label=LAB[s] if g == 0 and col == 3 else None)
    for a, nm in zip(axs, ("horizontal", "z (height)")):
        a.set_xticks([0, 1]); a.set_xticklabels(["no motor fault", "motor fault"]); a.set_ylabel(f"{nm} RMS error [m]"); a.set_title(nm, fontsize=7)
    axs[0].legend(loc="upper left")
    txt = "; ".join(f"{LAB[s]}: no fault {cnt[s][('nofault','scored')]} scored/{cnt[s][('nofault','unscored')]} unscored, fault {cnt[s][('fault','scored')]}/{cnt[s][('fault','unscored')]}" for s in ("indi", "pid"))
    fig.suptitle("150 draws per stack (fault = draw_factors weak_motor.on, %d draws); each stack uses its own scored draws\n%s" % (cnt["indi"][("fault", "n")], txt), fontsize=6.5, y=1.04)
    fig.tight_layout(); S.save(fig, "g3_fault")
    return cnt


def main():
    S.apply()
    di, dp = load("indi"), load("pid")
    m = paired(di, dp)
    for f in (f01, f02, f03, f15):
        f(di, dp, m)
    if os.path.exists(os.path.join(CACHE, "g3x_indi.npz")):
        print("F05", f05(di, dp, m)); f06(di, dp, m); print("F07", f07(di, dp, m))
    print("done", int(m.sum()), "paired")


if __name__ == "__main__":
    main()

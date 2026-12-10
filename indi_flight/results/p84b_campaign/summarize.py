#!/usr/bin/python3
"""Tabulate and plot the P8.4 INDI vs tuned-PID comparison campaign.

Usage: summarize.py [folder]   (default: the folder this script lives in)
Reads CELLS.tsv and m_<cell>_<stack>_s<seed>.json, writes SUMMARY.md,
SUMMARY.csv and summary.png into the folder.
"""
import csv
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

STACKS = ("indi", "pid")
SEEDS = (1, 2, 3)
COLORS = {"indi": "#0072B2", "pid": "#D55E00"}  # Okabe-Ito blue / vermillion
EXCLUDED = "m_gust_hover_indi_s1.json"


def read_cells(folder):
    with open(os.path.join(folder, "CELLS.tsv")) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    return [(r["cell"], r["metric_keys"].split(",")) for r in rows]


def load_runs(folder, cell, stack):
    """Return {seed: metrics dict} for the runs that exist."""
    out = {}
    for s in SEEDS:
        p = os.path.join(folder, "m_%s_%s_s%d.json" % (cell, stack, s))
        if os.path.exists(p):
            with open(p) as f:
                out[s] = json.load(f)
    return out


def values(runs, key):
    return [float(r[key]) for r in runs.values()
            if key in r and r[key] is not None and np.isfinite(float(r[key]))]


def stat(vals):
    if not vals:
        return None
    return float(np.mean(vals)), float(np.min(vals)), float(np.max(vals)), len(vals)


def build_table(folder):
    cells = read_cells(folder)
    data = {(c, s): load_runs(folder, c, s) for c, _ in cells for s in STACKS}
    rows = []
    for c, keys in cells:
        for k in keys:
            rows.append((c, k, {s: stat(values(data[(c, s)], k)) for s in STACKS}))
    return cells, data, rows


def fmt(st):
    if st is None:
        return "n=0"
    m, lo, hi, n = st
    return "%.3g [%.3g-%.3g] n=%d" % (m, lo, hi, n)


def write_tables(folder, rows):
    with open(os.path.join(folder, "SUMMARY.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell", "metric"] + [h for s in STACKS
                   for h in (s + "_mean", s + "_min", s + "_max", s + "_n")])
        for c, k, d in rows:
            line = [c, k]
            for s in STACKS:
                st = d[s]
                line += ["", "", "", 0] if st is None else \
                    ["%.6g" % st[0], "%.6g" % st[1], "%.6g" % st[2], st[3]]
            w.writerow(line)
    with open(os.path.join(folder, "SUMMARY.md"), "w") as f:
        f.write("# P8.4 comparison summary: INDI vs tuned PID\n\n")
        f.write("Entries: mean [min-max] n=seeds over seeds 1-3. "
                "`n=0` means no run available.\n\n")
        f.write("| cell | metric | INDI | PID |\n|---|---|---|---|\n")
        for c, k, d in rows:
            f.write("| %s | %s | %s | %s |\n" % (c, k, fmt(d["indi"]), fmt(d["pid"])))
        f.write("\n*Footnote: `%s` (old 9 m/s peak gust cell) is not in CELLS.tsv "
                "and is excluded.*\n" % EXCLUDED)


def cell_points(data, cell, stack, key):
    return [float(r[key]) for r in data.get((cell, stack), {}).values() if key in r]


def plot(folder, data, cells):
    names = [c for c, _ in cells]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))

    def draw(ax, cell_list, xs, key, ls, label_sfx):
        for s in STACKS:
            mx, my = [], []
            for c, x in zip(cell_list, xs):
                if c not in names:
                    continue
                pts = cell_points(data, c, s, key)
                if not pts:
                    continue
                ax.scatter([x] * len(pts), pts, color=COLORS[s], s=18, alpha=0.6,
                           marker="o" if ls == "-" else "s", zorder=3)
                mx.append(x)
                my.append(np.mean(pts))
            if mx:
                ax.plot(mx, my, ls, color=COLORS[s], lw=1.8,
                        label="%s %s" % (s.upper(), label_sfx))

    def tilt_label(c):
        t = [float(r["tilt_max_deg"]) for s in STACKS for r in data.get((c, s), {}).values()
             if "tilt_max_deg" in r]
        return (c, np.mean(t)) if t else (c, None)

    # (a) aggressiveness
    ax = axes[0]
    ac = ["lem_slow", "lem5", "lem6"]
    info = [tilt_label(c) for c in ac]
    # numeric tilt axis only if every cell has data; else categorical order
    xs = [t for _, t in info] if all(t is not None for _, t in info) \
        else list(range(len(ac)))
    for key, ls, sfx in (("h_rms", "-", "h_rms"), ("h_max", "--", "h_max")):
        draw(ax, ac, xs, key, ls, sfx)
    ax.set_xticks(xs)
    ax.set_xticklabels([("%s\n%.0f deg" % (c, t)) if t is not None else c
                        for c, t in info])
    ax.set_xlabel("nominal aggressiveness: lemniscate peak tilt [deg]")
    ax.set_ylabel("horizontal tracking error [m]")
    ax.set_title("(a) error vs trajectory aggressiveness (no wind)")

    # (b) wind
    ax = axes[1]
    wc = ["lem6", "wind3_o1lem", "wind6_o1lem", "wind9_o1lem"]
    wx = [0, 3, 6, 9]
    for key, ls, sfx in (("h_rms", "-", "h_rms"), ("h_max", "--", "h_max")):
        draw(ax, wc, wx, key, ls, sfx)
    ax.set_xticks(wx)
    ax.set_xlabel("steady wind [m/s] (o1 lemniscate)")
    ax.set_ylabel("horizontal tracking error [m]")
    ax.set_title("(b) error vs steady wind level")

    for ax in axes:
        ax.grid(alpha=0.3)
        ax.set_ylim(bottom=0)
        ax.legend(fontsize=8, title="solid/circles: rms, dashed/squares: max")
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "summary.png"), dpi=130)
    plt.close(fig)


def main(folder=None):
    folder = folder or os.path.dirname(os.path.abspath(__file__))
    cells, data, rows = build_table(folder)
    write_tables(folder, rows)
    plot(folder, data, cells)
    return rows


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

"""F13: roll/pitch shaped acceleration step (G2.STEP_RP), scorer signal (10 Hz filtered truth accel along setpoint) / a_sp."""
import json
import os
import re
import sys

import matplotlib.pyplot as plt
import numpy as np
from pyulog import ULog

import indi_calc as c
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "report_figs_v2"))
import style as S
S.OUTDIR = os.environ.get("STEP_OUTDIR", os.path.join(S.ROOT, "report", "pdf_v4", "figures"))

BUILD = os.environ.get("STEP_BUILD", os.path.join(S.ROOT, "..", "build", "p12_step"))
SCORES = os.environ.get("STEP_SCORES", os.path.join(S.ROOT, "results", "p12_refly", "step_rp", "SCORES.md"))
CG = os.environ.get("STEP_CG") == "1"  # plot and score the centre of gravity (SCORES then is p17_step/CG_KEY1.md)
RUNS = [f"step_{ax}_j{j}_s{s}" for ax in ("roll", "pitch") for j, ss in ((4, (1, 2, 3)), (8, (1,))) for s in ss]


def scores_os():
    """Key 1 overshoot % per run from SCORES.md."""
    out = {}
    if CG:  # rows "| p17 | run | origin / CG | ...": take the CG overshoot of the freeze named by STEP_FREEZE
        for ln in open(SCORES):
            m = re.match(r"^\| %s \| (\w+) \| [\d.]+ / ([\d.]+) \|" % os.environ.get("STEP_FREEZE", "p17"), ln)
            if m:
                out["step_" + m.group(1)] = float(m.group(2))
        return out
    for ln in open(SCORES):
        m = re.match(r"^\| (step_\w+) \| (\w+) \| (\d) \| (\d) \| ([\d.]+) \|", ln)
        if m:
            out[m.group(1)] = float(m.group(5))
    return out


def load(run):
    ul = ULog(os.path.join(BUILD, run, "flight.ulg"), ["trajectory_setpoint", "vehicle_local_position_groundtruth", "vehicle_attitude_groundtruth"])
    sp = ul.get_dataset("trajectory_setpoint").data
    gt = ul.get_dataset("vehicle_local_position_groundtruth").data
    q = ul.get_dataset("vehicle_attitude_groundtruth").data
    gx, gy = c.sc._truth_at(gt, q, c.sc.CG_OFFSET if CG else (0, 0, 0))
    res = c.sc.score_arrays_shaped(sp["timestamp"], sp["acceleration[0]"], sp["acceleration[1]"], gt["timestamp"], gx, gy)
    t, y, trs = c.step_trace(res, gt["timestamp"], gx, gy)
    return res, t, y, trs


def main():
    ref = scores_os()
    fig, axs = plt.subplots(1, 2, figsize=(S.FULL, 2.9), sharey=True)
    col = {4: S.INDIBLUE, 8: S.INDIORANGE}
    ls = {1: "-", 2: "--", 3: ":"}
    rows = []
    for ax, axis in zip(axs, ("roll", "pitch")):
        ax.axhspan(1.05, 1.7, color=S.INDIRED, alpha=0.10, lw=0)
        ax.axhline(1.05, color=S.INDIRED, lw=0.8)
        ax.axhline(1.0, color=S.INDIGREY, lw=0.5)
        for run in [r for r in RUNS if axis in r]:
            j, s = (int(v) for v in re.search(r"_j(\d)_s(\d)", run).groups())
            res, t, y, trs = load(run)
            os_p = c.overshoot_pct(t, y, trs)
            rows.append((run, os_p, res["os_filt_pct"], ref[run]))
            m = (t >= -0.9) & (t <= 1.5)
            ax.plot(t[m], y[m], color=col[j], ls=ls[s], lw=1.0, label=f"jerk {j}, seed {s}: OS {ref[run]:.1f} %")
        ax.set_title(axis, fontsize=9)
        ax.set_xlabel("time from ramp end (s)")
        ax.set_xlim(-0.9, 1.5)
        ax.set_ylim(0, 1.7)
        ax.legend(fontsize=6.5, loc="lower right")
    axs[0].set_ylabel(r"filtered accel / $a_{sp}$")
    axs[0].text(0.55, 1.075, "5 % overshoot limit", color=S.INDIRED, fontsize=7)
    fig.text(0.5, 1.0, "G2.STEP_RP shaped step, 8 flights (3 seeds at jerk 4, 1 at jerk 8 per axis); one flight per line" + (", truth at the centre of gravity" if CG else ""), ha="center", fontsize=7, color=S.INDIGREY)
    fig.tight_layout()
    S.save(fig, "step_rp_overlay")
    for r in rows:
        print(f"{r[0]:18s} trace OS {r[1]:6.2f}  scorer {r[2]:6.2f}  SCORES {r[3]:6.2f}  {'OK' if abs(r[1]-r[3]) < 0.01 and abs(r[2]-r[3]) < 0.01 else 'DIFF'}")


if __name__ == "__main__":
    main()

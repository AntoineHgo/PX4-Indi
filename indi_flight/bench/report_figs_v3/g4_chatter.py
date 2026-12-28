"""F14: G4 command chatter vs vibration. C20 (motor-command RMS above 20 Hz) and R20 (rotor-speed ripple, % hover)
per profile and phase with seed dots and G4 limits (values: R3F SCORES_R3_G4.md key 1 via data_v3, binary 688d81b6),
and the hover motor-command spectrum (seed 1 per profile, scorer window of the cell)."""
import json
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from pyulog import ULog

import data_v3 as d
import indi_calc as c
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "report_figs_v2"))
import style as S
S.OUTDIR = os.environ.get("FIG_OUTDIR", os.path.join(S.ROOT, "report", "pdf_v4", "figures"))

NOISE = ["quiet", "typical", "harsh"]
COL = {"hover": S.INDIBLUE, "cruise": S.INDIORANGE}
NCOL = {"quiet": S.INDIGREEN, "typical": S.INDIBLUE, "harsh": S.INDIRED}
BUILD = os.environ.get("FIG_G2G4", os.path.join(S.ROOT, "..", "build", "r3f_688d", "g2g4"))
R3 = os.environ.get("FIG_R3", os.path.join(S.ROOT, "..", "build", "r3f_688d", "score", "r3"))
LABEL = os.environ.get("FIG_LABEL", "R3F (688d81b6)")


def window(noise, seed):
    """Scorer window (s from log start) of a hover cell, from the key-1 metrics json."""
    return json.load(open(os.path.join(R3, f"g4m_indi_g4_hover_{noise}_s{seed}.json")))["window_s"]


def hover_spectrum(noise, seed=1):
    """Mean over 4 motors of the Welch PSD of actuator_motors in the scorer window. Returns (f, psd, c20_numpy, fs)."""
    ul = ULog(os.path.join(BUILD, f"indi_g4_hover_{noise}_s{seed}", "flight.ulg"), ["actuator_motors"])
    am = ul.get_dataset("actuator_motors").data
    key = "timestamp_sample" if "timestamp_sample" in am else "timestamp"
    t = (am[key].astype(np.int64) - ul.start_timestamp) * 1e-6
    t0, t1 = window(noise, seed)
    m = (t >= t0) & (t <= t1)
    t = t[m]
    fs = 1.0 / np.median(np.diff(t))
    tg = np.arange(t[0], t[-1], 1.0 / fs)
    x = np.stack([np.interp(tg, t, am[f"control[{i}]"][m]) for i in range(4)])
    ps = [c.psd(xi, fs)[1] for xi in x]
    f = c.psd(x[0], fs)[0]
    c20 = float(np.mean([c.hf_rms(xi, fs, 20.0) for xi in x]))
    return f, np.mean(ps, axis=0), c20, fs


def main():
    cells = d.g4_cells()
    n = len(cells)
    fig, axs = plt.subplots(1, 3, figsize=(S.FULL, 2.6), gridspec_kw=dict(width_ratios=[1, 1, 1.25]))
    for ax, vkey, ttl, lidx in ((axs[0], "c20", "Command RMS C20 (0 to 1)", 2), (axs[1], "r20", "Rpm ripple R20 (% hover)", 0)):
        for cell in cells:
            x = NOISE.index(cell["noise"]) + (-0.15 if cell["kind"] == "hover" else 0.15) + (cell["seed"] - 2) * 0.04
            ax.plot(x, cell[vkey], "o", color=COL[cell["kind"]], ms=3.2)
        for kind, off in (("hover", -0.15), ("cruise", 0.15)):
            for i, nz in enumerate(NOISE):
                ax.hlines(d.G4_LIMITS[kind][nz][lidx], i + off - 0.13, i + off + 0.13, color=COL[kind], lw=1.0, ls="--")
        ax.set_yscale("log")
        ax.set_xticks(range(3))
        ax.set_xticklabels(NOISE, fontsize=7)
        ax.set_title(ttl, fontsize=8)
        ax.grid(axis="x", visible=False)
    axs[0].legend(handles=[Line2D([], [], marker="o", ls="", color=COL["hover"], label="hover"),
                           Line2D([], [], marker="o", ls="", color=COL["cruise"], label="cruise"),
                           Line2D([], [], ls="--", color=S.INDIGREY, label="G4 limit")], fontsize=6.5, loc="lower right", ncol=1)
    ax = axs[2]
    c20 = {}
    for nz in NOISE:
        f, p, c20[nz], fs = hover_spectrum(nz)
        ax.loglog(f[1:], np.sqrt(p[1:]), color=NCOL[nz], lw=0.7, label=nz)
    ax.axvline(20, color=S.INDIGREY, lw=0.7, ls=":")
    ax.text(21, ax.get_ylim()[0] * 1.5, "20 Hz", fontsize=6.5, color=S.INDIGREY)
    ax.set_xlim(1, 400)
    ax.set_xlabel("frequency (Hz)")
    ax.set_title(r"Hover command spectrum (1/$\sqrt{Hz}$)", fontsize=8)
    ax.legend(fontsize=6.5, loc="upper right")
    fig.text(0.5, 1.0, f"G4 INDI {LABEL}, {n} flights (hover, cruise x 3 profiles x 3 seeds)\nspectrum: hover, seed 1 per profile",
             ha="center", fontsize=7, color=S.INDIGREY)
    fig.tight_layout()
    S.save(fig, "g4_chatter")
    ref = {nz: [x["c20"] for x in cells if x["kind"] == "hover" and x["noise"] == nz and x["seed"] == 1][0] for nz in NOISE}
    for nz in NOISE:
        print(f"hover {nz} s1: C20 numpy {c20[nz]:.4g}  SCORES {ref[nz]:.4g}  ratio {c20[nz]/ref[nz]:.3f}")
    print("cells", n)


if __name__ == "__main__":
    main()

"""G4 profiles: rpm ripple R20 and command RMS C20 per cell, as a fraction of the limit."""
import os
import sys

import matplotlib.pyplot as plt

import data_v3 as d
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "report_figs_v2"))
import style as S
S.OUTDIR = os.environ.get("FIG_OUTDIR", os.path.join(S.ROOT, "report", "pdf_v4", "figures"))

NOISE = ["quiet", "typical", "harsh"]
COL = {"hover": S.INDIBLUE, "cruise": S.INDIORANGE}


def main():
    cells = d.g4_cells()
    fig, axs = plt.subplots(1, 2, figsize=(S.FULL, 2.5))
    for ax, key, ttl, lidx, vkey in ((axs[0], "r20", "Rpm ripple R20 (% of hover speed)", 0, "r20"),
                                      (axs[1], "c20", "Command RMS C20 (0 to 1)", 2, "c20")):
        for c in cells:
            x = NOISE.index(c["noise"]) + (-0.12 if c["kind"] == "hover" else 0.12) + (c["seed"] - 2) * 0.03
            ax.plot(x, c[vkey], "o", color=COL[c["kind"]], ms=3.5, label=None)
        for kind, off in (("hover", -0.3), ("cruise", 0.0)):
            for i, n in enumerate(NOISE):
                lim = d.G4_LIMITS[kind][n][lidx]
                ax.hlines(lim, i + (-0.3 if kind == "hover" else 0.0), i + (0.0 if kind == "hover" else 0.3),
                          color=COL[kind], lw=1.0, ls="--")
        ax.set_yscale("log")
        ax.set_xticks(range(3))
        ax.set_xticklabels(NOISE)
        ax.set_title(ttl, fontsize=9)
        ax.grid(axis="x", visible=False)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", color=COL["hover"], label="hover"),
         Line2D([], [], marker="o", ls="", color=COL["cruise"], label="cruise"),
         Line2D([], [], ls="--", color=S.INDIGREY, label="limit (same colour)")]
    fig.legend(handles=h, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.07))
    fig.tight_layout()
    S.save(fig, "g4_profiles")


if __name__ == "__main__":
    main()

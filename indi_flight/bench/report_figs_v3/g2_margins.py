"""G2 margins of the frozen config: PM, GM, DM per loop, marker by controller rate."""
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import data_v3 as d
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "report_figs_v2"))
import style as S
S.OUTDIR = os.environ.get("FIG_OUTDIR", os.path.join(S.ROOT, "report", "pdf_v4", "figures"))

LOOPS = ["roll", "pitch", "yaw", "xy", "z"]
LABEL = {"roll": "roll rate", "pitch": "pitch rate", "yaw": "yaw rate", "xy": "accel xy", "z": "accel z"}
MARK = {800: "o", 400: "s", 267: "^"}
# Limits: GM 6 dB, PM 45 deg (GATES G2, see SCORES_RATE.md header). DM limit is 2 control periods
# (2.5 / 5 / 7.5 ms at 800 / 400 / 267 Hz); the figure draws the loosest, 7.5 ms.
GM_LIM, PM_LIM, DM_LIM_MS = 6.0, 45.0, 7.5


def points():
    pts = []
    for c in d.g2_rate():
        pts.append((c["loop"], c["rate_hz"], c["gm"], c["pm"], c["dm_ms"], True))
    for c in d.g2_accel():
        pts.append((c["loop"], 800, c["gm"], c["pm"], c["dm_ms"], c["valid"]))
    return pts


def main():
    pts = points()
    fig, axs = plt.subplots(1, 3, figsize=(S.FULL, 2.5))
    for ax, idx, ttl, lim, unit in ((axs[0], 3, "Phase margin", PM_LIM, "deg"),
                                    (axs[1], 2, "Gain margin", GM_LIM, "dB"),
                                    (axs[2], 4, "Delay margin", DM_LIM_MS, "ms")):
        for p in pts:
            x = LOOPS.index(p[0]) + {800: 0.0, 400: -0.15, 267: 0.15}[p[1]] * (1 if p[0] not in ("xy", "z") else 0)
            ok = p[5]
            col = S.INDIBLUE
            ax.plot(x, p[idx], MARK[p[1]], color=col, mfc=col if ok else "white", mew=0.8, ms=4)
        ax.axhline(lim, color=S.INDIORANGE, lw=0.9, ls="--")
        ax.set_xticks(range(len(LOOPS)))
        ax.set_xticklabels([LABEL[l] for l in LOOPS], rotation=40, ha="right")
        ax.set_title(f"{ttl} ({unit})", fontsize=9)
        ax.grid(axis="x", visible=False)
    axs[2].set_yscale("log")
    axs[0].text(4.4, PM_LIM, "limit 45", color=S.INDIORANGE, fontsize=7, ha="right", va="bottom")
    axs[1].text(4.4, GM_LIM, "limit 6", color=S.INDIORANGE, fontsize=7, ha="right", va="bottom")
    axs[2].text(4.4, DM_LIM_MS, "limit 7.5 (800 Hz: 2.5)", color=S.INDIORANGE, fontsize=7, ha="right", va="bottom")
    h = [Line2D([], [], marker=m, ls="", color=S.INDIBLUE, label=f"{r} Hz") for r, m in MARK.items()]
    fig.legend(handles=h, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.08))
    fig.tight_layout()
    S.save(fig, "g2_margins")


if __name__ == "__main__":
    main()

"""G3 B150 campaign: failing draws per item, INDI (150 draws) beside PID (first 60 draws)."""
import matplotlib.pyplot as plt

import data_v2 as d
import style as S

ITEMS = {1: "1 no LOC", 2: "2 no oscill.", 3: "3 steady state", 4: "4 tracking", 5: "5 recovery"}


def main():
    t = d.g3_tables()
    fig, ax = plt.subplots(figsize=(S.FULL, 2.6))
    w = 0.38
    for k, item in enumerate(ITEMS):
        for off, key, col, lab in ((-w / 2, "indi", S.INDIBLUE, "INDI (B150)"), (w / 2, "pid", S.INDIGREY, "PID (PID60)")):
            p, f, nr = t[key][item]
            n = p + f
            ax.bar(k + off, 100.0 * f / n, w, color=col, label=lab if k == 0 else None)
            ax.text(k + off, 100.0 * f / n + 1.5, f"{f}/{n}", ha="center", fontsize=7)
    ax.set_xticks(range(len(ITEMS)))
    ax.set_xticklabels(list(ITEMS.values()))
    ax.set_ylabel("failing draws (%)")
    ax.set_ylim(0, 112)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")
    fig.tight_layout()
    S.save(fig, "g3_b150")


if __name__ == "__main__":
    main()

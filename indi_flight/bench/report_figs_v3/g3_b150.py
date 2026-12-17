"""Report v3 figure g3_b150: per-item G3 failure counts, INDI and PID, from results/p98_refly score summaries.

Run: /usr/bin/python3 indi_flight/bench/report_figs_v3/g3_b150.py (reuses report_figs_v2 styling)."""
import re, sys
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/report_figs_v2")
import matplotlib.pyplot as plt
import style as S
R = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p98_refly/"
S.OUTDIR = "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/report/pdf_v4/figures"
def tab(fn):
    out = {}
    for ln in open(R + fn):
        r = [c.strip() for c in ln.strip().strip("|").split("|")]
        if ln.startswith("|") and re.match(r"^[1-5]$", r[0]) and "/" in r[1]:
            p, f = (int(x) for x in r[1].split("/"))
            out[int(r[0])] = (p, f)
    return out
t = {"indi": tab("SCORE_SUMMARY_INDI.md"), "pid": tab("SCORE_SUMMARY_PID.md")}
ITEMS = {1: "1 no LOC", 2: "2 no oscill.", 3: "3 steady state", 4: "4 tracking", 5: "5 recovery"}
fig, ax = plt.subplots(figsize=(S.FULL, 2.6)); w = 0.38
for k, item in enumerate(ITEMS):
    for off, key, col, lab in ((-w/2, "indi", S.INDIBLUE, "INDI"), (w/2, "pid", S.INDIGREY, "PID (reference)")):
        p, f = t[key][item]; n = p + f
        ax.bar(k + off, 100.0*f/n, w, color=col, label=lab if k == 0 else None)
        ax.text(k + off, 100.0*f/n + 1.5, f"{f}/{n}", ha="center", fontsize=7)
ax.set_xticks(range(5)); ax.set_xticklabels(list(ITEMS.values()))
ax.set_ylabel("failing draws (%)"); ax.set_ylim(0, 112)
ax.grid(axis="x", visible=False); ax.legend(loc="upper left"); fig.tight_layout()
S.save(fig, "g3_b150"); print(t)

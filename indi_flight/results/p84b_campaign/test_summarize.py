#!/usr/bin/python3
"""Self-test for summarize.py using a synthetic campaign folder."""
import csv
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import summarize


def main():
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "CELLS.tsv"), "w") as f:
            f.write("cell\tscenario\tenv\tpurpose\tmetric_keys\n")
            f.write("lem5\tx\t\tp\th_rms,h_max,tilt_max_deg\n")
            f.write("lem6\tx\t\tp\th_rms\n")
        def w(cell, stack, seed, **m):
            with open(os.path.join(d, "m_%s_%s_s%d.json" % (cell, stack, seed)), "w") as f:
                json.dump(m, f)
        for s, v in ((1, 1.0), (2, 2.0), (3, 6.0)):
            w("lem5", "indi", s, h_rms=v, h_max=2 * v, tilt_max_deg=30.0)
        w("lem5", "pid", 1, h_rms=3.0, h_max=5.0, tilt_max_deg=32.0)
        w("lem5", "pid", 2, h_rms=5.0, h_max=7.0, tilt_max_deg=32.0)  # seed 3 missing
        w("lem6", "indi", 1, h_rms=0.5)
        w("lem_slow", "indi", 1, h_rms=9.0)  # not in CELLS: ignored
        rows = summarize.main(d)
        t = {(c, k): dd for c, k, dd in rows}
        a = t[("lem5", "h_rms")]
        assert a["indi"] == (3.0, 1.0, 6.0, 3), a["indi"]
        assert a["pid"] == (4.0, 3.0, 5.0, 2), a["pid"]
        assert t[("lem5", "h_max")]["indi"][:2] == (6.0, 2.0)
        assert t[("lem6", "h_rms")]["pid"] is None
        md = open(os.path.join(d, "SUMMARY.md")).read()
        assert "| lem6 | h_rms | 0.5 [0.5-0.5] n=1 | n=0 |" in md, md
        assert "m_gust_hover_indi_s1.json" in md
        with open(os.path.join(d, "SUMMARY.csv")) as f:
            cr = list(csv.DictReader(f))
        r = [x for x in cr if x["cell"] == "lem6"][0]
        assert r["pid_n"] == "0" and r["indi_n"] == "1"
        assert os.path.getsize(os.path.join(d, "summary.png")) > 1000
    print("test_summarize: PASS")


if __name__ == "__main__":
    main()

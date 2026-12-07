"""Self-test: parsed values equal values read by hand from the committed result tables."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import data_v2 as d  # noqa: E402


def test_g2_rate():
    c = {(x["loop"], x["rate_hz"], x["seed"]): x for x in d.g2_rate()}
    assert len(c) == 15
    assert (c[("roll", 800, 2)]["gm"], c[("roll", 800, 2)]["pm"], c[("roll", 800, 2)]["dm_ms"]) == (10.83, 46.24, 24.04)
    assert c[("yaw", 267, 1)]["pm"] == 52.00


def test_g2_accel():
    a = {x["cell"]: x for x in d.g2_accel()}
    assert len(a) == 11
    assert a["y amp1.0 s1"]["pm"] == 30.51 and a["y amp1.0 s1"]["gm"] == 7.31 and a["y amp1.0 s1"]["valid"]
    assert a["z amp1.0 s2"]["valid"] is False and a["z amp2.0 s1"]["dm_ms"] == 260.5


def test_g3():
    t = d.g3_tables()
    assert t["indi"][1] == (146, 4, 0) and t["indi"][2] == (102, 19, 29) and t["indi"][5] == (100, 21, 29)
    assert t["pid"][4] == (0, 60, 0) and t["pid"][3] == (59, 1, 0)


def test_g4():
    c = {(x["kind"], x["noise"], x["seed"]): x for x in d.g4_cells()}
    assert len(c) == 18
    assert c[("cruise", "quiet", 3)]["c20"] == 9.369e-4 and c[("cruise", "harsh", 2)]["r4"] == 0.2479
    assert c[("hover", "quiet", 1)]["r20"] == 0.002705


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")

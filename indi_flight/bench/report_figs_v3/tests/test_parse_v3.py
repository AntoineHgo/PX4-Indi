"""Self-test of data_v3 parsers on synthetic table snippets with known values, plus the re-fly overrides."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import data_v3 as d  # noqa: E402

RATE = """| cell | k1 PM | k1 GM | k1 DM ms | k2 PM |
|---|---|---|---|---|
| roll_800hz_s2 | 45.96 | 10.72 | 24.8 | 45.97 |
| pitch_267hz_s1 | 46.07 | 9.75 | 29.8 | 46.10 |
| pitch_800hz_s2 | INVALID | INVALID | INVALID | INVALID |
| pitch_400hz_s1 | 50.95 | 8.15 | 40.6 | 51.18 | 8.12 | 40.7 | False/True | INVALID |
| yaw s1 | 0.04 | 1038.75 | 0.04 | 1 |
"""
ACCEL = """| cell | valid | PM deg | GM dB (min; classic/plateau) | DM ms |
|---|---|---|---|---|
| y_amp1.0_s2 | True | 45.52 | 7.72 (8.46/7.72) | 332.7 |
| z_amp2.0_s1 | False | 61.73 | 16.18 (16.50/16.18) | 251.9 |
"""
G4 = """| run | limits | k1 R20 | k1 R4 | k1 C20 | k1 clip | k2 R20 |
|---|---|---|---|---|---|---|
| indi_g4_cruise_harsh_s3 | 4.5 / - / 0.018 / 0.001 | 0.03187 | 0.3007 | 0.000784 | 0 | 0.03198 |
| indi_g4_hover_typical_s1 | 1.5 / 4 / 0.006 / 0 | 0.005918 | 0.01934 | 9.14e-05 | 0 | 0.0059 |
"""


def test_rate():
    c = {(x["loop"], x["rate_hz"], x["seed"]): x for x in d.g2_rate(RATE, refly=False)}
    assert list(c) == [("roll", 800, 2), ("pitch", 267, 1)]
    assert (c[("roll", 800, 2)]["pm"], c[("roll", 800, 2)]["gm"], c[("roll", 800, 2)]["dm_ms"]) == (45.96, 10.72, 24.8)
    # invalid k1 (valid False) row dropped without refly, replaced by the REFLY_PITCH400_S1 values with it
    assert ("pitch", 400, 1) not in {(x["loop"], x["rate_hz"], x["seed"]) for x in d.g2_rate(RATE, refly=False)}
    r = {(x["loop"], x["rate_hz"], x["seed"]): x for x in d.g2_rate(RATE)}
    assert (r[("pitch", 400, 1)]["pm"], r[("pitch", 400, 1)]["gm"], r[("pitch", 400, 1)]["dm_ms"]) == (51.14, 8.14, 40.75)
    assert len(r) == 3


def test_accel():
    a = {x["cell"]: x for x in d.g2_accel(ACCEL, refly=False)}
    assert (a["y_amp1.0_s2"]["pm"], a["y_amp1.0_s2"]["gm"], a["y_amp1.0_s2"]["dm_ms"]) == (45.52, 7.72, 332.7)
    assert a["z_amp2.0_s1"]["valid"] is False and a["z_amp2.0_s1"]["loop"] == "z"


def test_g4():
    c = {(x["kind"], x["noise"], x["seed"]): x for x in d.g4_cells(G4, refly=False)}
    assert c[("cruise", "harsh", 3)] == dict(kind="cruise", noise="harsh", seed=3, r20=0.03187, r4=0.3007, c20=0.000784, clip=0.0)
    assert c[("hover", "typical", 1)]["c20"] == 9.14e-05


def test_real_counts():
    assert len(d.g2_rate()) == 15 and len(d.g2_accel()) == 11 and len(d.g4_cells()) == 18
    assert all(x["valid"] for x in d.g2_accel())
    assert "r3f" in d.D


def test_real_values():
    """Spot values copied by hand from the R3F score files."""
    r = {(x["loop"], x["rate_hz"], x["seed"]): x for x in d.g2_rate()}
    assert min(x["pm"] for x in r.values()) == 49.47 and min(x["gm"] for x in r.values()) == 7.82
    assert (r[("pitch", 400, 1)]["pm"], r[("pitch", 400, 1)]["gm"]) == (51.14, 8.14)
    a = {x["cell"]: x for x in d.g2_accel()}
    assert a["x_amp1.0_s3"]["pm"] == 44.96 and a["y_amp1.0_s3"]["gm"] == 7.30
    g = {(x["kind"], x["noise"], x["seed"]): x for x in d.g4_cells()}
    assert g[("hover", "quiet", 1)]["c20"] == 2.03e-05 and g[("cruise", "harsh", 1)]["r20"] == 0.03198


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")

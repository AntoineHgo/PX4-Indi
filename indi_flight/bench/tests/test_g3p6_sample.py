"""Synthetic self-test of bench/g3p6_sample.py (option B box). Plain asserts: python3 bench/tests/test_g3p6_sample.py"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g3_sample as gs  # noqa: E402
import g3p6_sample as p6  # noqa: E402


def test_box_10000_draws():
    rng = random.Random(1)
    mx = {"steady": 0.0, "peak": 0.0}
    for i in range(10000):
        u = gs.free_point(rng, gs.DIMS_FREE)
        if i % 4 == 0:      # pins that force the stacking and wind extremes
            u.update({"sag_on": 0.0, "weak_on": 0.0})
        if i % 7 == 0:
            u.update({"wind_s": 1.0, "gust_pk": rng.random()})
        f, mode = p6.decode(u)
        w = f["wind"]
        assert 0.0 <= w["steady_ms"] <= 8.0 + 1e-6 and w["gust_peak_total_ms"] <= 12.0 + 1e-6, w
        assert w["gust_amp_ms"] >= 1.0 - 1e-5 and w["steady_ms"] <= w["gust_peak_total_ms"] - 1.0 + 1e-5, w
        assert not f["saturation"]["on"], "saturation drawn"
        assert not (f["thrust_sag"]["on"] and f["weak_motor"]["on"]), "weak motor together with sag"
        assert mode == "indi"
        assert 0.8 - 1e-6 <= f["g1_err"]["roll"] <= 1.2 + 1e-6 and 0.5 - 1e-6 <= f["tau_up"]["value"] <= 3.0 + 1e-6
        mx["steady"] = max(mx["steady"], w["steady_ms"])
        mx["peak"] = max(mx["peak"], w["gust_peak_total_ms"])
    assert mx["steady"] > 7.0 and mx["peak"] > 11.5, mx     # the box is actually used


def test_pins_keep_the_corner_factor():
    u = gs.free_point(random.Random(2), gs.DIMS_FREE)
    u.update({"sag_on": 0.0, "weak_on": 0.0})                  # C6 style pin: weak kept, sag dropped
    f, _ = p6.decode(u)
    assert f["weak_motor"]["on"] and not f["thrust_sag"]["on"]
    u.update({"sag_on": 0.0, "weak_on": 0.5})                  # C2 style pin with a drawn weak motor: sag kept
    f, _ = p6.decode({**u, "weak_on": 0.1})
    assert f["thrust_sag"]["on"] and not f["weak_motor"]["on"]


def test_campaign_counts_and_corners():
    runs = p6.campaign(7)
    assert len(runs) == 150
    kinds = [r["kind"] for r in runs]
    assert kinds.count("lhs") == 120
    for c in ("C1", "C2", "C3", "C4", "C5", "C6"):
        assert kinds.count(f"corner {c}") == 5, c
    assert sum(k.startswith("corner") for k in kinds) == 30
    for r in runs:
        f = r["factors"]
        assert not f["saturation"]["on"] and not (f["thrust_sag"]["on"] and f["weak_motor"]["on"])
        assert f["wind"]["steady_ms"] <= 8.0 + 1e-6 and f["wind"]["gust_peak_total_ms"] <= 12.0 + 1e-6
        assert r["mode"] == "indi" and "actc" in r and 0.0 < r["actc"]["mc_indi_act_tc"] < 0.2
        if r["kind"] == "corner C3":
            assert abs(f["wind"]["gust_peak_total_ms"] - 12.0) < 1e-6 and f["mass_scale"]["value"] > 1.299
        if r["kind"] == "corner C4":
            assert abs(f["wind"]["steady_ms"] - 8.0) < 1e-6 and f["wind"]["gust_peak_total_ms"] >= 9.0
    assert p6.campaign(7) == runs and p6.campaign(8) != runs      # deterministic per seed


def test_pretest_counts():
    runs = p6.pretest(7)
    assert len(runs) == 20
    k = [r["kind"] for r in runs]
    assert sum(x.startswith("pretest x_") for x in k) == 15 and k.count("pretest sampled") == 5
    for r in runs:
        f = r["factors"]
        assert not (f["thrust_sag"]["on"] and f["weak_motor"]["on"])
        assert f["wind"]["steady_ms"] <= 8.0 + 1e-6 and f["wind"]["gust_peak_total_ms"] <= 12.0 + 1e-6
        if r["kind"] != "pretest x_saturation":
            assert not f["saturation"]["on"]
    w = [r for r in runs if r["kind"] == "pretest x_wind"][0]["factors"]["wind"]
    assert abs(w["steady_ms"] - 8.0) < 1e-6 and abs(w["gust_peak_total_ms"] - 12.0) < 1e-6


if __name__ == "__main__":
    for n, fn in list(globals().items()):
        if n.startswith("test_"):
            fn()
            print("PASS", n)

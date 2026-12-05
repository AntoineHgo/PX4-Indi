#!/usr/bin/env python3
"""P6 G3 sampler: option B of design/pr_review/RETEST_PLAN.md as amended by the owner (Q40, 2026-12-04).

    python3 bench/g3p6_sample.py campaign MASTER_SEED --out DIR    # 150 runs: 6 mild corners x 5 + 120 LHS
    python3 bench/g3p6_sample.py pretest  MASTER_SEED --out DIR    # 20 runs: 15 injector extremes + 5 sampled

Why a new file: bench/g3_sample.py is pinned by results/*/chain_freeze.sha256. It is reused, not copied: this module patches the
module-level box constants and decode() of g3_sample and calls its campaign()/pretest()/write().
Differences from g3_sample (everything else, incl. G1 Q22 box, tau/delay/vibration/GNSS/telemetry draws, is unchanged):
  wind     steady 0-8 m/s (was 0-5), gust peak TOTAL <= 12 m/s (was 3-9); steady <= peak - 1 as before
  corners  C1-C6 with C3 made mild: the saturation pin is removed (C3 = gust 12 m/s + mass +30 %), 5 runs each = 30
           (C3 is kept rather than dropping a corner, so the set stays 6 corners as option B says); C4 pins steady 8, peak U[9, 12]
  stacking a draw never has a weak motor together with sag (the weak motor is dropped when both are drawn, unless the weak
           motor is pinned by corner C6, then the sag is dropped); saturation is never drawn (only the pretest extreme x_saturation
           keeps it: that run tests the injector, it is outside the campaign box)
  mode     100 % INDI flight mode (mode = "indi"); no stick-mode suppression of wind / thrust factors
  gnss     nominal GNSS (no_gnss draws: all pretest x_* except x_gnss) is the matched 110/110 plant (latency 110, SENS_GNSS0_DELAY 110),
           not latency 0 with the stock 110 ms EKF compensation (A-70); nominal recorded as 110
  actc     every draw carries the Q28 `actc` block (r x tau_mean x 0.033), as the S212 re-fly
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g3_sample as gs  # noqa: E402

SCHEMA_P6 = 1
WIND_P6 = (0.0, 8.0)         # steady m/s
GUST_PEAK_P6 = (3.0, 12.0)   # peak total wind m/s
C4_PEAK_LO = 9.0             # corner C4 pins steady = 8; peak U[9, 12] (old: steady 5, peak U[6, 9])
N_CAMPAIGN = 150
GNSS_NOMINAL_MS = 110        # A-70
CORNERS_P6 = {k: dict(v) for k, v in gs.CORNERS.items()}
CORNERS_P6["C3"] = {"gust_pk": 1, "mass": 1}      # saturation pin removed
_decode_orig = gs.decode


def decode(u, no_wind=False, no_gnss=False):
    u = dict(u)
    if u["sag_on"] < gs.SAG_FRAC and u["weak_on"] < gs.WEAK_FRAC:   # no weak motor together with sag
        if u["weak_on"] == 0.0:      # weak motor pinned (corner C6 / pretest x_weak): the sag goes
            u["sag_on"] = 1.0
        else:
            u["weak_on"] = 1.0
    f, mode = _decode_orig(u, no_wind=no_wind, no_gnss=no_gnss)
    f["gnss"]["nominal"] = GNSS_NOMINAL_MS
    if no_gnss:                  # A-70: nominal plant is matched 110/110, as the G4/G5.5 drivers
        f["gnss"].update(latency_ms=GNSS_NOMINAL_MS, matched=True, ekf_delay_ms=GNSS_NOMINAL_MS, mismatch_offset_ms=0)
    if not no_wind:
        if u["wind_s"] >= 1.0:       # corner C4 / pretest x_wind pin
            pk, s = gs.lin(u["gust_pk"], C4_PEAK_LO, GUST_PEAK_P6[1]), WIND_P6[1]
        else:
            pk = gs.lin(u["gust_pk"], *GUST_PEAK_P6)
            s = gs.lin(u["wind_s"], WIND_P6[0], min(WIND_P6[1], pk - 1.0))
        f["wind"] = {"steady_ms": gs.r6(s), "dir_deg": gs.r6(gs.lin(u["wind_dir"], 0.0, 360.0)),
                     "gust_peak_total_ms": gs.r6(pk), "gust_amp_ms": gs.r6(pk - s),
                     "gust_offset_s": gs.GUST_OFFSET_S, "nominal": 0.0,
                     "unit": "m/s, direction = where the air moves to; gust added on the steady wind (option B: steady <= 8, peak <= 12)"}
    return f, mode


gs.decode = decode
gs.CORNERS = CORNERS_P6
gs.MODE_MIX = (("indi", 1.0),)


def _add_actc(runs, master):
    for r in runs:
        r["p6"] = SCHEMA_P6
        r["actc"] = gs.actc_block(r["factors"], gs.actc_ratio(master, r["run_index"]))
    return runs


def campaign(master, n=N_CAMPAIGN):
    return _add_actc(gs.campaign(master, n), master)


def pretest(master):
    return _add_actc(gs.pretest(master), master)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=("campaign", "pretest"))
    ap.add_argument("master_seed", type=int)
    ap.add_argument("--n", type=int, default=N_CAMPAIGN)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    runs = campaign(a.master_seed, a.n) if a.what == "campaign" else pretest(a.master_seed)
    gs.write(runs, a.out, a.master_seed, "p6_" + a.what)
    print(f"p6 {a.what}: {len(runs)} runs -> {a.out}")


if __name__ == "__main__":
    main()

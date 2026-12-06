# P6.G4 re-fly scores (p6_refly2, 18 INDI cells)

Scored 2026-12-06 from `build/p6_refly2/g4_*.ulg` (symlinks into `build/p6_refly2/work/`). Metrics: `indi_flight/bench/g4_metrics.py` (R20, R4 in % of hover speed; C20, C4 as 0-1 command fraction; clip fraction). Entry edge: `indi_flight/results/p6_g4_pretest_s319/checks.py`. Limits: GATES.md section 4 (G4 pass table) and the S320 README. Cruise limits for R20 and C20 are the hover limit x1.5 (GATES: "hover limit x1.5"). Cruise R4 and C4 have no limit in GATES, so they are reported, not judged. Clip limit is the same for cruise as for hover.

Windows: hover T0 = entry + 3.3 s, T1 = T0 + 60 s; cruise T0 = entry + 3.3 s, T1 = T0 + 32.6 s (= entry + 35.9 s).

## Limits used

| profile | hover R20 / R4 / C20 / clip | cruise R20 / C20 / clip |
|---|---|---|
| quiet | <= 1.0 % / 3 % / 0.004 / 0 | <= 1.5 % / 0.006 / 0 |
| typical | <= 1.5 % / 4 % / 0.006 / 0 | <= 2.25 % / 0.009 / 0 |
| harsh | <= 3 % / 6 % / 0.012 / 0.1 % | <= 4.5 % / 0.018 / 0.1 % |

## Per-cell results

| cell | window (s) | R20 % | R4 % | C20 | C4 (no limit) | clip | limits applied | verdict |
|---|---|---|---|---|---|---|---|---|
| hover_quiet_s1 | 51.38-111.38 | 0.002705 | 0.008068 | 2.465e-5 | 4.837e-5 | 0 | hover quiet | PASS |
| cruise_quiet_s1 | 51.70-84.30 | 0.03721 | 0.1517 | 9.354e-4 | 1.431e-3 | 0 | cruise quiet | PASS |
| hover_typical_s1 | 51.48-111.48 | 0.005493 | 0.01871 | 8.891e-5 | 1.447e-4 | 0 | hover typical | PASS |
| cruise_typical_s1 | 51.72-84.32 | 0.03640 | 0.1685 | 9.084e-4 | 1.455e-3 | 0 | cruise typical | PASS |
| hover_harsh_s1 | 52.35-112.35 | 0.008604 | 0.02407 | 1.420e-4 | 2.260e-4 | 0 | hover harsh | PASS |
| cruise_harsh_s1 | 50.94-83.54 | 0.03676 | 0.2450 | 9.113e-4 | 1.746e-3 | 0 | cruise harsh | PASS |
| hover_quiet_s2 | 51.90-111.90 | 0.002718 | 0.008339 | 2.514e-5 | 5.015e-5 | 0 | hover quiet | PASS |
| cruise_quiet_s2 | 51.13-83.73 | 0.03709 | 0.1558 | 9.344e-4 | 1.442e-3 | 0 | cruise quiet | PASS |
| hover_typical_s2 | 52.19-112.19 | 0.005471 | 0.01814 | 8.812e-5 | 1.427e-4 | 0 | hover typical | PASS |
| cruise_typical_s2 | 51.57-84.17 | 0.03539 | 0.1647 | 8.875e-4 | 1.438e-3 | 0 | cruise typical | PASS |
| hover_harsh_s2 | 51.18-111.18 | 0.008656 | 0.02338 | 1.423e-4 | 2.258e-4 | 0 | hover harsh | PASS |
| cruise_harsh_s2 | 51.77-84.37 | 0.03618 | 0.2479 | 8.984e-4 | 1.770e-3 | 0 | cruise harsh | PASS |
| hover_quiet_s3 | 51.94-111.94 | 0.002693 | 0.008017 | 2.451e-5 | 4.815e-5 | 0 | hover quiet | PASS |
| cruise_quiet_s3 | 51.70-84.30 | 0.03737 | 0.1517 | 9.369e-4 | 1.433e-3 | 0 | cruise quiet | PASS |
| hover_typical_s3 | 50.71-110.71 | 0.005542 | 0.01801 | 8.872e-5 | 1.425e-4 | 0 | hover typical | PASS |
| cruise_typical_s3 | 51.27-83.87 | 0.03587 | 0.1701 | 8.982e-4 | 1.463e-3 | 0 | cruise typical | PASS |
| hover_harsh_s3 | 51.53-111.53 | 0.008658 | 0.02308 | 1.425e-4 | 2.247e-4 | 0 | hover harsh | PASS |
| cruise_harsh_s3 | 51.62-84.22 | 0.03655 | 0.2461 | 9.021e-4 | 1.753e-3 | 0 | cruise harsh | PASS |

Counts: 18 scored, 18 PASS, 0 FAIL, 0 not scored.

Worst value against limit (ratio value / limit, R20, R4, C20 and clip, hover and cruise): cruise C20 quiet, 9.3e-4 vs 6e-3 (about 16 %, all three seeds). Next: cruise R20 quiet, 0.037 % vs 1.5 % (about 2.5 %). Hover worst: R4 typical or quiet, under 0.5 % of limit.

## Checks (checks.py, all 18)

Entry edge in every cell: nav_state 23 active from entry to exit; INDI status logged at about 99.5-100 Hz through the window. One nav_state sample not 23 per cell (the exit sample itself, the same convention as the S319 pre-test).

## Command used

Inside Docker only, via `indi_project/docker/run.sh` (two calls, one per script, each run as its own command, container names g4score_checks and g4score_metrics). Staged symlinks: `build/p6_refly2/score_g4/g4_NAME/flight.ulg`.

1. checks.py per cell: `python3 indi_flight/results/p6_g4_pretest_s319/checks.py build/p6_refly2/score_g4/g4_NAME > build/p6_refly2/score_g4/checks_g4_NAME.json`
2. g4_metrics.py per cell, T0/T1 from t_entry: `python3 indi_flight/bench/g4_metrics.py build/p6_refly2/score_g4/g4_NAME/flight.ulg --t0 T0 --t1 T1 --json build/p6_refly2/score_g4/g4m_NAME.json`

Intermediate JSON in `build/p6_refly2/score_g4/` (gitignored). No bench file edited, no firmware change, nothing committed.

## Unverified / caveats

- Limits are GATES PROPOSED values (GATES says confirm after first measurement). Cruise x1.5 is also PROPOSED.
- Cruise windows are the lemniscate segment (not steady), so R20 there includes manoeuvre content, as in the pre-test convention.
- Cruise C20 is nearly identical across noise profiles (about 9e-4), so the cruise command effort is set by the manoeuvre, not the noise profile. Not investigated.
- Not run: the chatter scorer (not part of this scope; the S346 note says it waits for a new scorer).
- A container `px4-indi-s337_g57_s1` was running during scoring (another job); not touched.

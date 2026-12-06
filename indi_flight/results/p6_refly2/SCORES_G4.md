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

## Key 2 (g4_metrics_key2.py, Docker, 18 re-flown cells)

Run: `indi_project/docker/run.sh`, one call looping over `build/p6_refly2/score_g4/windows.txt` (T0 = t_entry + 3.3 s; hover T1 = T0 + 60 s, cruise T1 = T0 + 32.6 s). Output `build/p6_refly2/score_g4/g4m2_NAME.json` (gitignored). Units as key 1.

Agreement tolerance: the S320 README states none. Used 2 % relative per value, the tolerance inside key 2 own selftest (`chk(..., 0.02)`). This is my choice, not a stated limit; confirm or replace it.

Limit verdicts: PASS on all 18 cells on key 2 as on key 1 (worst R20 hover harsh 0.0085 % vs 3 %; worst cruise C20 9.4e-4 vs 0.006; clip 0).

| cell | key 2 R20 % | key 2 R4 % | key 2 C20 | key 2 C4 | key 2 clip | dR20 | dR4 | dC20 | dC4 | agree (2 %) |
|---|---|---|---|---|---|---|---|---|---|---|
| g4_cruise_harsh_s1 | 0.035879 | 0.2455 | 0.0008579 | 0.001718 | 0 | -2.4 % | +0.2 % | -5.9 % | -1.6 % | FAIL |
| g4_cruise_harsh_s2 | 0.035627 | 0.24859 | 0.0008633 | 0.001752 | 0 | -1.5 % | +0.3 % | -3.9 % | -1.0 % | FAIL |
| g4_cruise_harsh_s3 | 0.036691 | 0.24699 | 0.0009021 | 0.001753 | 0 | +0.4 % | +0.4 % | -0.0 % | -0.0 % | PASS |
| g4_cruise_quiet_s1 | 0.036502 | 0.15197 | 0.0008825 | 0.001396 | 0 | -1.9 % | +0.2 % | -5.7 % | -2.5 % | FAIL |
| g4_cruise_quiet_s2 | 0.036347 | 0.15593 | 0.0008812 | 0.001407 | 0 | -2.0 % | +0.1 % | -5.7 % | -2.4 % | FAIL |
| g4_cruise_quiet_s3 | 0.037502 | 0.15225 | 0.0009369 | 0.001433 | 0 | +0.4 % | +0.4 % | -0.0 % | +0.0 % | PASS |
| g4_cruise_typical_s1 | 0.036534 | 0.16913 | 0.0009084 | 0.001455 | 0 | +0.4 % | +0.4 % | -0.0 % | +0.0 % | PASS |
| g4_cruise_typical_s2 | 0.034669 | 0.16506 | 0.0008364 | 0.001407 | 0 | -2.0 % | +0.2 % | -5.8 % | -2.2 % | FAIL |
| g4_cruise_typical_s3 | 0.035399 | 0.17038 | 0.0008641 | 0.001441 | 0 | -1.3 % | +0.2 % | -3.8 % | -1.5 % | FAIL |
| g4_hover_harsh_s1 | 0.0084338 | 0.023995 | 0.0001389 | 0.0002238 | 0 | -2.0 % | -0.3 % | -2.2 % | -1.0 % | FAIL |
| g4_hover_harsh_s2 | 0.0084878 | 0.023297 | 0.0001392 | 0.0002236 | 0 | -1.9 % | -0.4 % | -2.2 % | -1.0 % | FAIL |
| g4_hover_harsh_s3 | 0.0084887 | 0.022998 | 0.0001394 | 0.0002225 | 0 | -2.0 % | -0.4 % | -2.2 % | -1.0 % | FAIL |
| g4_hover_quiet_s1 | 0.0025268 | 0.0080055 | 2.367e-05 | 4.784e-05 | 0 | -6.6 % | -0.8 % | -4.0 % | -1.1 % | FAIL |
| g4_hover_quiet_s2 | 0.0027185 | 0.0083397 | 2.514e-05 | 5.015e-05 | 0 | +0.0 % | +0.0 % | -0.0 % | +0.0 % | PASS |
| g4_hover_quiet_s3 | 0.0025768 | 0.0079757 | 2.386e-05 | 4.78e-05 | 0 | -4.3 % | -0.5 % | -2.7 % | -0.7 % | FAIL |
| g4_hover_typical_s1 | 0.0053149 | 0.018648 | 8.725e-05 | 0.0001436 | 0 | -3.2 % | -0.3 % | -1.9 % | -0.7 % | FAIL |
| g4_hover_typical_s2 | 0.0052942 | 0.018075 | 8.652e-05 | 0.0001416 | 0 | -3.2 % | -0.4 % | -1.8 % | -0.7 % | FAIL |
| g4_hover_typical_s3 | 0.0052748 | 0.017917 | 8.633e-05 | 0.0001409 | 0 | -4.8 % | -0.5 % | -2.7 % | -1.1 % | FAIL |

Agreement: 4/18 within 2 %. Largest gap: hover_quiet_s1 R20 -6.6 % (0.0027 % vs 0.0025 %, about 0.2 % of the 1.0 % limit). R20 and C20 at the noise floor differ most; R4 agrees within 1 % on all 18 cells.

## Chatter (g4_chatter_skip_key1.py and g4_chatter_skip_key2.py, Docker, --indi-window entry,exit --entry-skip-s 3.0)

Limit as in the s337 section: line peak > 20 x median and RMS >= 5e-4, in >= 3 consecutive 4 s windows. Strict = 33.3 Hz driver line counted. Outputs in `build/p6_refly2/chatter/` (gitignored). Key 1 flagged windows are the sustained-detector result after skip.

| cell | key 1 flagged windows (freq, motor) | key 1 worst line (Hz, ratio, RMS) | key 2 flagged motors | key 2 worst line (Hz, ratio, RMS) | strict verdict | s337 worst line (earlier flight, same cell family) |
|---|---|---|---|---|---|---|
| g4_cruise_harsh_s1 |  33.3 Hz, x675, 7.37e-04, win 63.6-67.6 (m2) | 54.6-85.6 (33.3-33.3 Hz, 7.4e-04)  | (see key1 .md) | m0 m1 m2 m3 | 33.25 332.47514738351515 0.0007457401736040411  | FAIL | - |
| cell | key 1 flagged windows (freq range, motor) | key 1 worst line (Hz, ratio, RMS) | key 2 flagged motors | key 2 worst line (Hz, ratio, RMS) | strict verdict (33.3 Hz counted) | s337 key 1 worst (earlier flight) |
|---|---|---|---|---|---|---|
| g4_cruise_harsh_s1 | 54.6-85.6 (33.3-33.3 Hz, 7.4e-04) | 33.3 Hz, x675, 7.37e-04, win 63.6-67.6 (m2) | m0 m1 m2 m3 | 33.25 Hz, x332, 7.46e-04 | FAIL | 33.3 Hz x1780, 7.99e-4 |
| g4_cruise_harsh_s2 | 55.5-85.5 (33.3-33.3 Hz, 8.1e-04) | 33.3 Hz, x2174, 8.14e-04, win 79.5-83.5 (m2) | m0 m1 m2 m3 | 33.25 Hz, x1469, 7.34e-04 | FAIL | 33.3 Hz x479, 7.38e-4 |
| g4_cruise_harsh_s3 | 55.3-86.3 (33.3-33.3 Hz, 7.2e-04) | 33.3 Hz, x1174, 7.17e-04, win 76.3-80.3 (m1) | m0 m1 m2 m3 | 33.25 Hz, x523, 7.10e-04 | FAIL | 33.3 Hz x548, 7.31e-4 |
| g4_cruise_quiet_s1 | 55.4-86.4 (33.3-33.3 Hz, 8.2e-04) | 33.3 Hz, x3806, 8.22e-04, win 57.4-61.4 (m2) | m0 m1 m2 m3 | 33.25 Hz, x3332, 8.04e-04 | FAIL | 33.3 Hz x1091, 8.03e-4 |
| g4_cruise_quiet_s2 | 54.8-84.8 (33.3-34.3 Hz, 8.0e-04) | 33.3 Hz, x753, 8.01e-04, win 63.8-67.8 (m0) | m0 m1 m2 m3 | 33.25 Hz, x2695, 8.10e-04 | FAIL | 33.3 Hz x2094, 7.91e-4 |
| g4_cruise_quiet_s3 | 55.4-86.4 (33.3-33.3 Hz, 8.2e-04) | 33.3 Hz, x1137, 8.17e-04, win 68.4-72.4 (m2) | m0 m1 m2 m3 | 33.25 Hz, x2428, 8.03e-04 | FAIL | 33.3 Hz x2166, 8.12e-4 |
| g4_cruise_typical_s1 | 55.4-85.4 (33.0-33.5 Hz, 8.0e-04) | 33.3 Hz, x1062, 7.99e-04, win 76.4-80.4 (m2) | m0 m1 m2 m3 | 33.25 Hz, x680, 7.85e-04 | FAIL | 33.3 Hz x2132, 8.00e-4 |
| g4_cruise_typical_s2 | 55.3-86.3 (33.3-33.3 Hz, 7.0e-04) | 33.3 Hz, x589, 7.03e-04, win 72.3-76.3 (m2) | m0 m1 m2 m3 | 33.25 Hz, x964, 7.21e-04 | FAIL | 33.3 Hz x3814, 7.91e-4 |
| g4_cruise_typical_s3 | 55.0-85.0 (33.3-33.3 Hz, 7.9e-04) | 33.3 Hz, x813, 7.88e-04, win 64.0-68.0 (m3) | m0 m1 m2 m3 | 33.25 Hz, x1825, 7.69e-04 | FAIL | 33.3 Hz x842, 7.98e-4 |
| g4_hover_harsh_s1 | 0 | 32.0 Hz, x691, 1.06e-04, win 74.1-78.1 (m2) | none | 70.0 Hz, x921, 9.79e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_harsh_s2 | 0 | 32.3 Hz, x449, 1.02e-04, win 85.9-89.9 (m3) | none | 70.0 Hz, x703, 9.91e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_harsh_s3 | 0 | 31.8 Hz, x417, 1.17e-04, win 61.2-65.2 (m2) | none | 32.0 Hz, x579, 9.45e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_quiet_s1 | 0 | 22.5 Hz, x74, 2.17e-05, win 101.1-105.1 (m3) | none | 20.5 Hz, x60, 1.42e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_quiet_s2 | 0 | 20.0 Hz, x76, 3.05e-05, win 85.6-89.6 (m2) | none | 20.0 Hz, x78, 3.19e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_quiet_s3 | 0 | 20.8 Hz, x38, 1.91e-05, win 55.6-59.6 (m2) | none | 21.25 Hz, x58, 1.47e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_typical_s1 | 0 | 20.5 Hz, x79, 7.69e-05, win 85.2-89.2 (m0) | none | 70.0 Hz, x131, 3.73e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_typical_s2 | 0 | 20.0 Hz, x61, 8.08e-05, win 61.9-65.9 (m0) | none | 70.0 Hz, x123, 3.88e-05 | PASS | n/a (cruise only in s337) |
| g4_hover_typical_s3 | 0 | 20.8 Hz, x73, 7.43e-05, win 104.4-108.4 (m1) | none | 32.25 Hz, x141, 5.99e-05 | PASS | n/a (cruise only in s337) |

Chatter verdict: strict (33.3 Hz counted) hover PASS 9/9 on both keys; cruise FAIL 9/9 on both keys, all on the 33.3 Hz driver line (key 2 motors m0-m3 on all nine). Excluding 33.x Hz, key 1 cruise flagged windows are all 33.0-34.3 Hz, so 9/9 by key 1 only; key 2 does not report per-window frequency, so its exclusion is unverified. Worst hover RMS 1.17e-4 (hover_harsh_s3, key 1, 31.8 Hz), limit 5e-4. Worst cruise RMS 8.22e-4 (quiet_s1, key 1), 8.10e-4 (quiet_s2, key 2). PID guard not re-run. Nothing committed.

Unverified: the key 2 agreement tolerance (2 % is my choice, the README gives none); the 33.3 Hz exclusion on key 2.

## Resolution (S369, D-AUTO-C-G4AGREE)
Key agreement judged as in S337 (each key's verdict on the GATES limits, no relative tolerance): both keys PASS 18/18,
so G4.PROFILES PASS. Chatter cruise NOT PASSED 9/9 on the 33.3 Hz line (D-AUTO-A-G4CHATTER), hover PASS 9/9.
Leaf P6.REFLY2.G4: FAILED (chatter cruise), same verdict as S337.

## Owner directive 2026-12-06 evening item 2 (S379)
Chatter cruise: 9/9 flagged at 33.3 Hz as scored above; accepted as harness artefact (setpoint stream ~33 Hz, S346 probe). Verdict PASS with stated limit (harness setpoint rate); D-OWNER-G4CHATTER supersedes D-AUTO-A-G4CHATTER. Profiles PASS 18/18, hover chatter 9/9.

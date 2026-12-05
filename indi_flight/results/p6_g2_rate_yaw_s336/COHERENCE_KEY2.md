# G2.RATE coherence rule, key 2 (S337, D-AUTO-C-G2RATECOH)

Keyed commit: `48dc1b064b` (key 1, `bench/g2_rate_cell.py`). Key 2 = `bench/g2_rate_key2_cli.py`, tests `bench/tests/test_g2_rate_key2_cli.py`.
Steps 1-2 were written before reading the key-1 diff or COHERENCE_S337.md; step 3 after. No firmware, no flight, nothing under indi_project/, no commit.
`grep -rl g2_rate_key2_cli indi_flight --include=chain_freeze.sha256` is empty (no chain pins the key-2 files).

## Step 1: implementation (written from GATES.md ~114-125 and D-AUTO-B-G2ACCELZ only)
- New `coherence_rule(f, L, coh)`: lines kept at coherence >= 0.8; crossovers = every gain crossover and every -180 phase crossing of the kept lines;
  lines with coherence < 0.9 inside fc/sqrt10..fc*sqrt10 of any crossover are dropped (not run-invalidating); crossovers re-found on the kept lines until
  the kept set is stable; PM/GM/DM from kept lines only. Invalid iff no gain crossover, fewer than 3 lines >= 0.8, or a crossover has too few kept lines on a side.
  `run_cell` `valid` now = `valid_coh` and no flags (the old `valid_core` bracketing-line rule stays as an informational field). Limits unchanged.
- Side requirement: flat 2 failed on a real data feature (step 2); handled as `min(2, excited lines on that side of the window)` and at least 1 kept line
  per side; the flat-2 reading is still computed and reported (`valid_coh_flat2`, `flat2_reasons`), not gating.
- Self-tests (class `TCoherenceRule`, 7 new; 18 total, all OK): low-coherence line inside the decade dropped -> valid (and the same 0.85 line outside
  the decade kept); through `analyse` with a real tone in the noise bins -> line dropped, valid, PM unchanged; one kept line above the crossover ->
  invalid, two -> valid; no kept line above gain crossover -> invalid; too few coherent lines -> invalid; band-edge -180 crossing at ~1.05 Hz valid with
  1 excited line below (flat-2 reading fails); band-edge loop with a thin gain-crossover side still invalid.
- Break check (once): `MIN_SIDE = 1` in the scorer makes `test_too_few_lines_on_a_side_invalid` and `test_one_kept_line_on_a_side_invalid_two_valid` FAIL (2 failures); restored, 18/18 OK.
  (A stale `.pyc` from the same-second edit briefly hid the restore; deleted, re-run OK.)

## Step 2: re-score, key 2 (esc source, att truth, all 18 lines 1-50.1 Hz, `--axis/--rate-hz` given for the two pre-test dirs, which are not named <axis>_<rate>_s<n>)
Yaw logs `build/g2_rate_s330/yaw_*`; pre-test `build/p6_yaw_amp_pretest_s337/yaw_amp0.00{3,6}.ulg` with `work/<run>/disturbance*` (scratch cell dirs of symlinks);
roll/pitch: `build/p6_actc_tune_s335/f2/roll_800_s1` and `build/p6_k_resp_s336/f1..f9`.

First pass, flat 2 per side: the ten roll/pitch K 8.5 cells came out INVALID with one reason each, `phase crossover 1.03-1.07 Hz: kept lines below/above = 1/5`. The
window fc/sqrt10..fc has a single excited line (1.0 Hz; the band starts at 1 Hz), coherent 1.000, so no data could cure it. Handling: `min(2, excited)` as above.
Yaw cells were valid under both readings.

| cell | PM deg | GM dB | DM ms (limit) | fc Hz | lines kept | dropped (<0.8 or <0.9 near crossover) | valid | flat-2 valid | verdict |
|---|---|---|---|---|---|---|---|---|---|
| yaw_800_s1 | 48.94 | 9.46 | 22.55 (2.5) | 6.03 | 15/18 | 31.6 39.8 50.1 | yes | yes | PASS |
| yaw_800_s2 | 48.52 | 9.67 | 22.15 (2.5) | 6.09 | 16/18 | 39.8 50.1 | yes | yes | PASS |
| yaw_400_s1 | 50.11 | 10.21 | 25.44 (5.0) | 5.47 | 15/18 | 31.6 39.8 50.1 | yes | yes | PASS (reported) |
| yaw_400_s2 | 50.31 | 10.47 | 25.58 (5.0) | 5.46 | 16/18 | 39.8 50.1 | yes | yes | PASS (reported) |
| yaw_267_s1 | 52.03 | 10.55 | 28.88 (7.49) | 5.00 | 16/18 | 39.8 50.1 | yes | yes | PASS (reported) |
| yaw_amp0.003_800_s1 | 49.59 | 10.39 | 24.94 (2.5) | 5.52 | 16/18 | 39.8 50.1 | yes | yes | PASS |
| yaw_amp0.006_800_s1 | 49.88 | 10.60 | 24.95 (2.5) | 5.55 | 16/18 | 39.8 50.1 | yes | yes | PASS |
| roll_800_s1 | 46.18 | 10.83 | 24.04 | 5.34 | 18/18 | none | yes | no (edge) | PASS |
| roll_800_s2 | 46.42 | 10.74 | 24.17 | 5.33 | 18/18 | none | yes | no (edge) | PASS |
| roll_400_s1 | 46.61 | 9.15 | 26.85 | 4.82 | 18/18 | none | yes | no (edge) | PASS |
| roll_400_s2 | 46.64 | 9.14 | 26.83 | 4.83 | 18/18 | none | yes | no (edge) | PASS |
| roll_267_s1 | 46.80 | 9.78 | 29.66 | 4.38 | 18/18 | none | yes | no (edge) | PASS (reported) |
| pitch_800_s1 | 46.35 | 10.83 | 24.07 | 5.35 | 18/18 | none | yes | no (edge) | PASS |
| pitch_800_s2 | 46.40 | 10.81 | 24.15 | 5.34 | 18/18 | none | yes | no (edge) | PASS |
| pitch_400_s1 | 46.70 | 9.11 | 26.87 | 4.83 | 18/18 | none | yes | no (edge) | PASS |
| pitch_400_s2 | 46.58 | 9.14 | 26.79 | 4.83 | 18/18 | none | yes | no (edge) | PASS |
| pitch_267_s1 | 46.73 | 9.72 | 29.56 | 4.39 | 18/18 | none | yes | no (edge) | PASS (reported) |

PASS = valid and PM >= 45, GM >= 6 dB, DM >= 2/rate. 0 INVALID, 0 FAIL under the `min(2, excited)` reading; roll/pitch 10/10 INVALID, yaw 7/7 valid under the flat-2 reading.
Yaw margin lines kept on each side (after drops): gain crossover 5/5 (6/5 at 267); phase crossing at 16-17 Hz keeps 2-3 lines above (400_s1 and 800_s1: 2, the minimum),
because 31.6/39.8/50.1 Hz are dropped. Sensitivity: dropping window fc/10..10 fc (GATES "within one decade", margins_est/key 1) instead of fc/sqrt10..sqrt10 changes
no kept set, validity or margin on any of the 17 cells (checked on a scratch copy, 0.000 differences).

## Step 3: review of key 1 (`git show 48dc1b064b`, COHERENCE_S337.md)
Compared after writing step 2. Tolerance 0.1 deg / 0.05 dB (earlier key comparisons). Key 1 values from COHERENCE_S337.md and `key1_amp*.json`.

| cell | PM k1 / k2 | GM k1 / k2 | DM k1 / k2 | validity k1 / k2 |
|---|---|---|---|---|
| roll_800_s1 | 46.18 / 46.18 | 10.84 / 10.83 | 24.03 / 24.04 | valid / valid |
| roll_400_s1 | 46.59 / 46.61 | 9.14 / 9.15 | 26.83 / 26.85 | valid / valid |
| roll_267_s1 | 46.77 / 46.80 | 9.74 / 9.78 | 29.63 / 29.66 | valid / valid |
| pitch_800_s1 | 46.36 / 46.35 | 10.85 / 10.83 | 24.06 / 24.07 | valid / valid |
| pitch_400_s1 | 46.68 / 46.70 | 9.10 / 9.11 | 26.85 / 26.87 | valid / valid |
| roll_800_s2 | 46.40 / 46.42 | 10.76 / 10.74 | 24.14 / 24.17 | valid / valid |
| pitch_800_s2 | 46.40 / 46.40 | 10.82 / 10.81 | 24.13 / 24.15 | valid / valid |
| roll_400_s2 | 46.62 / 46.64 | 9.12 / 9.14 | 26.81 / 26.83 | valid / valid |
| pitch_400_s2 | 46.56 / 46.58 | 9.12 / 9.14 | 26.78 / 26.79 | valid / valid |
| pitch_267_s1 | 46.68 / 46.73 | 9.68 / 9.72 | 29.52 / 29.56 | valid / valid |
| yaw_800_s1 | 48.94 / 48.94 | 9.47 / 9.46 | 22.54 / 22.55 | valid / valid |
| yaw_800_s2 | 48.55 / 48.52 | 9.66 / 9.67 | 22.16 / 22.15 | valid / valid |
| yaw_400_s1 | 50.09 / 50.11 | 10.17 / 10.21 | 25.42 / 25.44 | valid / valid |
| yaw_400_s2 | 50.28 / 50.31 | 10.46 / 10.47 | 25.56 / 25.58 | valid / valid |
| yaw_267_s1 | 51.93 / 52.03 | 10.47 / 10.55 | 28.80 / 28.88 | valid / valid |
| yaw_amp0.003_800_s1 | 49.61 / 49.59 | 10.43 / 10.39 | 24.93 / 24.94 | valid / valid |
| yaw_amp0.006_800_s1 | 49.87 / 49.88 | 10.60 / 10.60 | 24.94 / 24.95 | valid / valid |

16 of 17 cells within tolerance (largest PM 0.05 deg pitch_267_s1, GM 0.04 dB). The one outside is yaw_267_s1 (PM +0.10 deg at the limit, GM +0.08 dB), the reported-only
267 Hz cell and the same residual already recorded in YAW_KEY2.md (different coherence estimator, key 2 keeps 16 lines but not the same ones). Validity 17/17 equal.
The `key1_amp*.json` files are dated 13:48, before the 13:52 rule commit; they have no dropped line and no near-crossover failure, so the new rule changes nothing there.

Findings:
- Is the ~1.06 Hz crossing real or an unwrap artefact? Real. At 1.0 Hz the measured L is |L| = 14.8 dB (5.5), angle +174.7 deg (= -185.3), coherence 1.000, then
  -160.6 deg at 1.3 Hz and rising. The angle of L passes through +-180 between the 1.0 and 1.3 Hz lines whatever the unwrap/first-line convention (a 360 deg
  shift does not move a crossing of -180 mod 360). Physically it is a negative-real-axis crossing at |L| 5.5, i.e. left of -1: it is what the Nyquist
  criterion counts and what the gain-reduction branch of the GM (14.8 dB, far above 6) measures. Its exact frequency is interpolated between two lines and nothing is known below 1 Hz.
  Same for yaw (phase -145.7 at 1 Hz does not cross), so only roll/pitch hit this.
- Is `min(2, excited)` justified as "a validity condition that cannot hold by construction"? Yes. For any crossing in [1.0, 1.26) Hz the window fc/sqrt10..fc contains exactly one
  excited line whatever the coherence, so flat 2 invalidates every such run permanently, and the same at the 60 Hz top. The purpose of the rule (coherent evidence bracketing the
  crossing) is carried by that one line being kept at >= 0.9. Key 2 reached the same formulation independently, with the additional explicit `>= 1 kept line` per side (key 1 gets it
  implicitly because a crossing interpolated between two lines always has one excited line each side).
  MINOR-1: the deviation changes the written rule for every future band-edge crossing, so it needs the owner's mark (key 1 already says so). The clause belongs in GATES next to the
  "Scorer conformance" notes, and `g2_accel_cell.py` still has the flat rule (latent; not hit by the 4 z cells).
- Better formulation? Three options, none strictly better: (a) restrict "crossover" to the gain crossover and the stability-relevant -180 crossing (|L| < 1, classic GM) and handle
  |L| > 1 crossings only through the gain-reduction margin: cleaner physically but silently narrows GATES "each crossover"; (b) excite from 0.5 Hz so the crossing is interior: removes the
  special case but needs a re-fly and changes the frozen multisine; (c) `min(2, excited)` as both keys do. Keep (c). MINOR-2 (test coverage): key 1's band-edge self-tests use a 40 Hz top-edge
  loop; the roll/pitch low edge (|L| > 1, -185 deg at 1 Hz) is exercised only by the real re-score, key 2 now has a synthetic one.
- MINOR-3 (reading of the window): key 1 drops <0.9 lines in the full decade (|log10 f/fc| <= 1, as margins_est/accel) and counts in fc/sqrt10..sqrt10; key 2 drops and counts in
  fc/sqrt10..sqrt10 (task text of D-AUTO-B-G2ACCELZ); the constant `DROP_HALF_DEC` switches to 1.0, no effect on any of the 17 cells. DECISIONS/GATES should say which window the drop uses.
- MINOR-4: yaw margins sit on only 2 kept lines above the 16-17 Hz phase crossing in yaw_400_s1 and yaw_800_s1 (31.6/39.8/50.1 Hz dropped): valid at the minimum, not a margin of safety; the
  two keys keep different line sets (yaw_400_s1 key 1 17/18, key 2 15/18; yaw_800_s1 key 1 16/18, key 2 15/18) because the coherence estimators differ, with margins agreeing.
- No BLOCKER, no MAJOR.

## Verdict
Key 2 AGREES with key 1 (commit `48dc1b064b`): same rule, same band-edge handling reached independently, validity 17/17 equal, margins within 0.1 deg / 0.05 dB on 16/17 cells (yaw_267_s1, reported-only,
0.10 deg / 0.08 dB, a pre-existing estimator residual). Per cell: all 17 PASS (yaw_800_s1, yaw_800_s2, yaw_amp0.003, yaw_amp0.006 gate cells; yaw_400_s1/s2 and yaw_267_s1, roll/pitch 267 reported; roll/pitch 800 and 400 gate cells), 0 FAIL, 0 INVALID.
Caveat for the owner: roll/pitch are valid only under the band-edge `min(2, excited)` clause (flat 2: 10/10 INVALID, both keys).

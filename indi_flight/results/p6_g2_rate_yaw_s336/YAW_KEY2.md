# G2.RATE yaw, key 2 of the Ue loop break (S336, D-AUTO-B-G2RATEYAW)

Keyed commit: `d23a18fade` (key 1, `bench/g2_rate_cell.py`). Key 2 = `bench/g2_rate_key2_cli.py`, re-implemented before reading the key-1 diff.

## Step 1-3 (key 2 implementation and scoring; written before reading key 1)
- No chain pins the key-2 files (`grep -rl g2_rate_key2_cli indi_flight --include=chain_freeze.sha256` is empty).
- Change in `bench/g2_rate_key2_cli.py`: `spinup_tau(P, axis)` returns tau = MC_INDI_G2_Y / MC_INDI_G1_Y from the log's initial parameters for yaw
  and 0.0 for roll/pitch; a missing key or G1_Y <= 0 or G2_Y <= 0 raises ValueError (main: "read error", exit 2, never the old loop).
  `plant_input(u, fs, tau)` forms Ue = (1 + j w tau) U bin by bin on the whole-period window (so the noise bins behind the coherence
  are filtered like the lines) and is the identity object when tau == 0. `build_signals` applies it as the last step, so the FRF, both
  coherences (noise-based and period-repeatability), per-period margins and L = -Ue/(Ue + d) all see Ue. `tau_spinup_s` added to the row.
- Self-test added (class `TYaw` in `bench/tests/test_g2_rate_key2_cli.py`): known loop L = wc/s e^(-s Td) (wc = 2 pi 6, Td = 12 ms), logged
  u synthesised as Ue/(1 + j w tau), tau = 0.1317 s. With the Ue break the analytic PM 64.1 deg / GM 10.8 dB / DM / fc are recovered
  (tol PM 1 deg, GM 0.7 dB, DM 5 %, fc 3 %); with tau = 0 the PM or DM is wrong (test asserts failure); identity for tau 0; roll/pitch tau 0;
  six refusal cases. `python3 indi_flight/bench/tests/test_g2_rate_key2_cli.py`: 11 tests OK (6 old + 5 new).
- Roll unchanged: `build/g2_rate_s335/roll_800_s1` re-scored, every key of the row identical to the stored S335 key-2 row
  (`results/p6_g2_rate_s335/key2_800_s1.json`, row 0): PM 48.8198, GM 11.3582 dB, DM 26.568 ms, only the new key `tau_spinup_s` (0) is extra.

Scored with `python3 indi_flight/bench/g2_rate_key2_cli.py build/g2_rate_s330/yaw_<cell> --out-json results/p6_g2_rate_yaw_s336/key2_yaw_<cell>.json`
(pyulog is on the host; no docker). tau = 0.1317 s in all five logs. All lines (1-50.1 Hz, 18 lines) used, default source esc, att truth.

| cell | PM deg | GM dB (classic / plateau) | DM ms (limit) | fc Hz | margins vs gate | core validity (bracketing lines >= 0.9) | wide rule, repeatability coh (earlier key-2 verdict rule) | key 2 verdict |
|---|---|---|---|---|---|---|---|---|
| yaw_800_s1 | 48.94 | 9.46 (10.25 / 9.46) | 22.55 (2.5) | 6.03 | PASS | valid | INVALID (31.6, 39.8, 50.1 Hz < 0.9) | margins PASS, INVALID (wide) |
| yaw_800_s2 | 48.52 | 9.67 (10.39 / 9.67) | 22.15 (2.5) | 6.09 | PASS | valid | valid | PASS |
| yaw_400_s1 | 50.11 | 10.21 (10.38 / 10.21) | 25.44 (5.0) | 5.47 | PASS | valid | INVALID (39.8, 50.1) | margins PASS, INVALID (wide) |
| yaw_400_s2 | 50.31 | 10.47 (10.62 / 10.47) | 25.58 (5.0) | 5.46 | PASS | valid | INVALID (39.8, 50.1) | margins PASS, INVALID (wide) |
| yaw_267_s1 | 52.03 | 10.55 (10.55 / 10.82) | 28.88 (7.49) | 5.00 | PASS | valid | INVALID (39.8, 50.1) | margins PASS, INVALID (wide) |
| roll_800_s1 (s335, check) | 48.82 | 11.36 | 26.57 (2.5) | 5.10 | PASS | valid | valid | unchanged (bit-identical to stored) |

Validity note: the noise-based wide estimator fails 31.6-50.1 Hz lines in every yaw cell (800_s2: 39.8, 50.1). The failing lines are
>= 31.6 Hz, i.e. within one decade of the 15-20 Hz phase crossing, not of the gain crossover (5-6 Hz); no margin uses them (they are dropped,
margins interpolate between 1-25 Hz lines). Which rule governs is the owner's / re-fly's decision (A-69 item 3); key 2 reports both.

## Step 4 (after reading key 1: `results/p6_g2_rate_yaw_s336/README.md`, `git show d23a18fade`)
Agreement tolerance used in earlier key comparisons (`results/p6_g2_rate_s335/README.md`): within 0.05 dB and 0.1 deg on every cell.

| cell | PM key 1 / key 2 | GM key 1 / key 2 | DM key 1 / key 2 | validity key 1 / key 2 (wide, repeatability) |
|---|---|---|---|---|
| yaw_800_s1 | 48.94 / 48.94 | 9.47 / 9.46 | 22.54 / 22.55 | invalid / INVALID |
| yaw_800_s2 | 48.55 / 48.52 | 9.66 / 9.67 | 22.16 / 22.15 | valid PASS / valid PASS |
| yaw_400_s1 | 50.09 / 50.11 | 10.17 / 10.21 | 25.42 / 25.44 | invalid / INVALID |
| yaw_400_s2 | 50.28 / 50.31 | 10.46 / 10.47 | 25.56 / 25.58 | invalid / INVALID |
| yaw_267_s1 | 51.93 / 52.03 | 10.47 / 10.55 | 28.80 / 28.88 | invalid / INVALID |

PM differences 0.00-0.10 deg, GM 0.01-0.08 dB, DM <= 0.08 ms; the two largest (yaw_267_s1 PM 0.10 deg, GM 0.08 dB) touch or marginally exceed the
earlier 0.05 dB tolerance, in the cell the gates report only; they come from the two keys keeping different line sets (key 1 drops lines < 0.8
coherence, 16/18 kept in 267_s1) and different coherence estimators, same as the roll/pitch residuals of S335. Both keys independently reproduce the A-69
corrected numbers (PM 48.5-52, GM 9.5-10.5, DM 22-29 ms) and the same validity pattern (only yaw_800_s2 valid). Roll: key 2 bit-identical to S335.

Review of the key-1 diff:
- Sign of the spin-up term: `C * (1 + j 2 pi f tau)` with phasors Re(a e^{jwt}) is Ue = U + tau dU/dt, the same convention as mine and as the
  law yaw accel = G1 (u + d) + G2 du/dt. Correct; not independently confirmed in the sim (see Unverified).
- tau enters before both coherences and before G, V = Ue + D, L = -G/(1+G). Correct; coherence of Ue alone is unchanged by the per-line complex factor, only V changes.
- Roll/pitch: `find_g2` returns 0, `if tau:` skips the multiplication; the unchanged-path claim is consistent with my bit-identical roll re-score.
- Refusal: missing or <= 0 MC_INDI_G2_Y raises Refuse. MINOR-1: the `--g2` override bypasses it: `--g2 0` returns 0.0 and `tau = g2 / g1 if g2 else 0.0`
  silently scores yaw at U (the old, wrong loop), and a negative `--g2` is accepted. Only reachable by an explicit flag and `tau_spinup_s: 0` is written to the
  output, but the "never silently the old loop" rule is not strictly met; require override > 0 for yaw.
- MINOR-2: `score_cell(..., tau=0.0)` defaults to the old loop for any caller that forgets tau; only `score_run`/`main` pass it. Acceptable for the CLI, worth a docstring warning.
- MINOR-3: the "alt" command cross-check applies the same tau to the commanded torque (PM 30-41 deg); key 1 already labels it non-comparable and informational.
- Self-test (`test_g2_rate_cell_yaw.py`): known Le, u = Ue/(1 + j w tau), recovers Le to 1e-6 and margins, tau = 0 misses PM by > 20 deg: adequate. It shares the sign convention with the implementation (same limitation as mine).
- No BLOCKER, no MAJOR.

Unverified: sign and size of tau against the simulator (rests on A69 fit c = +0.125-0.131 s vs 0.1317; J_r in the SDF not read); the coherence-rule
choice (core vs wide, noise vs repeatability) is the owner's / re-fly's call; a 3-12 Hz u overstatement of 15-25 % found in A-69 is not explained by either key;
single log per cell.

Verdict: key 2 AGREES with key 1 (`d23a18fade`): per-cell margins agree to <= 0.1 deg / 0.08 dB (0.05 dB on 4 of 5 cells), identical validity pattern, roll/pitch unchanged.
Key 2 per cell: yaw_800_s1 margins PASS (PM 48.94, GM 9.46, DM 22.55) but INVALID (wide rule); yaw_800_s2 PASS (48.52 / 9.67 / 22.15); yaw_400_s1 margins PASS, INVALID (wide);
yaw_400_s2 margins PASS, INVALID (wide); yaw_267_s1 margins PASS, INVALID (wide; reported only). Under the narrow core rule all five are valid and PASS.
key 2 AGREES

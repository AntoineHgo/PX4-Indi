# S336 A-69 yaw loop break with the spin-up term, key 1 (g2_rate_cell.py)

Key 1 only. Not committed. Second key (g2_rate_key2_cli.py) not touched: still breaks the yaw loop at U. No flights, firmware and indi_project/ untouched.
Authority: owner rule B (i), QUESTIONS.md directive 2026-12-05 (scorer applies what GATES says it measures; thresholds unchanged; synthetic self-test; second key reviews later). Cause: results/p6_g2_rate_s330/A69_YAW_CHECK.md.

## Diff summary (indi_flight/bench/g2_rate_cell.py, not pinned in any chain_freeze.sha256; edited in place)
- `find_g2(params, axis, override)`: yaw reads MC_INDI_G2_Y from the log initial parameters (`--g2` overrides); missing or <= 0 gives Refuse (INVALID, never silently the old loop). Roll/pitch return 0.
- `frf_rate(..., tau=0.0)`: if tau, per period C := (1 + j 2 pi f tau) C before G = C/D, V = C + D and both coherences. Loop stays L = -G/(1+G) = -Ue/(Ue+D). tau = 0 skips the multiplication (same code path as before).
- `score_cell(..., tau)`, `score_run(..., g2)`, `main` pass tau = G2_Y / G1_Y through; cross-check source (command) uses the same tau.
- Outputs: result/summary JSON gain `tau_spinup_s`, `g2`, `g2_src`, `coh_bins` (per-bin coherence), text line "yaw loop break at Ue ...", docstring paragraph. Thresholds (GM 6, PM 45, DM, coherence 0.9 rule) unchanged.
- G1 element: G1_Y (MC_INDI_G1_Y, 205 in these logs), the yaw diagonal element of the controller G1 in `(G1 + G2 s) Delta = nu - ...` (yaw accel = G1 (u + d) + G2 du/dt), and the same G1_Y that already normalises d in this scorer. tau = 27/205 = 131.71 ms. G1 is read from the log, not assumed; G2 is a yaw-only parameter (G2_Y), no G2 for roll/pitch.

## Self-test (bench/tests/test_g2_rate_cell_yaw.py): 5/5 pass
Known loop Le = wc/s e^(-s Td), 6 Hz, Td 19 ms (analytic PM 48.96, DM 22.7 ms, GM 6.85 dB); u = Ue/(1 + j w tau) synthesised as exact multisine (18 lines, 3 periods) and scored through frf_rate / score_cell.
- frf_rate with tau recovers Le to < 1e-6 (noise-free), coherence c and v > 0.999999; with tau = 0 it is off by > 0.3 in L.
- score_cell with tau and noise: matches the same margin routine on exact Le at the same lines within 0.1 deg / 0.05 dB / 0.5 ms, dense analytic within 0.5 deg / 0.6 dB (line interpolation limit); tau = 0 (old break) misses PM by > 20 deg.
- tau = 0 path bit-identical; find_g2 refusal and roll/pitch zero tested.
- Existing suites still pass: test_g2_rate_cell.py 17/17, test_g2_rate_key2_cli.py OK.

## Roll/pitch identity (build/g2_rate_s335/roll_800_s1, pitch_800_s1)
Scored before and after the edit (`--axis roll|pitch --rate-hz 800 --out-json`). After dropping the four new keys (`g2`, `g2_src`, `tau_spinup_s`, `coh_bins`) the result JSON dicts compare equal with `==` (exact float equality): roll PM 48.822172486336626 GM 11.371259042856165, pitch PM 48.7510189895506 GM 11.300905313211707, unchanged. Text output differs only by the added keys in the JSON line.

## Yaw re-score (build/g2_rate_s330/yaw_*, `--axis yaw --rate-hz <r>`)
| cell | before PM / GM dB / DM ms | after PM / GM dB / DM ms | fc Hz | coh min kept | bins kept | coh min all | after valid |
|---|---|---|---|---|---|---|---|
| yaw_800_s1 | 76.97 / 16.68 / 178.8 | 48.94 / 9.47 / 22.54 | 6.03 | 0.819 | 17/18 | 0.703 | no (coherence flag) |
| yaw_800_s2 | 76.99 / 16.67 / 178.8 | 48.55 / 9.66 / 22.16 | 6.09 | 0.962 | 18/18 | 0.962 | yes, PASS |
| yaw_400_s1 | 75.68 / 17.36 / 177.2 | 50.09 / 10.17 / 25.42 | 5.47 | 0.943 | 17/18 | 0.747 | no |
| yaw_400_s2 | 75.51 / 17.33 / 177.4 | 50.28 / 10.46 / 25.56 | 5.47 | 0.935 | 16/18 | 0.701 | no (also hole report fails) |
| yaw_267_s1 | 74.49 / 17.67 / 176.6 | 51.93 / 10.47 / 28.80 | 5.01 | 0.956 | 16/18 | 0.478 | no (reported only) |

Margins agree with A69_YAW_CHECK.md section 2 (48.9 / 9.46 / 22.6 etc.; that note used lines <= 25 Hz, this scorer uses all kept lines <= 60 Hz).

Coherence of the corrected loop (min of coh(Ue, D) and coh(Ue + D, D)): coherence of Ue alone is unchanged by the (1 + j w tau) factor (same factor in every period); only V = Ue + D changes. Lines <= 25 Hz: min coherence 0.975-0.995 in all five cells. Every line below 0.9 is >= 31.6 Hz (800_s1: 31.6 Hz 0.819, 39.8 Hz 0.703; 400_s1: 50.1 Hz 0.747; 400_s2: 39.8 Hz 0.712, 50.1 Hz 0.701; 267_s1: 39.8 Hz 0.618, 50.1 Hz 0.478; 800_s2 none). The INVALID flags are the "coherence < 0.9 within one decade of crossover" rule: with fc 5-6 Hz the decade now reaches 50-60 Hz (it was 12 Hz at the artefact crossover 1.2 Hz). The rule is untouched, as A69 note section 3 item 3 says the re-fly decides it.

Plant fit residual (bench/yaw_plant_fit.py, key-2 style signals, 10-30 Hz, tau = G2/G1, a = b = 1, no free parameter / M1 free fit): 800_s1 4.9 % / 2.5 %, 800_s2 4.6 % / 1.8 %, 400_s1 7.4 % / 1.8 %, 400_s2 7.0 % / 2.0 %, 267_s1 10.0 % / 2.9 % (old M0 without the term: 24-31 %). The residual is computed by yaw_plant_fit.py, not by g2_rate_cell.py (key 1 does not read the gyro); a residual < 10 % gate in the scorer itself is not added.

## Unverified / notes
- "command" cross-check with the same tau gives PM 30-41 deg (before: 88): B x actuator_motors is the commanded not the delivered torque, so (1 + j w tau) command is not the plant input; treat the cross-check as non-comparable for yaw (it is informational only, not in the verdict).
- Sign of the spin-up term (+ j w tau on U) rests on A69_YAW_CHECK fit (c = +0.125-0.131 s positive in M1) and the synthetic test uses the same convention; no independent sim-side confirmation.
- Coherence-rule outcome on a re-fly not decided here. Key 2 yaw still uncorrected. Plant residual gate not implemented in the scorer.

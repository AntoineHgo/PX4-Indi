# G2.RATE key 2: independent margin recompute (S330 INDI 15 cells, S333 PID 2 cells)

Key 2 = `indi_flight/bench/g2_rate_key2_cli.py` (own FRF, own margin routine, own coherence), written without opening the key-1 scorer. Self-test: `indi_flight/bench/tests/test_g2_rate_key2_cli.py` (6 tests, all pass: closed loop K e^{-s tau}/(s(Ts+1)) clean and noisy, low-PM loop, gain-reduction branch, incoherent lines, rotation/B geometry). Not committed.

## Method (stated before the comparison)
- Raw logs: `build/g2_rate_s330/<cell>/z.ulg` (+ `disturbance.csv`, `disturbance_summary.json`), `build/g2_rate_pid_s333/<cell>/`. All 17 present.
- Break (GATES G2, S315 convention): d (world torque in `disturbance.csv`, ENU->NED->body FRD with the logged ground-truth attitude, axis component, / (I_total G1)) enters after the actuators; v = u + d; **L = -u/v**. u = delivered torque from `esc_status` instance 0 rpm: u_i = clip((rpm 2pi/60 / MC_INDI_W_MAX)^2, 0, 1), torque = B u with B from the CA_ROTOR geometry (roll -0.5 py/r, pitch 0.5 px/r, yaw 0.25 sign(km)); B checked against the module's logged `torque_measured` (rel rms 0.04-0.13). The PID cells use the same u definition (no INDI status in those logs).
- Window: periods 2..3 after the injection onset (20 s), resampled to 1 kHz, DFT at the 18 generator lines (1-50.1 Hz). Injected d line-energy fraction >= 0.9999 in every cell.
- Coherence (two estimators, both reported): (a) noise-based = (P_line - N)/P_line, N = mean power of unexcited DFT bins within +-0.5 Hz; (b) repeatability between period 2 and 3 phasors. Lines kept at >= 0.8; >= 0.9 required within one decade (|log10 f/fx| <= 1) of a crossover. Validity rule used for the verdict column = **wide**: crossovers = gain crossover(s) AND the phase crossing(s), estimator (b). (The GATES text does not define the estimator or say whether a phase crossing is a crossover; the narrow rule (gain crossover only, bracketing lines) is also reported in the JSON as `valid_core`; it is true in all 17.)
- Margins: log-f interpolation of |L| (dB) and unwrapped phase on kept lines. PM = 180 + arg L at |L| = 1 (worst crossing). DM = PM/(360 fc), limit 2/rate (2.5 / 5.0 / 7.5 ms; latency 0, as key 1). GM = min of classic (-180 crossing with |L| < 1), plateau (|L| < 1 bins within 10 deg of -180) and, separately, the gain-reduction margin (|L| > 1 bins/crossings near -180, reported, must be >= 6 dB; min taken into GM per Q13 A).
- **Agreement tolerance (fixed before comparing): PM +-1.5 deg, GM +-1.0 dB, DM +-10 %.**

## Key 2 results, INDI (S330)

| cell | PM deg | GM dB (classic / plateau / reduction) | DM ms (limit) | fc Hz | PM per period | validity (key 2) | verdict vs limits |
|---|---|---|---|---|---|---|---|
| roll_800_s1 | 43.43 | 9.51 (9.51 / 9.64 / 16.31) | 19.53 (2.5) | 6.18 | 43.46 / 43.41 | valid | FAIL (PM 43.4<45) |
| roll_800_s2 | 43.44 | 9.50 (9.50 / 9.64 / 16.18) | 19.61 (2.5) | 6.15 | 43.49 / 43.38 | valid | FAIL (PM 43.4<45) |
| pitch_800_s1 | 43.42 | 9.48 (9.48 / 9.66 / 16.32) | 19.58 (2.5) | 6.16 | 43.33 / 43.51 | valid | FAIL (PM 43.4<45) |
| pitch_800_s2 | 43.32 | 9.51 (9.51 / 9.64 / 16.24) | 19.52 (2.5) | 6.16 | 43.36 / 43.27 | valid | FAIL (PM 43.3<45) |
| yaw_800_s1 | 76.95 | 16.68 (17.63 / 16.68 / -) | 178.85 (2.5) | 1.20 | 77.06 / 76.84 | INVALID (wide rule, repeatability coh) | PASS |
| yaw_800_s2 | 76.97 | 16.66 (17.67 / 16.66 / -) | 178.79 (2.5) | 1.20 | 77.12 / 76.83 | valid | PASS |
| roll_400_s1 | 43.77 | 7.82 (9.22 / 7.82 / 15.84) | 21.83 (5.0) | 5.57 | 43.69 / 43.85 | valid | FAIL (PM 43.8<45) |
| roll_400_s2 | 43.85 | 7.80 (9.19 / 7.80 / 15.63) | 21.88 (5.0) | 5.57 | 43.83 / 43.88 | valid | FAIL (PM 43.9<45) |
| pitch_400_s1 | 43.90 | 7.77 (9.18 / 7.77 / 15.58) | 21.91 (5.0) | 5.57 | 43.89 / 43.91 | valid | FAIL (PM 43.9<45) |
| pitch_400_s2 | 43.77 | 9.19 (9.19 / 10.25 / 15.83) | 21.76 (5.0) | 5.59 | 43.75 / 43.79 | valid | FAIL (PM 43.8<45) |
| yaw_400_s1 | 75.66 | 17.36 (17.57 / 17.36 / -) | 177.17 (5.0) | 1.19 | 75.77 / 75.56 | INVALID (wide rule, repeatability coh) | PASS |
| yaw_400_s2 | 75.49 | 17.34 (17.55 / 17.34 / -) | 177.28 (5.0) | 1.18 | 75.41 / 75.56 | INVALID (wide rule, repeatability coh) | PASS |
| roll_267_s1 | 44.83 | 8.40 (9.09 / 8.40 / 15.24) | 24.68 (7.5) | 5.05 | 44.79 / 44.86 | valid | FAIL (PM 44.8<45) |
| pitch_267_s1 | 44.70 | 8.44 (9.11 / 8.44 / 15.38) | 24.57 (7.5) | 5.05 | 44.78 / 44.61 | valid | FAIL (PM 44.7<45) |
| yaw_267_s1 | 74.47 | 17.68 (17.68 / 18.25 / -) | 176.65 (7.5) | 1.17 | 74.46 / 74.49 | INVALID (wide rule, repeatability coh) | PASS |

## Key 2 results, PID (S333, same scenario, POSCTL, stock PID)

| cell | PM deg | GM dB (classic / plateau / reduction) | DM ms (limit 2.5) | fc Hz | validity (key 2) | verdict vs limits |
|---|---|---|---|---|---|---|
| roll_800_s1 PID | 40.84 | 8.86 (8.86 / 9.21 / 17.22) | 17.55 | 6.46 | valid; nav_state [2] (POSCTL) | FAIL (PM 40.8<45) |
| pitch_800_s1 PID | 42.06 | 9.44 (9.44 / 9.75 / 19.74) | 19.21 | 6.08 | valid; nav_state [2] (POSCTL) | FAIL (PM 42.1<45) |

## Side-by-side with key 1 (comparison done only now)

| cell | PM k2 / k1 | dPM | GM k2 / k1 | dGM | DM k2 / k1 ms | dDM % | agree | validity k2 / k1 |
|---|---|---|---|---|---|---|---|---|
| roll_800_s1 | 43.43 / 43.44 | -0.01 | 9.51 / 9.52 | -0.01 | 19.53 / 19.53 | +0.0 | YES | valid / valid |
| roll_800_s2 | 43.44 / 43.45 | -0.01 | 9.50 / 9.51 | -0.01 | 19.61 / 19.60 | +0.0 | YES | valid / valid |
| pitch_800_s1 | 43.42 / 43.40 | +0.02 | 9.48 / 9.49 | -0.01 | 19.58 / 19.55 | +0.1 | YES | valid / valid |
| pitch_800_s2 | 43.32 / 43.32 | -0.01 | 9.51 / 9.52 | -0.01 | 19.52 / 19.51 | +0.0 | YES | valid / valid |
| yaw_800_s1 | 76.95 / 76.97 | -0.01 | 16.68 / 16.68 | +0.00 | 178.85 / 178.82 | +0.0 | YES | invalid / invalid |
| yaw_800_s2 | 76.97 / 76.99 | -0.01 | 16.66 / 16.67 | -0.01 | 178.79 / 178.81 | -0.0 | YES | valid / valid |
| roll_400_s1 | 43.77 / 43.73 | +0.04 | 7.82 / 7.81 | +0.01 | 21.83 / 21.81 | +0.1 | YES | valid / valid |
| roll_400_s2 | 43.85 / 43.82 | +0.03 | 7.80 / 7.78 | +0.02 | 21.88 / 21.85 | +0.1 | YES | valid / valid |
| pitch_400_s1 | 43.90 / 43.87 | +0.03 | 7.77 / 7.76 | +0.01 | 21.91 / 21.88 | +0.1 | YES | valid / valid |
| pitch_400_s2 | 43.77 / 43.74 | +0.03 | 9.19 / 7.77 | +1.42 | 21.76 / 21.74 | +0.1 | NO | valid / valid |
| yaw_400_s1 | 75.66 / 75.68 | -0.01 | 17.36 / 17.36 | +0.01 | 177.17 / 177.19 | -0.0 | YES | invalid / invalid |
| yaw_400_s2 | 75.49 / 75.51 | -0.03 | 17.34 / 17.33 | +0.01 | 177.28 / 177.36 | -0.0 | YES | invalid / invalid |
| roll_267_s1 | 44.83 / 44.78 | +0.05 | 8.40 / 8.35 | +0.04 | 24.68 / 24.65 | +0.1 | YES | valid / valid |
| pitch_267_s1 | 44.70 / 44.64 | +0.06 | 8.44 / 8.40 | +0.04 | 24.57 / 24.53 | +0.2 | YES | valid / valid |
| yaw_267_s1 | 74.47 / 74.49 | -0.01 | 17.68 / 17.67 | +0.01 | 176.65 / 176.64 | +0.0 | YES | invalid / invalid |
| roll_800_s1 PID | 40.84 / 40.86 | -0.02 | 8.86 / 8.87 | -0.01 | 17.55 / 17.55 | +0.0 | YES | valid / flags (INDI-only) |
| pitch_800_s1 PID | 42.06 / 42.06 | -0.00 | 9.44 / 9.45 | -0.01 | 19.21 / 19.21 | +0.0 | YES | valid / flags (INDI-only) |

Cells outside tolerance: ['pitch_400_s2']. Key-1 values for INDI cells from `key1/<cell>.json` (pm_deg, gm_db, dm_s); PID values from `p6_g2_rate_pid_s333/README.md`.

## Ranges and findings

- INDI roll: PM 43.43-44.83 deg, GM 7.80-9.51 dB.
- INDI pitch: PM 43.32-44.70 deg, GM 7.77-9.51 dB.
- INDI yaw: PM 74.47-76.97 deg, GM 16.66-17.68 dB.
- PID roll (800 Hz s1): PM 40.84 deg, GM 8.86 dB, DM 17.55 ms.
- PID pitch (800 Hz s1): PM 42.06 deg, GM 9.44 dB, DM 19.21 ms.
- Roll/pitch INDI: PM 43.3-44.9 deg < 45 at every cell (FAIL on PM only, GM and DM pass). Reproduced independently; per-period PM spread <= 0.2 deg.
- PID roll/pitch PM 40.8 / 42.1 deg: also below 45; PID is not better than INDI on PM at these cells. Validity of the PID cells here only reflects my rule (coherence, window); the S333 hole check (OverflowError) is not repeated by key 2 (key 2 checks only the max esc_status gap in the window, in the JSON `meta.max_gap_ms`, 3.8-11.3 ms, which exceeds 3 periods at 800 Hz = 3.75 ms in some cells: unverified whether these are sim holes).
- Sensitivity (reported, not used for the verdict): u from the 100 Hz `indi_control_status.torque_measured` gives PM +0.1 to +0.4 deg and DM about +4 % vs the 800 Hz esc path (crossover 5.95 vs 6.17 Hz at 800 Hz; sample-and-hold of the 100 Hz status). EKF vs ground-truth attitude for the d rotation: <= 0.01 deg difference.
- **Yaw validity.** Yaw margins agree with key 1 in all 5 cells (PM 74.5-77.0, GM 16.7-17.7 dB, DM about 177-179 ms, single gain crossover at 1.2 Hz, phase crossing 7.5-8.5 Hz). Lines 1-25 Hz are coherent (>= 0.97 by both estimators). Only the lines >= 31.6 Hz (|L| <= -50 dB, far from any margin point) fail 0.9. Key 1 invalidates the yaw cells because the decade around the 8.5 Hz phase crossing reaches 85 Hz. Under the wide rule with estimator (b) key 2 reproduces key 1's validity pattern exactly (only yaw_800_s2 valid); with the noise-based estimator (a) all five yaw cells fail the wide rule (39.8 and 50.1 Hz) and all pass the narrow rule. So the yaw INVALID flags depend on the coherence estimator and on counting the phase crossing as a crossover; no margin depends on those lines (dropping them changes nothing: margins are interpolated between lines 1-15.8 Hz).

## Independent scale check (ad hoc, not in the CLI)
Fit of the gyro angular acceleration j w W(f) / G1 = a D + b U over lines 10-30 Hz (sensor_gyro, same window): roll a=0.99, b=0.99; pitch a=0.99, b=0.99 (residual 3 %); 3-12 Hz: a=0.95, b=0.97. So the d scale (I_total G1) and the u scale (rpm path) are confirmed physically for roll and pitch, independently of the injector/scorer assumption. **Yaw is NOT confirmed**: the same fit leaves residual 0.3-0.77 (a=1.45, b=-3.4 at 10-30 Hz; a=0.13, b=2.2 at 3-12 Hz), i.e. the model G1_Y (u + d) does not explain the yaw gyro. Likely cause (unverified): the physical yaw torque has a rotor spin-up term (MC_INDI_G2_Y = 27) that neither key's u (B x rpm^2) contains, and/or the yaw d acts on a different effective inertia. Consequence: yaw margins (key 1 and key 2 agree, but share the same u and d definition) are not independently validated; do not rely on yaw PM 75 / DM 177 ms as physical numbers without resolving this.

## Defects and open points
- **One cell outside tolerance: pitch_400_s2, GM 9.19 (key 2) vs 7.77 (key 1), +1.42 dB.** Cause found, not a computation error: the plateau rule has a hard 10 deg window. The 12.6 Hz line has arg L = -169.99 deg in key 2 (10.01 deg from -180, outside) and evidently just inside in key 1 (7.77 dB = |L| at that line). In pitch_400_s1 the same line sits at -170.21 deg (inside, both keys 7.77 dB). The GM jumps by 1.4 dB for a 0.02 deg phase change; PM, DM, classic GM (9.19 vs 9.17) and gain-reduction margin (15.83 vs 15.83) agree. Verdict unaffected (both >= 6 dB), but the plateau GM is a cliff function of a 0.01 deg estimate; the 400 Hz pitch GM is 7.8-9.2 dB depending on that edge.
- All other 16 rows agree within the tolerance (PM <= 0.06 deg, GM <= 0.04 dB, DM <= 0.2 %), PID rows included (the S333 README column order is GM, PM, DM). The shared inputs (injector, G1, I_total, ESC rpm path) were checked by the gyro fit above for roll/pitch only.
- Unverified: hole/gap handling (informational only here), amplitude linearity, G3-style model cross-check, yaw (above), whether the 'wide' rule is the owner's intended reading.

Files: indi_flight/bench/g2_rate_key2_cli.py, indi_flight/bench/tests/test_g2_rate_key2_cli.py, this file. Command: `python3 indi_flight/bench/g2_rate_key2_cli.py build/g2_rate_s330/*_*_s? build/g2_rate_pid_s333/roll_800_s1 build/g2_rate_pid_s333/pitch_800_s1 --out-json OUT.json` (python3 on the host, pyulog + numpy only).

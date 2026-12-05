# Yaw injection amplitude pre-test (S337): 0.003 vs 0.006 at 800 Hz, seed 1

Two flights, existing driver and runner, same command shape as chain.sh G2.RATE yaw cells:
`run_wt_control.sh -t 150 -- python3 indi_flight/results/p6_g2_rate_s329/drive.py 4 <run> 1 yaw 10 <AMP> 800`.
Binary `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`, sha256 356c9d3a (checked, matches). Stray px4-indi containers: none running.
Logs: `build/p6_yaw_amp_pretest_s337/yaw_amp0.003.ulg`, `build/p6_yaw_amp_pretest_s337/yaw_amp0.006.ulg`. Run folders and driver stdout in the same folder (`work/`, `run_*.out`).
Scoring: key 1, `g2_rate_cell.py --axis yaw --rate-hz 800` (uncommitted S336 version, used as is). JSON: `key1_amp0.003.json`, `key1_amp0.006.json`.

## Flight status

| | amp 0.003 | amp 0.006 |
|---|---|---|
| driver rc | 0 (OK, disarmed, 128 s) | 0 (OK, disarmed, 128 s) |
| ulg logged messages | 13, none WARNING/ERROR/CRITICAL or LOC/saturation text | 13, same |
| vehicle_status failsafe flag | never set | never set |
| scorer verdict | PASS, valid, flags [] | PASS, valid, flags [] |

## Margins (key 1, yaw, 800 Hz)

| | amp 0.003 (x1) | amp 0.006 (x2) |
|---|---|---|
| PM (>= 45) | 49.61 deg | 49.87 deg |
| GM (>= 6) | 10.43 dB (classic 10.81) | 10.60 dB (classic 11.42) |
| DM (>= 2.50 ms) | 24.93 ms | 24.94 ms |
| crossover fc | 5.53 Hz | 5.56 Hz |
| phase crossing | 16.24 Hz | 16.72 Hz |
| bins kept | 16/18 | 17/18 |
| coherence min kept | 0.984 | 0.950 |
| coherence min all (outside kept set) | 0.437 | 0.650 |
| dropped near crossover | 0 | 0 |
| d rms (normalised) | 0.0090 | 0.0180 |
| \|c/d\| lowest bin | 1.125 | 1.121 |
| cross-check, command c | PM 34.7, GM 7.3, invalid (informational) | PM 34.5, GM 7.3, invalid (informational) |
| hole report | not evaluated: scorer error `OverflowError: Python integer -1 out of bounds for uint8` | same error |

Notes: the injected torque amplitude doubled (d rms 0.0090 to 0.0180). Margins move by 0.26 deg PM, 0.17 dB GM, 0.5% fc. The hole-report error is a scorer bug (both runs), not a flight fault; it leaves that check open.

## Linearity gate (per line, fc/sqrt10 .. fc*sqrt10, |L| within 1 dB, arg L within 5 deg)

NOT EVALUABLE. The scorer JSON and the `--out-md` output carry no per-line L (only PM, GM, DM, fc, coherence summaries, kept-bin counts). Per the brief no new script was written. Available proxies only: fc differs 0.5%, PM 0.26 deg, GM 0.17 dB, |c/d| lowest bin differs 0.03 dB. These agree but are not the per-line gate. Verdict: UNVERIFIED (per-line data missing from the scorer output).

## Recommendation

0.006 flies without LOC or saturation, margins are stable against 0.003, and kept-line coherence stays above 0.9 (0.950). Usable for the re-fly on margin-level evidence. The formal per-line linearity gate is still open: the scorer would need to write per-line L to JSON to close it.

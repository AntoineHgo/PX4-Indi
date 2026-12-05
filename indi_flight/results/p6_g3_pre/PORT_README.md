# P6 G3 runner port (INDI flight mode, option B box)

Status: tooling built and smoke-flown on ONE pre-test draw (19). Nothing else flown. No commit made.

## Files (all new; nothing existing edited; bench/g3_run.py, g3_sample.py, g3_checks*.py are pinned by results/*/chain_freeze.sha256)
- `bench/g3p6_sample.py` option-B sampler: imports `g3_sample`, patches its box constants/decode (new copy chosen over a `--p6` flag because the v1 files are chain-pinned and cannot be edited).
- `bench/g3p6_run.py` one-draw P6 flight on the INDI mode; reuses `g3_run.build_run` (draw -> delay/vib/GNSS/model-variant/overrides) and `g3_run.timeline`, flight sequence is new.
- `bench/tests/test_g3p6_sample.py` synthetic self-test.
- `bench/g3_checks.py` was NOT changed and NOT fitted: it accepted the nav_state 23 run unchanged (no second key needed for the checker). Needs scipy: run it in Docker (`run_wt_control.sh -- "python3 ..."`).

## Box (option B + owner Q40)
- 150 runs = 120 LHS + 6 corners x 5 (C1-C6 of the existing list; C3 made mild: saturation pin removed, C3 = gust peak 12 m/s + mass +30 %; kept as a corner so the count stays 6 x 5; C4 pins steady 8, peak U[9,12]).
- Wind steady 0-8 m/s, gust peak total <= 12 m/s, steady <= peak-1 (gust amp >= 1), direction uniform. No saturation draw. No weak motor with sag (weak dropped when both drawn; sag dropped instead when weak is pinned by C6). Mode 100 % INDI.
- Unchanged from the table: G1 e [0.8,1.2] (Q22), tau 0.5-3 + asym, delay 0-10 ms, mass/inertia +-30 %, sag 40 %/weak 30 % (before the exclusion), tel latency/dropout/loss 2 s/frozen 1 s, vib x1-5 on the G4 typical profile (IMU_NSC 4, vib 10 m/s2 under it), GNSS, Q28 ACT_TC block (r x tau_mean x 0.033) on every draw.
- Side effect: dropping weak when sag is drawn lowers the effective weak-motor frequency from 30 % to about 18 % of LHS draws. Owner may want to know.
- Pre-test: 15 injector extremes + 5 sampled = 20. `x_saturation` is kept (it tests the injector; it is OUTSIDE the campaign box) so the count is 20; drop it if the owner prefers 19 + 1 sampled.
- Self-test: `python3 indi_flight/bench/tests/test_g3p6_sample.py` -> 4/4 PASS (10000 draws: wind <= 8 / peak <= 12, gust amp >= 1, no saturation, no weak+sag, mode indi, G1/tau in Q22 box; campaign 150 = 120 lhs + 5 x C1..C6, determinism; pretest 20 = 15 + 5, x_wind = 8/12). No mutation check done.

## Flight per run (g3p6_run.py)
arm, stock take-off 3 m, POSCTL 10 s, 2 s position pre-stream, DO_SET_MODE INDI (nav_state 23), then `scenarios.g3_lemniscate` segments: settle 3 s, event hover 23 s (anchor t0 of wind ramp / sag / weak motor / tel loss / frozen; gust at t0+12 s, Q33), lemniscate 17.8 s (trajectory_setpoint through MAVLink SET_POSITION_TARGET_LOCAL_NED, as the P6 G4/G5.5 drivers, NOT the sim_scenario_player), hold 35 s, POSCTL, land. About 26 s of INDI hover before the lemniscate (task said 25). Tel loss/frozen: set at t0 + offset; when the firmware leaves INDI the flight ends 6 s after the exit edge and lands (item 1 through fault, exit, 5 s after); that path is untested.
Command (one draw):
    indi_flight/bench/run_wt_control.sh -n g3p6_I -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/SAMPLES --index I --out-dir build/g3p6/SET
Samples: `python3 indi_flight/bench/g3p6_sample.py pretest 20261205 --out build/g3p6/pre_samples` (campaign: `campaign SEED --out DIR`). `--dry-run` prints the plan on the host. Output per run (outside git): `run_III_TAG.json` (run.json: draw factors, applied, not_applied, requested params, binary sha256, events, g3_timeline, driver log), `.ulg`, `.disturbance.csv`. Wall about 155 s per flight at speed 1 (sim 152 s).

## 20 PRE draws (master seed 20261205, build/g3p6/pre_samples)
| idx | kind | G1 e r/p/y | tau up/down | delay ms | mass | inertia x/y/z | thrust | tel | vib x | GNSS lat/ekf ms | wind steady/peak m/s | ACT_TC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | x_g1 | 1.20/1.20/1.20 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0296 |
| 1 | x_tau | 1.00/1.00/1.00 | 3.00/3.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.1008 |
| 2 | x_asym | 1.00/1.00/1.00 | 0.50/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0243 |
| 3 | x_delay | 1.00/1.00/1.00 | 1.00/1.00 | 10.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0300 |
| 4 | x_mass | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.30 | 1.00/1.00/1.00 | - | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0311 |
| 5 | x_inertia | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.30/1.30/1.30 | - | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0333 |
| 6 | x_sag | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | sag 0.70 | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0327 |
| 7 | x_weak | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | weak m0 0.70 | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0309 |
| 8 | x_saturation | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | SAT scale 0.27 | lat 0 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0305 |
| 9 | x_tel_lat_drop | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 3, drop 0.20 | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0309 |
| 10 | x_tel_loss | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0, LOSS 2s m0 @+1.0s | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0327 |
| 11 | x_tel_frozen | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0, FROZEN 1s m0 @+1.0s | 1.00 | 0/None | 0.0/0.0 @0 deg | 0.0291 |
| 12 | x_vib | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0 | 5.00 | 0/None | 0.0/0.0 @0 deg | 0.0327 |
| 13 | x_gnss | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0 | 1.00 | 250/200 | 0.0/0.0 @0 deg | 0.0318 |
| 14 | x_wind | 1.00/1.00/1.00 | 1.00/1.00 | 0.00 | 1.00 | 1.00/1.00/1.00 | - | lat 0 | 1.00 | 0/None | 8.0/12.0 @0 deg | 0.0332 |
| 15 | sampled | 1.00/1.07/0.84 | 0.77/1.96 | 3.75 | 1.05 | 1.25/1.05/0.77 | sag 0.73 | lat 1, LOSS 2s m3 @+1.7s | 2.63 | 245/280 | 2.8/8.8 @333 deg | 0.0443 |
| 16 | sampled | 1.11/1.11/0.99 | 1.11/2.17 | 10.00 | 1.18 | 1.04/1.28/1.18 | sag 0.90 | lat 0 | 1.73 | 105/57 | 2.0/4.2 @148 deg | 0.0550 |
| 17 | sampled | 1.10/1.02/1.19 | 0.50/0.51 | 2.50 | 1.27 | 1.18/1.19/0.90 | - | lat 2, drop 0.19, FROZEN 1s m1 @+4.2s | 2.61 | 190/190 | 3.2/4.9 @133 deg | 0.0157 |
| 18 | sampled | 0.81/0.88/0.89 | 0.86/0.51 | 7.50 | 0.86 | 0.77/1.22/0.83 | weak m2 0.91 | lat 1 | 4.29 | 178/178 | 4.3/11.5 @64 deg | 0.0215 |
| 19 | sampled | 0.89/0.84/1.02 | 1.22/1.33 | 1.25 | 0.77 | 0.98/1.18/0.73 | - | lat 3, drop 0.05 | 1.33 | 142/142 | 0.1/7.6 @281 deg | 0.0388 |

Note: GNSS latency 0 for non-GNSS extremes is the v1 pretest convention (nominal 0), whereas other P6 rows used 110 ms.

## Smoke flight: draw 19 (sampled, no tel fault, no sag/weak; G1 0.89/0.84/1.02, tau 1.22/1.33, delay 1.25 ms, mass 0.77, wind 0.1/7.6 m/s dir 281, GNSS 142 ms)
Speed 1, binary sha256 356c9d3af3513d95... (in run.json), exit_status ok, rc 0.
- Applied params confirmed in the ulog initial parameters: MC_INDI_G1_R/P/Y 1602.64/1167.70/288.43 (nominal 1757/1640/205 x k), MC_INDI_ACT_TC 0.03875, MC_INDI_EN 1, W_MAX 2700, K_R 8.5, SENS_GNSS0_DELAY 142, SIM_GZ_GPS_DLY 142, DLY_ACT/IMU 1/1, ERPM_LAT 3, VIB_ACC 11.33. (driver params_read_back in run.json shows raw int encodings, ignore it.)
- nav_state edges (ulog s): 4 -> 17 take-off (18.75) -> 4 -> 2 posctl (28.45) -> 23 (40.46) ... 23 until 121.59 (my commanded POSCTL) -> 2 -> 18 land. Entry into 23 confirmed; 81 s in INDI.
- Segments (ulog s): event 43.72-66.72 (gust at 55.72), lemniscate 66.73-84.54, hold 84.55-119.55; g3_timeline present in run.json.
- Signals: sim_ground_truth 800 Hz, actuator_motors 800 Hz, trajectory_setpoint 40 Hz, indi_control_status 100 Hz, esc_status 754/719 Hz, vehicle_status 2.1 Hz (edges only).
- g3_checks.py (--wind --mode position, unchanged): pass true. Item 1: tilt max 43.1 deg, 0 s over 60, height drop 0.003 m, no ground contact, excursion 0.296 m. Item 2: p, q, r, position not sustained. Item 3: horizontal RMS 0.030 m (<= 0.30), altitude mean 0.022 m (<= 0.10), roll/pitch part not gated for this mode. Item 4: lemniscate RMS 0.163 m horizontal (<= 0.5), 0.079 m vertical (<= 0.3). Item 5 (gust): recovered in 0 s, quiet err 0.050 m, b max 0.086 m / 0.81 deg: pass. Item 6 not applicable.
- Raw: build/g3p6/pre/run_019_sampled.{json,ulg}, run_019_checks.json.

## Unverified / flagged
- Only draw 19 flown. No tel loss/frozen draw (exit-to-stock path and the 6 s tail), no sag/weak/saturation, no corner flown: untested paths in the driver (sag staircase, weak-motor fault via SIM_GZ_EC_*, loss/frozen timing are copied from run_scenario.py logic, not run).
- Item 4 PID guard and PID on 60 seeds not ported (stock position mode flight on the same draw is not in this driver).
- Setpoints come over MAVLink, not the sim_scenario_player; entry 40.46 s differs from the other rows only by the stream.
- The checker was not fitted for tel-fault runs (items 2-5 need the full timeline; those runs end after the exit, g3_timeline is not written for them, item 1 only).
- ACT_TC box (r x tau_mean x 0.033) is centred on 0.033; whether the frozen default 0.033 in the airframe is the intended centre was not checked against the owner's P6 ACT_TC history.
- SIM_GZ_ERPM_LAT readback not verified for draw 19 beyond the log param (3).
- Item 1 'excursion' compares truth to trajectory_setpoint; fine here (0.30 m).
- Tool-call budget (35) was exceeded because of flight waits.

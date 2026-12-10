# PID outer-loop gain design from a linear model (P8.3.b, model only, no flight)

Tool: `bench/pid_outer_model.py` (self-test `bench/tests/test_pid_outer_model.py`, 7 cases, closed forms). Margins use the scorer routine `K.margins` (g2_key2_outer_s164) on a dense grid; plant values are the INDI design ones (G1_R 1757 / G1_P 1640, motor lag ACT_TC 0.033, estimator lag 8.7 ms, 800 Hz, filters 40/20 Hz; inertia and mass sit inside G1 and the hover-thrust scaling). Tags: [model], [log] measured, [?] unverified.

## Model (structure read from PositionControl.cpp, AttitudeControl.cpp, rate_control.cpp)
- xy: MPC_XY_P -> (Kv + Ki/s + Kd s Fd) with Kv/Ki/Kd = MPC_XY_VEL_P/I/D_ACC, Fd = 5 Hz low pass (MPC_VELD_LP) -> a/g tilt -> MC_ROLL_P -> rate PID (`margins_models.L_pid`/`L_att_pid`, sampled) -> a = g theta -> 1/s -> 1/s.
- z: MPC_Z_P -> (Kv + Ki/s + Kd s Fd) -> thrust (hover scaling, gain 1 when MPC_THR_HOVER is right) -> motor lag + 8.7 ms -> 1/s -> 1/s. No tilt lag.
- Breaks: rate (torque sp), attitude (rate sp), xyvel / zvel (acceleration sp, position loop open), xypos / zpos (velocity sp), plus xyacc / zacc = acceleration sp with the position loop closed, the loop INDI G2.ACCEL measures (stricter than xyvel; used in the pass test). GM = gain-increase margin; GMlow = gain-reduction margin of the PI loops (also tested >= 6 dB).
- Not modelled: drag, EKF velocity lag beyond 8.7 ms, saturation/anti-windup, the z thrust-sized-for-demanded-tilt effect (diag_ab.md b, 0.2-0.3 s z lag in INDI lemniscate).

## Validation (stock PID, results/p6_g2_rate_pid_s333, key-1 scorer, 800 Hz, seed 1) [model vs log]
| loop | quantity | model | measured | bias |
|---|---|---|---|---|
| rate roll / pitch | PM deg | 48.0 / 49.8 | 40.9 / 42.1 | +7.1 / +7.7 |
| | GM dB | 11.0 / 11.6 | 8.9 / 9.5 | +2.2 / +2.2 |
| | DM ms | 19.0 / 20.9 | 17.6 / 19.2 | +1.4 / +1.7 |
| | crossover Hz | 7.03 / 6.63 | 6.47 / 6.08 | +0.56 / +0.55 |
| attitude, xyvel, xypos, zvel, zpos | | not validated | no stock-PID break point exists | |
Model overpredicts the rate loop by ~7.5 deg PM, equal to ~3 ms of extra latency (`--validate`). One seed, both runs carry scorer validity flags (INDI-only flags), so the measured side is itself soft. Re-running the provisional set with the 3 ms added changes the outer rows by < 1.5 deg and the separations by < 0.05, so the outer design does not depend on this bias. Indirect only: INDI z at the same Z_P 1 / Z_VP 4 measured PM 60 [log]; model zacc 59.6 (different chain, not a validation). Velocity-step PID flight (G52_PID_REF: x settle 4.30 s, stock gains) is consistent with the stock xy ratio vel/pos 1.9 (low separation) but was not modelled.

## Result: PM is not the constraint, the 3x separation is
Stock gains (MPC_XY_P 0.95, Kv 1.8; Z 1.0 / 4.0; att P 8, rate 0.03/0.06/0.0006): all PM >= 56 and GM >= 16 dB except the rate loop (PM 48 model, ~41 measured, below 45: the autotune's job). Only xy fails the targets: xyvel/xypos = 1.9 (< 3). z passes (3.65).

## Final model set on the tuned rate loop (S415)
Rate loop: `bench/params/quad5in_pid_tuned.params` (K 1, P 0.025, I 0.06, D 0.0009, att P 8), measured PM 51.5-54.0 / GM 7.3-7.9 dB. Sweep on that file (`pid_gain_sweep_tuned.csv`, 318 rows, 151 ok; old `pid_gain_sweep.csv` kept) and `--select ... --fix MC_ROLL_P=8 --min-sep 3.3` return the SAME set as the provisional one (xy 0.7 / 2.4, z 1.2 / 5.0), so the provisional values are kept (att P 8 needed no change). I 0.4 / D 0.2 (xy) and I 2 / D 0 (z) stay at stock, not swept. Stock was MPC_XY_P 0.95, XY_VEL_P_ACC 1.8, Z_P 1.0, Z_VEL_P_ACC 4. Gains are appended to the tuned params file.
| loop (roll; pitch within 0.6 dB / 0.1 deg except rate) | fc Hz | PM deg | GM dB (GMlow) | separation |
|---|---|---|---|---|
| rate (model; measured 51.6 / 54.0 roll / pitch) | 8.01 (7.49) | 54.7 (57.4) | 10.0 (10.6) | rate/att 5.93 (5.54) |
| attitude | 1.35 | 63.6 (62.7) | 20.8 (20.3) | att/xyvel 3.52 |
| xyvel | 0.383 | 80.2 | 16.1 (15.7 pitch) | xyvel/xypos 3.32 |
| xypos | 0.115 | 72.7 | 26.7 | |
| xyacc (pos closed) | 0.399 | 64.5 | 15.7 (24.4) | |
| zvel | 0.788 | 73.6 | 27.5 | zvel/zpos 3.89 |
| zpos | 0.203 | 76.0 | 24.9 | |
| zacc (pos closed) | 0.809 | 60.2 | 27.1 (23.8) | |
All PM >= 54.7 and GM >= 15.3 dB, so the 45 deg / 6 dB targets hold with room; the binding number is xyvel/xypos 3.32 (target 3-5, margin 10 %). rate/att 5.9 / 5.5 sits above the 5x upper end (attitude slower than the rate loop needs); not changed since att P 8 is the fixed stock value and the 3x floor holds. Old provisional set (stock-rate design) gave the same gains with xy separations 3.57 / 3.30.

Model bias check on the tuned rate loop: model minus measured (mean of 3 seeds) is PM +3.1 deg roll (54.7 vs 51.6) and +3.4 deg pitch (57.4 vs 54.0), GM +2.7 / +2.7 dB (10.0 vs 7.28, 10.6 vs 7.86), crossover +0.8 / +0.8 Hz (8.01 vs 7.22, 7.49 vs 6.70). The bias is NOT the same as with stock rate gains (+7.1 / +7.7 deg, +2.2 dB): PM bias roughly halved, GM bias slightly larger, so a constant 3 ms latency does not explain both. The model still over-predicts, but by less. Outer rows depend on the bias by < 1.5 deg (stock-gain check above), so the design stands.

## Re-run (commands run in S415, from the repo root)
    python3 indi_flight/bench/pid_outer_model.py --sweep all --params indi_flight/bench/params/quad5in_pid_tuned.params --out indi_flight/design/tuning/pid_gain_sweep_tuned.csv
    python3 indi_flight/bench/pid_outer_model.py --select indi_flight/design/tuning/pid_gain_sweep_tuned.csv --fix MC_ROLL_P=8 --min-sep 3.3
    python3 indi_flight/bench/pid_outer_model.py --params indi_flight/bench/params/quad5in_pid_tuned.params          # table above (outer lines now in the file)
    python3 indi_flight/bench/pid_outer_model.py --params indi_flight/bench/params/quad5in_pid_tuned.params --validate   # stock-gain validation only (reads the s333 data)
(`--fix` and the sweep grid for att P: `--grid MC_ROLL_P=<att P>`; xy sweep sets MC_ROLL_P and MC_PITCH_P together.)

## Unverified
Outer-loop (att, vel, pos) margins unvalidated; Fd modelled first order (the PX4 filter type not checked); I/D gains held at stock and not swept; z tilt/collective coupling and drag not in the model; outer loops flown only after P8.3.c; MPC_THR_HOVER 0.137 assumed right (T/W check Q50).

## Attitude P re-selection (D-P83-ATTP)
Rule: highest round MC_ROLL_P = MC_PITCH_P with rate/att >= 3.3, every PM >= 45 after the measured model bias (rate -3.1 roll / -3.4 pitch deg, applied to every row of that axis), every GM >= 6 dB. Tuned rate loop (K 1, P 0.025, I 0.06, D 0.0009). Outer xy/z set picked per att P by `--select ... --min-sep 3.3`; z set is 1.2 / 5.0 for all. Worst values are roll/pitch over all loops (model PM, then PM after bias). Time constant = 1/(2 pi fc_att); DM = attitude delay margin.

| att P | xy P / vel P acc | rate/att roll / pitch | att fc Hz | att tau ms (DM ms) | att PM roll / pitch (after bias) | worst PM, all loops, after bias | worst GM dB | att/xyvel | xyvel/xypos |
|---|---|---|---|---|---|---|---|---|---|
| 8 | 0.7 / 2.4 | 5.93 / 5.54 | 1.35 | 118 (131) | 63.6 / 62.7 (60.5 / 59.3) | 51.6 (rate roll) | 15.3 | 3.52 | 3.32 |
| 9 | 0.7 / 2.4 | 5.37 / 5.02 | 1.49 | 107 (113) | 60.7 / 59.7 (57.6 / 56.3) | 51.6 (rate roll) | 14.6 | 3.87 | 3.35 |
| 10 | 0.8 / 3.0 | 4.92 / 4.60 | 1.63 | 98 (99) | 58.1 / 57.0 (55.0 / 53.6) | 51.6 (rate roll) | 12.5 | 3.33 | 3.77 |
| 11 | 0.8 / 3.0 | 4.56 / 4.26 | 1.76 | 91 (88) | 55.6 / 54.6 (52.5 / 51.2) | 51.2 (att pitch) | 12.1 | 3.58 | 3.80 |
| **12** | 0.8 / 3.0 | 4.26 / 3.98 | 1.88 | 85 (79) | 53.4 / 52.3 (50.3 / 48.9) | 48.9 (att pitch) | 11.6 | 3.82 | 3.81 |

All five rows pass; 12 is the highest value swept, so it is picked (the margin ahead of the PM 45 limit is 3.9 deg, ahead of rate/att 3.3 is 0.7). Attitude lag falls from about 118 to 85 ms (about 28 %). Worst GM is xyacc pitch (model; GM bias +2.7 dB applied to the rate loop only, outer GM >= 11.6 leaves > 8 dB after it). 13 and above were not swept.

Commands (repo root; `<a>` in 8 9 10 11 12, xy set from the select line, then the table from the full model run):
    python3 indi_flight/bench/pid_outer_model.py --sweep all --params indi_flight/bench/params/quad5in_pid_tuned.params --grid MC_ROLL_P=<a> --out /tmp/sw_<a>.csv
    python3 indi_flight/bench/pid_outer_model.py --select /tmp/sw_<a>.csv --fix MC_ROLL_P=<a> --min-sep 3.3
    python3 indi_flight/bench/pid_outer_model.py --params <tuned params with MC_ROLL_P/MC_PITCH_P=<a> and the selected xy pair>
Picked set written to quad5in_pid_tuned.params: att P 12, MPC_XY_P 0.8, MPC_XY_VEL_P_ACC 3.0 (previous att 8 set kept as a comment). Unverified: outer-loop margins are model only (bias for att/vel/pos loops never measured), the att PM bias is assumed equal to the rate PM bias, not flown (P8.3.c).

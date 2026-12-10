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

## Provisional gain set (file `pid_provisional.params`) -- provisional: re-run with the autotuned rate/attitude gains (results/p83a_pid_rate/)
Chosen as the highest position crossover with att P 8 (stock) and 10 % margin on both separations (`--select ... --fix MC_ROLL_P=8 --min-sep 3.3`). Grids: `pid_gain_sweep.csv` (318 rows, roll and pitch, xy 4 x 6 x 6, z 6 x 5).
| loop | stock -> provisional | fc Hz | PM deg | GM dB (GMlow) | separation |
|---|---|---|---|---|---|
| xy: MPC_XY_P 0.95 -> **0.7**, MPC_XY_VEL_P_ACC 1.8 -> **2.4** (I 0.4, D 0.2 kept) | | | | | |
| attitude | | 1.36 | 73 | 16.7 | rate/att 5.2 / 4.9 (roll / pitch) |
| xyvel | | 0.381 | 79.9 | 18.6 | att/vel 3.57 |
| xypos | | 0.115 | 72.7 | 27.6 | vel/pos 3.30 |
| xyacc (pos closed) | | 0.396 | 64.1 | 18.3 (24.4) | |
| z: MPC_Z_P 1.0 -> **1.2**, MPC_Z_VEL_P_ACC 4 -> **5** (I 2, D 0 kept) | | | | | |
| zvel | | 0.788 | 73.6 | 27.5 | |
| zpos | | 0.203 | 76.0 | 24.9 | vel/pos 3.89 |
| zacc (pos closed) | | 0.809 | 60.2 | 27.1 (23.8) | |
Position crossover xy 0.150 -> 0.115 Hz (softer hold, as the INDI set 0.6 vs 1.2), z 0.174 -> 0.203 Hz. xy figures are roll (pitch within 0.5 dB). All numbers [model]; PM is far above 45 so the +7 deg bias is covered; the separations are the binding numbers.

## Re-run
    python3 indi_flight/bench/pid_outer_model.py --params indi_flight/design/tuning/pid_provisional.params          # table above (append the autotuned MC_*RATE_*/MC_ROLL_P/MC_PITCH_P lines to the file first)
    python3 indi_flight/bench/pid_outer_model.py --sweep all --params <autotuned.params> --out indi_flight/design/tuning/pid_gain_sweep.csv
    python3 indi_flight/bench/pid_outer_model.py --select indi_flight/design/tuning/pid_gain_sweep.csv --fix MC_ROLL_P=<att P> --min-sep 3.3
(`--fix` and the sweep grid for att P: `--grid MC_ROLL_P=<att P>`; xy sweep sets MC_ROLL_P and MC_PITCH_P together.)

## Unverified
Outer-loop (att, vel, pos) margins unvalidated; Fd modelled first order (the PX4 filter type not checked); I/D gains held at stock and not swept; z tilt/collective coupling and drag not in the model; rate-loop values are stock-rate-gain ones until the autotune lands; MPC_THR_HOVER 0.137 assumed right (T/W check Q50).

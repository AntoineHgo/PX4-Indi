# P8.2.e2 xy acceleration-loop margins, INDI gain sets A and B (SITL)

Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 c7a23bd98cd7c4eeab770a8a2913fe698ff3011af6f28eae1ec802829f374548 (not rebuilt).
Set A: ROLL_P 8, PITCH_P 8, XY_P 0.6, XY_VP 2.0. Set B: ROLL_P 10, PITCH_P 10, XY_P 0.6, XY_VP 2.4.
drive.py = s318 drive.py + 7th arg (A|B) setting the four params with sim.set_param after the BASE_PARAMS block (driver.log
prints them; ulg initial params of cell A x confirm 8/8/0.6/2.0; B confirmed in driver.log only). Raw: build/p82e2_accel_xy/<cell>/.
Fly (all rc=0): indi_flight/bench/run_wt_control.sh -n p82e2_<cell> -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p82e2_accel_xy/drive.py 4 ../../../build/p82e2_accel_xy/<cell> 1 <x|y> 10 1.0 <A|B>
Score: run_wt_control.sh -n p82e2_sc_<cell> -t 600 -- python3 indi_flight/bench/g2_accel_cell.py build/p82e2_accel_xy/<cell>/z.ulg --axis <x|y> --Tp 10 --dist-csv build/p82e2_accel_xy/<cell>/disturbance.csv --mass 0.61 --out-json score_<cell>.json --out-md score_<cell>.md

| cell (amp 1.0, seed 1, Tp 10) | valid | GM dB | PM deg | DM ms | crossover Hz | xcheck dB / deg | invalid reason |
|---|---|---|---|---|---|---|---|
| A x | no | 10.22 | 51.64 | 438.4 | 0.33 | 0.33 / 13.2 | cross-check breached (tol 1.5 dB / 10 deg) |
| B x | no | 8.91 | 50.59 | 355.5 | 0.40 | 0.35 / 8.1 | 1 line < 0.9 coherence dropped; <2 coherent lines below crossover (1 below, 8 above), re-fly |
| A y | yes (PASS) | 10.15 | 48.53 | 418.3 | 0.32 | 0.18 / 9.1 | - |
| B y | no | 8.92 | 49.68 | 361.3 | 0.38 | 0.51 / 8.2 | same as B x (1 below, 8 above), re-fly |

Compare: old frozen x (att P 6.5, Kp 1.2, Kv 2.4) PM 33.9, GM 7.7 dB, 0.41 Hz. Model predicted A 52.5 / B 54.3; measured A 48.5-51.6, B 49.7-50.6 (both about +15-18 deg over old, B not better than A; B has lower GM and DM).

## Seeds 2-3 (S407)

Same fly and score commands as seed 1, seed changed to 2 and 3 (all rc 0 for fly; score rc 1 only where the scorer marked the cell invalid). Score files: score_<axis>_amp1.0_s<seed>_set<A|B>.json/.md.

| cell | valid | PASS | PM deg | GM dB (plateau) | DM ms | crossover Hz | xcheck dB / deg | flags |
|---|---|---|---|---|---|---|---|---|
| x s2 A | yes | PASS | 49.89 | 10.26 (9.37) | 410.0 | 0.34 | 0.67 / 7.7 | - |
| x s2 B | no | no | 50.33 | 8.90 (8.71) | 353.6 | 0.40 | 0.67 / 8.2 | 24/25 kept; 1 coherent line below crossover (1 below, 8 above), re-fly |
| y s2 A | yes | PASS | 48.79 | 10.24 (9.34) | 445.4 | 0.30 | 0.66 / 7.7 | - |
| y s2 B | yes | PASS | 51.54 | 8.91 (8.73) | 375.3 | 0.38 | 0.85 / 8.2 | - |
| x s3 A | yes | PASS | 48.63 | 10.23 (9.38) | 414.2 | 0.33 | 0.30 / 7.7 | - |
| x s3 B | yes | PASS | 48.94 | 8.91 (8.74) | 330.4 | 0.41 | 0.84 / 8.1 | - |
| y s3 A | yes | PASS | 49.83 | 10.25 (9.39) | 417.5 | 0.33 | 0.19 / 7.7 | - |
| y s3 B | no | no | 49.34 | 8.92 (8.74) | 352.6 | 0.39 | 0.18 / 8.1 | 24/25 kept; 1 coherent line below crossover (1 below, 8 above), re-fly |

# S483 P12.M G2 rate-loop margins on pr/indi-control bac581dccc

Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 b85ca58342cf722d551d30ee3593acc4f47e6333d05dda8a83feaaea53de032b (worktree HEAD bac581dccc124dac08ee8dea000480a3f63e0c6c; rebuilt with `run_wt_control.sh -n p12mbuild -t 2300 -- "cd /tmp/indi_pr_control && ninja -C build/px4_sitl_indi"`).

Cell command (helper /tmp/p12m_g2.sh axis hz seed; amp 0.003, yaw 0.006; same drive args as S473 loop.sh):
`run_wt_control.sh -n p12m_<cell> -t 150 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_rate_s329/drive.py 4 <abs build/p12m/<cell>> <seed> <axis> 10 <amp> <hz>`
Scorer: `/usr/bin/python3 indi_flight/bench/g2_rate_cell.py build/p12m/<cell> --axis <ax> --rate-hz <hz> --out-json indi_flight/results/p12_pr3/M_g2rate_<ax><hz>_s<seed>_metrics.json`
Pass = scorer pass flag (GM>=6 dB, PM>=45 deg, DM>=dm_min_s = 2 periods + latency, valid). Last column: S473 k1 (PM / GM / DM ms) on the old binary.

| cell | GM dB | PM deg | DM ms | pass | S473 |
|---|---|---|---|---|---|
| roll_800hz_s1 | 8.71 | 51.58 | 38.1 | PASS (valid=True, flags=[]) | PM 45.33 / GM 10.70 / DM 24.1 |
| roll_800hz_s2 | 8.59 | 51.14 | 38.0 | PASS (valid=True, flags=[]) | PM 45.96 / GM 10.72 / DM 24.8 |
| roll_400hz_s1 | 8.12 | 50.10 | 40.0 | PASS (valid=True, flags=[]) | PM 45.19 / GM 9.17 / DM 26.4 |
| roll_400hz_s2 | 8.18 | 50.04 | 40.0 | PASS (valid=True, flags=[]) | PM 45.26 / GM 9.19 / DM 26.8 |
| roll_267hz_s1 | 7.30 | 49.34 | 43.8 | PASS (valid=True, flags=[]) | PM 45.54 / GM 9.74 / DM 29.5 |
| pitch_800hz_s1 | 8.69 | 50.98 | 37.8 | PASS (valid=True, flags=[]) | PM 45.34 / GM 10.65 / DM 24.1 |
| pitch_800hz_s2 | 8.65 | 51.33 | 38.0 | PASS (valid=True, flags=[]) | PM INVALID / GM INVALID / DM INVALID |
| pitch_400hz_s1 | 8.14 | 49.91 | 40.1 | PASS (valid=True, flags=[]) | PM 45.41 / GM 9.13 / DM 26.4 |
| pitch_400hz_s2 | 7.96 | 50.23 | 40.3 | PASS (valid=True, flags=[]) | PM 45.49 / GM 9.16 / DM 26.7 |
| pitch_267hz_s1 | 7.31 | 49.14 | 44.2 | PASS (valid=True, flags=[]) | PM 46.07 / GM 9.75 / DM 29.8 |
| yaw_800hz_s1 | 13.61 | 57.79 | 39.4 | PASS (valid=True, flags=[]) | PM 49.84 / GM 10.81 / DM 25.2 |
| yaw_800hz_s2 | 13.40 | 57.69 | 39.6 | PASS (valid=True, flags=['1 line(s) with coherence < 0.9 within one decade of a crossover dropped (50.10 Hz); margins on the kept lines']) | PM 49.91 / GM 10.71 / DM 25.1 |
| yaw_400hz_s1 | 13.17 | 57.61 | 42.4 | PASS (valid=True, flags=[]) | PM 51.50 / GM 11.31 / DM 28.8 |
| yaw_400hz_s2 | 13.12 | 57.66 | 42.4 | PASS (valid=True, flags=['1 line(s) with coherence < 0.9 within one decade of a crossover dropped (39.80 Hz); margins on the kept lines']) | PM 51.17 / GM 11.30 / DM 28.3 |
| yaw_267hz_s1 | 12.62 | 58.55 | 47.4 | PASS (valid=True, flags=['1 line(s) with coherence < 0.9 within one decade of a crossover dropped (50.10 Hz); margins on the kept lines']) | PM 52.06 / GM 11.59 / DM 32.1 |

Passed 15/15. Worst PM 49.14 deg (pitch_267hz_s1).

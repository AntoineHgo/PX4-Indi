# S336 K_R=K_P=8.5 roll/pitch margins (G2.RATE cells)
Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 be8d4a6bf287190c811efdbcb497dfcec3ee2083020f0376d09fae9ec06d9c04 (verified before flying).
Command: `indi_flight/results/p6_k_resp_s336/fly.sh N <axis_rate> "MC_INDI_K_R=8.5,MC_INDI_K_P=8.5" <seed>` (copy of S335 fly.sh, output build/p6_k_resp_s336, run prefix s336_m, seed parametrised).
Key 1 = g2_rate_cell.py, key 2 = g2_rate_key2_cli.py (one cell dir per call, as in the S335 grid). GM dB / PM deg / DM ms. Logs: build/p6_k_resp_s336/f<N>/.
Params in log (pyulog initial_parameters): K_R=K_P=8.5, LEAD 1.0, ROLL_P/PITCH_P 6.5, ACT_TC 0.033 for all flown cells.

| cell | params in log ok? | key 1 GM/PM/DM | key 2 GM/PM/DM | valid |
|---|---|---|---|---|
| roll_800_s1 (S335 GRID row 2, not re-flown) | yes (S335) | 10.84/46.18/24.03 | 10.83/46.18/24.04 | key1 True, key2 True |
| roll_400_s1 | yes | 9.14/46.59/26.83 | 9.15/46.61/26.85 | True, True |
| roll_267_s1 | yes | 9.74/46.77/29.63 | 9.78/46.80/29.66 | True, True |
| pitch_800_s1 | yes | 10.85/46.36/24.06 | 10.83/46.35/24.07 | True, True |
| pitch_400_s1 | yes | 9.10/46.68/26.85 | 9.11/46.70/26.87 | True, True |
| roll_800_s2 | yes | 10.76/46.40/24.14 | 10.74/46.42/24.17 | True, True |
| pitch_800_s2 | yes | 10.82/46.40/24.13 | 10.81/46.40/24.15 | True, True |
| roll_400_s2 | yes | 9.12/46.62/26.81 | 9.14/46.64/26.83 | True, True |
| pitch_400_s2 | yes | 9.12/46.56/26.78 | 9.14/46.58/26.79 | True, True |
| pitch_267_s1 | yes | 9.68/46.68/29.52 | 9.72/46.73/29.56 | True, True |

Note: key 1 also prints an informational "cross-check c = command" PM (roll_400_s1 36.5, roll_267_s1 40.0); that alt row is not the gate key (K 7 S335 README rows not compared here).

**K 8.5 roll/pitch: 10/10 cells PM >= 45 both keys** (min PM 46.18 key 1/2, roll_800_s1 from S335; min among S336 flights 46.35).

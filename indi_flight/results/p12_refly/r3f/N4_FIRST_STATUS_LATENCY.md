# N4 first indi_control_status latency after INDI mode entry (R3F R6 vs S494 R6)

Tool: `indi_flight/bench/n4_first_status_latency.py` (self-test `indi_flight/bench/tests/test_n4_first_status_latency.py`, OK). Entry edge = vehicle_status.nav_state becomes 23 from another state (one edge per cell). Latency = first indi_control_status timestamp at or after the edge, minus the edge. Max gap = largest sample-to-sample gap of indi_control_status between the edge and edge+1 s. Times in s (edge) and ms (others).
Logs: R3F = `build/r3f_688d/r6/<cell>.ulg` (binary 688d81b6); S494 = `build/p12_r6/<cell>.ulg` (freeze 95a59131, symlinks to the work logs).

| set | cell | entry edge (s) | first status latency (ms) | max gap in 1 s (ms) | samples in 1 s |
|---|---|---|---|---|---|
| R3F | n1n4_fs1 | 62.30625 | 285.0 | 10.0 | 72 |
| R3F | n1n4_fs2 | 61.45125 | 210.0 | 10.0 | 80 |
| R3F | n1n4_fs3 | 61.77625 | 137.5 | 10.0 | 87 |
| R3F | n1n4_move1 | 77.74750 | 235.0 | 10.0 | 77 |
| R3F | n1n4_move2 | 77.79250 | 21.2 | 11.2 | 98 |
| R3F | n1n4_move3 | 77.39500 | 73.8 | 10.0 | 93 |
| R3F | n1n4_hover_seed1 | 61.70500 | 112.5 | 10.0 | 89 |
| R3F | n1n4_hover_seed2 | 61.71500 | 245.0 | 10.0 | 76 |
| R3F | n1n4_hover_seed3 | 61.66750 | 52.5 | 10.0 | 95 |
| S494 | n1n4_fs1 | 62.00625 | 71.2 | 10.0 | 93 |
| S494 | n1n4_fs2 | 61.36750 | 3.8 | 10.0 | 100 |
| S494 | n1n4_fs3 | 62.22625 | 122.5 | 10.0 | 88 |
| S494 | n1n4_move1 | 77.70000 | 222.5 | 10.0 | 78 |
| S494 | n1n4_move2 | 77.95250 | 145.0 | 10.0 | 86 |
| S494 | n1n4_move3 | 77.76625 | 41.2 | 10.0 | 96 |
| S494 | n1n4_hover_seed1 | 61.75250 | 168.8 | 10.0 | 84 |
| S494 | n1n4_hover_seed2 | 61.62375 | 72.5 | 10.0 | 93 |
| S494 | n1n4_hover_seed3 | 62.28125 | 45.0 | 10.0 | 96 |

R3F (688d81b6): max 285.0 ms, median 137.5 ms, 1 of 9 over 250 ms (n1n4_fs1, matches N4_HOLE_N1N4_FS1.md).
S494 (95a59131): max 222.5 ms, median 72.5 ms, 0 of 9 over 250 ms.
Note: the 1 s window max gap is 10.0 ms in 17 of 18 cells (11.2 ms in R3F move2); the latency, not the in-window gap, carries the difference between sets.

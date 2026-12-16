# P12 G5 R1 re-fly scores on freeze 95a59131 vs p98 (freeze ba446c3a)

33 INDI flights, all rc 0 (results/p12_refly/g5/status.txt), binary sha 733fdd59 (p98: 3d97667b).
Scorers unmodified; commands as p98 (see SCORES_G52_G53.md and SCORES_G55.md). Raw output in `raw/`.
No NOT-COMPUTED or INVALID cell. No scorer error (no Traceback in raw/).

## Per row
| row | cells | key 1 | key 2 | row result | worst value vs limit (p12) | key agreement | p98 (ba446c3a) |
|---|---|---|---|---|---|---|---|
| G5.2 velocity steps | 3 | 3/3 | 3/3 | PASS | z os 0.075 m vs 0.3; x os 0.110 m vs 0.5; x settle 0.07 s vs 4; min x d 2.954 m vs >= 2 | verdicts agree; overshoots agree to 0.001 m | 3/3 both keys; z os 0.047, x os 0.106 m |
| G5.3M mission | 3 | 3/3 | 3/3 | PASS | worst wp 0.112 m (k1) / 0.073 m (k2) vs 1.0; vmax 5.225 m/s vs 5.5 | verdicts agree | 3/3 both keys; worst wp 0.117 / 0.058 m |
| G5.3H hold in wind | 3 | 3/3 | 3/3 | PASS | RMS 0.061 m vs 0.3; max 0.111 m | RMS agrees to 0.0003 m | 3/3 both keys; RMS 0.061 m |
| G5.5 offboard (o1, vel step, o2-o7) | 24 | 24/24 | 24/24 | PASS | H 0.2534 m vs 0.5685 (o2) / 0.5; V 0.0958 m vs 0.3; vel step rms3 0.135 vs 0.2 | max key-2 H diff 0.00065 m | 24/24 both keys; H 0.2490, V 0.0878 m |

Tally: 33/33 cells computed, 33/33 PASS on both keys (key 1 and key 2 agree on every verdict).
Thinnest margins: G5.5 velocity step end-of-hold |vx| 0.087 m/s vs 0.1 (87 % of limit, p98 0.079); G5.5 vel-step rms3 0.135 vs 0.2 (68 %); G5.5 o2 H 0.2534 vs 0.5685 (45 %). All other gated worst values are at or below 32 % of their limit (G5.5 V 0.0958 vs 0.3).
Values that moved strongly from p98 (G5.2 overshoots and hover, G5.3M worst waypoint, G5.5 V on several cells) are listed in the per-row files; none changes a verdict.

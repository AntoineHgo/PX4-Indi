# P8.2.f3: XY_VP 2.88 plateau test (set F+VP, SITL, 2026-12-10)

Set F+VP = MC_INDI_ROLL_P/PITCH_P 9, XY_P 0.6, XY_VP 2.88 (F with XY_VP 2.4 -> 2.88 only; sed on drive.py/drive_bp.py F set, params set in-script, not re-read from ulg;
vstep_diag prints params from the log: XY_VP 2.88, att P 9, XY_P 0.6, K_R 8.5). Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 43fbe784...33a8be checked before flying.
Scripts: fly.sh (vstep s1 pre-test, then vstep s2, bp x s2, bp y s2; Docker via run_wt_control.sh, wall timeouts 420/900 s), score_vh.sh (track_metrics.py).
Raw in build/p82f3_vp_test/ (4 flights; pre-test px4.log and the other 3: no crash/panic/failsafe lines).
Score: score_vh.sh -> m_vstep_s*_FVP.json; bp: g2_accel_cell.py --Tp 20 --mass 0.61 --dist-csv ... -> score_{x,y}_amp1.0_s2_setFVP.json/.md;
plateau: p82f1 vstep_diag.py (`--kv 2.88`, /usr/bin/python3) -> diag_FVP.json. F plateau numbers: same tool run on the p82f2 logs (kv 2.4), matching the p82f1 table.

## Velocity step 2 m/s (F: p82f2 README + p82f1 rescore; new overshoot window)
| quantity | F+VP s1 / s2 | F s1 / s2 |
|---|---|---|
| t90 s | 0.325 / 0.329 | 0.439 / 0.436 |
| overshoot % (new window) | 2.85 / 2.44 | 0.76 / 1.20 |
| settle s | 0.36 / 0.90 | 0.95 / 0.96 |
| vx peak m/s (new) | 2.057 / 2.049 | 2.015 / 2.024 |
| plateau (stall flag, vstep_diag) | none / none | 0.77-1.05 s at ~1.87 / same |
| vx over 0.6-1.2 s | peak 2.05 at 0.75, falls to 1.90 at 1.10, back to 2.0 at ~1.45; vx < 1.95 for ~0.95-1.28 s | flat 1.87, 0.77-1.05 s (vx@0.8 1.88, @1.0 1.87) |
| t95 s (first reach) | 0.585 / 0.592 | 1.175 / 1.180 |
| z dip: min vz m/s / z down cm | -0.209 / 15.0, -0.196 / 15.3 | -0.136 / 12.9, -0.131 / 11.1 |
| tilt max deg | 32.1 / 31.9 | 27.6 / 27.5 |
| tilt shortfall (req for a_c+drag minus achieved), 1.0-1.25 s | up to 3.2 deg at 1.25 s, a_c only 0.2 m/s2 there | 1.1-1.3 deg in plateau (p82f1) |

Reading: the flat stall is gone (a_c at 0.8 s is 20 % larger, accel peak 6.1 vs 5.2 m/s2) but replaced by a faster rise, 2.4-2.9 % overshoot and a 0.3 s sag to
1.90 m/s below the 5 % band edge in s2 (settle 0.90 s in s2, 0.36 s in s1 where the sag stays at 1.904 and does not leave the band). The sag is the drag/tilt-lag
tail of the overshoot (tilt falls 32 -> ~5.6 deg faster than the small a_c can hold), not a stall by the p82f1 definition. Overshoot is up from F by ~1.5-2 points
and above the frozen stack (1.5-2.0 %, p82f1 rescore).

## xy break points, Tp 20, amp 1.0, seed 2 (F from p82f2 README)
| cell | valid / pass | PM deg | GM dB (plateau) | DM ms | crossover Hz | xcheck dB/deg |
|---|---|---|---|---|---|---|
| x s2 F+VP | yes PASS | 47.96 | 7.34 (7.51) | 289.2 | 0.46 | 0.62 / 7.9 |
| y s2 F+VP | yes PASS (28/29 lines, 1 line < coh 0.9 dropped at 0.20 Hz) | 48.02 | 7.35 (7.52) | 282.3 | 0.47 | 0.61 / 7.9 |
| x s2 F | yes PASS | 49.55 | 8.79 (9.04) | 343.5 | 0.40 | 0.29 / 7.8 |
| y s2 F | yes PASS | 49.02 | 8.61 (8.89) | 345.7 | 0.39 | 0.50 / 9.8 |
PM -1.6 / -1.0 deg, GM -1.4 / -1.3 dB, DM -54 / -63 ms, crossover +0.06-0.08 Hz. One seed per axis only (F seed spread PM 48.4-52.8): the PM change is within that spread, GM/DM/crossover are not.

## Verdict
Plateau removed (no stall, vx reaches 0.95 at 0.59 s instead of 1.18 s), but with 2.4-2.9 % overshoot and a 0.1 m/s sag after it; PM >= 45 held (47.96 / 48.02), GM down 1.4 dB.

## Unverified
- 1 seed per bp axis; vel step s2 settle 0.90 vs s1 0.36 differ only by whether the sag touches the 5 % band.
- Tilt shortfall column for F+VP is read from the vstep_diag table (tilt_req - tilt_ach) by a throwaway parse, not a tool output; its meaning at 1.25 s (small a_c) is unchecked.
- Build sha not written into run.json (drive.py does not record it).

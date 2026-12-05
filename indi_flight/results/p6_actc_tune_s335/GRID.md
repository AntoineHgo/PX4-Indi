# S335 ACT_TC 0.033 INDI gain tuning grid (owner directive 2026-12-05 evening, item 3)
Base: pr/indi-control 715240e744 binary (ACT_TC 0.033), no rebuild, no commit. Shipped: LEAD 1.0, K_R/K_P 10, ROLL_P/PITCH_P 6.5.
Overrides applied at flight time via PX4_PARAM_* env (drive.py copy here with TUNE env, fly.sh); scorers as in p6_actc_fix_s335.
Raw logs: build/p6_actc_tune_s335/f<N>/. Summary: sumry.py. GM dB / PM deg / DM ms (DM limit 2.5 ms). Seed 1, all scores valid.

| # | changed vs shipped | cell | key 1 GM/PM/DM | key 2 GM/PM/DM | params in log |
|---|---|---|---|---|---|
| 0 | none (ACT_TC fix) | roll_800 | 10.35/44.11/21.92 | 10.34/44.12/21.94 | ref |
| 1 | LEAD 1.15 | roll_800 | 10.35/44.13/21.97 | 10.33/44.13/21.99 | LEAD 1.15 yes |
| 2 | K_R=K_P=8.5 (-15 %) | roll_800 | 10.84/46.18/24.03 | 10.83/46.18/24.04 | yes |
| 3 | K_R=K_P=7 (-30 %) | roll_800 | 11.35/48.95/26.63 | 11.34/48.96/26.65 | yes |
| 4 | K_R=K_P=7 | roll_400 | 10.96/48.99/29.45 | 10.98/49.01/29.47 | yes, RATEMAX 400 |
| 5 | K_R=K_P=7 | roll_267 | 10.09/49.40/32.77 | 10.14/49.45/32.82 | yes, RATEMAX 267 |
| 6 | K_R=K_P=7 | pitch_800 | 11.30/48.84/26.70 | 11.29/48.83/26.71 | yes |

Notes: LEAD +15 % moved PM by +0.02 deg (negligible), so +30 % and the ROLL_P/PITCH_P moves were not flown (not needed; 6 of 12 flights used).
K down monotonic: -15 % +2.1 deg, -30 % +4.8 deg PM, GM +1 dB.

## Result
Best point: MC_INDI_K_R = 7.0, MC_INDI_K_P = 7.0 (-30 %, at the bound); everything else shipped (LEAD 1.0, ROLL_P/PITCH_P 6.5, ACT_TC 0.033).
Meets PM >= 46, GM >= 6 dB, DM on both keys on roll at 800/400/267 Hz and pitch at 800 Hz (PM 48.8-49.5). -15 % (8.5) alone also passes at 800 Hz (PM 46.18, only 0.18 deg headroom over 46; 400/267 not flown).
Caveat: lower K is not scored here for tracking, disturbance rejection, G3/G4 behaviour; the re-fly must cover that.

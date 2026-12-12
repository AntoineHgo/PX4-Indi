# P9.4.c: G2.ACCEL z re-scored on the amended cross-check (D-OWNER-Q61, Q61 A)

Scorer `bench/g2_accel_cell.py` as amended in 39ce3f13c2 (key 2 review `REVIEW_KEY2.md`: AGREES WITH MINORS). No flight, no scorer or
limit change; same logs and same arguments as the original scoring. Host `/usr/bin/python3`. Outputs in this folder
(`<stack>_z_<cell>.{json,md,stdout}`, `table.txt` = raw per-cell dump).
- INDI P8.5: `build/p85/indi_g2accel_z_<cell>/{z.ulg,disturbance.csv}`, `--axis z --Tp 10 --mass 0.61` (as results/p85_g2/SCORES.md).
- PID P8.5 (tuned): `build/p85/pid_g2accel_z_<cell>/`, `--axis z --Tp 20 --mass 0.61 --c-source pid` (as results/p85_g2_pid/SCORES.md; PID z flown at Tp 20).
- P6 INDI (history, P6.REFLY2 binary 0986b4b7): `build/p6_refly2/work/g2accel_z_<cell>/`, `--Tp 10 --mass 0.61`. The older P6 z logs (S318/S335, binary 356c9d3a)
  are not in build/ (only their score files remain), not re-scored.

Limits (GATES G2): PM >= 45 deg, GM >= 6 dB (min of classic and plateau), DM >= 2 control periods (2.5 ms at 800 Hz). Cross-check: measured vs model PM within
10 deg, GM within 3 dB (dPM, dGM below); per-bin breach (1.5 dB / 10 deg, bins <= 3 Hz) reported and explained.

## Per-cell table (GM = min(classic, plateau); DM = measured minimum delay margin)
| stack | cell | PM deg | GM dB | DM ms | dPM deg | dGM dB | per-bin breach (bins; worst) | valid / pass now | old result |
|---|---|---|---|---|---|---|---|---|---|
| INDI P8.5 | amp1.0 s1 | 60.78 | 16.16 | 247.8 | 1.04 | 0.04 | none (worst 0.97 dB / 6.5 deg) | yes / PASS | PASS |
| INDI P8.5 | amp1.0 s2 | 60.75 | 16.17 | 238.5 | 1.13 | 0.05 | 0.30 Hz: 2.34 dB / 9.9 deg | yes / PASS (breach explained, see below) | INVALID (xcheck mag 2.34 dB > 1.5) |
| INDI P8.5 | amp1.0 s3 | 59.51 | 16.19 | 241.8 | 2.30 | 0.07 | none (0.61 dB / 6.4 deg) | yes / PASS | PASS |
| INDI P8.5 | amp2.0 s1 | 61.55 | 16.21 | 254.0 | 1.47 | 0.03 | none (0.32 dB / 6.7 deg) | yes / PASS | PASS |
| PID P8.5 | amp1.0 s1 | 52.89 | 16.51 | 279.5 | 2.84 | 0.35 | none (0.40 dB / 9.1 deg) | yes / PASS | PASS |
| PID P8.5 | amp1.0 s2 | 52.57 | 16.61 | 277.6 | 2.42 | 0.35 | none (0.40 dB / 9.2 deg) | yes / PASS | PASS |
| PID P8.5 | amp1.0 s3 | 52.97 | 16.64 | 283.0 | 2.99 | 0.37 | 0.20 Hz: 0.14 dB / 12.3 deg | yes / PASS (breach explained) | INVALID (xcheck phase 12.3 deg > 10) |
| P6 INDI (hist.) | amp1.0 s1 | 60.47 | 16.16 | 244.6 | 1.49 | 0.06 | none (0.60 dB / 7.1 deg) | yes / PASS | PASS (valid) |
| P6 INDI (hist.) | amp1.0 s2 | 60.77 | 16.17 | 247.3 | 1.03 | 0.06 | 0.40 Hz: 0.22 dB / 10.3 deg | yes / PASS (breach explained) | INVALID (xcheck phase 10.3 deg) |
| P6 INDI (hist.) | amp1.0 s3 | 61.31 | 16.11 | 253.5 | 0.48 | 0.00 | none (0.52 dB / 9.5 deg) | yes / PASS | PASS (valid) |
| P6 INDI (hist.) | amp2.0 s1 | 62.92 | 16.22 | 260.5 | 0.09 | 0.03 | none (0.25 dB / 6.5 deg) | yes / PASS | PASS (valid) |

Tally: INDI P8.5 4/4 valid, 4/4 PASS (was 3/4, s2 INVALID). PID P8.5 3/3 valid and PASS (was 2/3, s3 INVALID). P6 INDI 4/4 valid and PASS (was 3/4, s2 INVALID).
Margins are unchanged from the old scoring in every cell (only validity changed). Largest margin-level disagreement with the model: dPM 2.99 deg, dGM 0.37 dB,
against tolerances 10 deg / 3 dB.

## MINOR-3: the 3 cells with a per-bin breach, explanation from the data
A breach counts only after this explanation. All three are explained, none needs an ANOMALIES.md row. Cells counting: INDI P8.5 s2, PID P8.5 s3, P6 s2 (all three
explained below); the 8 other cells have no breach.
1. INDI P8.5 amp1.0 s2, bin 0.30 Hz, 2.34 dB / 9.9 deg (phase inside 10). One bin of 16 (<= 3 Hz). It is the lowest line with usable coherence: per-line coherence at 0.30 Hz is 0.985
   (c) and 0.942 (a), the lowest kept value of the cell (the 0.20 Hz line has a-coherence 0.33 and is excluded by the 0.8 rule). 0.30 Hz is 3 cycles per 10 s period and
   less than half the crossover (0.71 Hz): the a/d estimate there is leakage-limited (4 averaged periods). Likely cause: low-frequency
   estimator structure plus weakest coherence of the cell, not a loop property. Supporting: margins agree with the model to dPM 1.13 deg, dGM 0.05 dB, and the other
   three INDI cells have worst bins of only 0.3-1.0 dB. Magnitude 2.3 dB at one bin at 0.3 Hz moves neither margin.
2. P6 INDI amp1.0 s2, bin 0.40 Hz, 0.22 dB / 10.3 deg (0.3 deg over the phase tolerance; magnitude 0.22 dB is 7 times inside). Neighbouring lines 0.2 and 0.3 Hz
   were dropped on coherence (a-coherence 0.87 and 0.83 < 0.9) and 0.40 Hz has a-coherence 0.912, only just above the 0.9 rule. Low-coherence low-frequency bin, edge of
   tolerance; dPM 1.03 deg, dGM 0.06 dB. Same class as the INVALID flagged for this log in S381 (10.3 deg).
3. PID P8.5 amp1.0 s3, bin 0.20 Hz, 0.14 dB / 12.3 deg. Magnitude agrees to 0.14 dB and coherence is 1.000 (c) / 0.986 (a): not a noise effect. It is the lowest bin
   of the cell, where |L| is large (gain crossover 0.52 Hz), so a small fixed error in (a - d) or the PID outer-law model (the cross-check compares a model with a simple
   P-PI structure against the stock PID, see key-1 README: a P-PI-vs-PID mismatch shows up per bin and not at margin level) maps to phase. The 3 PID cells all show
   9.1-12.3 deg worst phase, the other two just inside 10; so it is a systematic few-degree low-frequency phase offset of the model for this stack, with s3 over the line.
   Margin-level dPM 2.99 deg, dGM 0.37 dB. Plausible cause, not proven by a separate probe.
Not independently probed: no extra run or model variant was fitted to confirm causes 1 and 3; they are the likely readings from coherence, bin position and margin agreement.

## Verdict
G2.ACCEL z, INDI (GATES G2: PM >= 45 deg, GM >= 6 dB, DM >= 2 control periods, cross-check PM 10 deg / GM 3 dB, per-bin breach explained): **PASSED on the amended criterion**, 4/4 cells
valid and PASS on P8.5 (PM 59.51-61.55, GM >= 16.16 dB, DM >= 238.5 ms, dPM <= 2.30 deg, dGM <= 0.07 dB). The P6 history agrees (4/4 PASS, PM 60.47-62.92). The G2.ACCEL row as a whole
still needs xy (separate verdict; this result does not change xy).
PID beside (reported, never a pass condition): 3/3 PASS, PM 52.57-52.97, GM >= 16.51 dB, DM >= 277.6 ms; INDI and PID both fine on z.
Caveats: MINOR-3 is procedural (the code leaves valid/pass True with a breach, enforcement is this explanation); single scorer; cross-check shares T_est between
measured and model loops (REVIEW_KEY2).

# A-86: coherence at the two z cross-check breach bins

Script `bench/a86_coherence.py` (self-test OK, coverage 0.953), loader/estimator of `g2_accel_cell.py`, scorer unedited; reproduces its breach values. Both raw logs exist. S522 = build/p16_refly/g2g4, v4 = build/r3f_688d/g2g4.
Cell: coh c/a | diff dB/deg (measured -c/a over model F) | bar ±dB/deg. Limit: 1.5 dB / 10 deg (scorer judges kept bins <= 3 Hz).
Bar: 95 % radius of the complex ratio from the residual c - R a over 4 periods (F(2,6)); 180 = phase not bounded. `*` = model outside the bar.

| run | 0.20 Hz | 0.30 Hz | 0.40 Hz | 0.50 Hz |
|---|---|---|---|---|
| S522 z1 s1 | .92/.27 +2.9/-22 ±9.0/180 | .92/.78 -3.1/-1 ±4.0/36 | .98/.95 +0.6/+2 ±2.2/17 | 1.00/1.00 -0.4/-3 ±0.7/5 |
| S522 z1 s2 | .82/.27 -1.3/-8 ±8.8/180 | **.99/.96 -1.65/-20.0 ±1.5/11 \*** | .98/.94 -0.4/-2 ±2.1/16 | .99/.98 +0.2/-2 ±1.6/12 |
| S522 z1 s3 | .89/.46 -2.5/-4 ±6.7/180 | .93/.71 -0.7/-6 ±4.6/45 | .99/.98 -0.8/+1 ±1.2/9 | .98/.96 +0.8/-0 ±2.0/15 |
| S522 z2 s1 | .98/.74 +2.0/+14 ±4.9/49 | .99/.96 +0.2/-8 ±1.6/11 | .98/.92 +1.1/+4 ±2.9/24 | 1.00/1.00 -0.1/-2 ±0.7/5 |
| v4 z1 s1 | .96/.68 -3.3/-30 ±4.6/44 \* | .91/.73 -0.8/+19 ±5.1/53 | .99/.99 +0.5/+7 ±1.2/9 | .99/.99 +0.1/-4 ±1.1/8 |
| v4 z1 s2 | .89/.53 -3.8/+1 ±6.0/180 | .95/.65 +2.5/-4 ±5.2/56 | .98/.93 +0.7/-5 ±2.4/19 | .98/.96 +0.5/+4 ±2.2/17 |
| v4 z1 s3 | .81/.31 -2.7/-11 ±8.0/180 | .97/.89 +0.1/+39 ±3.8/33 \* | **.98/.92 +1.84/+9.2 ±2.7/21** | .99/.99 -0.1/-3 ±1.1/8 |
| v4 z2 s1 | .98/.82 -3.2/-6 ±3.5/29 | .97/.84 +0.4/+10 ±3.8/33 | 1.00/.99 +0.2/+7 ±1.2/9 | 1.00/1.00 +0.0/-0 ±0.6/4 |

z1/z2 = amplitude 1.0/2.0; s = seed. Also outside the bar, not a breach: S522 z1 s3 0.60 Hz (-0.34/-3.6, ±0.6/4).

Bar from the two coherences taken as independent (looser; ignores c/a noise correlation): s2 0.30 Hz ±2.3 dB / 18 deg, v4 s3 0.40 Hz ±3.1 dB / 25 deg.
Per-period diff at the breach bins (dB/deg, periods 2..5): s2 0.30: -0.7/-10, -2.1/-19, -2.7/-26, -0.8/-23. v4 s3 0.40: -1.3/+15, +3.0/+2, +1.8/-3, +3.9/+19.

## Shows
- v4 z1 s3 0.40 Hz (+1.84 dB): inside the error bar (±2.7 dB). The periods range from -1.3 to +3.9 dB. A low-precision estimate accounts for this breach.
- S522 z1 s2 0.30 Hz (-20 deg): coherence is not low (.99/.96) and the model is outside both bars (in the complex plane, also for the looser one). Phase lags in all 4 periods (-10 to -26 deg).
- A -20 deg lag is not seen as resolved at 0.30 Hz in the other 7 runs. The only other one outside its bar there is v4 z1 s3, opposite sign (+39 deg, coh .89, a line the scorer drops). Bars are 11 to 56 deg, so most could not resolve -20 deg.
- At 0.40 Hz all 4 v4 runs read positive in magnitude (+0.2 to +1.8 dB), S522 runs have both signs; none is outside its bar.

## Does not show
- Any cause for the s2 0.30 Hz difference, or that it is repeatable: it is one run; periods within one flight share that run's conditions.
- That it is more than chance with certainty: of the 40 bin/run results at 0.2-0.6 Hz, 4 are outside the 95 % bar (about 2 expected if noise is independent Gaussian per period). The bar rests on that assumption and on only 4 periods.
- Margins: unchanged from the score files (not re-judged here).

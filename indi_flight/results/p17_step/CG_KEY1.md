# P16/P17 shaped step, key 1: model origin vs centre of gravity (r = 0 0 -0.065 m body FRD)

Scorer `indi_flight/bench/g2_step_rp_accel.py`. Gated: OS % <= 5 and settle <= 450 ms (both filtered). (u) = unfiltered settle, reported only, as gap %.
Each cell is `origin / CG`. p16 = freeze 4d47c8d3, p17 = freeze ac424d5c20. Origin values match both SCORES_STEP_RP.md. Command (repo root; copies keep build/ untouched):

```
export PYTHONPATH=/tmp/f1_pydeps; W=$(mktemp -d)
for s in p16_refly/step p17_step/freeze; do for d in build/$s/step_*; do for v in org cg; do o=$W/${s%%_*}/$v/${d##*/}; mkdir -p $o; cp $d/flight.ulg $d/steps.json $o/; done; done; done
for n in p16 p17; do /usr/bin/python3 -B indi_flight/bench/g2_step_rp_accel.py --cg-offset 0 0 0 $W/$n/org/*; /usr/bin/python3 -B indi_flight/bench/g2_step_rp_accel.py $W/$n/cg/*; done
```

| freeze | run | OS % | settle ms | settle (u) ms | gap % | verdict |
|---|---|---|---|---|---|---|
| p16 | roll_j4_s1 | 15.01 / 6.04 | never / never | 702 / 705 | -6.37 / -6.40 | FAIL / FAIL |
| p16 | roll_j4_s2 | 14.10 / 5.73 | never / never | 706 / 703 | -6.72 / -6.61 | FAIL / FAIL |
| p16 | roll_j4_s3 | 14.72 / 5.75 | 1450 / never | 1420 / 670 | -7.09 / -6.94 | FAIL / FAIL |
| p16 | pitch_j4_s1 | 23.45 / 10.38 | never / never | 699 / 721 | -7.18 / -7.05 | FAIL / FAIL |
| p16 | pitch_j4_s2 | 23.68 / 10.87 | never / never | 983 / 719 | -6.71 / -6.49 | FAIL / FAIL |
| p16 | pitch_j4_s3 | 22.63 / 9.90 | never / never | 898 / 712 | -7.07 / -6.89 | FAIL / FAIL |
| p16 | roll_j8_s1 | 46.38 / 25.25 | 1053 / never | never / 977 | -7.36 / -7.09 | FAIL / FAIL |
| p16 | pitch_j8_s1 | 43.72 / 23.46 | 999 / never | 994 / 945 | -7.17 / -6.88 | FAIL / FAIL |
| p17 | roll_j4_s1 | 7.68 / 1.01 | never / never | 602 / 606 | -6.56 / -6.44 | FAIL / FAIL |
| p17 | roll_j4_s2 | 7.28 / 0.85 | never / never | 580 / 566 | -6.92 / -6.74 | FAIL / FAIL |
| p17 | roll_j4_s3 | 7.14 / 0.41 | never / never | 623 / 616 | -7.03 / -6.84 | FAIL / FAIL |
| p17 | pitch_j4_s1 | 6.59 / 0.29 | never / never | 657 / 631 | -6.91 / -6.74 | FAIL / FAIL |
| p17 | pitch_j4_s2 | 7.10 / 0.52 | 604 / never | 610 / 610 | -6.91 / -6.72 | FAIL / FAIL |
| p17 | pitch_j4_s3 | 6.42 / 0.00 | never / never | 609 / 593 | -6.64 / -6.63 | FAIL / FAIL |
| p17 | roll_j8_s1 | 29.85 / 13.16 | 701 / never | 834 / 716 | -7.23 / -7.06 | FAIL / FAIL |
| p17 | pitch_j8_s1 | 28.61 / 12.47 | never / never | 692 / 710 | -6.37 / -6.27 | FAIL / FAIL |

j8 is reported only. Filtered settle "never": the trace leaves the +-2 % band only in the last 4-22 ms before t_re+1.5 (release edge leaking back through the zero-phase filter).

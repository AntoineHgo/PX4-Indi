# G3 P6 tally, partial (S394)

Read-only tally of scorer outputs (key1 g3_checks.py, key2 g3_checks_key2.py); no judgement added.
agg_nc column = scorer `pass`: both scorers already exclude command_chatter from item 2 and from `pass` (g3_checks.py line 427), so chatter is only the separate sub-flag.

```
PYTHONPATH=/tmp/indi_pr_pydeps python3 indi_flight/bench/g3p6_tally.py build/g3p6/b150 --tsv OUT.tsv
PYTHONPATH=/tmp/indi_pr_pydeps python3 indi_flight/bench/g3p6_tally.py build/g3p6/pid60 --tsv OUT.tsv
```

Snapshot taken while both campaigns run; key2 gaps may just be scoring in flight.

## INDI b150: 71 draws
- key1: agg fails 22; item fails i1=1 i2=11 i4=4 i5=7; chatter sustained 56; non-chatter-fail draws 22; missing []
- key2: agg fails 14; item fails i2=4 i4=4 i5=7; chatter sustained 56; non-chatter-fail draws 14; missing [8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66]
- key disagreements (item): [(10, ['i2']), (17, ['i2']), (21, ['i2']), (34, ['i2']), (35, ['i2']), (45, ['i2']), (55, ['i2']), (59, ['i2']), (60, ['i2'])]; NR/absent vs scored: []
## PID pid60: 22 draws
- key1: agg fails 22; item fails i2=3 i4=22; chatter sustained 3; non-chatter-fail draws 22; missing []
- key2: agg fails 22; item fails i4=22; chatter sustained 3; non-chatter-fail draws 22; missing []
- key disagreements (item): [(13, ['i2']), (19, ['i2']), (21, ['i2'])]; NR/absent vs scored: []

## Draws 0-59: INDI non-chatter failures vs PID same draw
(failed items; ok = no item fails; n/s = not scored)

| draw | INDI key1 | INDI key2 | PID key1 | PID key2 |
|---|---|---|---|---|
| 3 | i2 | i2 | i4 | i4 |
| 10 | ok | i2 | i4 | i4 |
| 12 | i5 | i5 | i4 | i4 |
| 17 | i2 | ok | i4 | i4 |
| 18 | i5 | i5 | i4 | i4 |
| 21 | i2 | ok | i2,i4 | i4 |
| 24 | i4 | i4 | n/s | n/s |
| 26 | i5 | i5 | n/s | n/s |
| 28 | i4 | i4 | n/s | n/s |
| 30 | i2 | i2 | n/s | n/s |
| 32 | i4 | i4 | n/s | n/s |
| 34 | i2 | ok | n/s | n/s |
| 35 | i2 | ok | n/s | n/s |
| 36 | i5 | i5 | n/s | n/s |
| 45 | i2 | ok | n/s | n/s |
| 46 | i5 | i5 | n/s | n/s |
| 47 | i4,i5 | i4,i5 | n/s | n/s |
| 49 | i5 | i5 | n/s | n/s |
| 55 | i2 | ok | n/s | n/s |
| 58 | i1 | - | n/s | n/s |
| 59 | i2 | ok | n/s | n/s |

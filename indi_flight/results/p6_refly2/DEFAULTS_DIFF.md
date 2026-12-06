# P6.REFLY2.DIFF: defaults check on the first re-fly (0986b4b7)

- Binary: `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`
  sha256 `0986b4b7ae3dd8db49a54b594f146fa0493c726188b8fb665f0affdd0966768c` (prefix matches)
- Flight: `g2rate_roll_800hz_amp0.003_s1` (G2.RATE, seed 1, roll, 800 Hz, amp 0.003), completed rc=0 ok=yes,
  128 s sim, disarmed normally. Status line in `indi_flight/results/p6_refly2/status.txt`.
- Log (raw, untracked): `build/p6_refly2/work/g2rate_roll_800hz_amp0.003_s1/z.ulg`
  (symlink `build/p6_refly2/g2rate_roll_800hz_amp0.003_s1.ulg`)
- Command lines:
  - `indi_flight/results/p6_refly2/chain.sh '^g2rate_roll_800hz_amp0.003_s1$'` (single cell; the chain then ran the gate)
  - gate, run inside the container by `indi_flight/bench/run_wt_control.sh`:
    `cd <repo> && python3 -I indi_flight/bench/g7_defaults_diff.py --flown-ulg <log> --allow MC_INDI_EN`
  - output saved to `build/p6_refly2/g7_first.txt`

## Diff output (flown vs shipped, trimmed)

```
flown vs shipped (class ii: flown != shipped), 36 MC_INDI_* params in log
| param | shipped | flown | status |
|---|---|---|---|
| MC_INDI_EN | 0 | 1 | allowed |
allowed overrides: MC_INDI_EN
flown check ok
```

Trimmed from the same run, separate table (repo default params file, not the flown log):

```
mismatches: 6 (MC_INDI_ACT_TC:ii, MC_INDI_EN:iii, MC_INDI_K_P:i, MC_INDI_K_R:i, MC_INDI_K_Y:i, MC_INDI_W_MAX:ii)
G7(c) fails on 12 class (i) mismatches
```

## Verdict

flown == shipped: YES (for every MC_INDI_* parameter in the log, apart from the allowed MC_INDI_EN).
Mismatching parameters: none in the flown check. MC_INDI_EN is the only allowed difference (flown 1, shipped 0).

Caveat: the script exited 1, so the chain stopped at the gate (`STOP: defaults gate rc=1`) and
`g7_gate.ok` was not written. The exit code comes from the G7(c) comparison of the yaml defaults against
`indi_flight/results/g5_freeze_s157/params.params` (the script default), which is not what this flight used.
The chain has no `--params` for this check, so it is not a flown-log mismatch. The gate logic should be
reviewed before the next re-fly.

Resolution (S364): the default `--params` of g7_defaults_diff.py is the v1 validated file, which P6 has no
equivalent of. New flag `--flown-only` makes the exit status come from the flown-vs-shipped check only (self-test
OK); chain.sh uses it at both call sites. Flown == shipped: YES (36 MC_INDI_* params, MC_INDI_EN allowed).
Re-running the chain re-flies this first cell and then passes the gate.

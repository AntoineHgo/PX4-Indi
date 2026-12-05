# G7 shipped-vs-flown check (S336)

## Rebuild
`run_wt_control.sh -n s336_build -t 1800 -- "cd /tmp/indi_pr_control && make px4_sitl_indi"`: rc 0, HEAD 56a25bc633,
px4 sha256 356c9d3af3513d9594c855f37811313f9f7551f9a00f77d412a764c9f87373d2.

## g7_defaults_diff.py (not pinned by any chain_freeze)
- Defaults now: `--repo-root /tmp/indi_pr_control`, yaml `src/modules/mc_indi_control/mc_indi_control_params.yaml`,
  airframe `4040_gz_quad5in` under that root. ID_OK/POS_EN removed from CLASS (not in the new yaml).
- New `--flown-ulg F [--allow N,N]`: every MC_INDI_* initial param of the log vs shipped (airframe set-default, else
  yaml default), float32 tolerance 1e-6 relative; any difference = class (ii) mismatch, exit 1. Needs pyulog, absent on
  the host (script exits 2 with a message). Run: `run_wt_control.sh -n g7 -t 300 -- "cd $PWD && python3 -I indi_flight/bench/g7_defaults_diff.py --flown-ulg <ulg> --allow MC_INDI_EN"`.
- The old `--params` default still points at g5_freeze_s157 (v1 params), so the first table still shows v1 noise
  (K_P/K_R/K_Y, "not in any yaml"); ignore that table, use the flown section.
- Self-test: `python3 -I indi_flight/bench/tests/test_g7_flown.py` -> PASS (one known mismatch ACT_TC). The older
  tests/test_g7_defaults_diff.py still passes its own synthetic cases.

## Flown S336 g52 K8.5 s1 (flight.ulg, previous binary, overrides)
Only mismatch: MC_INDI_EN shipped 0, flown 1 (harness enable, expected; use --allow MC_INDI_EN). K_R, K_P (8.5),
W_MAX 2700, ACT_TC 0.033, THR_HOV 0.137, THR_MIN 0.05 all equal shipped. Exit 1 without --allow.

## Task 3: NOT DONE, pinned
`run_scenario.py` and `params/quad5in_indi_g1.params` are in chain_freeze.sha256 of g3_campaign_f10, g3_pretest_s227,
g3_refly_actc_s212, g3_refly_actc_s212_pretest, g3_speed1_repeat_f10, g3_speed4_check_f10, g6_item7_s212. Not edited.

## Orchestrator note (S336): item 7 bench clean-ups not applied
run_scenario.py and bench/params/quad5in_indi_g1.params are pinned by the v1 chain_freeze.sha256 files (g3_campaign_f10,
g3_pretest_s227, g3_refly_actc_s212*, g3_speed*_f10, g6_item7_s212); editing them breaks those reproducibility pins. The
MC_INDI_ID_OK setdefault is already a no-op on the P6 build (guarded by a parameters.xml check), and the bench W_MAX 2700
now equals the shipped 4040 value (pr/indi-control f45653c32a), so neither hides a shipped default. The flown-vs-shipped
check (--flown-ulg, --allow MC_INDI_EN) is the guard: run it on the first re-fly log and on the final evidence set.
Old self-test test_g7_defaults_diff.py switched from the removed MC_INDI_ID_OK to MC_INDI_W_MAX as its class (ii) case.

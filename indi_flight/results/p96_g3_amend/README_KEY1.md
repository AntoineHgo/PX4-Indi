# Key 1 (g3_checks.py) under the G3 amendments T1-T3 (Q62, 2026-12-12)

Spec: SPEC.md in this folder (key 2 is amended independently from it; no key-2 file was touched). Nothing committed.
Python: `/usr/bin/python3`, `PYTHONPATH=/tmp/f1_pydeps` (+ `/tmp/p96_extra` for pytest, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` because a local xonsh pytest plugin breaks collection).

## Diff summary
- `bench/g3_checks.py`
  - `windows_from_run_json`: new keys `item2_win` = [g3_timeline.event_t0_us, hold_end_us] (ulog base) and `stack` (run.json `stack`).
  - new `q62_item2_window(win, nav_changes)`: window end for stack indi is also cut at the first nav_state change after the start (end of nav_state 23); PID not.
  - `evaluate(..., item2_win=None, drop_qd_b=False)`: with `item2_win` the p, q, r detector input is only the truth samples in [start, end]
    and the 4 s / 1 s grid starts at the first truth sample >= start (T1 + T3; JSON `item2_window` records start, end, grid_origin_s).
    Without it the old whole-airborne-span path is unchanged. Position limit cycle, chatter, item 1, items 3, 4, 6 untouched.
  - `item5_recovery(..., drop_qd_b)`: for INDI with a position reference, part B drops the tilt-vs-q_d term (T2); JSON per event `b_tilt_term`
    ("scored" / "dropped (Q62 T2)"), `b_max_tilt_truth_deg` (informational, no limit). Part A unchanged.
  - `main`: new flag `--pre-q62` (old behaviour). Default applies T1-T3 when run.json has `g3_timeline` (stack from run.json `stack`); JSON key `q62`.
- `bench/g3_checks_early_exit.py`: docstring only (early-exit runs report items 2-5 NOT REACHED; other runs pass through to `g3_checks.main()` with the
  same argv, so `--pre-q62` and the default both work through the wrapper).
- `bench/tests/test_g3_q62_key1.py` (new, 6 tests).

## Self-test (all 40 key-1 tests: new 6 + q33, q34, checks, early_exit, align_s227, s226)
`40 passed` before and after the break-checks (baseline before my change: 34 passed for the 6 pre-existing files).
Break-check (rule reverted in g3_checks.py, tests run, file restored with `cmp` = same):
| rule reverted | result |
|---|---|
| T1 window ignored (uniform over airborne span) | 3 failed: test_t1_line_before_event_hover_is_not_scored, test_t1_line_after_window_end_..., test_t3_grid_starts_at_window_start |
| T1 INDI nav_state 23 end cap removed | 1 failed: test_t1_window_end_stack_rule |
| T2 q_d term kept in B for INDI | 1 failed: test_t2_indi_b_drops_qd_tilt_pid_keeps_it |
| T3 grid phase shifted 0.7 s | 1 failed: test_t3_grid_starts_at_window_start |
Restored: `6 passed`.
Each T1/T2 test also asserts the old behaviour first (burst fails item 2 without the window; stale-q_d tilt fails B without the flag), and that
a line inside the window and a position error in B still fail under the new rule.

## Sanity, B150 draws 75, 26, 10 (existing logs, key 1 via `g3_checks_early_exit.py ... --skip-nav-change`, as in g3p6_final_score.sh)
`--pre-q62` output equals the stored `final_partial/b150/checks/run_NNN_lhs.key1.json` on all three draws (identical except the new fields).
| draw | rule | item 2 p/q/r/pos sustained, lines (Hz, start s in span, windows) | item 2 window (ulog s) | item 5 events A,B (B pos max m, B qd-tilt max deg, truth tilt max deg) | item 5 | overall |
|---|---|---|---|---|---|---|
| 75 | old | 1/1/0/0 p and q 12.5 Hz, 9.0 s, 5 windows | whole airborne 22.9-131.6 | A1 B1 (0.07, 1.1)  | PASS | FAIL |
| 75 | new | 0/0/0/0 | 44.7-120.5 | A1 B1 (0.07, dropped, truth 0.4) | PASS | PASS |
| 26 | old | 0/0/0/0 | whole airborne 24.4-133.0 | A1 B0 (0.15, 3.3) | FAIL | FAIL |
| 26 | new | 0/0/0/0 | 46.1-121.9 | A1 B1 (0.15, dropped, truth 3.4) | PASS | PASS |
| 10 | old | 0/0/0/0 | whole airborne 23.7-132.1 | A1 B1 (0.06, 1.0) | PASS | PASS |
| 10 | new | 1/0/0/0 p 2.0 Hz, 4.0 s, 3 windows | 45.1-120.9 | A1 B1 (0.06, dropped, truth 0.5) | PASS | FAIL |
(Each draw has one item 5 event, the gust; no motor fault.) Raw JSON: /tmp/p96k1/out/NNN_{old,new}.json (scratch).
Reading: 75 is the group C case T1 removes (12.5 Hz line in take-off phase, ulog about 32-37 s); 26 is the stale-q_d case T2 removes (truth tilt 3.4 deg,
position 0.15 m); draw 10 flips to FAIL on key 1 because the grid now starts at the window start (T3): the 2.0 Hz burst that key 1 saw in 2 of 3 windows
(S395, "INDI 10, type a") now appears in 3, as key 2 reported. Not an error of the amendment, but it is a new item 2 failure under the unchanged limit.

## Unverified
- Truth tilt in T2 is reported, not gated. The Q62 text says "keeps position error plus truth tilt", but no limit exists for truth tilt (original limit was
  against q_d; a 3 deg truth limit would fail the steady-wind draws 26, 49, 96, 123, 147 at 3.3-4.6 deg). If the owner meant a gated truth-tilt limit, SPEC T2 and the code need a number.
- Part A of item 5 still contains the q_d in-band term for INDI (T2 is B only per the text). A can still fail on a stale q_d at an event; not seen on 26, 75, 10.
- "Hold end (nav_state 23 for INDI)" read as min(hold_end, first nav change after event start); on the three draws hold end binds (nav 23 ends about 2 s later).
- T3: GATES text gives no grid origin or airborne height; neither key matches it more closely. The origin is now the T1 window start; the old whole-span origin only remains behind `--pre-q62`.
- Runs without `g3_timeline` (old runs) get the old rule (no window); not exercised here.
- The early-exit wrapper docstring says g3_checks.py is pinned by chain_freeze.sha256 files. The checked-in `results/p6_refly2/chain_freeze.sha256` does not list it; other freeze files were not checked. Its sha256 changed.
- No full re-score was run; early-exit draws were not exercised with the new code (wrapper unchanged in behaviour).
- Key-2 agreement with this key under the same rule is not checked.

## Update S439: T2 (a) settledness gate and (b) part A without q_d (orchestrator decision, SPEC.md T2 bullets)
This supersedes the first T2 text above ("truth tilt reported, not gated"; "part A unchanged"), and the first Unverified item on T2.
- Code (`g3_checks.py`, `item5_recovery`, INDI with a position reference): (b) the in-band test for t_recover is position error only
  (`pass_a_with_qd` per event reports A as scored with the q_d term); (a) part B also requires, on every sample of [e + 5, e + 10],
  |truth tilt - mean truth tilt over that window| <= 3 deg (`b_max_tilt_truth_deg`, `b_max_tilt_dev_deg` reported). Position <= 0.3 m in B unchanged. PID unchanged.
- Tests (`test_g3_q62_key1.py`, now 8): `test_t2a_indi_steady_lean_passes_oscillating_tilt_fails` (steady 4 deg lean B pass, deviation 0; 0-8 deg oscillation at 1 Hz
  mean 4 fails B with deviation > 3), `test_t2b_indi_part_a_band_is_position_only` (4 deg lean vs stale q_d from the event on: A fails with q_d, passes without).
  All 42 key-1 tests pass.
- Break-checks (one each, restored, 42 passed after): settledness forced True -> `test_t2a_...` FAILED (1 failed, 7 passed);
  part A band back to the q_d band -> `test_t2b_...` FAILED (1 failed, 7 passed).
- Sanity (B150 draws 26, 49, 96; one gust event each; key 1 via early-exit wrapper, `--pre-q62` = old):
| draw | old A / B (B pos m, B tilt vs q_d max deg) | new A (A with q_d) | new B (pos m, truth tilt max, max deviation deg) | item 5 old / new |
|---|---|---|---|---|
| 26 | A pass / B FAIL (0.15, 3.3) | pass (pass) | PASS (0.15, 3.4, 1.89) | FAIL / PASS |
| 49 | A pass / B FAIL (0.09, 3.6) | pass (pass) | PASS (0.09, 3.5, 0.92) | FAIL / PASS |
| 96 | A pass / B FAIL (0.10, 3.9) | pass (pass) | PASS (0.10, 4.0, 1.38) | FAIL / PASS |
  Draws where (b) changes A: none of 26, 49, 96 (A passes with and without the q_d term; t_recover 0.0-0.15 s). Not checked on the other item 5 draws.
- Unverified: the deviation gate reads the settledness limit as the original 3 deg, per SPEC; the wording "every sample" includes the window end sample e + 10 s (a step
  in tilt right at e + 10 s counts). SPEC.md still has the older line "Part A ... is unchanged for both stacks" under the (b) bullet; it contradicts (b) and should be dropped there.

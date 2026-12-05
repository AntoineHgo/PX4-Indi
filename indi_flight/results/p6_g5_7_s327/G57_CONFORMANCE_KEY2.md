# G5.7 scorer conformance, second-key review (D-AUTO-B-G57, rule B)

Verdict: APPROVE WITH MINORS (one MAJOR test gap to close before the re-score counts as evidence; the code itself reads correct).
Reviewed: git diff of bench/g57_check.py, bench/g55_g57_key2.py, GATES.md (uncommitted) and bench/tests/test_g57_indi_conformance.py.
Did not read SCORES_S334.md / CONFORMANCE_DIFF_S334.md.

## Checks
1. Rule B scope: OK. (ii) nav_state 23 + EXPECT_INDI (g57_check.py:~10, ~95; key2 g57 expect_indi), N1 tilt jump and N1/N4 motors thrust replace
   topics the mode does not publish (both defined elsewhere in GATES / n1n4_edges.py). (iii) speed rule skipped for non-P/M sources, reported per edge
   (speed_rule / speed_ok fields). Non-INDI edges untouched. Setpoint-based figures kept as info only (tilt_err_setpoint_info_deg).
   Judgement 1, entry-edge thrust from actuator_motors: accepted. Stock thrust topic is silent after an entry edge and the metric is the N1/N4
   one; the 20 % limit stays (N1 itself uses 10 %, not imported). Judgement 2, speed rule: accepted under (iii), see MINOR 2.
2. Limits unchanged: THR_LIM 0.20, TILT_LIM 5.0, V_MIN 1.5, N_V_MIN 8, LOC_TILT 80 and key 2 THR_LIM_FRAC/TILT_LIM_DEG are not in the diff
   (only the literal 1.5 reused in key 2's new okv line).
3. Tilt jump: key 1 calls n1n4_edges._tilt_jump directly (identical by construction). Key 2 re-implements it independently with the same
   windows [te,te+0.1), [te-0.1,te), mean truth tilt, one-sample minimum; its thrust step uses MIN_MOT=3 = n1n4 MIN_WIN_SAMPLES 3. Match.
4. NaN: key 1 `<=` on NaN is False, so ok_thrust/ok_tilt are False and the all() fails; missing actuator_motors gives NaN, not zero. Key 2 flags
   nan_edges, takes max() only when no NaN, and ok1/ok2 are False on NaN (g55_g57_key2.py ~257-285). No silent drop.
5. Tests: new test file passes (all tests ok); test_g55_g57_key2, test_g57_check, test_n1n4_edges pass. Mutations on a temp copy (scratchpad,
   tracked files untouched): caught: EXPECT_INDI changed, INDI_STATE changed (23 addition removed), MOVING_SRC widened, TILT_LIM loosened (key 1).
   NOT caught: key 2 INDI_NAV changed, key 2 speed rule replaced by `okv = True`, key 2 ok1 forced True.

## Findings
- MAJOR: bench/tests/test_g57_indi_conformance.py:104-115. Key 2 is tested only through indi_edge_metrics (values). The key 2 g57() wiring is
  not exercised by any test: INDI routing (g55_g57_key2.py:~253), indi_seq expected order (~244), the P/M-only speed rule (~268-271), and the NaN-as-FAIL
  path (~262, 276-281; requirement 4). Three mutations of it pass the suite. Add a synthetic log through g57() (clean pass, one NaN edge
  -> FAIL, slow P-source edge -> INVALID, slow H-source edge -> still VALID).
- MINOR 1: n1n4 N1/N4 divide the motors collective step by MPC_THR_HOVER; here the denominator is the thrust-setpoint hover (g57_check.py check(): mean
  collective settle+1..3 s; key 2 run['hover_thr_used']), while the numerator is an actuator_motors collective. Different quantities if the thrust model
  is nonlinear (THR_MDL_FACTOR). Same on both keys, so keys agree, but state it in GATES or compare with MPC_THR_HOVER once.
- MINOR 2: speed rule on the INDI sequence checks 2 edges (the two P>I), the legacy leaveP rule checked 4 (P>A, P>S, P>H, P>A), and the earlier
  8-of-10 rule 10. Edges leaving INDI (I>H/A/S/P) are reported only. This is within (iii) but weaker coverage; the report should list the
  speed of all 10 edges (it does per edge) and say that H/A/S/I-source entries are mostly near-hover by design.
- MINOR 3: g57_check.py evaluate(): `(lambda x: (x[0], x[1]))(...)` and per-call sys.path.insert in _n1n4() are clumsy; harmless. sp_step_deg and
  rise_peak_err_deg stay setpoint-based on INDI edges (info only, not gated), label them in the report.
- MINOR 4: the "validity" argument is ignored when the sequence is INDI (both keys); intended, but the printed rule says so only in key 2.

## MAJOR closure (S334)
Added to bench/tests/test_g57_indi_conformance.py (scorer code untouched): key 2 `g57()` runs end to end on a synthetic in-memory log (`load()` patched, real run.json):
`test_key2_g57_clean_indi_pass` (INDI routing, 23 sequence accepted, all 10 edges via INDI metrics), `test_key2_g57_sequence_without_23_fails` (expected order),
`test_key2_g57_nan_thrust_counts_as_fail` (no actuator_motors -> NOT COMPUTED, FAIL), `test_key2_g57_thrust_step_fails` (30 % motor step), `test_key2_g57_speed_rule_only_p_m` (H/A/S/I-source edges at rest stay VALID, slow P>I INVALID).
Break-check on a temp copy (tracked files untouched): INDI_NAV changed -> test fails; speed rule `okv = True` -> fails; `ok1 = True` -> fails; unmutated copy passes.
Whole file plus test_g55_g57_key2, test_g57_check, test_n1n4_edges all pass. MAJOR closed.

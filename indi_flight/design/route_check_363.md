# Route check 363 (S363, 2026-12-06)

Read-only check; inputs: STATE, PLAN P6 rows, JOURNAL tail, DECISIONS tail, route_check_100, plan.py header.

1. Shortest path? Yes for the code (GAP closed, binary 0986b4b7 is the REFLY2 binary). No for the last 2 sessions: S361/S362 were a probe write-up and a default commit, no P6 leaf closed. P6.REFLY2 is one TODO leaf of about 112 flights (3.4 h) plus scoring: too big for one session, so it never starts. That is the blocker.
2. Consequence of: D-Q57-GAP (new allocator estimate, unfreeze) and D-OWNER-Q57 "one re-fly of every P6 INDI row"; each fix re-opened a full re-fly and the plan kept it as one leaf.
3. Fresh start: define the re-fly as 8 session-sized leaves keyed to the existing chain.sh/scorers (below), fly the first cell, run g7_defaults_diff, commit evidence per leaf, freeze last.
4. P6.FW.GAP is ALREADY DONE in PLAN.tsv with verified evidence: `commit:f360337378@pr/indi-control; file:results/p6_fw_gap_code2/GAIN_TC_BUILD.md` (all 4 children DONE). Nothing to close. P6.FW has no row: plan.py derives a parent from its leaves; its own state is not progress. Optional display row (same evidence kinds):
P6.FW	Firmware fixes before the re-fly (KILL, ENTRY, Q57 literature, GAP)	DONE	commit:f360337378@pr/indi-control; file:results/p6_fw_gap_code2/GAIN_TC_BUILD.md	display only
Caveat for the verdict text: PROBE007 item 5 INDI-only 0.93 m vs limit 0.3 (A-71) stays open until B150.
5. Moved since check 100: CODE2 SITL build, KEY2 (AGREES WITH MINORS), PROBE007 (draw 007 no LOC, g_0 0.701; item 4 fails both stacks, item 5 INDI-only), GAIN_TC 0.2 default committed (f360337378, bin 0986b4b7). No gate row changed state; G3 B150/PID60 still TODO.
6. Cut/simplify: (a) no 017 probe, no wrapper MINORs, no v2 before REFLY2.FREEZE. (b) Rows known to fail by test definition (G2.ATT, G2.ACCEL xy, STEP_RP, G5.11, G4.CHATTER): fly 1 seed first, 3 seeds only if the verdict flips (needs owner or rule C; the directive says every row). (c) One session = one leaf, commit evidence at the end of each.

## Re-fly list (binary 0986b4b7)
Re-fly (flown on 4d2044ec/356c9d3a or older): G2.RATE (DONE, K 8.5 binary), G2.ATT (FAILED), G2.ACCEL (FAILED), G2.STEP_RP (FAILED), G2.STEP_YAW (DONE), G4.PROFILES (DONE), G4.CHATTER (FAILED), G5.2, G5.3H, G5.3M, G5.5, G5.7, G5.8 (all DONE), G5.9K, G5.9R (DONE), G5.11 (FAILED), G5.N1 (TODO, Q56 B before/after), G5.N2 (DONE, s297 old build; entry code changed), G5.N3, G5.N4, G5.N5 (DONE; N5 cheap).
No re-fly: S1-S4 and PRE (scorers/pre-test, no gate verdict), G2.ACCEL_INV (artefact check, not a gate row), G3.WIND_PID (PID only), G3.PRE (DONE; B150 supersedes), G5.10 (SKIPPED, covered by G3 C3), FW.* and Q57LIT (code/literature), G3.B150/PID60 (after freeze).

## Proposed PLAN.tsv lines (tab-separated; parent P6.REFLY2 stays TODO and closes from its leaves)
P6.REFLY2.DIFF	Binary check: first flight g2rate_roll_800hz_amp0.003_s1, bin sha 0986b4b7, g7_defaults_diff --allow MC_INDI_EN	TODO		results/p6_refly2/DEFAULTS_DIFF.md (chain.sh of p6_refly_frozen_s337 copied, sha guard changed to 0986b4b7)
P6.REFLY2.RATE	Re-fly G2.RATE roll/pitch/yaw 15 cells, keys 1+2 (g2_rate_cell.py, g2_rate_key2_cli.py, hole_report.py)	TODO		results/p6_refly2/SCORES_RATE.md
P6.REFLY2.ACCEL	Re-fly G2.ACCEL z and xy cells (g2_accel_cell.py), gives G2.ATT and G2.ACCEL verdicts	TODO		results/p6_refly2/SCORES_ACCEL.md
P6.REFLY2.STEP	Re-fly G2.STEP_RP and STEP_YAW (step_fly.sh, g2_step_metrics.py, key 2 scorers)	TODO		results/p6_refly2/SCORES_STEP.md
P6.REFLY2.G4	Re-fly G4 hover/cruise 3 noise profiles + chatter (checks.py, g4_metrics.py, g4_metrics_key2.py)	TODO		results/p6_refly2/SCORES_G4.md
P6.REFLY2.G5A	Re-fly G5.2, G5.3H, G5.3M, G5.5 (g52_check.py, g53_hold_check.py, g53_mission_check.py, score_g55.py, key 2 pairs)	TODO		results/p6_refly2/SCORES_G5A.md
P6.REFLY2.G5B	Re-fly G5.7, G5.8, G5.9K/R, G5.11, N1-N5 (g57_check.py, score_g58.py, n1n4_edges.py; N1 before/after stopping distance)	TODO		results/p6_refly2/SCORES_G5B.md
P6.REFLY2.FREEZE	New freeze: chain_freeze.sha256, D-FREEZE-<sha8> in DECISIONS, update the P6 rows from the SCORES files	TODO		DECISIONS.md D-FREEZE entry + commit
Evidence at closing is `file:results/p6_refly2/<name>.md` (plus `commit:<sha>@feat/indi-flight`); the file paths above are the expected names. Each leaf can use `chain.sh REGEX` to fly only its subset.

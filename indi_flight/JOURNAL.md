# Journal (append-only, not read at launch)

Older entries (S1 to S3xx, closed Q sections, stage ledgers): JOURNAL_ARCHIVE.md (grep for a specific entry, do not read).

- S360/S361 PROBE007 (moved from STATE S367): no LOC at GAIN_TC 0.2/0.3, g_0 0.701; item 4 fails both stacks (INDI 0.64, PID 1.06 m); item 5 INDI-only (0.93 m at 0.2, 1.26 m at 0.3, PID 0.174, limit 0.3): A-71, bounded until B150; default commit S362.
- S367 (2026-12-06): STATE trimmed, route check inline (route_check_363 holds; blocker = REFLY2 chain CPU + RATE hole check); found chain.sh lacks STEP and ACCEL xy cells; G4 scoring agent launched (haiku, low). Gate progress: none (REFLY2 chain in flight; G4 scoring started)
- S367 G4 scoring agent blocked (host Bash permission denied after a python -I run lost pyulog); failed outputs deleted, Docker scoring path next.
- S368: STATE trimmed under budget; route check S368 (route_check_363 holds, no agent): cut to scoring of flown cells only (G4, ACCEL z, RATE holes) while the REFLY2 chain flies G5.5; S367 R-block history moved here (G4 host run denied, chain.sh STEP/ACCEL-xy gap). Gate progress: none (chain still flying; scoring queued).
- S368: REFLY2 G4 scored, key 1 18/18 PASS, key 2 limits 18/18, chatter hover 9/9 / cruise 0/9 (33.3 Hz, as s337); key-agreement tolerance open. Gate progress: P6.REFLY2.G4 scored both keys, not closed (agreement rule).
- S369 2026-12-06: route check 369 (orchestrator, budget); P6.REFLY2.G4 FAILED by S337 precedent (D-AUTO-C-G4AGREE: both keys 18/18 on limits, chatter cruise 9/9 33.3 Hz). Gate progress: P6.REFLY2.G4 scored and closed (FAILED, as S337).
- S371: P6.REFLY2.G5A scored (results/p6_refly2/SCORES_G5A.md): G5.3H, G5.3M, G5.5 PASS both keys; G5.2 2/3 (s1 x settle 4.059 s > 4 s), leaf FAILED, PID reference next. Gate progress: P6.REFLY2.G5A FAILED (scored, keys agree).
- S372 REFLY2 G5.2 s1 PID reference flown (binary 0986b4b7): x settle 4.30 s both keys, fails like INDI (4.06 s); rule A, G5.2 NOT PASSED 2/3 (D-AUTO-A-G52). Gate progress: P6.REFLY2.G5A G5.2 row closed NOT PASSED (rule A, PID value recorded).
- S373/S374 2026-12-06: P6.REFLY2.G5B scored (results/p6_refly2/SCORES_G5B.md), leaf FAILED: G5.7, G5.8 rc, G5.9K/R, N1 (3/3, step 0.2-0.37 % vs s337 15 %), N2, N3, N5 PASS; G5.8 link 1/3 and G5.11 xy FAIL as s337. S374 (budget session) recorded it in STATE. Gate progress: P6.REFLY2.G5B scored and closed (FAILED).
- S375 (2026-12-06): low-budget session; G3 chain line stale (ignored); S337 hole precedent read for P6.REFLY2.RATE, rule written in STATE item b. Gate progress: none (budget; RATE hole classification queued).
- S376 STATE trim: moved out (a) P6.G2.RATE scorers keyed (Ue break, coherence); hole_report.py numpy-2 uint8 fix S338 (e7ab756da0, key 2 HOLE_FIX_KEY2.md); yaw amp 0.006 pre-test hole UNRESOLVED (HOLE_FIX_S338.md); leave-out rule now in STATE item b. (b) v1-only notes: gate binary 903eae63 (D-BINARY-GZFIX); key2 rows script writes results/g5_events_s145/key2_rows.md (git checkout after use).
- S376 route check 376 filed (sonnet/low): RATE leaf blocked by hole classes; cut table verification; GATES l.88-94: indi_control_status is not a controller-hole class, so the S375 RE-FLY 5 rows rest on the wrong topic. Gate progress: none (route check + STATE trim; RATE hole rule clarified).
- S376 hole recount per GATES class (haiku, HOLES_BY_CLASS_S376.md, unverified): no cell over 0.1 % on GATES-named topics; hole_report controller total broader than GATES l.91 (5 cells over). Gate progress: none (P6.REFLY2 RATE re-fly list reduced from 5 to 0 pending the class-list check).
- S377 STATE trim (supervisor, 8858 B): moved out of item R: S369 G4 FAILED detail (profiles PASS, chatter cruise as S337, D-AUTO-C-G4AGREE); chain FINISHED 13:33 S370 (last cell n5_en1_s3, g7_all mismatches 0, status.txt committed); G5A/G5B closed FAILED (SCORES_G5A/G5B.md; G5.8 link 1/3, keys disagree linkq2/3, judge by rule C at the G5 verdict; G5.11 xy FAIL as s337); RATE history S375 (haiku table RATE_HOLES_S375.md, RE-FLY rows rested on indi_control_status, not a GATES class) and S376 (route check 376, GATES l.88-94 read, recount HOLES_BY_CLASS_S376.md). Route check (supervisor, 3 sessions no leaf): not re-run, route_check_376 is one session old and its cut stands; blocker of P6.REFLY2.RATE = hole_report.py class list vs GATES l.91. Gate progress: none (budget $1.15, trim + cut only).
- S378: P6.REFLY2.RATE DONE (15/15 PASS both keys, worst PM 46.24; hole classes per GATES <= 0.053 %, HOLE_CLASS_CHECK_S378.md); route-check request answered by cut in STATE. Gate progress: P6.REFLY2.RATE closed DONE.
- S379 (2026-12-06): owner directive 2026-12-06 evening acted on: G4 cruise chatter PASS with stated limit (D-OWNER-G4CHATTER), P6.G4.CHATTER + P6.REFLY2.G4 DONE; G5.8 link PASS 3/3 both keys on Q48 ref (SCORES_G5B.md). Next: ACCEL+STEP follow-up batch. Gate progress: P6.G4.CHATTER and P6.REFLY2.G4 FAILED -> DONE (owner decision); G5.8 link 1/3 -> 3/3 (Q48 reference).
- S380 (2026-12-06): REFLY2 follow-up chain (16 cells: ACCEL xy 7, STEP_RP 6, STEP_YAW 3) written, pre-test accel_x s1 OK on 0986b4b7, rest running in background; scoring next session. Gate progress: none (cells flying; P6.REFLY2 ACCEL/STEP leaves scored next session).
- S381: route check 381 (no cut); P6.REFLY2.ACCEL FAILED (xy PM 30.5-32.8 < 45, z 3/4 valid PASS), follow-up chain 9/16 at end. Gate progress: P6.REFLY2.ACCEL scored FAILED (G2.ACCEL xy, G2.ATT).
- S382: P6.REFLY2.STEP scored on bin 0986b4b7, both keys: STEP_RP FAILED 6/6 (never settle, steady accel gap 7.97-9.42 %), STEP_YAW PASS 3/3 (settle 1009-1059 ms). Gate progress: P6.REFLY2.STEP FAILED (verified leaf).
- S385 (2026-12-06): P6.REFLY2.FREEZE DONE: defaults check flown = shipped on 16/16 follow-up logs (FREEZE_CHECK.md), chain_freeze.sha256, D-FREEZE-0986b4b7 (pr/indi-control f360337378) supersedes K85; P6.REFLY2 and P6.G5.N1 DONE. Gate progress: P6.REFLY2.FREEZE and P6.G5.N1 leaves verified DONE; freeze set for B150/PID60.
- S386 (2026-12-07): G3 B150 wind range checked (0-8 / gust 12 OK); 3-run pre-test launched on bin 0986b4b7 (results/p6_g3_b150/README.md); B150 set has no saturation corner (open before batch). Gate progress: none (pre-test in flight, unscored).
- S387 (2026-12-07): B150 seed recorded (D-G3P6-SEED); pre-test run 0 rc 0, runs 1-2 flying; haiku scorer agent launched. Gate progress: none (pre-test still flying; G3 B150 waits on its scores).
- S387: B150 pre-test scored, 3/3 rc 0 and g3_checks pass (44a8d0de1c); chatter reading and item 7 open before the 150 batch. Gate progress: P6.G3.B150 pre-test passed (3/3 flights, scorer runs).
- S388 (2026-12-07): route_check_388 filed and cut in STATE; G5.10 coverage settled (D-G510-COVER); scipy in /tmp/indi_pr_pydeps; B150 runs 3-149 launched (PID 3104398, results/p6_g3_b150/README.md "B150 launch (S388)"). Gate progress: P6.G3.B150 campaign running (3/150 flown and scored), no leaf closed yet.
- S389 (2026-12-07): B150 running, run 44/149; route_check_388 stands (blocker = CPU time); PID60 recipe deferred (budget). Gate progress: none (P6.G3.B150 batch still flying).
- S381-S385 (moved from STATE S390): follow-up chain 16/16 (results/p6_refly2/FOLLOWUP_S380.md); ACCEL leaf FAILED S381 (SCORES_ACCEL.md: xy PM 30.5-32.8, z PASS 3/4 valid); STEP leaf FAILED S382 (SCORES_STEP.md: STEP_RP 6/6 never settle, gap 8-9.4 %; STEP_YAW PASS 3/3); FREEZE S385 D-FREEZE-0986b4b7 (pr/indi-control f360337378, FREEZE_CHECK.md); N1 DONE (SCORES_G5B.md).
- S386-S389 (moved from STATE S390): wind OK (g3p6_sample.py 0-8 / gust 12); B150 pre-test runs 0-2 g3_checks pass 3/3 (44a8d0de1c); scipy added to /tmp/indi_pr_pydeps; D-G510-COVER; B150 runs 3-149 launched S388.
- S390 (2026-12-07): STATE trimmed (S381-S389 history to JOURNAL); route_check_388 stands (B150 blocked by CPU only); PID60 recipe written (results/p6_g3_pid60/README.md, g3p6_run.py --stack pid, draws 0-59), pre-test run 0 rc 0 and scored (item 4 FAIL, PID reference), runs 1-59 launched alongside B150 (run 47/149). Gate progress: P6.G3.PID60 batch launched after a passing pre-test; P6.G3.B150 at 47/150.
- S391 (2026-12-07): route_check_391 (route_check_388 stands, B150 run 47/149 and PID60 run 1/59 running, PR #2/#3 no comments); no agents. Gate progress: none (B150/PID60 CPU-bound, not yet scored).
- S392 (2026-12-07): status check only; B150 run 48/149, PID60 run 1/59 committed; route_check_391 stands (CPU-bound). Gate progress: none (P6.G3.B150 and PID60 still flying)
- S393 2026-12-07: route-check request (7 sessions without a leaf): route_check_391 stands, blocker CPU time only (B150 49/149, PID60 3/59); status progress committed, no agents. Gate progress: none (P6.G3.B150 and PID60 still flying).
- S394 (2026-12-07) STATE trim, moved from "Cuts in force": S378 route-check request: route_check_376 stood, RATE hole class closed, P6.REFLY2.RATE DONE; cut: ACCEL+STEP in one batch, no further hole/table verification agents. S388 route_check_388: FAILED P6 rows final, PID60 may fly alongside B150, B150 scored by g3_checks + rule A, no per-run review; v2 skeleton not started (cut S341). S390-S393 supervisor requests (4-7 sessions without a leaf): route_check_388/391 stand, blocker CPU time only, no cut, no agents until B150 ends. 2026-12-07 02:58 local: disk full stopped both chains (B150 after run 68, PID60 after run 19); owner added per-draw score+compress post step (bcda3c42d6).
- S394 (2026-12-07): STATE trimmed; B150 (from 69) and PID60 (from 20) relaunched after the disk-full stop; tally script bench/g3p6_tally.py + partial tally; key-2 early-exit wrapper e6267c639b, review AGREES, keys agree 16/16 exit draws (D-AUTO-B-G3EXIT addendum); item 1 FAIL both keys on 058 and 070; PID ref 070 PASS (38.5 deg) -> INDI-only LOC, cause shown (LOC070_CAUSE.md: one stale motor drops measured state for all 4, model-only law diverges); A-72 exit_t_us offset. Gate progress: P6.G3.B150 item 1 evidence scored by both keys on 16 exit draws, first INDI-only LOC explained (leaf still running).
- S395 (2026-12-07): G3 item-2 key disagreement explained (11/14 = key 1 missing --skip-nav-change per GATES Q27 item 6,
  confirmed by re-score; 4 near-limit window-grid cases counted FAIL); D-AUTO-B-G3NAVSKIP, D-AUTO-C-G3ITEM2KEYS. Batches
  running (B150 ~80, PID60 ~29). Gate progress: P6.G3.B150 item 2 scoring rule settled and applied to 80+29 draws.
- S396 (2026-12-07): STATE.md trimmed under budget (v2 limits and docs facts moved to design/v2_inputs.md); batches
  running (B150 85/150, PID60 35/60); route check 396. Gate progress: none (waiting on CPU for B150/PID60).
- S397 (2026-12-07): route note (CPU blocker gone); B150 150/150 + PID60 60/60 scored both keys (g3p6_final_score.sh):
  B150 NOT PASSED items 1 (58 70 103 140), 2, 4, 5; P6 closed; G5.2 leaf corrected to FAILED (REFLY2 2/3); N4 holes
  D-AUTO-C-N4HOLES; P7 split into 7 leaves, P7.1 inventory and P7.2 v2 skeleton DONE, chapter 03 drafting.
  Gate progress: P6.G3.B150 FAILED, P6.G3.PID60 DONE (verified), P7.1/P7.2 DONE.
- S398 (2026-12-07): report v2 chapters 04, 05 (from pr/indi-control f360337378), 06 margins, 07 validation (16/6/1 of
  23 rows), 08 limits written by sonnet/medium agents; G5.11 text fixed by hand (stock 0.530 m is a pre-test at another
  setting; 1 m is the reset size, limit 0.5 m), ch 08 PID chatter and item 4 sentences corrected; FLAG comments left for
  P7.6. Gate progress: P7.3 DONE (verified); P7.4/P7.5 partly written (figures, 09, 10, 00-02, appendices open).
- S399 (2026-12-08): report v2 P7.4 DONE (figures g2/g3/g4, inner-loop diagram) and P7.5 DONE (chapters 00-02, 09, 10, appendices A-C; 62 pages); P7.6 check items in STATE. Gate progress: P7.4, P7.5 leaves DONE (G8 v2 report).
- S400 (2026-12-08): P7.6 cross-check parts A (ch 00-05, 1132fddf56) and B (ch 06-07, e307fabff3) done, 0 BLOCKER, yaw K flown 10 corrected; part C next. Gate progress: none (P7 report work; P7.6 leaf pending part C).
- S401 (2026-12-08): P7.6 part C (4e47568e81, 1 BLOCKER fixed: moving-entry thrust step 0.20-0.37 %), skeptical-expert reread (5dec997ec8, 42 cuts, 3 misleading emphases fixed), page check + abstract (7669667ee1, 63 pages), clean-checkout build OK; v2 PDF committed, P7 DONE, DONE recreated. Gate progress: P7.6, P7.7 leaves DONE (G8 v2 report complete).
- S402 (2026-12-08): owner directive 2026-12-08 steps 0-1: trim (1d290b617d, QUESTIONS 56.5->16.8 kB, DECISIONS 199->22 kB, JOURNAL 404->12 kB, 79 verified leaves kept); step 1 diagnosis from flown logs (design/tuning/DIAG_STEP1.md): xy overshoot = achieved/commanded accel shortfall (0.91/0.97, 25-38 ms) not outer-gain peaking; z lag = collective sized for desired tilt; STEP_RP ramp lag, no (iv) amendment; yaw offset = estimator bias; PID reference untuned. Q58 asked, WAIT_OWNER. Gate progress: none (diagnosis step of the tuning directive; P8.0, P8.1.a-e DONE)
- S403 (2026-12-09): Q58 closed (owner answer A amended, D-OWNER-Q58). Full text:
    ## Q58 (2026-12-08, S402): step 1 diagnosis done, tuning plan for steps 2-4 (BLOCKING for P8.2-P8.5)
    Context (design/tuning/DIAG_STEP1.md; details diag_ab.md, diag_cde.md, figures results/tuning_diag_s402/):
    - xy: feed-forward is used in full and on time; feedback is only 11-15 % of it. The overshoot (path/ref 1.03 x, 1.08 y)
      is reproduced by a linear model from the measured achieved/commanded acceleration (gain 0.91/0.97, delay 25/38 ms),
      not by peaking from outer gains. Open: why x gets 91 %; why G2.ACCEL PM 31 deg vs ~59 deg implied by the lemniscate.
    - z: the 0.2-0.3 s lag is the tilt lag: collective jumps to g/cos(desired tilt) at once, real tilt arrives 0.22-0.28 s
      later -> vertical excess ~1.1 m/s2, a 5-6 cm climb on the velocity step. Rotor chain only 25-42 ms.
    - STEP_RP: ramp still rising at release (8.1-9.5 %), not a definition mismatch: no amendment under (iv).
    - Yaw 1.3 deg: estimator heading bias vs truth, not a controller error (report only).
    - PID reference: x500 rate gains hand-scaled in 4040, stock MPC_*; not tuned for quad5in.
    Proposed plan (about 30 INDI + 30 PID tuning flights, then ~70 comparison flights, 3 seeds where gate evidence):
    1. INDI firmware fixes first (freeze lifted per directive, unit-tested, two keys): (z) size the collective from the
       achieved tilt (c = -t_c,z / z_b,z with the measured attitude); (xy) one session of cause search for the x 91 % /
       25-38 ms shortfall (attitude P vs rate blend) and for the G2.ACCEL 31 vs 59 deg discrepancy (measurement check),
       then fix the cause. Feed-forward lead/gain compensation only if no cause is found (it would be a tuned plant
       correction, against "identified, never tuned").
    2. Then outer gains from the model (bandwidth separation 3-5x, PM >= 45, GM >= 6 dB; diag model hint Kp 1.2, Kv 3.6),
       checked at the break points; training/held-out/sensitivity as the directive says.
    3. PID: mc_autotune_attitude_control for the rate/attitude loops on quad5in, then MPC_XY/Z gains by the same rule,
       PID params file, same budget.
    4. Comparison set as step 4; step 5 re-fly.
    Options: A plan as written (recommended); B skip the cause search in 1 and compensate feed-forward lead/gain directly
    (faster, but a tuned correction); C as A but no firmware change, gains only (z climb and x shortfall likely stay).
    Meanwhile: nothing (step 2 waits for this answer per the directive). Blocked: yes, WAIT_OWNER.
    
    ### Owner answer Q58 (2026-12-09): A, amended
    1. **Settle G2.ACCEL PM 31 deg vs 59 deg first, before any model-based gain; take 31 deg as real until shown
       otherwise.** The plant G (0.91/0.97, 25-38 ms) was identified on the lemniscate, where a_c is almost all
       feed-forward and the jerk -> body-rate feed-forward is active; that rate ff is built from the ff alone
       (IndiPositionLoop.cpp "the feedback part of the acceleration must not enter it"). Feedback content gets no rate ff,
       so the feedback loop sees the full tilt lag: step tilt lag 0.22-0.28 s, G2.ACCEL DM 0.213 s and stock att P 6.5
       (tau ~0.15 s + rate loop) all agree. If so, the 59 deg and the hint (Kp 1.2, Kv 3.6 -> PM 64) rest on the wrong
       plant, and raising Kv would lower the real margin below 31 deg. Check: identify G on the feedback part alone
       and/or show a ~0.2 s attitude lag model reproduces the G2 break point. Report the result before step 2 gains.
    2. **z fix: use the projection c = t_c . z_b (measured attitude), not c = -t_c,z / z_b,z.** Same vertical balance
       at the start of a step, within a few % through the transient, no division, no extra clamp to tune. Unit-tested,
       two keys, as planned. Do not oversell it: the climb is a step artefact (no jerk ff on a step); on the lemniscate
       tilt arrives on time, the 0.30 s z "lag" compares feedback-only a_c,z with its own cause, and the tilt-lag model
       there failed (0.66 predicted vs 0.20 achieved). Claim only what the step and disturbance flights show.
    3. **Add attitude P (and the rate ff / blend settings that go with it) to the step 2 gain set**, designed with the
       same 3-5x bandwidth-separation rule and margin targets. It acts on the shared cause (tilt lag in the feedback
       path) for xy feedback, the z climb and the G2 margin, and matches my responsiveness preference
       (D-OWNER-K-RESPONSIVE). Not just a suspect for the x 91 %.
    4. **x 91 % cause search: keep, one bounded session** as written.
    5. **B (feed-forward lead/gain compensation) is the fallback only**, if 1-4 leave a measured shortfall; state it as
       a tuned plant correction if used.
    Rest of the plan (PID via mc_autotune_attitude_control + same rule, budgets, comparison set, step 5) as written.
- S403 (2026-12-09): D-OWNER-Q58 acted on. P8.2.a: owner hypothesis confirmed, feedback sees ~0.2 s tilt lag (no rate ff), parameter-free model PM 33-34 vs measured 30.5-32.8; raising Kv lowers PM; PM 45 needs lower Kp and/or att P ~10-12 with K 12 (design/tuning/G2ACCEL_PM.md). P8.2.b: collective = -t_c.z_b (46dc60edf1 pr/indi-control, unpushed), 228/0 tests, key 2 AGREES. Gate progress: P8.2.a, P8.2.b, P8.2.b2 DONE (G2.ACCEL tuning basis).
- S404 (2026-12-09): P8.2.c done (X91.md: x gain 0.905, drag ruled out, A-73); P8.2.d draft table (GAIN_DESIGN.md) invalid at K 12 vs rate-loop limit K 8.5, redo at K 8.5. Gate progress: P8.2.c leaf DONE (tuning step 2 toward G2.ACCEL xy PM).
- S405 (2026-12-09): P8.2.d done at K 8.5 (GAIN_DESIGN.md, gain_sweep_k85.csv, model only): set A att P 8/Kp 0.6/Kv 2.0 pred PM 52.5; set B att P 10/Kp 0.6/Kv 2.4 pred PM 54.3 (att PM 46.5). Next P8.2.e flights. Gate progress: P8.2.d leaf DONE (gain design toward G2.ACCEL xy PM >= 45).
- S406 (2026-12-09): P8.2.e split into e1-e4; e1 velocity-step probe with set A flown (results/p82e1_vstep_probe): flies, no oscillation, slower rise (0.72 vs 0.43 s) and settle (1.09 vs 0.52 s), z up-excursion 1.0 vs 6.4 cm. Gate progress: P8.2.e1 leaf DONE (tuning step 2 toward G2.ACCEL xy PM).
- S407 (2026-12-10): P8.2.e2 done: xy accel break points sets A/B seeds 1-3 (results/p82e2_accel_xy): PM 48.5-51.5 deg both (frozen 31-34), B crossover 0.38-0.41 Hz vs A 0.30-0.34, set B picked (D-TUNE-E2-SETB); B cells at Tp 10 partly invalid (1 line below crossover), gate re-score at Tp 20. Gate progress: P8.2.e2 leaf DONE (G2.ACCEL xy PM >= 45 on 8/12 valid cells, model-free).
- S413 (2026-12-10): P8.3.a autotune does not start in SITL (4 flights, results/p83a_pid_rate/README.md) -> D-P83-RATE-MARGIN (model + measured margins); P8.3.b PID outer model + self-test (9cccbe4173): stock PID rate PM 40.9/42.1 measured fails 45, model bias +7 deg, provisional outer set XY_P 0.7/XY_VEL_P_ACC 2.4/Z_P 1.2/Z_VEL_P_ACC 5. Q59 still open. Gate progress: none (P8.3 PID reference tooling; no gate row scored).
- S414 (2026-12-10, cap $1.43): Q59 still unanswered. P8.3.a split: the model sweep of the PID rate gains is done (9484fac8a8, design/tuning/PID_RATE_SWEEP.md, 90 points, 14 meet PM 52/GM 8.2 with the bias). Chosen K 1/P 0.025/D 0.0009, model PM 54.7/57.4. The 6 rate cells are not flown yet (budget). Gate progress: none (PID reference params designed, not yet measured at a break point).
- S415 (2026-12-10, cap $6): route check 100 (P8.3.a/b leaf text, train/held-out cut not taken). Tuned PID rate cells
  roll/pitch s1-3 PM 51.5-54.0 GM 7.3-7.9 dB -> P8.3.a DONE; outer model set on tuned rate -> P8.3.b DONE. PID harness +
  pre-test: lemniscate 0.644 vs INDI 0.213 m, structural (no jerk ff, att lag) -> D-P83-ATTP att P 12 (model). Scorer
  --c-source pid (af1d777f46), key 2 launched. Gate progress: none (gates frozen; plan leaves P8.3.a, P8.3.b DONE).
- S416 (2026-12-10): PID c-source scorer fixed (82ad98bf4d, saturation share + VELD_LP guard), key 2 AGREES (06f0cca92b).
  Att-12 PID pre-test PASS (2bfefebf16). P8.3.c campaign: xy bp 6/6 valid PM 48.6-49.8 (Tp 20), lemniscate 0.51 vs
  INDI 0.21 m, held-out 2.2-3.1x INDI, vel step no settle (644bcd1e58); +-20 % smooth, att P +20 % fails model att PM
  like INDI (b80323e0a2). P8.3.d note PID_TUNING_RESULTS.md (994adc8160). P8.3.e added (z bp, rate s2-3).
  Gate progress: none (gates frozen for tuning; plan leaves P8.3.c, P8.3.d DONE).
- S417 2026-12-10: P8.3.f PID z re-tune done (Z_P 0.8, Z_VP 6, z bp PM 51.8-53.0 s1-3, 73f29e7fee); P8.3 complete; WAIT_OWNER on Q59. Gate progress: P8.3.f (PID reference z break point now PM >= 45).
- S418 2026-12-10 (STATE trim): P8.3 history moved from STATE: P8.3.a rate cells PM 51.5-54.0, GM 7.3-7.9; P8.3.b outer set model-only; P8.3.c harness 26ececddd7, pre-test PRETEST.md, LEMNISCATE_GAP.md -> D-P83-ATTP att P 12 XY 0.8/3.0; scorer --c-source pid af1d777f46 + 82ad98bf4d, key 2 AGREES 06f0cca92b; att-12 pre-test 2bfefebf16; campaign block 1 644bcd1e58 (xy bp PM 48.6-49.8 Tp 20; lemniscate 0.51 vs INDI 0.21; held-out 2.2-3.1x INDI); SENS b80323e0a2; P8.3.d 994adc8160; P8.3.e GAPS 0b322d7097; P8.3.f ZRETUNE 73f29e7fee (PID hover z_rms 0.056 single seed, bound: report single-seed). P8.2.d sets A/B (GAIN_DESIGN.md), e1-e4 in TUNING_RESULTS.md. Route check 100 (S415). Gate progress: none (bookkeeping).
- S418 2026-12-10: Q59 closed (owner answer A). Full text:

## Q59 (2026-12-10, S412): INDI tuning targets not all met after ~32 flights: which gain set to freeze?
Context (design/tuning/TUNING_RESULTS.md e2-e4, SENS_MARGINS.md, GAIN_DESIGN.md):
- Set B (MC_INDI_ROLL_P = PITCH_P 10, XY_P 0.6, XY_VP 2.4; rate K 8.5, z gains unchanged) raises the measured xy
  accel-loop PM from 30.5-33.9 deg (frozen) to 48.9-51.5 deg, GM 8.9 dB, crossover 0.38-0.41 Hz.
- Lemniscate training and held-out: horizontal RMS equal or better (ratio 0.91-1.01), no overfitting; feed-forward
  carries ~90 % of the acceleration. +-20 % flights: smooth, no cliff.
- Not met: (1) "hold margins at +-20 %": the xy loop holds them at every point, but the attitude loop (model only,
  not a measured break point) is 46.5 deg at att P 10 (44 after the model bias) and 42 at att P 12. Lowering att P
  fixes it but drops the xy PM below 45 at -20 %. No att P satisfies both loops at +-20 % (structural trade-off).
  (2) Velocity step 2 m/s settles slower than the frozen gains (0.93 vs 0.49 s, overshoot 6 vs 4 %, z dip 9-12 cm).
- Flight budget of step 2 used (about 32 of ~30).
Options:
- A (recommended): att P 9 / XY_P 0.6 / XY_VP 2.4, the balance point (model: both loops >= 45 nominal even with
  the 4 deg bias; +20 % att P fails the attitude loop). About 6 confirming flights (xy break points 3 seeds at Tp 20,
  vel step, H1), then freeze. Report states the +-20 % shortfall and the vel-step settle regression as limits.
- B: freeze set B as flown (no more flights); same limits, attitude PM 46.5 model nominal, at the limit after bias.
- C: B or A plus up to ~12 more flights to find the vel-step settle cause (XY_P 0.6 vs 1.2 suspected) before freezing.
Meanwhile: step 3 (tuned PID reference, P8.3), which does not depend on this answer. Blocking: the INDI freeze and
steps 4-5 only; not blocking P8.3.

### Owner answer Q59 (2026-12-10): A, with a log diagnosis of the vel-step first (act on it at the next launch)
Why A and not B: B's attitude loop is 46.5 deg model nominal, 44.0 / 42.5 after the 2.5 / 4 deg bias, i.e. below 45
at nominal gains, not only at +-20 %. att P 9 passes both loops nominal at both biases (att 46.6 / 45.1). The +-20 %
margin shortfall is structural (att P trade-off): report it as a limit, do not loosen the criterion.
Vel-step finding (owner check of the e3 logs, build/p82e3_training/vstep_s{1,2} and p6_refly_frozen_s337
indi_offb_vel_step_s{1,2}; script results/p82e3_training/settle_bands.py):
- The B regression is a stall, not an overshoot: vx holds at ~1.81-1.82 m/s (91 %) from 0.5 to 0.8 s, then creeps to
  2.0 by ~1.2 s. Frozen gains reach 2.01-2.04 by 0.6-0.7 s (true overshoot ~1.5-2 %). The stall coincides with B's
  9-12 cm altitude dip (frozen: 6-7 cm up). Shape does not fit "XY_P too low" well; tilt/thrust coupling is the
  first suspect. Unverified.
- The track_metrics.py "overshoot" (6.0/5.7 % B, 3.4/4.4 % frozen) is the peak at ~4.9 s, just before the setpoint
  returns to 0, on both stacks: not step overshoot. Scorer defect, reason (iv); fix for both stacks (overshoot over a
  window that ends before the step-down) and record per the amendment rules.
- Settle 0.93 s is real (still 0.84 s with a 7 % band).
Do, in order:
1. No flight: diagnose the stall from the existing e3 logs (accel setpoint vs achieved x and z, ff/fb split, collective
   and tilt saturation or limiting, timing of the z dip vs the plateau). Fix the overshoot window, re-score B and
   frozen. Short note in TUNING_RESULTS.md (e5).
2. Fly the A confirmation on att P 9 / XY_P 0.6 / XY_VP 2.4, about 6 flights: xy break points 3 seeds at Tp 20,
   vel step 2 m/s seeds 1-2, H1.
3. Only if step 1 names a cause (XY_P or a thrust-path item) and the att P 9 vel step still stalls: at most 4 extra
   flights to test it. No open-ended search; option C's 12-flight budget is not granted.
4. Freeze the result. The report states as limits: the +-20 % margin shortfall (structural) and any vel-step settle
   regression that remains.
P8.3 (tuned PID) continues in parallel; it does not depend on this answer.

- S419: P8.2.f step 1 (vel-step stall: small P command + 1.4 deg attitude undershoot, no limit; overshoot window fixed, key 2 pending) and step 2 (set F 8 flights, xy PM 48.4-52.8) done. Gate progress: P8.2.f steps 1-2 (tuning evidence for G2.ACCEL xy / vel step).
- S420 2026-12-10: route check 100 (step 3 kept, Q59 condition holds); window fix key 2 AGREES; PLAN P8.2.f1, f2 DONE. Gate progress: P8.2.f1, P8.2.f2 leaves verified.
- S421 2026-12-10: P8.2.f step 3 (XY_VP 2.88 removes the vel-step plateau, PM 48/GM 7.3 one seed; not adopted, +20 % sensitivity of F held); freeze D-FREEZE-8bd32ce9 (set F via 4040 defaults, ZFIX MINORs 1+3 closed with break-checked tests, 206 unit tests pass), pr/indi-control pushed; P8.2 DONE; P8.4.a pre-test done (INDI h_rms 0.19 vs tuned PID 0.41 m on H1), A-74 opened. Gate progress: P8.2.f3 freeze declared (tuning closed), P8.4.a leaf verified.
- S425 2026-12-11: pre-test s1 metrics committed; route check 101 (path holds, leaves b/c close per cell group); detached serial loop over CAMPAIGN.txt started. Gate progress: none (P8.4.b/c runs in flight, CPU only).
- S426 2026-12-11: P8.4.b/c campaign 53/53 summarized (6e21057862), P8.4.d comparison note (b87b5d3681): INDI h_rms 0.33-0.60 of tuned PID in every tracking/wind/payload cell, PID lower vstep overshoot and tilt_max; P8.5 plan (6e911bc403), D-P85-NOREUSE, P8.5.a pre-test 3/3 (83dd8e85b8), detached loop over 126 gate runs. Gate progress: P8.4 DONE (b, c, d leaves verified), P8.5.a DONE.
- S427 2026-12-11: P8.5 loop alive (7/126 runs at 02:43, ~45 s/run); nothing to score, session ended to save budget. Gate progress: none (P8.5 runs in flight, CPU only).
- S428 2026-12-11: P8.5.b G2 INDI scored (RATE 15/15, xy 7/7 PM >= 49.6, z 3/4 + s2 INVALID xcheck, STEP_RP 0/6 overshoot 16 %, YAW 3/3; rate holes indi_control_status only, D-AUTO-C-P85HOLES); P8.5.c G4 18/18 both rows (cruise chatter stated limit); D-AMEND-G52-XYBAND decided before re-score, both keys changed (d48e90c8ff), reason (i) shown by calm hover 0.04-0.07 m; P8.5.d INDI G5.2/3M/3H/5 all pass both keys. PID loop 86/126 at 04:37. Gate progress: P8.5.b, P8.5.c, P8.5.d DONE (G2/G4/G5 INDI rows scored on the new freeze).
- S429 2026-12-11: P8.5 loop finished (126 runs); P8.5.e PID scored (results/p85_g2_pid, p85_g5_pid); P8.5.f verdicts results/p85_verdicts/VERDICTS.md (INDI 9/11 PASSED; G2.ACCEL z NOT PASSED as written D-AUTO-C-P85ACCELZ; STEP_RP NOT PASSED overshoot 16 %, no amendment D-P85-STEPRP-NOAMEND); P8 38/38; Q60 v3 scope asked; DONE created. Gate progress: G2.ACCEL xy and G5.2 PASSED on new tuning, all step-5 rows have verdicts.
- S430 2026-12-12: directive 2026-12-12 items 1-2 done: G5.11 removed (records), G2.STEP_RP shaped flown 8, NOT PASSED (overshoot 15-25 %, A-75); G3 item 1 (4/4 F) and items 2+5 classified from logs. Gate progress: G2.STEP_RP verdict on the new definition; G5.11 removed; G3 classification items 1, 2, 5.
- S431 2026-12-12: G3 item 4 classified (ITEM4.md: 18 L/T(ii) GNSS-delay mismatch, PID60 60/60 fail, 14 counted after Q35 C guard; draw 100 F); Q62 G3 checkpoint asked (fixes F1-F5, amendments T1-T3, item 4 options, re-fly plan); P9.3 DONE; DONE + WAIT_OWNER created per directive. Gate progress: G3 classification complete (items 1, 2, 4, 5), checkpoint question asked.
- S432 2026-12-12: Q60 B, Q61 A, Q62 answers recorded, PLAN P9.4-P9.9; P9.4 G2.ACCEL z scorer amended (key 1 39ce3f13c2, key 2 AGREES WITH MINORS), re-scored: INDI 4/4 PASSED, PID 3/3; F1 fix 6a129c5d4b on pr/indi-control (unit tests break-checked), probe and key 2 running. Gate progress: G2.ACCEL z PASSED (was NOT PASSED as written); G3 fix F1 coded.
- S432 (end): F1 key 2 AGREES WITH MINORS (45cf025667), fix probe draws 70/103 no LOC (f79767e9ea; tilt 3.9/39.7 deg vs 136/99). Gate progress: G3 item 1 M1 fix shown on logs (probe).
- S433: F2 coded (8f56fd4240 keep gains/offset over a <10 s stock exit; 2ca437a08a tilt 20 deg / rate 1 rad/s bound in readiness while inactive, after orchestrator found the entry-gate version left no controller output), F1 key-2 MINORs closed (5aa6f56fb0); F3 trace: no confirmed path, one t_f-filter probe allowed (D-P95-F3). Gate progress: G3 item 1 M2 fix coded (unflown), item 2 2 Hz mode traced (no fix yet).
- S434 2026-12-12: F2 second key AGREES WITH MINORS (results/p95_f2/F2_KEY2.md); MAJOR M1 pre-existing (entry refusal after commander switch -> no output) to decide before freeze; budget end before probes. Gate progress: G3 F2 fix keyed (P9.5.F2 key 2).
- S436 2026-12-12: F5 finished (51552f0957, MC_INDI_XY_VI_Z 0.2, 18 break-checks), key 2 AGREES WITH MINORS, merged into pr/indi-control; F3 probe t_f filter 1.08x only -> 2 Hz mode stated limit; F5 probe: 5-2 offset NOT removed on 18/100/113 (item 5 fails, lower peaks; item 2 new fails 100/113). Gate progress: G3 F3 closed as stated limit, F5 keyed but probe fails item 5 (diagnosis next).
- S437 2026-12-12: P9.5.F5d diagnosis (results/p95_f5/DIAG.md): F5 integral works, clamp 1.0 binds (floor 0.30 m draw 100), item 5 fails on the onset peak (PROBE 'never' was a scorer misreading), item 2 = 2 Hz mode; D-P95-F5D: clamp 2.0 (P9.5.F5b), peaks to F4. Gate progress: G3 item 5 cause shown on log for 18/100/113 (P9.5.F5d DONE).
- S438 (2026-12-12): P9.5.F5b coded: F5 xy velocity-integral clamp 1.0 -> 2.0 m/s^2 (pr/indi-control ba446c3aa1, gain unchanged, PositionLoop 60/60, break-check 3 fail at 1.0, SITL 3d97667b); key 2 + probe draw 100 next. Gate progress: G3 item 5/item 4 (draw 100 clamp floor) fix coded, not yet probed.
- S439 2026-12-12: F5b key 2 AGREES WITH MINORS; draw 100 probe floor removed (gust event passes, onset still fails item 5); F4 GAIN_TC 0.1 -22 % onset peak, item 5 A still fails -> stated limit D-P95-F4; freeze D-FREEZE-ba446c3a declared (A-71 closed); P9.6 T1-T3 SPEC + key 1 (T2 tilt settledness D-P96-T2-TILT). Gate progress: G3 fixes frozen (P9.5, P9.7 DONE), G3 scorer amendments key 1 coded.
- S440 2026-12-12: P9.6.K2 key-2 T1-T3 scorer done, keys agree on 7 draws (D-P96-K2-SKIPTOL); P9.8 pre-test draws 0/58/13 fly on 3d97667b (58 item 1 now PASS); INDI B150 re-fly launched detached (results/p98_refly). Gate progress: G3 T1-T3 scorer second-keyed; G3 re-fly started.
- S441 2026-12-13: key-1 one-sample skip tolerance per D-P96-K2-SKIPTOL (1d88ed437c, break-checked, sanity draws 75/26/10 verdicts unchanged); g3p6_final_score.sh --pre-q62/--src (7914a2f8e3, draw 10 matches both READMEs); P9.6.RS re-score of old B150+PID60 launched detached; B150 re-fly at 88/150. Gate progress: G3 T1-T3 keys aligned, re-score running, re-fly 88/150.
- S442 2026-12-13: GATES "Owner amendment 2026-12-12 G3 T1-T3" written from SPEC.md (T3 sentence fixed, skip tolerance stated); B150 re-fly at 88/150 and P9.6.RS re-score still running detached, nothing else unblocked. Gate progress: G3 T1-T3 amendment recorded in GATES.
- S443 2026-12-13: route check 100 (design/route_check_100.md), cuts in STATE E; P9.8 split into leaves, P9.6.K1t recorded DONE; B150 re-fly 89/150 and RS running detached. Gate progress: none (G3 re-fly and re-score in progress on CPU, P9.6.K1t leaf verified).
- S444 2026-12-13: P9.6.RS DONE (RS_SUMMARY.md: keys agree on NEW rules; B150 item 2 19->13, item 5 21->17, items 1/4 unchanged 4/19; PID60 item 2 1->0, item 4 60/60); P9.8.R row list (ROWS_8BD32CE9.md, 62 re-fly flights, 2 candidate skips). Gate progress: G3 T1-T3 re-score of old logs done both keys (P9.6 closed).
- S444: P9.8.R driver check: F5 integral on the path of every 8bd32ce9 row -> all re-flown (~80 + STEP_RP 9). Gate progress: G2/G4/G5 re-fly scope fixed (P9.8.R sized).
- S445 2026-12-13: B150 INDI re-fly at 112/150; P9.8.P PID loop on draws 0-149 queued behind it (pid_loop.sh, D-P98P-PID150). Gate progress: G3 re-fly, PID reference queued (CPU).
- S445: report v3 outline (report/v3/OUTLINE.md; 1 chapter READY, 6 wait G3/re-fly, 4 NEW-TEXT). Gate progress: none (report prep while G3 flies).
S446 status check: INDI B150 at 126/150, PID loop waiting; no owner answer pending. Gate progress: none (G3 B150 flying, scoring waits for status DONE)
- S447 2026-12-13: route check 101 (design/route_check_101.md): blocker is wall clock (B150 126/150), cut status-only sessions; next session scores the INDI half (P9.8.S). Gate progress: none (G3 B150 flying, CPU only)
- S448 2026-12-13: B150 INDI re-fly at 127/150 (loop alive); route check request answered by route check 101, nothing cut. Gate progress: none (G3 B150 still flying, CPU-bound).
- S450 (2026-12-13): INDI B150 re-fly done (150 draws, rc 1 on 75 76 143), P9.8.I DONE, P9.8.S ACTIVE, scoring of the INDI half launched; PID half at draw 21/150. Gate progress: G3 re-fly INDI half flown (P9.8.I verified DONE).
- S451 2026-12-13 03:38Z: check only. INDI B150 scoring (pid 2570660) running 1.5 min, no summary yet; PID loop at draw 21/150 (status_pid.txt dirty while it flies, allowed). No agent launched ($1 cap, nothing to score). Gate progress: none (waiting on CPU: P9.8.S scoring, P9.8.P PID flights).
- S452 2026-12-13: status check: PID B150 loop at draw 23/150 (inline post-scorer lacks scipy, final scorer re-scores), INDI scoring running. Gate progress: none (G3 re-fly CPU time only).
- S453 2026-12-13 03:41Z: route check 109 (orchestrator, CPU-bound: INDI B150 scorer pid 2570660 running, PID loop at draw 22/150); rule: next session ends at once unless SCORE_SUMMARY_INDI.md exists or the scorer died. Gate progress: none (G3 re-fly scoring and PID flights, CPU time only).
- S454 2026-12-13: INDI B150 re-fly scored (SCORE_SUMMARY_INDI.md, SCORES_INDI.md): item 1 0 fail (was 4), item 2 34 (was 19), item 4 9 (was 19), item 5 15 (was 21); 75/76/143 unscored rc 1; route check 109 kept (CPU-bound, PID half at 66/150). Gate progress: G3 INDI half scored both keys, item 1 LOC fixed.
- S455 (2026-12-13) STATE trim: moved from STATE.md: S429 final summary (P8 38/38, INDI 9/11 step-5 rows, PRs #2/#3, report v2 PDF); P9.4 G2.ACCEL z PASSED 4/4 (D-P94-G2ACCELZ-VERDICT); P9.5/P9.7 freeze D-FREEZE-ba446c3a (ba446c3aa1, F3/F4 stated limits); P9.6 re-score DONE; route check 100 cuts (A-75, F-fix MINORs, A-4/6/34/35 parked until after G3 verdict); P9.8.R row list DONE S444 (re-fly all ~80 rows of 8bd32ce9, results/p98_refly/ROWS_8BD32CE9.md); P9.8 pre-test S440; P9.8.I DONE S450; S454 SCORES_INDI.md. Route check: 109 (S453) stands, blocker PID half CPU time (draw 68/150 at 05:43Z), no cut. rc 1 draws 75/76/143 classified as INDI entry refusals (A-76, no LOC). Gate progress: G3 P9.8.S, 3 unscored INDI draws classified (A-76); PID half still flying.
- S456 (2026-12-13) route check (supervisor 5-session rule): P9.8.P PID half at draw 69/150, ETA ~09:30Z; blocker is CPU time, no cut; PR #2/#3 no comments. Gate progress: none (waiting on G3 PID reference half).
- S457 (2026-12-13) route check (supervisor 6-session rule): PID half at draw 70/150 at 05:50Z, ETA ~09:30Z; blocker CPU time; scope cut: no token work until it ends. Gate progress: none (waiting on G3 PID reference half).
- S458 2026-12-13: route check repeated (7 sessions without a DONE leaf): blocker is still the PID half of P9.8.P flying (draw 113/150 at 07:47Z, ETA ~09:30Z); no cut beyond S457, session ended at once. Gate progress: none (waiting on CPU: PID half of the G3 re-fly).
- 2026-12-13 S459: route check (8 sessions without a DONE leaf): blocker is CPU wall-clock only, PID half at draw 113/150 (ETA ~09:30Z), no cut beyond S455-S458; status_pid.txt left dirty (running flight). Gate progress: none (waiting on PID half of P9.8.P).
- 2026-12-13 S460: route check (9 sessions without a DONE leaf): blocker is CPU wall-clock only, PID half at draw 114/150 (ETA ~09:30Z), no cut beyond S456; status_pid.txt dirty while the loop runs. Gate progress: none (waiting on PID half of P9.8.P).
- 2026-12-13 S461: route check (10 sessions without a DONE leaf): same answer as S456-S460, blocker is CPU wall-clock only, PID half at draw 114/150 (ETA ~09:30Z), no further cut; status_pid.txt dirty while the loop runs. Gate progress: none (waiting on PID half of P9.8.P).
- 2026-12-13 S462 07:53Z: route check, PID half at draw 114/150 (ETA ~09:30Z), status_pid.txt dirty while flying, session ended per scope cut. Gate progress: none (P9.8.P CPU wall-clock, PID half flying).
- 2026-12-13 S463 10:55Z: route check (12 sessions w/o DONE leaf): blocker was PID-half wall-clock, now ended; P9.8.P DONE (status_pid.txt 150/150); PID scorer relaunched detached (first run died as agent child). Gate progress: G3 P9.8.P PID reference flown and verified (PLAN leaf DONE); scoring running.
- S464 2026-12-13: PID scorer finished (11:16), SCORES_PID.md (a105cf0a0a); G3 re-fly verdict NOT PASSED (items 2 33 INDI-only, 3 draw 123, 5 14 INDI-only; item 1 0 LOC; item 4 9 shared, PID 150/150); P9.8.S DONE. Gate progress: G3 verdict declared on the re-fly (NOT PASSED).
- S465 2026-12-13: Q35 C guard applied to the 9 shared G3 item-4 draws (0 counted, results/p98_refly/ITEM4_Q35C.md); owner digest line for the S464 G3 verdict; budget too small for P9.8.R. Gate progress: G3 item 4 scored under the Q35 C guard (0 counted); G3 verdict unchanged, NOT PASSED.
- S466 (2026-12-13): P9.8.R split into R1-R5 (PLAN.tsv); R1 G5 re-fly (33 flights, SITL 3d97667b) handed to a detached batch, results/p98_refly/g5_refly/. Gate progress: none (re-fly in flight, no row scored).
- S467 (2026-12-13): startup check only, low cap ($1.03): R1 G5 batch alive (2/33 rc 0, cell 3 flying), no agent launched, scoring waits for DONE. Gate progress: none (R1 batch still flying; second none in a row, next session cuts scope first or scores R1 if DONE).
- S468 (2026-12-13): route check 100 written by the orchestrator (blocker = R1 wall-clock flight time; R5 optional; no progress-check sessions while R1 flies). R1 3/33 rc 0 at 12:04Z. Gate progress: none (R1 G5 batch still flying, 3/33; scope cut written in STATE per route check 100).
- S469 (2026-12-13): startup check only: R1 G5 batch alive, 4/33 rc 0 (cell 5 vstep_indi_s1 flying); supervisor route-check request answered by route check 100 (S468, same blocker); no agent launched. Gate progress: none (R1 G5 batch still flying, 4/33; scope already cut per route check 100).
- S470 (2026-12-13): R1 G5 batch done 33/33 rc 0, scored with the existing keyed scorers: G5.2, G5.3M, G5.3H 3/3 and G5.5 24/24 PASS both keys on freeze ba446c3a (P9.8.R1 DONE); A-77 vel-step vx offset 0.12 m/s under the 0.2 limit; R2+R4+R3 (G2.ACCEL, G2.RATE, STEP_YAW, G4) launched as one detached batch results/p98_refly/g2g4_refly. report v3 tree report/pdf_v3 + design text ch 4, 5, 10, A (P9.9.1 DONE). Gate progress: P9.8.R1 (G5 rows on the new freeze) DONE, 33/33 PASS; P9.9.1 DONE; v3 G3 ch 7 text and appendix B/C written.
- S472 (2026-12-13): G2/G4 batch DONE 47/47; R3 G4 18/18 PASS both keys (hover_quiet_s2 re-flown, A-80 rc 0 on RunError); R2 G2.ACCEL 11/11 PASS (x_amp2.0_s1 re-fly PM 48.4, A-79); R4 STEP_YAW 3/3, rate 15/15 on deciding flights but roll_400hz_s1 loaded 44.87 vs quiet 45.84 (orchestrator ran a scorer beside flights; D-P98-QUIET-REFLY) -> Q63 v3 checkpoint asked, WAIT_OWNER. Gate progress: G2.ACCEL, G4 rows re-scored PASS on ba446c3a; G2.RATE scored, verdict waits Q63.

- S473 2026-12-13: Q63 closed (owner: q1 A quiet flight counts, G2.RATE PASSED 15/15 on ba446c3a; q2 A fly R5; q3 A v3 scope as listed, v3 writing unblocked). Entry text:
  > ## Q63 (S472, 2026-12-13): v3 checkpoint (directive 2026-12-13 item 3). BLOCKING report v3 and the G2.RATE verdict.
  > Owner answer 2026-12-13 (Q63 closed; this is the owner approval for P9.9 required by the 2026-12-13 directive):
  > - Question 1: **A**. Count the quiet flight: G2.RATE PASSED 15/15; the loaded value (44.87/44.89) and host-load
  >   sensitivity ~0.4-1 deg stated as a G1 limit.
  > - Question 2: **A**. Fly R5 (STEP_RP re-fly on ba446c3a, reported only) before the v3 G2 chapter.
  > - Question 3: **A**. v3 scope as listed (ch 2 keeps the P8.4 numbers, freeze 0986b4b7 named, not re-flown); directive item 8
  >   review economy. v3 writing is unblocked.
  > Context: P9.8.R1-R4 are flown and scored on freeze ba446c3a (SITL 3d97667b), keyed scorers unchanged, no limit changed
  > (GATES "G2/G4 re-fly on freeze ba446c3a"). Results that go into v3:
  > - G3: NOT PASSED as flown (S464): items 2 (33 draws), 3 (draw 123), 5 (14) INDI-only; item 1 0 LOC (4 on the old freeze);
  >   item 4 0 counted (9 draws shared with PID, PID fails 150/150; Q35 C guard, ITEM4_Q35C.md). Draws 75/76/143 refused entry (A-76).
  > - R1 G5.2, G5.3M, G5.3H, G5.5: 33/33 PASS both keys (A-77: vel-step vx offset 0.12 m/s, under 0.2).
  > - R2 G2.ACCEL z 4/4, xy 7/7 PASS. R3 G4 PROFILES 18/18, CHATTER 18/18 (cruise stated limit). R4 STEP_YAW 3/3.
  > - R4 G2.RATE: 14/15 cells PASS (PM 45.2-45.9). roll_400hz_s1 was flown beside a scorer container (my error): PM 44.87/44.89,
  >   log drop 394 ms; its quiet re-fly gives 45.84/45.86 (S471 flight, invalid holes: 45.19). The other three loaded cells
  >   rose 0.4-0.5 deg when flown alone. Tuned PID same cell 49.5. D-P98-QUIET-REFLY.
  > - G2.STEP_RP NOT PASSED (shaped, P9.1, freeze 8bd32ce9). R5 (its re-fly on ba446c3a, 9 flights, reported only) not flown.
  > Question 1, G2.RATE roll_400hz_s1: A count the quiet flight (G2.RATE PASSED 15/15, loaded value and host-load
  >   sensitivity ~0.4-1 deg stated as a G1 limit); B count the loaded flight (G2.RATE NOT PASSED, 44.87 < 45).
  >   Recommendation A: the loaded flight has a shown set-up fault (log drop, CPU contention); the rule was fixed before the
  >   quiet result was known. Either way v3 says the rate PM sits within 1 deg of the limit by design (K 8.5, D-OWNER-K-RESPONSIVE).
  > Question 2, R5: A fly it (~10 min CPU, one haiku agent, ~$0.3) so every v3 G2 number is on ba446c3a; B skip, v3 cites the
  >   8bd32ce9 STEP_RP numbers with the freeze named. Recommendation A.
  > Question 3, v3 scope and plan (report/v3/OUTLINE.md, results-first): ch 1 summary table (one line per row, limit, INDI,
  >   PID, verdict), 2 INDI vs tuned PID (P8.4 numbers, freeze 0986b4b7, kept with the era named, not re-flown), 3-5 design
  >   (ch 4/5 done S470: F1, F2, z fix, F5), 6 G2, 7 G3 (draft S470, re-checked), 8 G4/G5/N, 9 limits (G3 F3/F4, STEP_RP, ACCEL
  >   PM, A-77, host-load limit), 10 bring-up (done S470), 11 conclusion, appendix history/errata/traceability; docs/en page
  >   updated for entry bounds and new parameters. Done: P9.9.1. Left: P9.9.2 ch 6-8, P9.9.3 ch 1/9/11/appendix, P9.9.4 one
  >   sonnet tech review + one fix pass + BLOCKER/MAJOR re-check + PDF (directive item 8 economy).
  >   Options: A as listed (recommended); B also re-fly the ch 2 comparison on ba446c3a (~60 flights, +1 session).
  > Cost: A about 3 sessions, $15-18 total; B about 4 sessions, $20-24.
  > Meanwhile: nothing (v3 is the only work left). Blocked: yes, WAIT_OWNER created.
- S473 2026-12-13: Q63 acted on (G2.RATE PASSED 15/15 ba446c3a, P9.8.R4 DONE); R5 STEP_RP re-fly 0/8 both keys (reported only, P9.8.R5 DONE); v3 07_validation G2, G4, G5 (R1 rows) text written; gap found: G5.7-G5.9/N1-N5 last flown S373 -> P9.8.R6 (D-P98-R6), haiku re-fly started. Gate progress: G2.RATE verdict PASSED on ba446c3a; G2.STEP_RP re-fly scored (verdict unchanged).
- S475 2026-12-13: P9.8.R6 re-fly finished (39/39 valid; G5.7, G5.8 rc/link (Q48), G5.9K key 1, G5.9R, N1-N5 all pass on freeze ba446c3a; G5.9K key 2 not computed, v1 topic), scored, v3 ch 7/8 text updated, P9.9.2 DONE; A-81 N1 time to rest 4.9-5.2 s vs 3.5-3.7 s. Gate progress: P6.G5 rows G5.7-G5.9/N1-N5 re-flown and scored on the final freeze (all pass).
- S476 (2026-12-13): P9.9.3 DONE (v3 00/01/10 on ba446c3a, 07 row count 22/19/2/1); P9.9.4 review (1 B/3 M/6 m) + fix pass (ch 6 margins on ba446c3a), PDF 75 pp; re-check and g2_margins figure left. Gate progress: G8 report v3 summary/conclusion and ch 6 brought to final freeze numbers (no gate row state change).
- S477 (2026-12-13): P9.9.4 done: fresh re-check of v3 review fixes (items 1-4 OK, GM range fixed, G3 row INDI counts), figs g2_margins/g4_profiles regenerated on ba446c3a (bench/report_figs_v3), docs page updated on pr/indi-control (c797ef03d4, docs only), PDF 75 pp clean; P9.8, P9.9 DONE; GATES G5/N re-fly record, GATE_STATUS v3.* rows; Q64 (push PR #3, project end/G6 outlook) asked, WAIT_OWNER. Gate progress: G8 report v3 done; G2/G3/G4/G5 final-freeze rows recorded in GATE_STATUS.
- Q64 closed (owner 2026-12-14): q1 A (owner pushed origin/pr/indi-control 8bd32ce9b5 -> c797ef03d4; do not touch PR branches while reviews wait); q2 A (G6 outlook not flown, sentence added to v3 ch 10 S478; DONE deferred until the 2026-12-14 figures directive). Question text: git show 062dbbaa14:indi_flight/QUESTIONS.md, lines 127-147.
- S478 (2026-12-14): Q64 closed (A/A, ch 10 G6-outlook sentence); figures directive: plan FIG_PLAN_S478 (D-P10-FIGDATA freeze-binary data only), 8 new figures in v3 (G3 paired INDI vs stock PID: median horizontal RMS 0.245 vs 0.782 m on 119 scored draws, 31 INDI unscored shown; F13 step, F14 chatter), PDF 82 pp; 30 figure-only flights M1/M1b/M2/M3 running. Gate progress: none (figure-only work under the owner directive; no gate row changes)
- S479: P10.3 flights 30/30 committed; P10.4 F08-F11 (dbb8f43cc8); P10.5 part 2 inserted, PDF 87 pp (c298327bb9). Gate progress: none (report v3 figures, owner directive 2026-12-14; no gate row moves).
- S479: P10.6 review of v3 figures (REVIEW_FIGS_S479.md, 0B/3M/6m); A-82 PID vstep oddity bounded; fix pass next. Gate progress: none (report v3 figures per owner directive 2026-12-14).
- S480 (2026-12-15): P10.6 fix pass (3 MAJOR + 6 MINOR, re-check MAJOR 1-3 FIXED, f60e239878), P10.7 Q65 filed (12 figures), P10 DONE; PR #3 directive filed, PLAN P11 opened. Gate progress: v3.REPORT figures complete (no verdict change).
- S481 (2026-12-15): P11.1 PR #3 review checked by tracing code (3 sonnet agents): 39 items, 31 CONFIRMED, 8 PARTLY, 0 WRONG (design/PR3_REVIEW_CHECK.tsv); P11.2 fix plan C1-C9 (design/PR3_FIX_PLAN.md); Q66 blocking, WAIT_OWNER. Gate progress: none (owner directive work: PR #3 review, no gate row in scope).
- S482 (2026-12-15): Q66 closed (owner 1 A, 2 A with guardrails: one re-tune on 4040 if set F fails G2 after C1/C2, 3 A v4 replaces v3; D-OWNER-Q66). Q65 closed (seen, no change; no more v3 figure polish). PLAN P11 DONE, P12 opened (C1-C9, keys, margins, freeze, re-fly, v4). D-PR3-C1 spec written; C1 coder launched on pr/indi-control.
- S483: C2 finished 559856b9ab (resume of cut S482 coder), key 2 AGREE WITH MINORS (MAJOR F1 -> D-PR3-C2F, fixed bac581dccc); P12.M pre-test FLIES 3/3 on 559856b9ab (roll 800 Hz PM 51.6). Gate progress: none (PR #3 fix work P12, gates re-flown after the new freeze).
- S485 (2026-12-15): P12 C3 ae07ae5f55, C4 f90b26eabe, C5 90afa574f0 on pr/indi-control (343 gtest + PosLoop 65, break-checked), C2FT 5c4aae6472; specs D-PR3-C4/C5; C35K key AGREE WITH MINORS (0 BLOCKER/MAJOR, M1-M4 -> C8); D-PR3-C6 spec from a drafted item list. Gate progress: none (PR #3 law fixes C1-C5 complete; gates re-flown after the new freeze).
- S486 (2026-12-15): C6 commit 1 e98c5dc171 (entry before setpoint takeover, landed/bound in enterMode, gyro dt, now after copies, O(1) settle reset; 353 gtest); C7 spec + D-PR3-C7; x500 G1/G2 derived from SDF (936f586c88, 5-inch cross-check 0.15 %). Gate progress: none (P12 PR #3 fixes, pre-freeze code work toward re-fly of G2-G5).
- S487: P12 C6 commits 2-3 coded (287b5c81cf, 1131d8eae5) and C6 keyed AGREE WITH MINORS over the three commits (results/p12_pr3/C6_KEY2.md). Gate progress: none (PR #3 fix series, P12.C6B/C6C/C6K leaves; gates re-fly after freeze).
- S488 (2026-12-15): P12 C7 parameters coded in four commits on pr/indi-control (71e4d09b4a text/reboot, 79eeb5f535 delays in s, cb0e139be4 stock limits + latched hover estimate, f9875a4e85 x500 G1/G2 defaults with 5-inch pinned in 4040) and keyed AGREE WITH MINORS (C7_KEY2.md); D-PR3-C7-U, D-PR3-C7-ACT; C7F 40086e7b9d + C7G 24ca6854a8 (mean gyro period seeded from IMU_GYRO_RATEMAX). Gate progress: none (PR #3 fix series P12.C7A-D/C7K leaves; gates re-fly after freeze).
- S489 (2026-12-15): STATE trim; P12 C1-C7 task history moved here (details in PLAN.tsv P12.* notes and results/p12_pr3/*). Kept in STATE: C8/C9 routing of key minors, pre-test checklist.
- S489 (2026-12-15): P12 C8 coded on pr/indi-control: C8N neutral cleanup 15e226b631 (681/683 functions identical), C8B spec ruled tests-only (all logic minors ACCEPTED, D-PR3-C8), C8B tests 98c8dd0cef + a967fe5a05 (420 gtest), C8D dead accel paths f2a8c2d12f; A-83 opened (base/torque mismatch after reset or cutoff change). Gate progress: none (P12 PR #3 fix series, pre-freeze; gates re-fly after freeze).
- S491 (2026-12-15): P12.PT SITL pre-test PASS on 95a591312a (PT_S490.md, 8 steps: 4040 flights, param diff, kill/re-arm, in-air kill release, GPS loss, x500 docs example, entry transient). Gate progress: none (P12 pre-freeze pre-test; gates re-fly after the freeze).
- S492 (2026-12-16): P12.FZ freeze D-FREEZE-95a59131 (pr/indi-control 95a591312a, binary sha 733fdd59, stock zero diff, F-10 grep 0 ids); P12.RF split into 6 leaves; G2 accel/rate/yaw-step + G4 47-flight batch started (results/p12_refly/g2g4, pre-test cell rc 0), WAIT_BATCH. Gate progress: P12.FZ done; P12.RF.G2ACCEL/G2RATE/G4 flying (1/47).
- S493 (2026-12-16): G2/G4 re-fly on freeze 95a59131 scored: G2.RATE 15/15 (worst PM 49.9), G2.ACCEL z 4/4 xy 7/7 (worst PM 45.01), STEP_YAW 3/3, G4 18/18 -> v4 rows PASSED; A-84 opened (indi_control_status hole). Re-fly chain STEP_RP 8 + G5 R1 33 + R6 39 + G3 B150 150 launched (pid 3410215, pre-tests G5/G3 PASS both keys), WAIT_BATCH. Gate progress: v4.G2.RATE, v4.G2.ACCEL, v4.G2.STEP_YAW, v4.G4 PASSED.
- S494 (2026-12-16): chain s493 done. R6 stopped by its G7 check (params file ERPM_DLY/POS_DLY in old cycle units), filter fixed, R6 re-flown 39/39. STEP_RP NOT PASSED 0/6 both keys (as ba446c3a). G5 R1 33/33, R6 all computed rows (N2 9/9 after rule B D-AUTO-B-N2DUP, A-85 SITL IMU repeated stamp) -> v4.G5 PASSED. G3 B150: 48/150 INDI entry refused, 45 under eRPM dropout; cause C6 inactive 100 Hz poll + failed-frame discard in MeasuredRotor (RC1_CAUSE.md) -> Q67 blocking G3. Gate progress: v4.G2.STEP_RP NOT PASSED, v4.G5 PASSED, G3 cause found (Q67).
- S495 (2026-12-16): Q67 closed (owner A', D-OWNER-Q67; full text moved here from QUESTIONS): Context: the G3 B150 re-fly (150 draws, same samples as p98) flew 102 draws; on 48 INDI DO_SET_MODE was rejected (TEMPORARILY_REJECTED), so they never ran INDI (results/p12_refly/g3/RC1_CLASS.md). 3 are the entry rate bound (as on ... fix scope in DECISIONS.
- S495: digest entries seen by the owner 2026-12-16, none overturned, moved from QUESTIONS: F4 (GAIN_TC 0.2 kept, D-P95-F4), T2 reading, G3 ba446c3a NOT PASSED, rule B N2 D-AUTO-B-N2DUP.
- S495 (2026-12-16): Q67 A' implemented: bridge counter a3764f9dab (pr/indi-sim, cherry-picked 2504b1d44a), MeasuredRotor rule 7db450e039 + wrap test 84a820713c, keyed AGREE WITH MINORS; draw-3 probe enters INDI; D-FREEZE-84a82071 (binary 688d81b6); G3 B150 launched (results/p12_refly/g3_q67); R3P parts 1-2: only R6 N2 L affected. Gate progress: G3 (v4) fix frozen and B150 flying; G5 R3P parts 1-2 done.
- S498 (2026-12-17): R3F chain relaunched (died at S497 end after 2 flights; pid 222908). Report v4 started: PLAN_V4.md, D-R4-SCOPE (STEP_RP 6 cells on 688d81b6; illustration figures keep their freeze), pdf_v4 tree, ch 3-4 design (C1-C4, Q67), ch 7 G3 NOT PASSED text, ch 5 + ch 10, parameter appendix. Gate progress: none (no gate evidence changed; P12.R4 report v4 sections 1-5 drafted, R3F 10+/119 flights flying).
- S499: v4 G3 figures (8, on 84a82071) and history appendix section done; ch 6 draft launched; R3F chain flying (pid 222908). Gate progress: none (report v4 work only; gate rows wait for the R3F chain)
- S500 (2026-12-17): R3F chain (G2/G4 47, R1 33, R6 39 on 688d81b6) found DONE rc=0 at launch; status files committed. STATE trimmed (P12.RF S493-S499 history: G2RATE/ACCEL/G4 PASSED S493, STEP_RP 0/6 S494, v4.G5 PASSED S494 incl. D-AUTO-B-N2DUP, Q67 freeze 84a82071 S495, B150 NOT PASSED S497, R3P spot -> R3F full re-fly, chain relaunched S498 pid 222908, report v4 tasks 1-7 S498-S499).
- S500: R3F scored on freeze 84a82071: G2.ACCEL NOT PASSED (x_amp1.0_s3 PM 44.96, D-V4-G2ACCEL), G4 18/18, STEP_YAW 3/3, STEP_RP 0/6, R1 33/33, R6 all but N4 hole n1n4_fs1 (285 ms entry latency); G2.RATE pitch_400hz_s1 key-1 INVALID from logger dropout -> rule C re-fly (D-AUTO-C-G2RATE-P400S1). Gate progress: v4.G2.ACCEL, v4.G2.STEP_RP, v4.G4, v4.G2.STEP_YAW scored on the final freeze; v4.G2.RATE and v4.G5 one cell each left.
- S501 (2026-12-17): v4.G2.RATE pitch_400hz_s1 re-flown (rule C), valid, PM 51.14/51.15 both keys -> v4.G2.RATE PASSED 15/15; GATES R3F section written; N4 entry latency over 9 cells (R3F 1/9 over 250 ms, 285 max; 95a59131 0/9) -> Q68 blocking the v4.G5 N4 row. Gate progress: v4.G2.RATE PASSED; v4.G5 N4 latency measured, verdict on Q68.
- S502 (2026-12-17): report v4 task 8 done (ch 6/7 G2/G4/G5, B, summary, conclusion, traceability on 84a82071; figures g2_margins, g4_*, p10_vstep on R3F; N4/G5 text left [pending owner decision Q68]); R3F accel xcheck breaches classified (15/17 F5 class, 2 -> A-86); v4.G2.ATT NOT PASSED with the accel xy cells (S429 combined row); QUESTIONS.md Q68 block moved out of directive item 5; consistency review launched (report/v4/REVIEW_V4_S502.md). Gate progress: v4.G2.ATT NOT PASSED scored; v4.G2.ACCEL cell validity explained; report v4 (G8) numbers filled.
- S503 (2026-12-17): report v4 fix pass on REVIEW_V4_S502 (ch 06/07/08/C/01): 4 BLOCKER + 13 MAJOR closed, targeted re-check 17 closed, residuals fixed by orchestrator, PDF builds; appendix A check vs freeze 84a82071 launched. Q68 still open (G5/N4 text). Gate progress: G8 report v4 (consistency review findings closed; only Q68 text left).
- S504 (2026-12-17): Q68 answered B; one-session cause search INCONCLUSIVE (N4_CAUSE_Q68.md), no amendment. Gate progress: v4.G5 scored NOT PASSED (N4 8/9 as flown on 84a82071).
- S505 (2026-12-17): report v4 G5/N4 text (Q68 B: N4 8/9, v4.G5 NOT PASSED) in ch 00/07/08/09/10/B/C, PDF 96 pp committed; P12.R4, P12 and P9 closed in PLAN; G7 re-check on final head 84a820713c launched (mechanical + F-10 delta review). Gate progress: G8 report v4 complete (P12.R4.T9 DONE).
- Q68 closed (owner 2026-12-17, B): one-session cause search of the 285 ms first indi_control_status sample on N4 n1n4_fs1 INCONCLUSIVE -> N4 8/9 as flown, v4.G5 NOT PASSED, latency a stated limit + bring-up item (D-OWNER-Q68). Question text: git show 9b3221fe86:indi_flight/QUESTIONS.md, Q68 section.
- S505 (cont.): v4.G7 PASSED on 84a820713c (mechanical checks + F-10 delta review 0 BLOCKER/0 MAJOR), G7 row in report v4, PDF rebuilt; Q69 asked (push PR branches, then DONE), WAIT_OWNER. Gate progress: v4.G7 scored PASSED.
- S506: Q69 B: F-10 neutral clean-up 03b1f01046 on pr/indi-control (6 MINOR + 4 NIT, ctest 247/247, NuttX instructions identical, D-F10N); final summary in STATE; WAIT_OWNER on who pushes. Gate progress: none (v4.G7 evidence extended to 03b1f01046 by D-F10N; no row state changed).
- Q69 closed (owner 2026-12-17): B (F-10 neutral clean-up, done S506 as 03b1f01046, D-F10N), then "push" (orchestrator pushes, fast-forward, then DONE). Question text: git show 5366d4b912:indi_flight/QUESTIONS.md, Q69 section
- S507: pushed pr/indi-control 03b1f01046 and pr/indi-sim a3764f9dab to the owner fork (fast-forward from c797ef03d4 / 172e838d99); STATE rewritten as final summary; PLAN P13 DONE; DONE created. Gate progress: none (no gate evidence changed; project closed per Q69).
- Q70 closed (owner 2026-12-17): A (accept upstream stick override for INDI, docs sentence, smoke check). Question text: git show 3b5facf75f:indi_flight/QUESTIONS.md, Q70 section
- S509: Q70 A applied: docs commit amended in /tmp/indi_upstream (MAN_OVERRIDE_SPD sentence under "Leaving the Mode"), new tip f3ca58fc02 (was 7f0f08ea6a); smoke A/B P14.4 launched.
- S509: P14.4 smoke A/B: INDI on the upstream branch had z std 10x A; cause stock gz_bridge esc_rpm in rad/s (conversion was in the dropped harness commit) -> own fix commit f5f970d4aa under rule C (D-AUTO-C-P14-ESCRPM), tip a680ce5def; after fix B hover matches A, step gap explained by setup (A with B params moves to B). D-OWNER-Q70 recorded; Q70 non-blocking report; P14 DONE; DONE re-created. Gate progress: none (packaging directive, no gate evidence changed).
- S510 2026-12-26: owner directive PR #4 review taken in: P15 added to PLAN.tsv, worktree /tmp/indi_upstream recreated at 20ef24f7a2, review sources committed, DONE removed (owner). Gate progress: none (v4 verdicts unchanged; P15 is packaging review work, budget cap $1.23).

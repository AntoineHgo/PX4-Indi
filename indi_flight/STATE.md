# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary (S259, 2026-11-27; DONE removed S260 for the owner PDF directive)
- G1, G2, G4, G5, G7, G8 PASSED (G7, G8 with justified limits). G3 NOT PASSED (final, owner Q35 A: draw 3 INDI-only
  2 Hz pitch, draw 264 LOC on saturation + weak motor). G6 NOT PASSED (needs G3; item 7 6/58 failures). All written
  up with data: GATES.md verdict sections, report 03_validation 3.3/3.6, 04_limits 4.1/4.2. Simulation only.
- R1 enforced in firmware: INDI refuses arming without fresh rpm on every motor (e6af4b6b0d) or with W_MAX 0 / no
  rotor geometry (ac744d360e); 6 break-checked tests (results/q36_s258, q37_s259).
- v1 PDF finished S269 (report/pdf/indi_report.pdf, d835072368, 93 pages).

## Status
- Phase P4 (PHASES.tsv): triage and changes for owner-review PR #1 on AntoineHgo/PX4-Indi (indi-fw-pr fcd212f228).
- Q38 answered 2026-12-02 (JOURNAL S271): refactor plan accepted. O-11/F-6/F-7/G7 AMENDED: INDI accel stage moves
  inside `mc_pos_control` behind a default-off parameter, `mc_indi_pos_control` removed; PID path behaviour-identical
  (stock unit tests + one PID SITL before/after); measured rpm torque and collective thrust move into
  `control_allocator` (MC_INDI_W_MAX -> CA_*); mc_rate_control, mc_att_control, CA library, commander stay zero diff;
  mc_indi_rate_control standalone (like mc_nn_control / mc_raptor). Sim tooling, sysid excitation, 4040 airframe
  removed from indi-fw-pr only. F-1 and all modes unchanged. Two keys per control-law commit; no clean-up mixed with
  behaviour change. Comments 4731324267/4774696455: keep only with measured justification, no silent FF drop.
- FREEZE-10 lifted for files the refactor touches; record which gate evidence each change underpins (TRIAGE note).
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PHASES P7). G3 chain line from the supervisor is stale: ignore it.

## Route check
RC262/RC267 current. S270: verdicts frozen until P6; no route-check agent bought while P4 has a defined plan.

## Next actions (P4, order set by owner)
Done S271: TRIAGE.tsv (all ACCEPT; s1-s5 track the plan), REFACTOR_INVENTORY.md, REFACTOR_DESIGN.md reviewed
(REFACTOR_DESIGN_REVIEW.md 0 BLOCKER/5 MAJOR/9 MINOR, MAJORs resolved in the note's "Review resolutions", which
override sections A-D), DECISIONS D-PR1-REFACTOR.
Done S272: commit 1 (e375ef913a) + key 2 0 BLOCKER/0 MAJOR/6 MINOR (COMMIT1_KEY2.md); MINORs 1, 5, 6 fixed in a
follow-up commit; 2 (tiltrotor/heli valid with servos at trim), 3 (reversed motors), 4 (backup cadence <= 25 Hz)
accepted as limits: write them into the docs page limits in commit 6.
Done S273: commit 2 (85f874b526) + key 2 1 MAJOR/4 MINOR (COMMIT2_KEY2.md); fixes 7c801d1181 (read measured torque
right before the law, ERPM_TO max 0.02), ec1331b61e (quad X sign tests, lib rename). Docs MINOR (indi_control.md still
names MC_INDI_W_MAX/ERPM_FRZ) -> commit 6. run_scenario.py/run_validity.py/quad5in_indi_g1.params still set
MC_INDI_W_MAX (chain-pinned): update with a new freeze before any P6 flight.
Done S274: commit 3 (f02f235959, notes 330b7d9110): IndiAccelStage, PositionControl flag, MPC_INDI_EN; ctest 25/25,
7 new tests break-checked; stock zero diff checked. Kconfig symbol MC_POS_CONTROL_INDI (CONFIG_MODULES_* breaks
configure), set y in sitl/default.px4board (move to px4_sitl_indi in commit 6). MC_INDI_POS_LPF/DLY/TB now in
mc_pos_control yaml: commit 4 keeps them. Unverified: real commander handshake, board build with stage off.
2. Commit 3 key 2 (sonnet high, one interface: code vs fork behaviour, B/B1 port table in COMMIT3_NOTES.md) and PID
   SITL before/after (haiku low, f63adff939 vs f02f235959, same scenario/seed). Then commits 4-6 with their keys.
3. Port to indi-fw-pr (drop sim tooling, sysid, 4040), push both, reply per comment, TRIAGE rows DONE.
4. Then P5 RETEST_PLAN.md + owner question.

## Tasks in flight
(none)

## Notes
- Gate binary = 903eae63 (D-BINARY-GZFIX): do NOT rebuild build/px4_sitl_default from HEAD for old-gate re-scores.
- G5 trap: key2 rows script writes results/g5_events_s145/key2_rows.md (fixed path): `git checkout` it after use.
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- Runner traps: MC_INDI_EN 1 in a params file does not start the module, only MC_RATE_CTL_TYPE 1 does.
  margins_of hangs if ts_true=0. Logger misses the first ~0.2 s of indi_pos_status (late subscription).
- quad5in defaults: bench/params/quad5in_indi_defaults.params (ACT_TC 0.033); MC_INDI_ID_OK 0 halves K.
- Guard blocks long `git commit -m`: use `-F <file>`. Guard denies a segment naming indi_project with rm/tee/git
  apply; run each run.sh call alone, redirect only into indi_flight/. Guard blocks shell reads that touch
  supervisor files (USAGE_TARGETS) in a compound command.
- Worktrees and big builds go OUTSIDE the repo (S196 OOM: VS Code indexed an in-repo worktree to 23 GB).
- Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop; 267 Hz
  analytic only. Motor latency optional (lat_s, S175).
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.

# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary (S259, 2026-11-27; DONE removed S260 for the owner PDF directive)
- G1, G2, G4, G5, G7, G8 PASSED (G7, G8 with justified limits). G3 NOT PASSED (final, owner Q35 A: draw 3 INDI-only
  2 Hz pitch, draw 264 LOC on saturation + weak motor). G6 NOT PASSED (needs G3; item 7 6/58 failures). All written
  up with data: GATES.md verdict sections, report 03_validation 3.3/3.6, 04_limits 4.1/4.2. Simulation only.
- R1 enforced in firmware: INDI refuses arming without fresh rpm on every motor (e6af4b6b0d) or with W_MAX 0 / no
  rotor geometry (ac744d360e); 6 break-checked tests (results/q36_s258, q37_s259).
- Firmware-only branch indi-fw-pr head fcd212f228 (local, no upstream), G7 re-checked S259; no PR opened.

## Status
- Stage 7 done; all gates have verdicts (GATE_STATUS.tsv). FREEZE-10 firmware 7fe6206fcc; later firmware commits
  behaviour-neutral or owner-lifted (R1 arming checks). No gate flights remain. No open question.
- Current work: owner directive 2026-11-28 (QUESTIONS.md, D-OWNER-PDF): professional PDF
  `report/pdf/indi_report.pdf`, presentation only (G8 stays PASSED). Then the queued v2 directive
  (`report/pdf_v2/`), no DONE in between. DONE only after v2.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.

## Route check
RC262 current (design/route_check_262.md). Supervisor requests (GATE_STATUS unchanged 3-5 sessions) answered by it:
the file cannot change under a presentation-only directive (verdicts frozen); no new check bought. What blocks the
next step (v1 PDF complete) = 7a/7b reviews of ch06-09/A/B, fixes, 7c reviews, page check. Cut in force: merged
7a+7b review agent per chapter batch; one build/render per batch; writers batched (08+09+A+B together).
Supervisor "g3_campaign_f10 chain finished" line is hardcoded and stale (chain stopped, Q35 A): ignore it.
S269 (GATE_STATUS unchanged 9): same answer, nothing blocks a gate verdict; cut: no new route-check agent, the MAJOR
check and page check run in parallel this session, no further v1 review rounds (owner addendum 8).

S270 (GATE_STATUS/PHASES unchanged 10): verdicts frozen until P6; what blocks the next phase = P2 (indi-fw-pr is
current at fcd212f228). Cut: no route-check agent; v2 work stopped until P6; actions 1-5 below are v1 history.
S270 done: P2 DONE, owner-review PR #1 opened (body design/pr_review/PR_BODY.md); P3 waits owner (Q38, WAIT_OWNER).
NEXT: P4 triage of PR #1 comments into design/pr_review/TRIAGE.tsv (QUESTIONS directive item 3).

## Next actions (G8 PDF directive, v1 FINISHED S269: superseded by PHASES.tsv P2-P7)
1. Fix agent for reviews/ch01_02_05_rereview_ch_review.md open items: 3 MAJOR (M1 ch03 "no integrator" vs blend
   state; M2 "final configuration" undefined, ch01:105/108; M3 abstract "measured in flight"/all modes) + 13 MINOR,
   plus FIGURES.md g2_margins 250 -> 267 Hz. -> reviews/ch01_02_05_fixes2.md.
2. Merged 7a+7b review of ch06+07 (NOTES_G.md lists unverified values) -> reviews/ch06_07_review.md; then fixes.
3. Write 08 bring-up + 09 conclusion + A parameters + B traceability (one writer), then one merged review + fixes.
4. 7c: fresh-eyes reader (no project context) + whole-document technical reviewer, fixes, re-review.
5. Orchestrator renders every page (pdftoppm, via agent) and checks them; commit PDF + reviews; start v2.
Agents build into /tmp/indi_pdf_*, never build/ (parallel builds clash). Costs seen: write ~$0.35, review
$0.3-0.6, fix ~$0.25 (sonnet-medium).
RC247 cut list (justification lines in G7/G8 verdict, no code work): unit renames, K_pos/K_vel dead path,
harness extraction, MC_INDI_ID_OK call site, D-JFF-SOURCE, D-OFFB-POSVEL test, omega_ff step on offboard entry,
g510 one-sample LOC, ACT_TC/W_MAX vs bench, guard params unevidenced, esc_status instance 0, G6 item 2 rescore.

## Tasks in flight
S269: v1 PDF FINISHED per owner addendum 8. MAJOR check (reviews/final_major_check.md): T-1/2/3/5/6/7 resolved,
no open BLOCKER/MAJOR. Page check (reviews/page_check.md): 93 pages viewed at 40 dpi, 0 overfull / 0 float too
large / 0 undefined refs after layout-only longtable fixes (Table 2.2 notation, Table B.1 code map); half-empty
float pages left as is; diagrams only seen at 40 dpi. Committed with the PDF.
NEXT SESSION: start v2 (QUESTIONS.md queued directive) -> report/pdf_v2/. Do not edit v1. Plan: (1) one writer
agent per chapter batch (sonnet-medium, reuse v1 preamble/diagrams/figs, results-first emphasis, failures only in
Limits, exec summary one factual scope sentence, <=100 pages); (2) one cross-check agent vs v1 (no inflation or
drift); (3) one fix pass; (4) page check; (5) skeptical-expert reread; then DONE. No other review rounds.
S268: supervisor route-check request (GATE_STATUS unchanged 8) answered by RC262/RC267: verdicts frozen under a
presentation-only directive, nothing blocks a gate verdict; cut kept (layout half of 7c folded into action 5).
Done: 7c technical review (reviews/final_technical.md, 479b180296: 0 BLOCKER/6 MAJOR/10 MINOR; figures and page
images not opened). Fixes f67498da89 (reviews/final_technical_fixes.md: 13 fixed, 4 rejected: T-10/T-11 need
data or owner call, T-15 unreferenced figs/tables deferred, T-17 no change); build rc 0, 93 pages, PDF copied.
Owner addendum 8 (QUESTIONS.md, 2026-11-28) overrides the re-review loop: 7c reviewer (a) and fix pass (b) done.
Next session, and nothing more for v1: (1) ONE short targeted check (sonnet-medium) of the MAJOR fixes only
(T-1, T-2, T-3, T-5, T-6, T-7 passages) -> reviews/final_major_check.md; MINORs and rejections (incl. T-15)
are not re-reviewed; no fresh-eyes re-read. (2) Page check of rendered images (agent renders with pdftoppm into
/tmp; Table B.4 float 16.6 pt too large at B_traceability.tex:196, Overfull 1.25 pt Table B.1). (3) Commit PDF +
reviews, start v2 with the same economy (one cross-check vs v1, one fix pass, page check, skeptical reread).
S267 (RC267: RC262 holds; cut: one 7c reviewer per session within the cap):
- done: 7c fresh-eyes reader (reviews/final_fresh_eyes.md: readable, 0 BLOCKER/4 MAJOR/10 MINOR; it read ch2-5, 8
  only by heading/grep) and fixes 13/14 (8497b010cc, reviews/final_fresh_eyes_fixes.md; corners renamed K1-K6,
  new Table 6.1 "build per verdict" added: verify). Build rc 0, 91 pages.
- Next session: 7c whole-document technical reviewer (sonnet-high, ~$1) -> reviews/final_technical.md; it also
  re-reviews the fresh-eyes fixes (Table 6.1, K1-K6 consistency), the 08/09/A/B and ch06/07 fixes and open checks
  m-1 (GNSS "+60 ms" sign), M-3 (O6 wording), 3 box warnings. Then one fix agent, a short fresh-eyes re-read of
  ch2-5/8, re-review, page check (action 5).

## Notes
- Gate binary = 903eae63 (D-BINARY-GZFIX): do NOT rebuild build/px4_sitl_default from HEAD.
- G5 trap: key2 rows script writes results/g5_events_s145/key2_rows.md (fixed path): `git checkout` it after use.
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- Runner traps: MC_INDI_EN 1 in a params file does not start the module, only MC_RATE_CTL_TYPE 1 does.
  margins_of hangs if ts_true=0. Logger misses the first ~0.2 s of indi_pos_status (late subscription).
- quad5in defaults: bench/params/quad5in_indi_defaults.params (ACT_TC 0.033); MC_INDI_ID_OK 0 halves K.
- Guard blocks long `git commit -m`: use `-F <file>`. Guard denies a segment naming indi_project with rm/tee/git
  apply; run each run.sh call alone, redirect only into indi_flight/.
- Worktrees and big builds go OUTSIDE the repo (S196 OOM: VS Code indexed an in-repo worktree to 23 GB).
- Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop; 267 Hz
  analytic only. Motor latency optional (lat_s, S175).
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.

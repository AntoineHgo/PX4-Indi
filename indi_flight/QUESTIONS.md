# Questions to the owner

Closed questions Q1-Q57 and closed owner directives 2026-11-20..2026-12-06 (except the 2026-12-05 autonomy directive): QUESTIONS_ARCHIVE.md (grep, do not read).

## Owner directive (2026-12-05): more orchestrator autonomy on recurring issue types (act on it at the next launch)
Why: P6 asks about twice as many questions per session as v1, mostly of the same few kinds (both stacks fail the
same limit; a v1 scorer that does not fit the INDI mode). Those kinds now have standing answers. This directive
amends MISSION.md "Questions to the owner" (the PID sentence and "any change to a gate after its first test")
where they differ. Record each use as DECISIONS `D-AUTO-<rule>-<row>`, citing this directive.
1. **Rule A, shared failure.** When a gate row fails a limit and the PID reference, same scenario, seed, injector and
   binary, also fails that limit on the same cell, do not ask. Keep the limit, close the row NOT PASSED, and put the
   PID value next to the INDI value (F-5 unchanged: PID is never a pass condition, and the limit is never relaxed).
   Before closing: the INDI numbers are second-keyed, and the PID cell is flown and scored with the same scorer. No
   cause search beyond what the scope rule (owner note 2026-11-21) allows. The report says "fails in both stacks".
   Exception, still ask: INDI is clearly worse than PID (more than 2x the PID margin to the limit) on a safety row
   (G5.9, G5.11, N1-N5).
2. **Rule B, scorer conformance.** You may change a scorer without asking when the change only (i) makes it apply
   the GATES text it claims to implement (the scorer is stricter or looser than the text), or (ii) fits a v1 scorer
   to the INDI mode: it adds nav_state 23 or the INDI status fields, or it replaces a stock topic the mode does not
   publish with an equivalent metric that is already defined and keyed elsewhere in GATES (e.g. the N1 truth-tilt
   jump), or (iii) skips a validity condition for the edges or cells where it cannot hold by construction, with
   those edges reported. Guardrails: limits and pass thresholds unchanged; second key reviews the diff plus a
   synthetic self-test; re-score existing logs first, re-fly only if needed; GATES gets a dated "Scorer
   conformance" note per change. Anything else that changes what a row measures still goes to the owner.
3. **Rule C, precedent.** When a new issue is the same kind as one the owner already answered (same mechanism, same
   kind of option chosen), apply that answer and cite it (e.g. "per D-OWNER-Q43"). If you are unsure it is the
   same kind, ask, and say which precedent you considered and why it may not apply.
4. **Still ask** (unchanged): firmware changes after the freeze (including a parameter value), new firmware
   features, limit changes, dropping a row or factor, a step back of more than about 3 sessions, and options
   that turn a FAIL or INVALID into a PASS other than through rule B.
5. **Owner digest.** Under the heading "## Decided under the 2026-12-05 directive" in this file, keep one line per
   use: rule, row, verdict, DECISIONS id. Non-blocking: the owner reads it at their own pace and may overturn an
   entry, and the row then reopens. Move the lines to JOURNAL.md once the owner has marked them seen.
6. **Open questions now.** Settle Q51 (rule B (i), option A), Q52 (rule A, option A: NOT PASSED in cruise with the
   PID 33.3 Hz value; no probe), Q53 (rule B (ii)+(iii), option A) and Q54 (rule A, option A: key-2 margin script
   first, yaw re-flown at higher amplitude) under this directive, and close them as usual. Q49 and Q50 stay open
   for the owner.

Q49 and Q50 closed S334 (owner answers A and A; DECISIONS D-OWNER-Q49, D-OWNER-Q50; full text in JOURNAL.md S334).
Q51-Q54 closed S334 (settled by the owner directive 2026-12-05 item 6; DECISIONS D-AUTO-*; full text in JOURNAL.md S334).

## Decided under the 2026-12-05 directive
- Rule B (i), P6.G2.ACCEL z: coherence rule applied as written (b4e8fe22d1, keyed); re-score: margins unchanged,
  s1/s3 still invalid on the cross-check, NOT PASSED as written; D-AUTO-B-G2ACCELZ (Q51).
- Rule A (item 6), P6.G4.CHATTER cruise: NOT PASSED, PID line at floor not sustained; D-AUTO-A-G4CHATTER (Q52).
- Rule B (ii)+(iii), P6.G5.7: N1 tilt jump for INDI edges, PASS 4/4 both keys; D-AUTO-B-G57 (Q53).
- Rule A, P6.G2.RATE roll/pitch: NOT PASSED (PM 43.3-44.8 both keys; PID 40.8/42.1), yaw re-fly pending; D-AUTO-A-G2RATE (Q54).
  SUPERSEDED S335 (evening item 6): roll/pitch PASS 10/10 on the new freeze, results/p6_g2_rate_s335.
- Evening directive item 2, ACT_TC 0.033 (fix): PM 44.1/44.2, not enough; D-OWNER-ACTC-TUNE.
- Evening directive item 3, grid: K_R=K_P 7.0 (-30 %) PM 48.8-49.4 deg in 6 flights; full set PASS 10/10 (PM 48.6-49.5), freeze declared; D-OWNER-ACTC-TUNE.
- Rule B (i), P6.G2.RATE yaw: loop break at Ue = (1 + j w G2/G1) U (A-69), key 1 done, key 2 pending; D-AUTO-B-G2RATEYAW.
- Evening item 2b (owner 13:10), K: highest K with PM >= 45 is 8.5 (10/10 both keys); K 7 freeze suspended; G5.2 s1 passes, STEP_RP fails at every K (drag) -> Q55; D-OWNER-K-RESPONSIVE.
- Rule B (i), P6.G2.RATE yaw Ue break: key 2 AGREES (S337, dea7c7f6c7); D-AUTO-B-G2RATEYAW.
- Rule C (per D-AUTO-B-G2ACCELZ), P6.G2.RATE coherence: incoherent crossover lines dropped, yaw 5/5 valid, margins
  unchanged (old config, re-fly decides); key 2 AGREES 17/17; roll/pitch validity rests on the band-edge clause
  min(2, excited lines) (flat 2 invalidates all 10 by construction): please mark; D-AUTO-C-G2RATECOH. [owner: seen, accepted 2026-12-05]
- Rule B (i), P6.G2.RATE hole windows: hole_report.py numpy-2 uint8 crash fixed (e7ab756da0), key 2 AGREES
  (287c4808d9); no limit or logic change; D-AUTO-B-HOLEREPORT.
- Rule B (ii), P6.G2.STEP_YAW: setpoint source trajectory_setpoint (9ce4a7dab7), key 2 AGREES; PASS 3/3; D-AUTO-B-G2STEPYAW.
- Rule B (iii), P6.G3 early-exit runs (rpm loss -> stock): wrapper g3_checks_early_exit.py, item 1 over fault..exit+5 s,
  items 2-5 NOT REACHED, other runs byte-identical; key 2 found MAJOR (drop from ground row), fixed 1877c78f19, key 2
  of the fix AGREES (S346, CHECKER_EXIT_FIX_KEY2.md, 2 MINOR); D-AUTO-B-G3EXIT.
- Rule C (per D-OWNER-Q34-Q35, v1 draw 3), P6.G3 pre 016/017 item 2: INDI-only 2 Hz band-edge flags (016 lemniscate
  content, 017 real 1.5 Hz hold cycle ~6.5 deg/s vs limit 5) counted as item 2 failures, no test change; D-AUTO-C-G3ITEM2.
- Evening directive item 5, P6.G4.CHATTER cruise 50 Hz probe (S346, results/p6_g4_chatter50_s346): INDI 33.3 Hz line
  falls 5.8e-4 -> 8e-5 at a 50 Hz stream, 50 Hz component appears (2.7e-4, not flagged): setpoint stream passed through
  (one seed, jittered 50 Hz grid). Verdict stays NOT PASSED as written (PID 33 Hz line 4.96e-4); D-AUTO-A-G4CHATTER.

- Rule C, P6.REFLY2.G4 key agreement (S369): judged as S337 (both keys on limits, no relative tolerance), 18/18
  both keys; chatter cruise NOT PASSED as S337. D-AUTO-C-G4AGREE.
- Rule A, P6.REFLY2.G5A G5.2 s1: NOT PASSED 2/3, x settle INDI 4.06 s vs PID 4.30 s (limit 4 s), both keys;
  D-AUTO-A-G52.
- Owner directive 2026-12-06 evening item 2, P6.G4.CHATTER + P6.REFLY2.G4: cruise PASSED with stated limit (harness
  setpoint rate); D-OWNER-G4CHATTER supersedes D-AUTO-A-G4CHATTER.
- Owner directive 2026-12-06 evening item 1, P6.REFLY2.G5B G5.8 link: PASS 3/3 both keys on the Q48 flag reference
  (exit 0.010 s; old ref 1/3 kept); application of D-OWNER-Q48. S337 SCORES_G5_N.md lines 64/123 still word the row
  on Q47 C (PLAN P6.G5.8 already Q48 PASS): wording only.
- Rule B (iii), P6.G3.B150 early-exit draws, key 2 (S394): independent key-2 wrapper e6267c639b, review AGREES; keys agree
  16/16; drop/excursion cut at RTL start as GATES item 1 (whole window would flip 11 draws, reported); D-AUTO-B-G3EXIT.
- Rule B (i), P6.G3 item 2: key 1 re-scored with --skip-nav-change as GATES Q27 item 6 states (post step omitted it;
  11/14 key disagreements); D-AUTO-B-G3NAVSKIP.
- Rule C (per S199 counting), P6.G3 item 2 near-limit key disagreement (INDI 10 34 74, PID 21 so far): counted as
  failures; D-AUTO-C-G3ITEM2KEYS.
- Rule C (per S378 G2.RATE hole basis, orchestrator's own: please mark), P6.G5.N4 REFLY2 holes: only indi_control_status
  gaps (not a GATES topic), GATES topics < 0.1 %; N4 stays PASS; D-AUTO-C-N4HOLES.
- P6.G3.B150 final: NOT PASSED (items 1, 2, 4, 5; INDI-only on draws 0-59 except item 4), PID60 reported;
  results/p6_g3_b150/SCORES_P6_G3.md. P6.G5.2 leaf corrected to FAILED (REFLY2 2/3, D-AUTO-A-G52).


## Owner directive (2026-12-08): trim the working set, then a principled INDI tuning against a well-tuned PID (act on it at the next launch)
Why: report v2 shows the INDI inner loop works (angular acceleration estimate matches truth; xy acceleration follows
its setpoint closely on the lemniscate, results/tracking_nominal/outer_lemniscate_accel.png), but the vehicle-level
results do not show it: lemniscate horizontal RMS 0.17 m (max 0.36 m) with the path outside the reference, z lagging,
xy acceleration-loop PM 31 deg. The gap is in the outer loop and the thrust path, not in INDI itself. Goal: a very good,
not overfitted, INDI tuning that shows what INDI brings over a correctly tuned PID. Robustness work (G3 campaign, EKF
reset, saturation step, faults) is paused: no new flights or analysis on it in this directive, verdicts stay as they are.

### Step 0: trim the working set (before any flight)
Every session re-reads its context; JOURNAL.md (404 kB), DECISIONS.md (199 kB), GATES.md (109 kB), QUESTIONS.md
(48 kB), ANOMALIES_CLOSED.md are mostly closed history.
a) Move closed history to archive files (JOURNAL_ARCHIVE.md, DECISIONS_ARCHIVE.md, QUESTIONS_ARCHIVE.md, ...): keep in
   the live files only what this directive and the open rows need (active decisions, current freeze, open questions,
   current GATES rows and amendments). Leave a one-line pointer per archived block. Move, do not delete; git keeps all.
b) DECISIONS.md: keep the decisions still in force as a short index (id, one line, pointer); superseded ones go to the
   archive.
c) Sessions must not read archive files unless a row needs a specific entry (grep, not full read). State this in
   README/STATE.
d) Results: no deletion. Optionally list result folders no longer referenced by PLAN.tsv or the v2 report in
   results/UNREFERENCED.md for the owner; do not remove them.
e) One commit, then check that the next session starts with a smaller context (report the size before/after).

### Step 1: diagnose from the logs already flown (no flight)
Use bench/plot_tracking.py and results/tracking_nominal/ (commit them). Write a short note with figures:
a) **xy tracking budget on the lemniscate.** The achieved acceleration tracks the acceleration setpoint, yet the path
   overshoots outward (x 5.1 vs 5.0 m, y 2.7 vs 2.5 m). So the setpoint itself is too large/late. Split the
   acceleration setpoint into trajectory feed-forward and position/velocity feedback, plot both: is the feed-forward
   used in full and on time (POS_DLY, POS_LPF, POS_TB, the 33 Hz offboard stream), and does feedback do most of the work?
   Check whether the outward overshoot is closed-loop peaking (lemniscate at ~0.27 Hz is near the 0.4 Hz crossover with
   PM 31 deg).
b) **z / thrust path.** z acceleration lags its setpoint by about 0.25 s on the lemniscate, and the velocity step
   shows a 4 cm altitude dip at each tilt transient (vz -0.18 m/s). Find where the collective/tilt coupling loses
   time (thrust increment from filtered specific force, tilt compensation, ACT_TC, z gains).
c) **Roll/pitch acceleration step (STEP_RP).** During the 1.5 s hold the roll setpoint rises from 15 to 22 deg as the
   controller adds tilt against drag. Check whether the 8-9 % "steady gap" is a definition mismatch (specific force vs
   kinematic acceleration under growing drag) rather than a controller defect.
d) **Yaw.** Inner step log shows a constant ~1.3 deg yaw offset (setpoint 91.1, truth 89.8). Say whether it is
   estimate vs truth or a controller steady-state error.
e) **PID reference.** State how the stock PID used as reference is tuned today (stock 4040 values, not tuned for
   quad5in?) and its margins on the same break points where they exist.
f) **STOP after step 1.** Commit the note and its figures, write an owner question (WAIT_OWNER) summarising the
   diagnosis and the proposed tuning plan for steps 2-4 (gains to change, flight budget), and wait. Do not start
   step 2 before the owner answers. Do not create `DONE` here.

### Step 2: tuning method (the core of this directive; only after the owner answers the step 1 question)
Firmware freeze lifted for tuning and for fixes found in step 1 (small, unit-tested changes; stock code still
untouched). One new freeze at the end.
a) **Design from the model, then verify.** With INDI the xy acceleration loop is close to unity with a delay; use this
   to set the outer gains analytically (velocity and position bandwidth from the measured acceleration-loop bandwidth
   and delay, bandwidth separation about 3-5x between loops, target PM >= 45 deg and GM >= 6 dB at each break point).
   Then confirm the margins by the existing break-point measurement. Same for z. Record the design calculation.
b) **Feed-forward first, feedback second.** Get the trajectory feed-forward exact and on time before raising feedback
   gains; feedback should only correct residuals.
c) **No overfitting.** Tune on a training set, judge on a held-out set:
   - training: velocity step 2 m/s, lemniscate 10x5 m at one speed, hover, seeds 1-2;
   - held-out (never used to choose gains): lemniscate at a second speed and size, a different path (e.g. circle or
     square with corners), seed 3, light wind (e.g. 3 m/s steady + light turbulence);
   - sensitivity: each final gain +-20 % must degrade the held-out scores smoothly (no cliff), and hold margins;
   - prefer round, physically explained values; no gain chosen for one seed or one manoeuvre.
d) **Budget.** About 30 tuning flights for INDI; stop and write an owner question with the best point and the
   table if targets are not met.

### Step 3: a correctly tuned PID reference
The comparison is only meaningful against a PID tuned with the same care.
a) Tune the stock PID stack for quad5in with the same method and budget (rate loop via mc_autotune_attitude_control
   or the same margin targets, then velocity/position loops with the same bandwidth-separation rule), same
   feed-forward available (stock offboard accepts acceleration feed-forward), same setpoint stream, same targets
   (PM >= 45 deg, GM >= 6 dB). Stock code unchanged: parameters only, in a separate PID params file.
b) Record the PID tuning in the same format as INDI's, so a reader sees both had equal effort.
c) Keep the old stock-default PID results as a second reference only.

### Step 4: comparison set (the showcase)
Same manoeuvres, same seeds, same setpoint stream, INDI vs tuned PID, both on their final tuning:
a) nominal tracking at increasing aggressiveness (lemniscate at 3 speeds up to about 40 deg tilt, velocity steps, a
   path with corners): position, velocity, attitude and acceleration vs setpoint, error vs time;
b) disturbance rejection, the classic INDI benefit, kept nominal (not the fault campaign): steady wind and gusts at a
   few levels, a step wind gust in hover, a payload mass change (e.g. +20 %) without re-tuning;
c) one summary figure: tracking RMS / max error vs aggressiveness and vs wind level, both stacks.
Report the result whatever it is: if tuned PID matches INDI somewhere, say so.

### Step 5: gates touched by tuning
Re-fly and re-score the rows the tuning changes (G2 margins and steps, G4 profiles, G5.2, G5.3, G5.5) on the new
freeze, both stacks. Test changes follow the amendment rules below. Rows of the paused robustness work keep their
current verdicts, marked "not re-flown on the new tuning".

### Rules for changing a test
A row may be amended only because: (i) the limit sits at the noise/measurement level; (ii) the stock PID fails it in
the same conditions; (iii) it cannot be run validly as built; (iv) it measures the wrong quantity. Decide from the
reason before re-scoring, same criterion for both stacks, record in GATES "Owner amendment 2026-12-08 <row>" and
DECISIONS, keep the original criterion and result next to the new ones. A tuning shortfall is fixed by tuning, not by
loosening. Candidates already known: G5.2 xy settle band 2 % of 3 m = 6 cm (reasons i, ii; align with z rule Q10 B:
max(2 %, 0.10 m)); STEP_RP steady gap if step 1c shows reason iv.

Done: tuning note (design, training/held-out scores, sensitivity), tuned PID note, comparison set with figures, gate
rows of step 5 re-scored. Then write an owner question proposing the report v3 scope (do not start it). Then `DONE`.

Q58 closed S403 (owner answer A amended 2026-12-09; DECISIONS D-OWNER-Q58; full text in JOURNAL.md S403).

Q59 closed S418 (owner answer A + vel-step log diagnosis first, 2026-12-10; DECISIONS D-OWNER-Q59; full text in JOURNAL.md S418).

## Owner digest, not blocking (S421)
- D-OWNER-Q59 step 4, P8.2.f3 freeze: set F frozen (XY_VP 2.4). Step 3 showed XY_VP 2.88 removes the vel-step plateau
  (PM 48, GM 7.3 one seed) but its own +20 % point is untested: kept as report limit + remedy. Say if you prefer
  2.88 (then P8.5 re-flies on it); D-FREEZE-F.
- Directive 2026-12-08 test-change rule, G5.2 xy settle band max(2 % d, 0.10 m) as z, decided before the P8.5 re-score
  (reason ii: tuned PID x settle 6.0 s; reason i checked on calm pre-step hover); D-AMEND-G52-XYBAND.
- Rule C (per D-AUTO-C-N4HOLES), P8.5 G2.RATE: hole FAILs only on indi_control_status, margins 15/15 stand; D-AUTO-C-P85HOLES.
- Rule C (per D-AUTO-B-G2ACCELZ), P8.5 G2.ACCEL z: s2 INVALID on cross-check 2.34 vs 1.5 dB (margins would pass), NOT
  PASSED as written, 3/4; D-AUTO-C-P85ACCELZ. STEP_RP: no steady-gap amendment, fails on overshoot 16 %; D-P85-STEPRP-NOAMEND.

## Q60 (S429, 2026-12-11): report v3 scope (directive 2026-12-08, last step). Blocking only the report; DONE created.
Context: directive steps 0-5 are done (PLAN P8 37/37). Tuning: model-based gains, training/held-out, +-20 % sensitivity
(design/tuning/TUNING_RESULTS.md), freeze 8bd32ce9 (set F). Tuned PID with the same method (design/tuning/
PID_TUNING_RESULTS.md). Comparison (results/p84b_campaign/COMPARISON.md): INDI horizontal RMS 0.33-0.60 of tuned PID in
every lemniscate, corner, wind and payload cell (seed ranges never overlap), gap holds with wind; PID matches INDI in z
(inside seed spread); vel step INDI settles 0.96 vs 4.8 s but dips 12 vs 4.5 cm in z. Gates re-flown on the new tuning
(results/p85_verdicts/VERDICTS.md): INDI 9/11 rows PASSED (G2.ACCEL xy and G5.2 now pass; were NOT PASSED in v2);
NOT PASSED: G2.ACCEL z (one cell invalid on the cross-check, PID also has one invalid z cell), G2.STEP_RP (overshoot
~16 %, was 4-5.5 %: a regression of set F's faster attitude loop). Robustness rows (G3, G5.10, G5.11) not re-flown.
Options:
A (recommended) v3 = v2 PDF plus one chapter "Tuning against a tuned PID" (method, held-out, sensitivity, comparison
  set with its figures, step-5 gate table), verdict tables switched to the P8.5 rows with P6 beside them, robustness rows
  marked "not re-flown on the new tuning", STEP_RP regression and XY_VP 2.88 (digest S421) as stated limits. Same review
  economy as v2 (one tech reviewer, one fix pass, targeted re-check). About 2-3 sessions.
B) results-first rewrite around the INDI vs PID comparison (more pages, ~5 sessions).
C) no PDF: a short addendum (~10 pages) next to v2.
Side questions (answer if you want them): (1) unfreeze to fix STEP_RP overshoot (attitude/rate-ff retune, then re-fly
G2 + G5 rows)? I recommend no, report it as a limit. (2) Re-fly G3/G5.11 on the new tuning? I recommend not before v3.
Meanwhile: nothing; DONE is created as the directive says. Blocked: report v3 only.

## Q61 (2026-12-12): test design of the two NOT PASSED rows, G2.ACCEL z and G2.STEP_RP. No unfreeze.
Owner decision 2026-12-12: no unfreeze; freeze D-FREEZE-8bd32ce9 (set F) stays (answers Q60 side question 1: no).
Both parts are test decisions only, re-scored from the existing build/p85 logs (plus one flight in 1B). Each is decided
before any re-score, same rule for INDI and PID (directive 2026-12-08 test-change rules). Q60 still open.

### Part 1: G2.ACCEL z (results/p85_g2/SCORES.md, D-AUTO-C-P85ACCELZ)
Facts: 3/4 cells PASS, z s2 INVALID on the cross-check only (worst 2.34 dB vs 1.5 dB tolerance, bins <= 3 Hz); its
margins PM 60.75 deg, GM 16.17 dB, DM 238.5 ms would pass; all 4 cells PM 59.5-61.6 deg, GM 16.2 dB. The cross-check
compares measured -c/a with the analytic position/velocity law F from the logged gains: it tests the estimator's
structure assumption, not stability. The 1.5 dB / 10 deg per-bin tolerance is a scorer constant
(bench/g2_accel_cell.py XCHK_MAG_DB, XCHK_PHASE_DEG), not in GATES. GATES G2 "Cross-check with the linear model" says:
PM within 10 deg and GM within 3 dB, or the difference explained in ANOMALIES.md before the result is used (explain or
block, not invalid). Tuned PID: 2/3 z cells valid, s3 INVALID on the same check (phase 12.3 vs 10 deg), so reason (ii) holds.
Options:
A (recommended) amend the scorer to the GATES text (reason iii/iv): cross-check on PM within 10 deg and GM within 3 dB;
  a per-bin breach is reported and must be explained in ANOMALIES.md before the cell counts, not made INVALID. Re-score
  the P8.5 z logs of both stacks (and, as history, the P6 z cells), no flight; code review as the row's second key.
  Record as "Owner amendment Q61 G2.ACCEL z" in GATES with the original criterion and result beside the new one.
B) keep the 1.5 dB tolerance; s2 counts as invalid (GATES: invalid = re-fly); fly one new seed (s4) on the freeze
  binary, same cell; the row is decided on the valid cells. One flight.
C) no change: G2.ACCEL z stays NOT PASSED as written, stated in the report.

### Part 2: G2.STEP_RP (results/p85_g2/SCORES.md, D-P85-STEPRP-NOAMEND)
SUPERSEDED 2026-12-12 by the owner directive below (item 1); kept for the record.
Facts: 0/6, overshoot 15.8-17.0 % (limit 5 %), never settles inside +-2 % of a_sp (limit 450 ms), steady gap
5.8-6.9 %, both keys agree. The 1.5 s open hold reaches ~4 m/s; drag rises like a ramp and leaves a steady error
larger than the 2 % band, so settle cannot pass even with no overshoot. The limits come from the stock PID attitude
step (412 ms x 1.1) on a different test; no PID reference exists on this test (no driver), so reason (ii) cannot be
checked. The overshoot is real: P6 (att P 6.5) 4-5.5 %, set F (att P 9) ~16 %; attitude-loop PM at att P 9-10 is
44-46 deg (model only), and by the second-order rule of thumb PM ~45-50 deg goes with ~16-25 % overshoot, <= 5 % needs
~65-70 deg (approximation, not measured on this loop). It is the cost of the responsive tuning (D-OWNER-K-RESPONSIVE).
Note: Q55 (owner) chose scoring against the setpoint, not a final value, and called a drag-gap fail "a real INDI
finding, not a test defect". Option A below reverses that part of Q55.
Options:
A (recommended) amend the settle only (reason iv): 2 % settle measured against the final value (mean of the last 0.5 s
  of the hold); overshoot stays against a_sp, limits unchanged; the steady gap is reported beside it as the Q55 drag
  finding. Re-score the 6 P8.5 logs with both keys, no flight. Verdict stays NOT PASSED on overshoot; the report states
  the ~16 % overshoot on a raw (unshaped) acceleration step as a limit of set F, with the PM/overshoot trade-off.
B) no amendment: STEP_RP NOT PASSED as written (overshoot, settle, gap), same stated limit of set F.
Meanwhile: nothing; DONE stays. Blocked: these two rows' final text in report v3 only.

## Owner directive (2026-12-12): redefine G2.STEP_RP, remove G5.11; G3 investigation with targeted fixes (act on it at the next launch)
Supersedes Q61 Part 2 (STEP_RP). Q61 Part 1 (G2.ACCEL z) stays open. Q60 (report v3) stays open; v3 waits for this.
Set F gains stay frozen (no retune). Items 1-2 change tests only, no firmware.

Honesty rule for item 1: the definition is chosen AFTER the results are known. Record it as "Owner amendment
2026-12-12 G2.STEP_RP (post-result)" in GATES and DECISIONS, with the original criterion and its result kept beside the
new one; the report says so in the row's text. The verdict comes from new flights on freeze 8bd32ce9, not from the
prediction below. If the row fails its new definition, it is NOT PASSED: no second redefinition.

### 1. G2.STEP_RP: shaped acceleration step (replaces the Q55 raw step as the pass test)
Reason: the mode receives jerk-limited setpoints in use (stock trajectory generation); the raw step measured a 16 %
overshoot that no real setpoint produces, and its settle against a_sp can never pass under the drag gap (ramp
disturbance, 5.8-6.9 %), whatever the tuning. Same shaping precedent as G5.2/G5.3M (D-OWNER-Q43).
- Input: same flight and axis as Q55; acceleration setpoint rises from 0 to a_sp = g tan 15 deg = 2.6277 m/s^2 at
  constant jerk MPC_JERK_AUTO = 4.0 m/s^3 (stock default, ramp 0.66 s), then holds a_sp for 1.5 s after the ramp end.
- Pass, every seed: overshoot (max - a_sp)/a_sp <= 5 % (against the setpoint, as Q55); 2 % settle measured from the
  ramp end, against the final value (mean of the last 0.5 s of the hold) <= 450 ms. Limits unchanged.
- Reported, not pass: steady gap vs a_sp (the Q55 drag finding stays a stated INDI finding); raw-step P8.5 results
  (overshoot 15.8-17.0 %) as the damping indicator of set F; one seed per axis at MPC_JERK_MAX = 8 m/s^3 (stock manual
  jerk, ramp 0.33 s), reported only. Truth signal and filter as Q55.
- Prediction (no flight, linear superposition of the 6 P8.5 raw-step logs, scratch script, not a scorer): jerk 4:
  overshoot vs a_sp -1.4..-0.1 %, settle from ramp end 414-425 ms (close to 450: may fail); jerk 8: overshoot 8.3-9.7 %.
- Work: driver option for the shaped step; both step scorers (key 1, key 2) get the shaped mode, synthetic self-tests
  break-checked; flights roll/pitch seeds 1-3 at jerk 4 + roll/pitch seed 1 at jerk 8, freeze 8bd32ce9 binary.

### 2. G5.11 (EKF reset in hold): row removed, xy and yaw (owner decision 2026-12-12)
Reason (iii), as found under Q49 (D-Q49-FALLBACK-B): the SITL reset is not persistent (the EKF pulls the estimate back
to GNSS within 2-5 s even at param3 0.05), so the xy truth excursion measures the estimator's correction, not the
controller; both stacks fail it for opposite reasons. The yaw part is dropped with it by owner decision (it passed 3/3
on the P6 freeze); no re-fly, no scorer work.
- Record as "Owner amendment 2026-12-12 G5.11 (removed)" in GATES and DECISIONS; the original definition and both
  stacks' results stay as history (xy INDI 0.771 m, stock Hold 0.530 m, limit 0.5 m, both FAIL; yaw PASS 3/3).
  PLAN.tsv: P6.G5.11 marked removed by owner decision, not PASSED.
- Report (behaviour only, no verdict): INDI shifts its hold point by the reset delta (SetpointHold rebase, in the
  module since 22d74d160c, 2026-12-04, as stock Position mode's FlightTaskManualAcceleration reset handler), so the
  reset causes no motion and the vehicle then follows the estimate as the EKF corrects it (~1 m final truth offset);
  stock Hold keeps its global target and flies back. Table from the S342 seed-1 logs (old freeze 356c9d3a): truth
  0-1 s INDI 0.02 m / Hold 0.30 m (tilt 9.8 deg), final INDI ~0.96 m / Hold 0.06 m. Stock Position mode not flown
  (behaviour inferred from code). Unit test EstimatorResetsTest covers the reset handling.

### 3. G3: investigate first, then classify, then fix or amend
G3 (B150) was flown on freeze 0986b4b7: 4 LOC (draws 58, 70, 103, 140, all early-exit after rpm telemetry loss),
19 item 2, 19 item 4 (shared: PID fails item 4 on all 60), 21 item 5; items 2 and 5 INDI-only on draws 0-59.
- Order: item 1 first (safety), then items 2 and 5, then item 4. From the existing logs, no flight first. Group the
  failing draws by drawn factors (delay, tau, weak motor, sag, wind/gust, telemetry fault, mode) before reading single
  logs; compare with PID60 on the same draws where it exists.
- Classify every failing draw with log evidence: (T) test defect -> amendment only under reasons (i)-(iv) of the
  2026-12-08 rules, same criterion both stacks; (F) firmware defect -> fix; (L) plant/harness limit -> stated limit.
- Checkpoint: after the classification, one owner question (WAIT_OWNER) listing per item the classes, the proposed
  amendments and fixes, and the re-fly plan. No G3 amendment and no firmware change before the answer.
- Firmware fixes (after the answer) are allowed; set F gains do not change. Each fix: unit tests break-checked,
  second key, new freeze.
- Re-fly rule: a row already passed on freeze 8bd32ce9 is not re-flown only if it is shown unaffected: (1) a written
  argument from the diff that the changed code is not on the row's path (e.g. guarded by a condition the row never
  meets), (2) verified on the row's existing logs (the condition never triggers there, or replay outputs identical
  where replay exists), and (3) one spot re-fly cell of the row on the new freeze within the seed spread of the old
  value. Any row lacking one of the three is re-flown.
- G3 itself is re-flown on the final freeze (same 150 draws, master seed 20261207, PID60 kept as reference): it was
  never flown on set F, so tuning alone requires it.

Order and stop: items 1 and 2 first (item 1: 8 flights; item 2: records only), then item 3 up to its checkpoint. DONE
only when item 1 has its verdict, item 2 is recorded, and the G3 checkpoint question is asked.

## Q62 (S431, 2026-12-12): G3 checkpoint (directive 2026-12-12 item 3). BLOCKING G3 (amendments, fixes, re-fly).
Context: B150 (freeze 0986b4b7) failing draws classified from existing logs, no flight, no change made. Notes:
results/p93_g3_classify/ITEM1.md, ITEM25.md, ITEM4.md. Classes: T test defect, F firmware defect, L plant/harness limit.
PID60 exists for draws 0-59 only. Set F gains untouched in every option below.

| item | group (draws) | class | evidence in one line |
|---|---|---|---|
| 1 LOC | M1 stale-rpm bridge (70, 103) | F | INDI keeps flying on stale rpm for 0.2-0.5 s until the commander exits; tilt > 89 deg before the exit |
| 1 LOC | M2 re-entry reset (58, 140) | F | LOC 0.3-0.7 s after INDI re-entry 2.1-2.3 s after the fault; gains/trim reset to 1.0/0 at entry |
| 2 | A persistent 2 Hz roll/pitch line (6) + B 2 Hz burst after events (10) | F | INDI-only lightly damped 2 Hz mode (PID line 0.05-0.8 dps), code path not traced |
| 2 | C (75, 107, 143) | T(iv) | flagged windows are stock takeoff/RTL phases, not INDI |
| 2 | key disagreement (10, 34, 74, 82, 88) | scorer | window grid phase between keys (ITEM2_KEYS_S395 type a) |
| 5 | 5-1 weak-motor peak (13) | F | peak > 0.3 m at fault onset (INDI 103 dps, 38 deg tilt vs PID 4 deg), back in band < 2.5 s |
| 5 | 5-2 offset never back in band (18, 100, 113) | F | 0.5-0.8 m held 10 s: no xy integral, motor gain not learned |
| 5 | 5-3 B tilt vs q_d (26, 49, 96, 123, 147) | T(iv) | INDI publishes no attitude setpoint: logged q_d is a constant stale value |
| 4 | 18 draws, lemniscate RMS 0.5-0.7 m | L + T(ii) | GNSS delay compensation 20-50 ms short in 18/19 fails (18/26 mismatched draws fail, 1/59 matched); PID60 fails 60/60 (0.72-0.94 m, matched too); INDI better on every shared draw (4 guarded by Q35 C, 14 counted, all draws >= 60) |
| 4 | draw 100 | F | 5-2 offset carried into the trajectory |
Also A-75 (P9.1): shaped STEP_RP overshoot rises with jerk (15-25 % at 4, ~40 % at 8), opposite to the linear
prediction: suspect a jerk-dependent path (jerk feed-forward or setpoint differentiation), not checked. Unrelated to G3
so far; a fix there would be a firmware change and is listed as F6 only if you want it.

Proposed (each fix: break-checked unit test, second key, then one new freeze for all of them):
F1 (M1) when any rotor speed stays stale past the bridge, the module stops using the measured path for that motor
   (modelled state) instead of waiting for the commander exit. F2 (M2) re-entry shortly after an exit keeps the last
   motor gains and rate trim, and entry is refused above a tilt/rate bound. F3 (2 Hz mode) one bounded investigation
   session to trace the path, then a structural fix (no K change) or a stated limit if none is found. F5 (5-2, draw 100)
   slow xy offset estimate in the position loop (a new feature, hence asked). F4 (5-1) motor-gain learning rate:
   this is a parameter, not a set F gain, but it changes behaviour: fix only if you say so, else stated limit.
Amendments (same criterion both stacks, re-score from logs): T1 item 2 window = event hover start to hold end for both
stacks (removes C); T2 item 5 B for the INDI mode drops q_d (position error and truth tilt only), precedent G5.7
D-AUTO-B-G57; T3 item 2 key grid-phase fix as scorer conformance (rule B (i), I would do it without asking).
Item 4 options: A (recommended) no amendment: fly the PID reference on the counted item-4 draws >= 60 in the re-fly
and apply the existing Q35 C guard as written; GNSS-delay sensitivity stated as a limit and a bring-up item.
B replace the 0.5 m limit under reason (ii) with a value you set (Q25 B, G5.5, derived H_lim ~0.53 m for this
lemniscate; at 0.53 m 16 INDI draws still fail). C keep as is: item 4 NOT PASSED with PID failing 60/60 (rule A wording).
Re-fly plan after the new freeze: G3 B150 in full (master seed 20261207, 150 draws) + PID60 + PID on the item-4 draws
>= 60 (A); rows passed on 8bd32ce9 re-flown unless the directive's three-part argument holds for each (expected: F1/F2
are on the rpm-loss and re-entry paths only, F5 touches every position-mode row and forces their re-fly).
Recommendation: F1, F2, F5 yes; F3 investigation then decide; F4 stated limit; T1, T2, T3 yes; item 4 option A.
About 4-6 sessions (fixes 2, freeze 1, re-fly 1-3). Meanwhile: nothing on G3; Q60/Q61 Part 1 stay open. Blocked: yes.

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

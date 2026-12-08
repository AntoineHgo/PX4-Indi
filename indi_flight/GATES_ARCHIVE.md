# Gates archive (superseded drafts and intermediate verdicts moved from GATES.md in S402; not read at launch)

## G1 Evidence integrity (draft 2026-11-15, not yet tested)

Each item is one command (`indi_flight/bench/gate_g1.sh <item>`, to be written) and a pass rule.

| item | test | pass |
|---|---|---|
| G1.1 log rates | parse a nominal flight; for every topic an analysis script declares it needs, compare logged median sample period with the declared rate | every declared topic logged at >= the declared rate, max gap < 3 declared periods outside the start-up second |
| G1.2 ground truth | ground-truth pose carries the simulator's own pose time stamp (sim time), not reception time; check against a scripted constant-velocity truth segment | stamp offset vs sim time < 1 physics step; tracking metrics read truth, not the EKF |
| G1.3 two keys | every primary metric computed by two independently written scripts from the same raw logs | agreement within 1 % relative or 1 mm / 0.1 deg / 0.1 % FS absolute, whichever is larger, on the G1 sample set (>= 5 logs spanning hover, steps, trajectory, disturbance) |
| G1.4 self-tests | every metric and identification script has a synthetic test with a known answer, including one closed-loop case for each identification script | all pass in the bench test runner; each test checked once to fail when the script is broken (lesson 20) |
| G1.5 injectors and variants | each injector and plant variant flown once with the effect measured on the simulator side: frame (body vs world), units, application time in sim time vs commanded, effect on the measured rotor speed | frame and sign correct; magnitude within 2 %; applied time within 1 physics step of commanded and logged as applied |
| G1.6 determinism | same seed, plant and scenario flown 5 times at speed factor 1 and 5 times at the batch speed factor; hover, one step scenario, one trajectory; mode instants checked in the ULog (not the runner's HEARTBEAT view) | (a) PX4 mode transitions within 2 IMU periods across runs; (b) for every primary metric, same-seed spread (max-min) <= max(10 % of the threshold of the gate that uses it, the G1.3 absolute floor); (c) the cause of any remaining run-to-run difference is identified and its bound stated; (d) rule for every later verdict: a metric passes or separates two configurations only if its distance to the threshold (or the difference) exceeds the measured same-seed spread |

G1.1 declared-rate fix (2026-11-16, s20, test defect): the declared rates were a stale copy of the 4 ms world config, not the analysis need. Now: truth topics (position, attitude, angular velocity) at the controller rate (they score rate/attitude tracking); vehicle_local_position 88 Hz (EKF2 output 800/9 Hz on the 1.25 ms world, cause in `design/t39_g1_fixes_s20.md`; position estimator error is a separate metric, not a tracking score). Gap rule unchanged; truth rows FAIL on it (A-15).
G1.6 protocol clarification (2026-11-18, s69, test-protocol defect, thresholds unchanged): the G1.6 runs are flown strictly sequentially on an otherwise idle host, as in S32. Evidence: the G1.6 command at HEAD gives rise span <= 1.5 ms sequentially and ~11 ms (bimodal) with 5 concurrent runs (`results/a32_load_s69/README.md`). A parallel batch (G3) carries the measured load floor as its same-seed spread, stated with the result.

G1.6 change before first test (2026-11-15, s13): relative 2 % target replaced by (a)-(d). Reason: hover metrics sit at the noise floor (max deviation 3-4 cm, attitude RMS 0.03 deg), where a relative spread is ill-conditioned (`design/determinism_s12.md`, `design/determinism_s13.md`). See DECISIONS.md D-G1.6.

G1 provisional verdicts (2026-11-16, s27, route check 27 item 1). PROVISIONAL: they assume the recommended option
of owner questions Q2 (A) and Q3 (A); no item is marked passed until the owner answers; reopened if the owner picks B or C.
Thresholds unchanged.
- G1.1 under Q2-A: (i) logger completeness sim_ground_truth 56578 vs gyro 56586 samples (-0.014 %, limit 0.1 %): met;
  (ii) sim holes 7 in 56586 steps (0.012 %, limit 0.05 %), single holes 5.0-6.3 ms (limit 10 ms): met (S24 numbers,
  hover speed 4; re-measure on the final G1 command).
- G1.6 under Q3-A (evidence `results/g16_sched_set_s26/speed4/README.md`; speed 1 pending): (a1) triggers at the same
  sim time within 1 IMU period: met (0 or +1250 us, 15/15). (a2) PX4 response spread 6.25-8.75 ms: within one
  Commander period; latency 1.25-10 ms (arm) and 11.25-20 ms (offboard), so the response is bounded at 2 Commander
  periods, not 1. (b) spreads recorded in `spread.json` (step_roll tighter than pre-player by 3-10x on timing
  metrics). (c) NOT MET: in 2/15 runs the EKF height is 2.3 m off before arm (A-14 reopened), so the flown hover
  altitude differs; cause not identified. (d) in force.

G1.6 verdict (2026-11-15, s17, evidence `results/det_g16_s4/`, `results/det_g16_s1/`, `results/det_g16_w125/README.md`,
second key `results/second_key_window_s15.md`): (a) NOT MET: mode-instant spread 7.5-11 ms on the 1.25 ms world
(threshold 2 IMU periods = 2.5 ms), 12-16 ms on the 4 ms world. (b) open until the G3/G5 thresholds exist; the
spreads are recorded in `spread.json` per batch. (c) MET: cause = mode commands sent over UDP into gz, which is not
lockstepped with PX4, so a command lands on a different IMU tick per run; tracking spreads of the same order with
the window anchored on the logged mode change (<30 % relative on non-floor metrics). (d) in force. Thresholds not
changed. Remedy candidates (stage 1, before G3): lockstep gz, or switch modes inside PX4 at a scheduled sim time.
Effort metric: raw derivative RMS is sample-rate dependent (A-11, closed s17), so G4 effort is defined at a fixed
bandwidth on a uniform grid.

G1 status (2026-11-16, s33). Thresholds unchanged; nothing marked passed (Q2, Q3, Q4 open).
- G1.1, G1.6(a): provisional under Q2-A/Q3-A as above. G1.2, G1.3, G1.4: met with two keys (second-key attitude
  angle fixed to the atan2 form, s33).
- G1.5: not tested; deferred per injector to G3/G5 if the owner accepts Q4-A.
- G1.6 re-fly with the baro fixes (`results/g16_set_s32/speed{4,1}/README.md`, 2 x 15 runs): spreads equal at speed
  1 and 4 (step delay <= 1.7 %, settle <= 1 IMU period, traj position <= 1.1 %, effort <= 2.5 %). (b) recorded,
  thresholds pending G3/G5. (c) remaining differences with known source and bound: Commander tick (Q3), EKF heading
  error A-19 (mechanism candidate s33: EKF2 declination vs sim field and mag-bias state; hover attitude spread
  0.86-0.93 deg), EKF-truth height A-14/A-20 (<= 0.174 m, 2/30 runs with 0.72 m initial baro bias). (d) in force.


## G3-G8 test text, S64 amendments (superseded by G3-G8 FINAL S94 below, kept as history)
Draft: `design/gates_g3_g8_draft_s64.md` (T130, sonnet, every number PROPOSED). Each gate's section here is finalised,
with its numbers, before that gate's first pre-test; until then the draft is the stage-5 acceptance target. Orchestrator
review S64, amendments that override the draft:
- Draft item 7 resolved: command is thrust fraction (THR_MDL_FAC 1 inverts thrust ~ w^2), hover thrust fraction 0.137 = (999/2700)^2, so thrust/weight = 7.3, not 53. Consequence: "available thrust
  0.7" (G3) and "sag 0.6" (G5.10) leave 5x hover thrust and do not saturate anything on this airframe. G3 keeps the
  owner's 1.0-0.7 range (owner value) and ADDS a saturation corner sized on hover: available thrust down to 2.0 x hover
  (scale 0.27); G5.10 is sized the same way (scale ~0.2, T/W ~1.5) plus an aggressive manoeuvre that saturates at full scale.
- G3 G1-error factor = controller G1 (control effectiveness) vs plant, x[0.5, 2] per axis, not a rotor-inertia map.
- G4 metric reported on two cut-offs (4 Hz and 20 Hz) until the noise-profile sources fix the band; the S64 pre-look
  (`results/stage3_s64/README.md`) gives the quiet-sim floor: motor command HF RMS 2.7e-4, rpm HF RMS ~8 rpm (0.1 % of hover).
- G4 acro case needs an RC stick quantisation/sample-rate model (r_dot_f path, S64 pre-look) before r_dot_f in acro is closed.
- Hooks marked NOT FOUND (loop delay, GNSS latency, vibration scale) are to be checked against stage-1 simulator work
  (STATE/JOURNAL, `sim_review.md`) before being built: the draft read only `scenarios.py`.


## G4 verdict at freeze-7 (S178, 2026-11-21): NOT PASSED
Evidence: `results/freeze7_s177/G4_SCORES.md` (18 runs, both keyed scripts, S175 rules). R20, C20, R4 and clip rows 18/18
PASS; harsh-hover items 1-3 PASS 3/3 (item 2 both keys). Command chatter (20-100 Hz detector): hover 1/9 FAIL
(hover_harsh_s1, 20.0 Hz, RMS 9.7e-4), cruise 9/9 FAIL on both keys: 33.2-33.5 Hz line through the lemniscate (about
3x floor; the freeze-6 89 Hz line is gone) and the 20-22 Hz line in AUTO_LAND (3.6-9.6x floor). PID on the same cruise
seed was clean (S176), so the failure is INDI-specific. Outside the gate scope, noted: harsh cruise shows sustained
p/q rate flags of 11-13 dps (item 2 applies to harsh hover only). Under the freeze discipline, one session of cause
search (on logs) follows; a fix shown on a log changes firmware, invalidates the G4 rows and re-flies them, and this
verdict is then re-opened.


## G2 verdict at freeze-7 (S179, 2026-11-21): NOT PASSED
Evidence: `results/g2_outer_freeze7_s177/SCORES.md` (24 outer cells, keyed scorer + key2.md),
`results/g2_spot_freeze7_s178/SCORES.md` (2 spot cells, primary only). Outer xy: phase margin 38.4-44.8 deg on 13 of
16 cells (limit 45; worst pt0_ax2_r400_s1 38.4), GM 11.3-12.9 dB, DM 190-280 ms. Outer z: PM 61-71 deg PASS
(pt1_ax3_r800_s1 invalid, no coherent bins). Spot: attitude pitch400_s1 PM 43.0 (freeze-6 53.4) FAIL; rate
roll800_fwdef_s2 PM 47.8 PASS (freeze-6 54.3). Cause: the freeze-7 xy gains MC_INDI_XY_P/VP 1.9/3.6 (D-OFFB-POSVEL,
model predicted 46 deg); its overturn rule is met. Q16 A (PASSED once these cells pass) does not apply. The freeze-6
67/67 evidence stands for the freeze-6 gains only. Next: gain probe (results/g55_gain_probe_s179), then freeze-8.


## G4 re-score under Q18 (S180, 2026-11-21): verdict unchanged, NOT PASSED
Evidence: `results/freeze7_s177/q18_rescore_s180/KEY1.md`, `KEY2.md` (both keys with the skip, self-tests incl. break
check). Both keys' gate span is the airborne span, which ends 1-2 s before ground_contact: 0 windows skipped, no
verdict moves. Hover 1/9 FAIL: hover_harsh_s1 20.0 Hz, 9.7e-4, all 4 motors, take-off/loiter (not touchdown:
ground_contact 104.5 s, flag at ~12-18 s key 1); PID hover_harsh s1-s3 clean. Cruise 9/9 FAIL: 33.0-33.5 Hz line in
the lemniscate, both keys. The AUTO_LAND 20-22 Hz flags came from the whole-log phase script (S176), not the gate
span; with the span extended to the last sample, land windows hold 20-23.5 Hz 1.2-4.7e-3 (INDI) and 20-26 Hz
1.1-1.5e-3 (PID, 5 runs), reported only. Both keys agree on the GP probe (XY_P 1.2) lemniscate lines m3 33.5 Hz and
m2 89.25 Hz (`results/g55_gain_probe_s179/RECONCILE_S180.md`): F2 targets these.


## G2 verdict at freeze-8 (S182, 2026-11-21): NOT PASSED
Evidence: `results/freeze8_s181/G2_SCORES.md` (24 outer cells, keyed scorer + `g2o/key2.md`; 2 spot cells, primary
only as at freeze-7). Outer: 24/24 PASS on margins (xy PM 49.9-63.7 deg, GM >= 10.8 dB; z PM >= 60.2, no GM crossing;
DM >= 240 ms), holes 24/24 PASS; key2 agrees on 22/24 (pt0_ax3_r400_s2, pt1_ax3_r400_s1 dPM 3.5/3.6 deg > 3 tol, z
PM >= 60 so no verdict effect). Spot: rate roll800_fwdef_s2 PM 41.3 FAIL (freeze-7 47.8, freeze-6 54.3); attitude
ax2_r400_s1 PM 42.2 FAIL (43.0, 53.4), GM 13.6 (19.1). The freeze-7 attribution of the attitude drop to the xy gains
is contradicted (xy back to 1.2, attitude spot unchanged). G2-STEP rows still flying; they cannot lift the verdict.
Next: one session of cause search on the spot drop since freeze-6 (D-FREEZE-8 overturn), PID reference first.


## G2 verdict at freeze-9 (S184, 2026-11-21): PASSED
Evidence: `results/freeze9_s183/G2_SCORES.md` (outer table, G2-STEP, spot, section "Re-score S184" after hole
re-flies; keyed scorer + `g2o/key2.md`). Outer 24/24 meet the limits: xy PM >= 48.5 deg, GM >= 13.4 dB; z PM >= 59.9,
no GM crossing (key2 plateau GM >= 14.0 where found); DM >= 231 ms. Spot (Q16 A): rate roll800_fwdef_s2 PM 47.3, GM
16.1, holes PASS; attitude ax2_r400_s1 PM 47.4, GM 13.2, holes PASS (primary only, as freeze-8). G2-STEP 9/9, both
keys (roll/pitch settle <= 345 of 450 ms, yaw <= 1180 of 1350). Evidence limits carried: (1) pt1_ax3_r800_s1 hole
report FAIL on max gap 13.75/15.0 ms only (missing 0.016/0.017 %, under the 0.1 % of evidence limit 1; the 10 ms bound
was withdrawn by Q2); flown three times, PM 63.1/61.0/59.9, result unchanged, counted. (2) key2 BLOCKED on 3 ax3 cells
(dPM 3.3 deg on two, GM found by key2 only, 20.9 dB, on the third); both keys above the limits in each. (3) rate and
attitude spot margins are thin (+2.3/+2.4 deg). (4) 3 rate x-check groups and A-51 as in Q16 A. 250 Hz not measured.


## G4 verdict at freeze-9 (S184, 2026-11-21): NOT PASSED
Evidence: `results/freeze9_s183/G4_SCORES.md` (18 INDI runs, both keys with the Q19 skip; PID refs `g4_pid/`),
`results/freeze9_s183/g4/Q19_KEY2_REVIEW.md` (second key: skip correct in both keys, guard data correct, guard
comparison not coded, metric undefined in the S183 text -> Q20). Pass: effort R20/C20/R4/clip 18/18; item 1 18/18;
chatter (Q19 skip) 0/18 flagged both keys (max line 4.2e-4, floor 5e-4); item 2 harsh hover 3/3, quiet/typ 12/12,
harsh cruise flagged 3/3 (p 11.9-12.7, q 11.3-12.0 dps; informational per S183); item 3 harsh hover 3/3 (cruise
offsets 0.11-0.22 m reported only, as S180). Fail: PID guard. Flagged-line reading: INDI holds a 20.0-20.8 Hz line
5.0-5.3e-4 inside skipped windows at 5 of 16 transitions (17->4 hover_harsh_s2, cruise_harsh_s1; 14->18
hover_harsh_s1/s2, cruise_harsh_s2), PID unflagged there (2.7-4.4e-4). Any-window reading: 9 of 12 fail. The verdict
is NOT PASSED under both readings. Next: one session of cause search on the INDI 20 Hz transition line (PID clean).


## G4 verdict at freeze-9 under Q20 (S187, 2026-11-21): PASSED
Evidence: `results/freeze9_s183/G4_SCORES.md` (all rows other than the guard, S184, both keys), guard re-score under
the S187 rule (no re-fly) in `results/freeze9_s183/g4/GUARD_Q20_KEY1.md` and `GUARD_Q20_KEY2.md` (scripts
`bench/g4_guard_q20_key1.py`, `bench/g4_guard_q20_key2.py`, written independently, each with a synthetic self-test).
Both keys: 54 transitions in 18 INDI runs, 0 checked, 0 FAIL; max INDI narrow-band RMS in a skipped window 4.84e-4
(hover_harsh_s2 17->4, 20.0 Hz), below the 5e-4 flag; 14->18 2.3-2.95e-4. Reported, not checked: 17->4 INDI/PID narrow
RMS 2.94/3.78, 4.84/4.28, 4.47/3.93, 2.86/3.88 e-4 (4 s windows, ratio 0.78-1.14). With effort 18/18, item 1 18/18,
chatter 0/18, item 2 and item 3 harsh hover 3/3 (S184), every G4 row passes. Limits carried: harsh-cruise rate flags
informational (S183); cruise item-3 offsets 0.11-0.22 m equal PID (S180); the 20 Hz take-off->loiter transient exists
in both stacks at 0.05 % of full command; cruise_harsh_s2 exclusion of freeze-8 is history only (freeze-9 flew it).


## G3 verdict at freeze-10 (S199, 2026-11-22): NOT PASSED
Evidence: `results/g3_campaign_f10/` (300/300 runs at speed 4, FREEZE-10 binary d220e193, `SCORES.tsv`, both keys per
run), `FAILS_S199.md` (classification), `results/g3_refly_s199/SUMMARY.md` (speed-1 re-fly and PID reference of the same
draws, campaign speed rule and reference-before-cause rule).
- Item 1 (no LOC, no quota): FAIL. Run 245 (corner C1: controller G1 x2, tau x3, delay 10 ms) diverges in a growing 2 Hz
  pitch oscillation and falls (watchdog height < 0.3 m at 64.7 s; speed 1: 65.05 s). Run 264 (corner C3: saturation hook
  0.351 with weak motor 0.709) tilts past 60 deg at the fault (60.7 s; speed 1: 60.9 s). PID flies both draws without LOC.
- Item 2 (no sustained oscillation, no quota): FAIL. 79 of 297 scored runs fail on at least one key (key 1 73, key 2 45).
  Real lines: class A, 10.75-11.5 Hz pitch, 8 runs (high delay, fast motor, controller G1 below plant); class B, 2.0-2.5
  Hz, 37 runs (high delay, slow motor; corners C1 and C6 fail 19/19 scored). Reproduced at speed 1 on 283 (A) and 239
  (B), where PID passes; 008 (A) also fails for PID (other axis, 161-207 dps), a draw shared with PID. Class C (25 runs,
  key 1 only) are landing windows that key 2 skips by design; class D (9, key 1 only) are borderline 2 Hz lines.
- Items 3-6: 15 item-3 misses in 297 scored runs (94.95 %, all within the speed-1 spread of their limit); items 4-6
  not reported separately by the classification. Not decisive given items 1-2.
- Aborts: 039 is a harness artefact (LAND overridden by the stick re-centre; both stacks hover until the wall
  timeout, re-flown at speed 1), not a control failure.
The remaining 77 item-2 indices were not re-flown at speed 1: the verdict does not depend on them (item 1 fails on two
confirmed, INDI-specific runs). Step back: QUESTIONS.md Q26.


## G3 verdict, re-fly with drawn controller ACT_TC (S213, 2026-11-23): NOT PASSED (campaign halted)
Evidence: `results/g3_refly_actc_s212/` (chain C212, freeze-10 firmware and params, controller ACT_TC drawn in the S211
box; SCORES.tsv, progress.txt, HALT_ON_FAIL.json) and `speed1_s213/README.md` (speed-1 and PID reference flights).
- 25 runs flown (block 1, critical first). Halt 1, run 022 (draw 262, C3): item 2 FAIL on both keys at speed 4, not
  reproduced at speed 1 (S208 rule), so not counted; the chain resumed. PID on the same draw fails item 2 (2.0 Hz).
- Halt 2, run 024 (draw 264, C3: thrust scale 0.351, motor 3 at 0.709, mass 1.3): item 1 loss of control, tilt > 60 deg
  at 60.78 s (speed 4) and 61.03 s (speed 1), controller ACT_TC 0.0177. The freeze-10 flights of the same plant
  (ACT_TC 0.033) lost control at 60.67 s and 60.91 s: the failure does not depend on ACT_TC. PID flies the draw without
  loss of control (tilt max 40 deg). Under S211b a halted campaign is NOT PASSED; under the failure-explanation rule
  this is an INDI-specific failure, class (b) or (c) still to be shown by factor restoration (Q31).
- Item 3 is not scored for the verdict: its window is open in Q30 (run 022 0.308 m at speed 1 against 0.30 m).


## G3 verdict, route B (S242, 2026-11-26): NOT PASSED (campaign halted at run 003)
- Route B (Owner amendment S225), 300 fail-fast on 903eae63, results/g3_routeB_s239/campaign: halted at run 003
  (HALT_S240.md). Speed-1 re-fly and PID references: results/g3_routeB_s239/REF_S241.md (keys 1 and 2 agree on
  every item).
- Item 2, draw 3 (slow motors tau x2.4-2.8): INDI q line at 2.00 Hz, sustained, both keys, reproduced at speed 1.
  PID on the same draw and seed: item 2 PASS. INDI-specific failure -> G3 NOT PASSED.
- Item 4, draws 2 and 3: INDI 0.834 / 0.553 m (re-fly 0.546 m), PID 0.862 / 0.917 m, limit 0.5 m. Fails in both
  stacks: whether this is a test defect is owner question Q35 (blocking for item 4 rows). It does not change the
  verdict, which item 2 decides.
- Route B was the last route of D-OWNER-Q32: next step is owner question Q35.


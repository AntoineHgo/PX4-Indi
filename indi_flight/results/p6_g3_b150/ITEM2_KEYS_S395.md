# G3 item 2: why key 1 and key 2 disagree (S395, read-only)

Scope: INDI B150 draws 10 17 21 34 35 45 55 59 60 74 and PID60 draws 13 19 21 22 (tally rerun at S395; 74 and PID 22 are new).
No scorer, GATES or DECISIONS file was edited. Chatter is excluded from item 2 by both keys and not counted here.
Times below are seconds since ulog start (key 2 works on the absolute px4 clock, converted). Per-window values come from
my own re-computation with each key's detector arithmetic on the archived logs (script `/tmp/claude-1001/s/trace.py`,
scratch, not part of the repo); the keys' own JSON (`build/g3p6/{b150,pid60}/checks/run_NNN_lhs.key{1,2}.json`) agree with it
on every verdict and line start. I did not re-run the scorers themselves.

## Limit as written (GATES.md 325, 785-788)
No sustained oscillation on p, q, r and position, whole flight. Detector: 4 s Hann windows, 1 s step, band 2-40 Hz, peak > 20 x
band median and line RMS >= 5 dps, 3 consecutive windows within +-10 % in frequency. Windows containing a fault/gust step start
are skipped (S225). Class C (GATES 785, Q27 item 6): windows overlapping the 3 s after a `nav_state` change are skipped,
"on both keys (key 1 `g3_score.sh --skip-nav-change`)", and the skipped land-entry lines are tabled for both stacks.

## Two causes, found in code
**Cause 1, nav-change skip is on in key 2 and off in key 1 (13 of 14 draws touch it).**
- Key 2 always skips: `g3_checks_key2.py` 40 (window vs `(c, c+3 s)`), 67 (`skip` built from `nav_t`), 423 (`nav_t` from `vehicle_status`).
- Key 1 skips only if `--skip-nav-change` is given: `g3_checks.py` 556 (flag), 572-573 (`navc if a.skip_nav_change else None`), 416.
  `g3_score.sh` 45 passes the flag (comment at line 14), but the P6 driver `g3p6_post.sh` line 43 calls
  `g3_checks.py "$ulg" --run-json "$rj" $flags --json ...` without it. The key 1 JSONs confirm it: `item2_skipped_windows`
  lists only the 8 step-start windows, no nav windows.
- Every INDI/PID run has nav_state changes 4->17->4->2 (take-off), 2->23 (about 40-42 s), 23->2 (about 121.6-123.9 s) and
  2->18 (land, about 127.6-129.9 s) (draw 55, read from the log; other draws shift by under 2.3 s; meaning of the numbers
  taken from the log, not from a state table I checked). The 23->2 edge ends the INDI segment; the 3 s after it
  (windows starting about 118-125 s) is what key 2 drops.
This is a departure of the P6 invocation from the GATES text (type b), not a defect in the scorer: key 1 is correct when given
the flag. Fixing it is re-scoring with the documented flag (rule B conformance); I did not run it.

**Cause 2, window phase (type a).** The two keys start their 4 s / 1 s window grid at different samples: key 1 at the first
sample above 1.0 m (`g3_checks.py` 74 `AIRBORNE_M`, 381, grid at 415), key 2 at the first sample above 0.3 m over the first 800
samples (`g3_checks_key2.py` 372). Key 2 starts 0.72-0.75 s earlier in every log, so its windows sit 0.25-0.3 s off key 1's.
Other differences are immaterial: `>=` 5 dps (key 1 152-153) vs `>` 5 dps (key 2 59), identical Hann PSD and +-2 bin line RMS,
same +-10 % chain rule (key 1 156-165, key 2 54-64), same 3-window rule.

## Table (rms = line RMS dps at the flagged window; limit 5)
| draw | key 1 | key 2 | reason | class |
|---|---|---|---|---|
| INDI 10 | p 2 windows (49.7 s 16.1, 50.7 s 16.4; 48.7 s 2.6, 51.7 s <2) PASS | p 3 windows 2.0 Hz (49.0 s 6.25, 50.0 s 18.4, 51.0 s 12.9) FAIL | 2.0 Hz burst of about 3 s between the two steps (45.1, 57.1); the 3rd window clears 5 dps on key 2 only (phase) | (a), band edge 2.0 Hz |
| INDI 34 | p 2.0 Hz 3 windows 66.5-68.5 s (11.3, 18.6, 8.5) FAIL | 66.8 s 15.0, 67.8 s 17.1, 68.8 s 3.0: 2 windows PASS | same burst, 3rd window 8.5 vs 3.0 (phase) | (a), band edge |
| INDI 74 | q 2.0 Hz 3 windows 66.8-68.8 s (8.9, 14.7, 6.5) FAIL | 67.0 s 11.4, 68.0 s 13.7, 69.0 s 4.0: 2 windows PASS | same, 3rd window 6.5 vs 4.0 | (a), band edge |
| PID 21 | q 11 Hz windows 75-77 s (5.26, 7.89, 5.53) FAIL | 75.3 s 6.3, 76.3 s 7.7, 77.3 s 4.4: 2 windows PASS (plus late nav lines, below) | 3rd window 5.53 vs 4.43, 5 dps floor | (a), 5 dps floor |
| INDI 45 | p 10 Hz, 5 windows 26-30 s (6.6, 6.4, 5.06, 5.06, 5.06) FAIL | only 34.3 s 5.14 PASS | all inside the nav skip (nav edges at 25.5 and 30.1 s, windows 22-33 s dropped by key 2); values at the 5 dps floor | cause 1 |
| INDI 17 | p 3.25 Hz, 122-124 s (17.8, 16.9, 5.6) FAIL | PASS | overlaps nav 23->2 at 123.9 s | cause 1 |
| INDI 21 | q 11 Hz, 8 windows 120.5-127.5 s, up to 48 dps FAIL | PASS | all windows overlap nav 122.9 s or the land edge 128.9 s | cause 1 |
| INDI 35 | q 2.25-2.5 Hz, 120.2-122.2 s (7.8, 14.0, 6.1) FAIL | PASS | overlaps nav 122.9 s | cause 1 |
| INDI 55 | p 2.0 Hz, 118.7-120.7 s (5.5, 12.5, 7.3) FAIL | PASS (mid-flight 75.7/76.7 s: 2 windows in both keys) | overlaps nav 121.6 s | cause 1 |
| INDI 59 | q 2.0 Hz, 119.9-121.9 s (5.4, 11.1, 5.8) FAIL | PASS | overlaps nav 122.7 s | cause 1 |
| INDI 60 | p 3.5-3.75 Hz, 119.6-121.6 s (23.6, 23.9, 7.0) FAIL | PASS | overlaps nav 121.75 s | cause 1 |
| PID 13 | q 2.0 Hz, 118.8-120.8 s (6.1, 15.4, 9.6) FAIL | PASS | overlaps nav 121.7 s | cause 1 |
| PID 19 | p 2.5 Hz, 120.0-122.0 s (6.4, 11.7, 5.5) FAIL | PASS | overlaps nav 122.7 s | cause 1 |
| PID 22 | q 2.0 Hz, 118.9-120.9 s (5.3, 12.5, 7.4) FAIL | PASS | overlaps nav 121.75 s | cause 1 |

Every key 1 fail in the cause 1 rows lies at or after 118.7 s (the land-entry segment), except INDI 45 (26-30 s, take-off
nav edges). Draw 21 (INDI) and PID 21 also have 10-48 dps 11 Hz lines in the land-entry windows; GATES 785 requires these to be
tabled for both stacks (not done here, listed so they are not lost).

## Proposed verdicts under the precedent (rule C)
Precedent applied: S337 / D-AUTO-C-G4AGREE, each key judged on the limit as written, no relative agreement tolerance;
D-AUTO-C-G3ITEM2, band-edge and 5 dps-floor flags are counted, not argued away.
- **Cause 1 draws (INDI 17 21 35 45 55 59 60; PID 13 19 22): item 2 PASS.** The limit as written (GATES 785) includes the nav
  skip on both keys; key 1 as invoked in P6 did not apply it. Key 1 must be re-scored with `--skip-nav-change`; I expect it to
  agree with key 2 on each, but have not run it. Tabling the skipped land-entry lines (incl. INDI 21 at 48 dps) is owed.
- **INDI 10: item 2 FAIL (key 2), unresolved against key 1.** Real 2.0 Hz burst, 18 dps peak; key 1 sees 2 of 3 windows.
- **INDI 34, INDI 74, PID 21: item 2 FAIL on key 1, PASS on key 2** under the same reading; real bursts of 8-18 dps (INDI) /
  5-8 dps (PID 21), the third window is the only difference.
- **Plain statement of the ambiguity.** The GATES text fixes window length, step and the 3-window rule but not where the grid
  starts, so both phases are "as written". S337 says each key is judged on the limit; it does not say what to do when two
  conformant keys give opposite verdicts on one run. The only written rule is GATES 834 (route B chain): halt on a failure
  "confirmed on both keys"; GATES 765 counted "at least one key". Which applies to the P6 campaign verdict is not stated
  that I could find. Under "any key" INDI 10, 34, 74 and PID 21 fail; under "both keys" they pass. If the owner wants one
  answer, the cheap objective test is a fixed grid origin (e.g. both keys start at the same airborne sample) - that would be a
  rule B change to a scorer, not proposed or made here. Every draw in this group is also within 1-3 dps of the floor in at
  least one window of one key, so type (a) is the right class; none is a scorer defect.
- INDI-vs-PID: the PID reference shows the same two causes (3 of 4 PID disagreements are cause 1), so none of this is
  INDI-specific except the size of the INDI bursts (up to 18 dps vs 8 for PID 21).

## Unverified
- Name of nav_state 23 and of the 23->2 edge (read as numbers from the log only).
- The re-scored key 1 outcome with `--skip-nav-change` is inferred from my own window computation, not from running
  `g3_checks.py`.
- Whether the P6 campaign rule is "any key" or "both keys" (see above).

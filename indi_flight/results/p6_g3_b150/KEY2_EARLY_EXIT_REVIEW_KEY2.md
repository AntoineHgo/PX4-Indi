# Review of key-2 early-exit scorer (e6267c639b), G3 B150 - reviewer's own check
Verdict: AGREES (code matches GATES "Scorer conformance ... G3 early exit"; 0 BLOCKER, 1 MAJOR (disclosure), 2 MINOR).
Reviewed: bench/g3_checks_key2_early_exit.py + bench/tests/test_g3_checks_key2_early_exit.py at e6267c639b. Nothing edited.

## Checks
1. Window: run_058 g3_timeline exit_t_us=64.097 s, event_t0_us=58.086, motor_fault set, erpm_loss.on_us=62.987. Wrapper window
   [58.086, 69.097] = [min(fault onsets), exit_t_us + 5 s]; fields correct, same clock as key 2 (sim/ulog). Telemetry-only window
   also reported (same verdict on 058). Key 1 uses erpm_loss.on_us only (so a narrower start); key 2 starts earlier = stricter. OK.
2. Item 1 limits: the wrapper calls k2.loc()/k2.excursion() unchanged (tilt >60 deg > 0.2 s, drop > 2.0 m, excursion > 5 m (EXC_LIMIT),
   NaN, ground contact). No thresholds re-declared. Identical. Draw 058: key2 FAIL 85.7 deg / 0.376 s (key 1: 0.375 s). OK.
3. Land/RTL cut: GATES LOC text says height drop / ground contact / excursion are "outside land/RTL"; key 1 (g3_checks.evaluate,
   tl = min(te, t_land)) does the identical cut, key 2 on normal runs too. So the cut is what the text and key 1 do, not a new
   loophole. Tilt and NaN run over the whole window in both. Context numbers (058): excursion 0.65 m cut vs 5.78 m whole window.
4. Non-exit passthrough: draw 069 staged (flight.ulg from .zst + run.json), wrapper vs g3_checks_key2.py with --wind --out:
   stdout and output JSON cmp-identical.
5. Self-test: 9 tests OK. Mutation (window end exit+0 in a temp copy): 4 tests fail. Mutation reverted only in the temp copy.

## Findings
- MAJOR (disclosure, not a code defect): in all 16 early-exit draws the land/RTL start precedes the exit (0.12 to 0.99 s before), so
  the cut makes the post-exit stock failsafe fully uncounted for drop/contact/excursion. Whole-window values would flip the verdict
  on 11 draws that now PASS (excursion >5 m: 008, 015, 033, 040, 043, 048, 050, 066; drop >2 m: 027, 048, 062; 070 and 058 already
  fail on other grounds / tilt). Excursion is vs the lemniscate setpoint, which the stock failsafe does not follow, so the cut is
  defensible and matches GATES + key 1; the owner should still see this in the tally. Fields item1_loc.*_full_window_* carry it.
- MINOR: the self-test has no excursion case (position_mode=False everywhere); the excursion path is exercised only by the real
  draws. Add one synthetic excursion-inside/after-land case when convenient.
- MINOR: onset differs from key 1 (key 1 erpm_loss.on_us only; key 2 the earliest fault). Not verdict-changing on the 16 draws,
  but say so in the tally text. GATES does not define "fault onset" to one field.

# Key 2 early-exit scoring, B150 (S394)
Scorer: `indi_flight/bench/g3_checks_key2_early_exit.py` (independent of key 1; written from GATES.md "Scorer conformance ... G3 early exit"
and key 2's own `loc()`/`excursion()`). Test: `indi_flight/bench/tests/test_g3_checks_key2_early_exit.py`. Not committed.

## Design
- Early exit = run.json `g3_timeline.early_exit` true. Other runs: handed unchanged to `g3_checks_key2.py` (subprocess, same args).
- Window = [onset, exit + 5 s], run.json clock (= ulog sim clock, as key 2). Fields: exit = `g3_timeline.exit_t_us` (commander exit to stock);
  onset = earliest injected fault = min(`event_t0_us` if `motor_fault` is set (plant step, key 2's fault@t0), `erpm_loss.on_us`,
  `erpm_frozen.on_us`). Why: "fault onset" is not defined to one field; the earliest fault gives the widest window (conservative).
  A narrower window from the first telemetry fault is also scored (`early_exit_info.window_telemetry_onset`); verdicts identical on all 16.
- Item 1 = key 2's `loc()` on the window samples, limits unchanged: tilt > 60 deg for > 0.2 s, drop > 2.0 m, excursion > 5 m, NaN, ground contact.
  As in key 2, drop, ground contact and excursion run to the land/RTL start (nav_state or commanded land) when it falls in the window
  ("outside land/RTL", GATES LOC); tilt and NaN run over the whole window. Whole-window values are reported beside (`*_full_window_*`).
- Items 2-5 (and item 6, chatter): string "NOT REACHED (exit at t s, reason)". `pass` = item 1 verdict (tally convention, as key 1);
  `pass_all_items` always false; `result` text says items 2-5 not reached. JSON = key 2 normal shape + `early_exit`, `early_exit_info`.
- Output: build/g3p6/b150/checks/run_III_lhs.key2.{json,txt}. Flags as g3p6_post.sh (--wind all; --sag 008 033 040).

## Checks
- Self-test (9 cases, known answers): tilt 75 deg for 0.5 s at exit+2 s -> FAIL; same at exit+5.5 s and before onset -> PASS; 0.1 s spike -> PASS;
  items 2-5 never PASS; drop after land start excluded; log shorter than exit+5 s -> error; non-exit passthrough (args forwarded unchanged).
  Break-check: window end exit+0 (KEY2EE_POST_EXIT_S=0) makes 3 tests fail. Result: OK.
- Byte identity (non-exit): draws 000 and 069 staged as the post script does; wrapper `.json` and `.txt` cmp-identical to the stored
  checks/run_000_lhs.key2.* and run_069_lhs.key2.* (produced by g3_checks_key2.py).

## Per draw (item 1: key 2 tilt max / >60 deg time, peak time vs exit; key 1 from checks/*.key1.json)
- 008: key2 PASS 55.9 deg/0.000 s (peak +1.89 s vs exit) | key1 PASS 55.9 deg/0.000 s | agree yes
- 015: key2 PASS 58.8 deg/0.000 s (peak +2.38 s vs exit) | key1 PASS 58.8 deg/0.000 s | agree yes
- 025: key2 PASS 25.7 deg/0.000 s (peak -0.44 s vs exit) | key1 PASS 25.7 deg/0.000 s | agree yes
- 027: key2 PASS 45.7 deg/0.000 s (peak -0.12 s vs exit) | key1 PASS 45.7 deg/0.000 s | agree yes
- 033: key2 PASS 51.2 deg/0.000 s (peak +1.94 s vs exit) | key1 PASS 51.2 deg/0.000 s | agree yes
- 039: key2 PASS 15.4 deg/0.000 s (peak -0.88 s vs exit) | key1 PASS 15.4 deg/0.000 s | agree yes
- 040: key2 PASS 57.0 deg/0.000 s (peak +2.39 s vs exit) | key1 PASS 57.0 deg/0.000 s | agree yes
- 043: key2 PASS 61.6 deg/0.140 s (peak +1.82 s vs exit) | key1 PASS 61.6 deg/0.139 s | agree yes
- 048: key2 PASS 70.6 deg/0.094 s (peak -0.78 s vs exit) | key1 PASS 70.6 deg/0.093 s | agree yes
- 050: key2 PASS 57.1 deg/0.000 s (peak +2.24 s vs exit) | key1 PASS 57.1 deg/0.000 s | agree yes
- 056: key2 PASS 11.8 deg/0.000 s (peak -3.62 s vs exit) | key1 PASS 11.1 deg/0.000 s | agree yes
- 058: key2 FAIL 85.7 deg/0.376 s (peak +1.55 s vs exit) | key1 FAIL 85.7 deg/0.375 s | agree yes
- 061: key2 PASS 25.3 deg/0.000 s (peak -0.88 s vs exit) | key1 PASS 25.3 deg/0.000 s | agree yes
- 062: key2 PASS 83.8 deg/0.189 s (peak -0.88 s vs exit) | key1 PASS 83.8 deg/0.188 s | agree yes
- 066: key2 PASS 53.1 deg/0.000 s (peak +2.03 s vs exit) | key1 PASS 53.1 deg/0.000 s | agree yes
- 070: key2 FAIL 136.2 deg/0.260 s (peak -0.80 s vs exit) | key1 none - | agree n/a (no key1 json)

## Notes
- Key 2 and key 1 agree on all 15 draws that have a key 1 json. 070 has no key 1 json yet (key1.txt only); key 2: FAIL (tilt 136 deg, 0.260 s,
  peak 0.80 s BEFORE the exit; vehicle is already in the land/RTL failsafe, nav change 0.86 s before exit).
- 058: FAIL, tilt 85.7 deg, 0.376 s above 60 deg, peak at exit + 1.55 s (after the exit to stock; land/RTL nav change was 0.77 s before exit).
- Near the limit: 062 (0.189 s vs 0.2 s limit, 0.011 s margin), 043 (0.140 s), 048 (0.094 s). 062 and 070 peaks occur before the exit.
- Unverified / judgement: excursion and drop are truncated at the land/RTL start as key 2 does. Over the whole window the excursion exceeds 5 m on
  008 015 033 040 043 048 050 058 066 070 (up to 20 m on 048) and the drop reaches 2.1-3.0 m on 027 048 062 070: this is the stock failsafe
  RTL/land after the exit, not a commanded landing, and no ground contact. Verdict impact if the owner wants it counted: many draws would FAIL.
  `item1_loc.*_full_window_*` hold the numbers. The tilt rule needs no such choice.
- Independence: I read key 1's output JSONs (058, 008) before coding, to see the `pass` convention; they also show key 1's window
  (onset = telemetry loss). I did not open key 1's code or CHECKER_EXIT notes. The onset choice and the land/RTL truncation were made
  from the GATES text and key 2's code; a first run without the drop truncation had flipped 027 048 062 070 to FAIL, and the truncation
  was then added because GATES LOC says drop and excursion are "outside land/RTL" (it also brings the keys together).

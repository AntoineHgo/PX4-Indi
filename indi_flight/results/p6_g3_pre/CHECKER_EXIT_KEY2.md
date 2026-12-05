# Second key: G3 early-exit scorer wrapper (commit fdcd6a4609)
Reviewed bench/g3_checks_early_exit.py + tests against GATES.md "Scorer conformance (2026-12-05, rule B (iii))". Python: /tmp/g3venv/bin/python.

Verdict: DISAGREES (1 MAJOR, 2 MINOR). Everything else in the spec agrees.

AGREES
- Window: a = erpm_loss.on_us (else g3_timeline.event_t0_us) in us*1e-6 - ulog start_s; b = exit_t_us*1e-6 - start_s + 5.0 s. Units and base consistent (ulog s).
- Limits: item 1 calls G.evaluate unchanged (TILT_DEG, TILT_S, DROP_M 2.0, CONTACT_M, EXCURSION_M); no limit is redefined in the wrapper.
- Items 2-5: only ever set to the string "NOT REACHED (...)"; no code path writes PASS for them. "result" says "items 2-5 NOT REACHED".
- Fall-through: no --run-json, no g3_timeline, or early_exit false/absent -> G.main() with unchanged argv (byte-identical by construction; parse_known_args reads only a copy of argv).
- Early_exit true but exit_t_us/event_t0_us missing -> KeyError (loud crash, not a silent PASS). Empty window -> ValueError.
- Self-test: 4/4 ok. Break-check (scratch copy, TAIL_S window +25 s): test_window fails with AssertionError, as it should.

MAJOR  Item 1 height-drop is lost. score() prepends a synthetic rest-height row at tt[k][0]-1e-3; evaluate() uses i0=searchsorted(tt, t0=a), which lands on that row (h=0) whenever the first real sample is > 1 ms after a. Drop is then measured from ground, not from the altitude at fault onset. Probe: 5 m hover dropping to 2 m inside the window (3 m drop, limit 2 m) gives height_drop_m 3.0 when the sample sits on a, but 0.0 and item1 PASS at grid offsets 2 and 4 ms. Real 200 Hz-ish truth is not aligned to on_us, so a drop-only LOC can PASS. Fix: pass t0 = first real row time (not a), or insert the rest row without it being counted, then add a test with a drop-only case and misaligned samples.
MINOR  Test never covers drop/contact/excursion or sample misalignment; it only tests tilt (hence the MAJOR passed).
MINOR  Excursion check is dead: sp is read from the whole log but the setpoint is then dropped to "sp=sp" only; confirm intended (hover setpoint may be NaN in INDI mode), and note the item-1 window omits the "z_rest" airborne-span rule on a vehicle already on ground at onset.
Not run on build/g3p6/telloss_probe real logs after the fix; re-score both key outputs once the MAJOR is fixed.

# G3 telemetry-loss exit draws (010, 015): scoring

Pass condition (GATES Q39; MODE_GATE_AMENDMENTS point 3): item 1 (no LOC) through fault, commander exit and 5 s after, under the
stock stack. No pass condition is stated for items 2-5 of an exit draw; the flight never reaches the main segment or the hold.

## Driver fix (indi_flight/bench/g3p6_run.py)
When the firmware leaves INDI and the driver ends the flight (`ended_after_exit`), run.json now gets a `g3_timeline` with
`early_exit`, `exit_t_us`, `exit_reason`, `segments_flown_us`, `event_t0_us`, `event_end_us` (planned), the unreached times
(main/hold/gust) as null and `items_not_reached`. Runs that complete are written by the unchanged branch (diff is one added elif).

## Existing runs (rebuilt, no re-fly): build/g3p6/telloss_probe/rebuild_timeline.py -> *.rebuilt.json
| run | exit (PX4 s) | item 1 (fault on to exit + 5 s) | items 2-5 |
| 010 x_tel_loss | 60.64 | PASS 47.8 deg / 0.076 m (existing checks_010_fault_window) | not reached (exit 1.0 s after fault onset, in the event hover, 58.6 s; main segment would start later) |
| 015 sampled   | 61.77 | PASS 48.3 deg / 0.081 m (existing checks_015_fault_window) | not reached (exit 0.36 s after fault onset, in the event hover) |

## Probe flight (draw 010, fixed driver): build/g3p6/telloss_probe/run_010_x_tel_loss.{json,ulg}
Exit at 61.73 s, flown OK, g3_timeline written. Item 1 over 60.74..66.73 s: tilt max 4.4 deg, no LOC, no NaN, no ground contact.
(Not the same flight as the pre run: tilt 4.4 vs 47.8 deg, the sim is not bit-repeatable here.)

## Checker (NOT changed; rule B (iii), described only)
`g3_checks.py --run-json` now no longer raises "event segment but no g3_timeline", but stops at `ap.error("run.json has no hold
event of >= 20 s")`, so it still cannot score an exit run. Needed for automatic scoring: in `main()`, when
`rj["g3_timeline"].get("early_exit")`, skip the item 3-5 windows, set the item 1 window to [fault on_us, exit_t_us + 5 s] and
report items 2-5 as "not reached (exit at t)". Until then the item 1 window is scored with --t0/--t1 as above.

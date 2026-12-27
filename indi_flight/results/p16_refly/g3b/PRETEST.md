# G3b pre-test: simulated eRPM loss seen again (W 7e34cc404b)

Binary: be1ef261023d9904e86499091bfeb68cc79d9c12c1bdb6f9e6bb1c236d15ebb5 (flown before: cdb0d9c4).
Flights: draws 25, 34, 0 at speed 1, all rc 0, lines kept in `status.txt`. Raw: `build/p16_refly/g3b/`.

## Review of the diff: OK
- DShot.cpp sets ESC_CONNECTION_TYPE_DSHOT (mixerChanged); failed BDShot frame: error count up, rpm held, fresh time.
- Readers of esc_connectiontype: McIndiControl.cpp:335 and MAVLink ESC_INFO (now reports 5). No other reader.
- `_esc_truth_pub` is a copy and carries type 5 too. Only set with _esc_feedback == 2.
- Counter: +1 per publish, as the driver (+1 per publish). Full loss: counter_delta == error_delta, so failed.
  Dropouts: a look that spans more frames than failures takes the newest report, rpm may be the held one.
- Seen, outside this fix: a real channel that stays silent is also marked offline; the SITL bridge keeps it online.

## Draw 25 (total loss, motor 1, 2 s): loss seen, mode left
- Type 5. First error count rise 63.293 s; rotor stale mask 2 from 63.318 s; nav_state 23 -> 5 at 63.804 s.
- Onset to nav_state 5: 0.51 s. v4 log: 0.19 s from stale to exit (0.24 s from nominal onset), v4 also 23 -> 5.
  By the driver's exit_t_us: 0.75 s here, 0.73 s in v4 (nominal onset).
- Likely latency chain (code, not measured): 20 ms age + 100 ms kRotorSpeedLoss + 300 ms arming check request
  interval + 100 ms commander cycle. 0.51 s is near its upper end.
- loop.sh's post step writes NO key JSON for an early exit ("no hold event"), and leaves the .ulg uncompressed.
  Expected: g3p6_final_score.sh uses the exit wrappers. Run by hand (/tmp/g3b_score.kRi4IA): both keys valid,
  item 1 PASS, items 2-5 NOT REACHED, key 2 max dt 1.25 ms.

## Draw 34 (dropout p 0.151, no loss): no unwanted exit
- Type 5. Failed frames per motor 0.150-0.152 of publishes (800 Hz). Stale and frozen never set in the mode.
- Same nav_state sequence as g3. Keys 1 and 2 valid and pass, items 1-6 pass; key 2 max dt 3.75 ms.
- NOT shown by the log: that the module rejects each dropped frame. A held rpm equals the last good value and
  stale needs 20 ms (16 frames) without a good one. Rests on the code and on draw 25 (same branch).

## Draw 0 (no failed frame): item results equal g3
Keys 1 and 2 valid, all items 1-6 pass in both, max dt 1.25 ms. Values g3 -> g3b (key 1):
- item 1 tilt max 42.33 -> 42.23 deg, height drop 0.025 -> 0.018 m, excursion 0.351 -> 0.405 m
- item 2 max rms ratio p 2.89 -> 3.20, q 3.08 -> 3.24, r 0.31 -> 0.26
- item 3 horizontal rms 0.029 -> 0.075 m
- item 4 horizontal rms 0.190 -> 0.188 m, vertical 0.070 -> 0.047 m
With no error count the changed code path gives the same result, so these differences are run-to-run spread.
Draw 34 (key 1): item 3 0.054 -> 0.035 m, item 4 0.298 -> 0.287 m horizontal, 0.056 -> 0.029 m vertical.

## Other
- esc_status as logged has steps up to 6 ms (logger topic); the "4 ms" gap check is taken from key 2 max dt.
- guard.sh blocked one of my commands (recursive rm on a variable path, scratch in /tmp). Re-run without the rm.

## Verdict: GO for the 150-draw batch (BIN_SHA8=be1ef261), scored with g3p6_final_score.sh

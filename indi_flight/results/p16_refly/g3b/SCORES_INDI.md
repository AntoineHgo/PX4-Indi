# G3b re-fly on 4d47c8d3 + sim fix 7e34cc404b (binary be1ef261): INDI scores (facts only, no verdict)

Source: `SCORE_SUMMARY_INDI.md` (150 draws, master seed 20261207); per-flight JSONs build/p16_refly/g3b_score/b150/checks.
v4 = 84a82071 (`../../p12_refly/g3_q67/`), first batch = `../g3/` (cdb0d9c4, rpm loss not visible). PID = p98 run,
reused. Key 1 and key 2 agree on every draw and item. Scored: 146 draws (28 early exits: item 1 only; 118 on items 2-5).
Unscored: 75, 76, 143 (entry refused), 93 (harness wall timeout in landing); see RC1.md.

## Item counts
| item | key 1 pass/fail | key 2 pass/fail | first batch fail (of) | v4 fail (of) | PID fail (of 150) |
|---|---|---|---|---|---|
| 1 | 146/0 | 146/0 | 0 (147) | 0 (147) | 0 |
| 2 | 118/0 | 118/0 | 0 (147) | 9 (119) | 7 |
| 3 | 118/0 | 118/0 | 0 (147) | 0 (119) | 1 |
| 4 | 107/11 | 107/11 | 13 (147) | 4 (119) | 150 |
| 5 | 111/7 | 111/7 | 9 (147) | 12 (119) | 3 |

Early exits: 28 (v4 28, first batch 0). Draws with any fail: 18 (first batch 22, v4 23). No fail, not early exit: 100.
- Item 4: 11 [22, 41, 89, 114, 116, 118, 125, 135-138]; 0 counted after Q35 C (ITEM4_Q35C.md).
- Item 2 PID-only on draws with an INDI verdict: 21, 105, 107; item 3: 21.

## Item 5 fails (value = max position error after return, event fault@t0; limit 0.3 m; all pass part B and the gust event)
| draw | INDI (m) | PID, same draw | v4 (m) | first batch (m) | class | telemetry faults |
|---|---|---|---|---|---|---|
| 46 | 0.379 | 0.237 pass | 0.800 | 0.315 | INDI-only | dropout |
| 47 | 0.430 | 0.193 pass | 0.368 | 0.381 | INDI-only | - |
| 108 | 0.303 | 0.168 pass | 0.533 | 0.307 | INDI-only | - |
| 145 (C6) | 0.311 | 0.270 pass | 0.644 | 0.335 | INDI-only | frozen |
| 146 (C6) | 0.414 | 0.222 pass | 0.406 | 0.440 | INDI-only | - |
| 147 (C6) | 0.370 | 0.335 FAIL | 0.417 | 0.391 | shared (INDI higher) | frozen |
| 149 (C6) | 0.380 | 0.240 pass | 0.954 | 0.341 | INDI-only | dropout |

- Since the first batch: 12 passes (0.316 -> 0.269), 148 is an rpm-loss early exit. Since v4: 12, 54, 100, 102, 138 pass; no new draw.
- Plant factors: 145/146/147/149 (corner C6) share tau_scale 3.0 and 5 ms loop delay; 46/47/108: tau_scale 1.9/1.1/2.7, delay 2/3/1 ms.

## Early exits: exactly the 28 rpm-loss draws (total loss on one motor)
Detected 28/28: the stale mask bit of the lost motor set 0.035-0.054 s after on_us; frozen mask 0. All left INDI by
nav_state 23 -> 5 (Return), none to Descend; later 18 (Land), then 2. No other draw left INDI early.
Onset -> nav_state 5 (s, from ulog), draw(motor):
8(1) .36, 15(0) .33, 25(1) .53, 27(1) .33, 33(3) .28, 39(1) .23, 40(2) .20, 43(2) .33, 48(1) .34, 50(3) .43,
56(2) .23, 58(2) .33, 61(0) .43, 62(1) .43, 66(0) .33, 70(0) .52, 79(0) .22, 86(0) .30, 87(0) .22, 91(1) .48,
98(3) .33, 103(3) .38, 117(0) .41, 120(0) .17, 124(0) .24, 139(0) .42, 140(0) .33, 148(1) .23.
Range 0.17-0.53 s. Stale set -> exit is the rest (no exit reason decoded).

Item 1 after exit (window onset to exit + 5 s): 28/28 PASS both keys, no NaN.
Key 2: tilt max 0.5-17.6 deg, drop <= 0.093 m, excursion <= 0.34 m. Key 1: 0.5-11.3 deg, <= 0.005 m, <= 0.13 m, no contact.

## Telemetry faults, visibility
- esc_connectiontype = 5 (DShot) on all 150 logs (first batch: 0). Total loss is now seen (above).
- Dropped frames: 76 draws have error count > 0 (28 loss, 48 dropout only). On the 48 the stale and frozen masks stay 0
  and there is no early exit. The log does not show each dropped frame being rejected (PRETEST.md).
- Frozen rpm (1 s): 35 draws, 7 of them also total loss. On the 28 frozen-only draws both masks stay 0 and INDI is
  not left; all pass item 1. Their fails: item 4 on 22, 114, 135, 138; item 5 on 145, 147.
- Draws 2, 4, 141: motor 3 rpm has 1 value for about 1.0 s (other motors 2-3 values, unchanged up to 0.67 s); not
  flagged. GATES.md Q41: a frozen rpm with command range < MC_INDI_FRZ_T is not observable (stated limit).

## Validity
- Key 2 max_dt_s = 0.005 s on 19, 46, 48, 123 (first batch max 0.0025, v4 0.00375); all others <= 0.004 s.
  No ulog dropout records in any of the 150 logs. Allocator valid and measurement in use for every active status sample.
- Draw 46 is one of the four and fails item 5 (it also failed in the first batch with no such gap).

## Not verified
- Whether 0.005 s makes 19/46/48/123 dropout draws; no re-fly.
- Command range on the frozen draws (why the detector stays quiet is taken from the stated limit).
- Source of the Land (18) command after Return. Cause of the item-5 and item-4 results (no cause search).
- PID is the p98 flight, not re-flown. One flight per draw, no spread estimate.

## Added after the re-flight of draw 93 (RC1.md "93 re-flown")
Draw 93 passes items 1-5 on both keys (item 5 0.107 m, item 4 0.357 m). Totals with it: item 1 147/0, item 2 119/0, item 3 119/0,
item 4 108/11, item 5 112/7; 101 draws without a fail or early exit. The tables above and SCORE_SUMMARY_INDI.md are without it.

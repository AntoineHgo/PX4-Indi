# G2-STEP roll/pitch acceleration step, key 2 (independent scorer)

Status: scored. Logs are at `build/p6_g2_step_rp_s343/step_{roll,pitch}_s{1,2,3}/flight.ulg` (no `work/` level). Key-1 comparison at the end.

## Scorer `indi_flight/bench/g2_step_rp_accel_key2.py` (uncommitted)
Written from "Owner amendment Q55" in `GATES.md` and the driver description in `STEP_RP_PRETEST.md` only. numpy + pyulog; scipy is not installed on the host, so
the 2nd-order Butterworth (bilinear, prewarped) and the forward-backward filter (odd edge padding, steady-state initial conditions) are implemented in the script.
- Signal: `vehicle_local_position_groundtruth` `ax`, `ay` (NED). They ARE populated (checked on the S336 pre-test log: 800 Hz, matches d(vx)/dt, r = 0.9992; no
  differentiation used). Projected on the unit vector of the mean horizontal `trajectory_setpoint` acceleration over the hold (heading-independent).
- Setpoint: edge = first logged setpoint sample with horizontal magnitude >= 50 % of the plateau; hold end = first later sample below 50 % (release);
  a_sp = median magnitude over the hold.
- Filter: linear resample to 1 kHz over [edge - 3 s, hold end], zero-phase Butterworth 10 Hz. Design choice: the record is cut at the hold end before filtering, because a
  zero-phase filter looks ahead and the release/brake transient after the hold would otherwise leak into the last samples of the hold (the first version, which filtered the
  whole record, turned a clean synthetic pass case into "never settles"; the self-test caught it).
- Metrics over [edge, hold end]: overshoot = (max - a_sp)/a_sp (<= 5 %); settle = time from the edge after which the signal stays within +-2 % of a_sp to the hold end
  (<= 450 ms; outside at the last sample = never settles = FAIL); steady gap = |mean over the last 0.5 s - a_sp|/a_sp. The spec gives no numeric gap limit; I fail a gap
  > 2 % (the settle band; it cannot settle anyway). Filtered values decide, unfiltered are printed alongside. `--guard-ms N` shortens the hold end for sensitivity runs (default 0).

## Self-test (`--selftest`): PASS
Filter: gain 1.000 at 0.5 Hz, 0.500 at 10 Hz (two passes of a -3 dB corner), 0.004 at 40 Hz, DC preserved. Five synthetic flights (setpoint direction (0.6, -0.8), post-hold
decay present), each checked unfiltered against a dense analytic value (overshoot within 0.05 %-pt, settle within 8 ms, gap within 0.05 %-pt) and filtered for the verdict:
pass (zeta 0.9, wn 40) PASS; overshoot (zeta 0.4, 25.4 %) FAIL; slow settle (zeta 1, wn 8, 730 ms) FAIL; steady gap 5 % low FAIL; steady gap 4 % high FAIL. Also checks a_sp
and the direction are recovered.

## Smoke run on the S336 K 8.5 roll pre-test log (not a gate cell, different flight)
`build/p6_k_resp_s336/work/step_roll_K8.5_s1`: filtered overshoot 5.46 %, settle never, steady gap 9.91 % (unfiltered 5.48 %, never, 9.91 %), FAIL; direction (-1, 0), hold 1500 ms.

## Gate cells (a_sp 2.6277 m/s2, hold 1500 ms, limits overshoot <= 5 %, settle <= 450 ms, gap <= 2 %)
Command: `python3 indi_flight/bench/g2_step_rp_accel_key2.py build/p6_g2_step_rp_s343/step_{roll,pitch}_s{1,2,3}/flight.ulg`. Filtered values decide.
| cell | overshoot % | settle ms | steady gap % (last 0.5 s) | unfiltered os % / settle / gap % | verdict |
|---|---|---|---|---|---|
| roll s1  | 5.49 | never | 9.42  | 5.61 / never / 9.42  | FAIL |
| roll s2  | 5.02 | never | 9.29  | 5.00 / never / 9.29  | FAIL |
| roll s3  | 5.18 | never | 9.32  | 5.46 / never / 9.32  | FAIL |
| pitch s1 | 3.96 | never | 9.00  | 4.02 / never / 9.00  | FAIL |
| pitch s2 | 5.66 | never | 10.22 | 5.63 / never / 10.22 | FAIL |
| pitch s3 | 3.57 | never | 9.29  | 3.60 / never / 9.29  | FAIL |

All six FAIL on settle (never inside +-2 %) and on the steady gap: the truth acceleration sits about 9-10 % below a_sp at the end of the hold (signed gap negative, drag). Overshoot alone
fails only roll s1, s3 and pitch s2 (> 5 %); roll s2 is borderline (5.02 filtered, 5.00 unfiltered). Sensitivity, `--guard-ms 50` (hold end 50 ms earlier): overshoot identical, gap 9.5-10.5 %, same verdicts.

## Comparison with key 1 (opened only after the table above was written)
Key 1 = `indi_flight/bench/g2_step_rp_accel.py`, committed in 48da133868 (`git log --oneline -1 -- indi_flight/bench/g2_step_rp_accel.py`, 10-char short sha 48da133868). Sources: its `README.md`, `step_*.json`, `score_table.txt`.
| cell | key 1 os % / settle / gap % | key 2 os % / settle / gap % | os diff %-pt | settle | verdict | agree |
|---|---|---|---|---|---|---|
| roll s1  | 5.49 / never / 9.42  | 5.49 / never / 9.42  | 0.00 | both never | FAIL / FAIL | yes |
| roll s2  | 5.02 / never / 9.29  | 5.02 / never / 9.29  | 0.00 | both never | FAIL / FAIL | yes |
| roll s3  | 5.18 / never / 9.32  | 5.18 / never / 9.32  | 0.00 | both never | FAIL / FAIL | yes |
| pitch s1 | 3.96 / never / 9.00  | 3.96 / never / 9.00  | 0.00 | both never | FAIL / FAIL | yes |
| pitch s2 | 5.66 / never / 10.22 | 5.66 / never / 10.22 | 0.00 | both never | FAIL / FAIL | yes |
| pitch s3 | 3.57 / never / 9.29  | 3.57 / never / 9.29  | 0.00 | both never | FAIL / FAIL | yes |
Unfiltered overshoot also matches in all six (5.61, 5.00, 5.46, 4.02, 5.63, 3.60 in both). Agreement criteria (os within 0.5 %-pt, settle within 20 ms, same verdict) met in 6 of 6; differences are below the printed precision (0.01).
Setpoint edge, hold length (1500 ms), a_sp (2.6277) and direction ((-1,0) roll, (0,1) pitch) also match key 1's JSON.

Differences found by reading key 1 (none changes a number here):
- Filter window: key 1 filters [t_on - 1 s, t_rel + 1 s], i.e. it includes the post-release brake transient, so a zero-phase filter can leak it into the last tens of ms of the hold. Key 2 cuts at the
  hold end before filtering. Both give identical values to 0.01 on these logs because the truth only reacts to the release after the hold end; this would matter only for a faster release response.
- Gap: key 1's PASS rule is overshoot and settle only (README), key 2 also lists gap <= 2 %; redundant, since a gap above the 2 % band forces "never settles". Key 1 reports gap as a positive shortfall,
  key 2 as signed (all six about -9 to -10 %).
- Padding: key 1 odd-extension pad 500 samples, key 2 30 samples; no effect on the result.
No defect found in key 1.

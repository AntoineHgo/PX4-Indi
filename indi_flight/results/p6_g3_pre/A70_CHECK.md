# A-70 check: G3 pre-test item 4 (lemniscate tracking) 0.58-0.65 m

Verdict: (i) SET-UP FAULT shown on the logs. Read-only; no bench file or firmware touched. Helpers: scratchpad a70.py, a70b.py, a70c.py
(pyulog on host, same loaders as g3_checks.py).

## What is NOT the cause (runs 000, 017, 019 compared)
- Same lemniscate in all runs (run.json trajectory: ax 5, ay 2.5, w 0.8485, 2 laps, ramp 3 s, dur 17.81 s). Peak ref speed 4.24 m/s.
- Stream: MAVLink send_pva, position + velocity + acceleration feed-forward, every 0.03 s sim (dt med 0.030, 595-596 samples).
  The logged trajectory_setpoint equals the analytic path from run.json: xy rms diff 0.0097 m (000), 0.0047 (019), 0.0056 (017).
  Scorer reference (time-matched trajectory_setpoint) vs analytic reference: RMS 0.638 vs 0.641 (000), 0.163 vs 0.166 (019).
  So: no reference time shift, no frame or origin fault, no feed-forward omission in the scorer or the runner.
- Best lag of truth against the reference: 0.05 s (000, RMS 0.638 -> 0.612), 0.03 s (019), 0.04 s (017). Not a time offset.
- Along/cross split (000): along rms 0.354 (mean -0.185), cross rms 0.531 (mean -0.214). 019: along 0.146, cross 0.071.
  017: along 0.215, cross 0.258. Error in 000 grows from 0.14 m (0-2 s) to 0.9 m (8-10 s).

## Cause: GNSS delay mismatch in the nominal single-factor draws
All of 000-006, 009, 011, 012, 014 (x_*, except x_gnss) flew SIM_GZ_GPS_DLY 0 with SENS_GNSS0_DELAY unset (stock 110 ms)
(boot_params of run_000 has no SENS_GNSS0_DELAY; applied.gnss = latency 0, ekf_delay None). Source: bench/g3_sample.py:382
passes no_gnss=(name != "x_gnss"), and decode() (g3_sample.py:228-231) then gives lat 0, matched True, ekf None = stock 110.
The gz GNSS has no latency and no sample stamp, so the EKF assumes 110 ms that are not there: it leads the truth.
GATES.md (G5.5 row, "SET-UP FIX S140") already records this exact fault as "a G3 mismatch draw, not the nominal plant", and
the G4/G5.5 drivers fly --gps-dly 110 --gnss-delay 110 (matched). The G3 sampler never got that fix for its x_* draws.

Log evidence, regression est(t) - truth(t) = k * truth_velocity over the lemniscate window:
| run | EKF delay / sim latency | k (s) | est-truth rms (m) | est-ref (m) | truth-ref, item 4 (m) |
|---|---|---|---|---|---|
| 000 x_g1 (also 001-006, 009, 011, 012, 014) | stock 110 / 0 | +0.119 | 0.45 | 0.47 | 0.638 (0.58-0.65) |
| 013 x_gnss | 200 / 250 | -0.049 | 0.32 | 0.58 | 0.624 |
| 016 sampled | 57 / 105 | -0.053 | 0.35 | 0.73 | 0.803 |
| 017 sampled (matched) | 190 / 190 | -0.003 | 0.054 | 0.30 | 0.336 |
| 018 sampled (matched) | 178 / 178 | -0.006 | 0.069 | 0.61 | 0.586 |
| 019 sampled (matched) | 142 / 142 | -0.004 | 0.074 | 0.155 | 0.163 |
k equals EKF delay minus sim latency in every row (+110, -50, -48, 0, 0, 0 ms). Every mismatched run has item 4 >= 0.62 m;
the x_* values are uniform (0.58-0.65) because the mismatch is identical and the plant factors (tau x3, mass 1.3, inertia 1.3)
move item 4 by under 0.05 m. Same lemniscate, same stream, matched 110/110: P6 G5.5 o1 lemniscate 0.223-0.239 m (SCORES_G5_N.md).

## Minimal fix (described, not applied)
In bench/g3_sample.py decode(), no_gnss branch: nominal GNSS = latency 110 ms, matched, ekf_delay 110 (the S140 nominal; or 0/0 with
SENS_GNSS0_DELAY 0 passed explicitly). The runner already forwards --gps-dly and --gnss-delay via g3_run.build_run (g3_run.py:211-213), so
no runner or scorer change. g3_checks.py stays as is.

## Unverified / open
- No matched flight of an x_* draw was flown here, so sufficiency (item 4 <= 0.5 on x_g1 once matched) rests on 017/019 and G5.5, not on a
  direct re-fly. One x_g1 flight with --gps-dly 110 --gnss-delay 110 would close it.
- Draws that are mismatched by design (GATES: 50 % of sampled draws, +-50 ms) will probably still fail item 4: 013 and 016 are at -50 ms
  and 0.62-0.80 m. Whether item 4 should apply to them is a gate question, not a set-up fault.
- 018 (matched, 0.586) fails items 2, 3, 5 too (tau_down 0.51, mass 0.86): not explained by this cause, not analysed here.
- v1 g3_pretest_s227 run_000 also has stock SENS_GNSS0_DELAY; its 0.421 m was not reanalysed.

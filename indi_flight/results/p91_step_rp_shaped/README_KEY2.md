# Key 2: shaped G2.STEP_RP scorer (indi_flight/bench/g2_step_rp_accel_key2.py)

Written from GATES.md "Owner amendment 2026-12-12 G2.STEP_RP" and "Owner amendment Q55" only. Key 1 and the p91 results were not read.

## CLI
- `g2_step_rp_accel_key2.py --shaped flight.ulg [...]`  shaped mode, one line per log
- `g2_step_rp_accel_key2.py --selftest`  raw self-test (output unchanged), then shaped self-test
- `g2_step_rp_accel_key2.py --selftest --shaped [--break settle-ref|shift-tre]`  shaped self-test only; `--break` is the break-check (must FAIL)
- raw mode (`flight.ulg [--guard-ms N]`) is untouched.

## Definitions as implemented (flight.ulg only)
- Direction d: unit mean of the logged horizontal trajectory_setpoint acceleration over the contiguous stretch >= 50 % of the peak. a_sp: median magnitude of samples within 1e-3 (relative) of the peak.
- t_re: first logged setpoint sample with (sp . d) >= a_sp (1 - 1e-3). Ramp start: last logged sample before t_re with (sp . d) <= 1e-3 a_sp (so quantised to the setpoint log period). Jerk (reported): least-squares slope of (sp . d) on the 10-90 % ramp samples.
- Truth: vehicle_local_position_groundtruth ax, ay (NED) projected on d, resampled 1 kHz, record cut at t_end = t_re + 1.5 s (or the release sample if earlier) BEFORE the zero-phase 2nd-order Butterworth 10 Hz (same cut convention as raw mode; odd-symmetric padding at the cut).
- a_f = mean filtered truth over [t_re + 1.0, t_end]. Overshoot = (max filtered over [ramp start, t_end] - a_sp)/a_sp, limit 5 %. Settle = time from t_re after which the filtered truth stays in a_f +- 2 % |a_f| until t_end (0 if inside from t_re, "never" if outside at t_end), limit 450 ms. PASS = both.
- Reported only: gap (a_f - a_sp)/a_sp (signed), unfiltered overshoot and settle (vs unfiltered a_f), filtered settle against a_sp ("st@sp").

## Self-test (synthetic, direction (-0.6, 0.8), ramp start off the 250 Hz setpoint grid, release 4 ms after the hold, decaying post-release truth)
Cases: pass (2nd order zeta 0.9 wn 40), overshoot (exact ramp + 8 % gaussian bump: raw 8.00 %, filtered 7.97 %, settle 292 ms), settle (first order tau 0.25: analytic settle 686 ms from a closed form, scorer 686 ms, overshoot < 0), drag gap (first order tau 0.08, gain 0.94: a_f/a_sp 0.9400, gap -6.00 %, settle 145 ms vs a_f, never vs a_sp, PASS). Each also checks t_re, ramp start (within one setpoint sample), jerk 4.00, a_sp, direction, and unfiltered metrics against a dense 10 kHz brute force. Result: SHAPED SELFTEST PASS.

## Break-checks (both restored; production default is no break)
- `--break settle-ref` (settle against a_sp instead of a_f): FAIL. The settle case reads 718 ms (analytic 686) and the drag-gap case reads "never" and flips from PASS to FAIL.
- `--break shift-tre` (t_re + 0.3 s): FAIL. t_re/a_f/settle checks fail on all cases; settle case verdict flips FAIL to PASS (settle 400 ms), overshoot case loses its settle/os checks.

## Regression, raw mode
build/p85/indi_g2step_roll_s1/flight.ulg: os 16.98 %, settle never, gap 6.92 %, FAIL = SCORES.md roll s1 k2 row (16.98 / never / 6.92). Raw self-test output byte-identical to before the change.

## Not verified
- No real shaped flight exists yet; shaped mode ran only on the synthetic cases and (as a smoke test, meaningless numbers) on the raw-step p85 log.
- Cut at t_re + 1.5 s with odd padding can bias a_f if the truth still drifts at the end; key 1 may choose differently. Compare keys on real flights.
- Tilt and the jerk-8 run are not scored here (reported-only, outside this scorer).

# G2 accel injection time origin (S296 follow-up, existing logs only)

Verdict: **aligned within 1 ms** (csv px4_time_s vs ulog time base, amp1p0s and amp0p5s, consistent). The +-50 ms sensitivity of README Finding 3 does not matter: the real offset is < 1.25 ms, one 800 Hz tick. Not committed, no flight.

Script: `time_origin.py` (`selftest`: known lag recovered to < 0.05 ms by A', C and B; `run <name> <ulg> <csv>`). Independent of g2_accel_cell.py. Lag > 0 = response behind the csv time; the ideal plant already shows +1 tick for a wrench held over (t, t+1.25 ms].

## Methods and numbers (ms)
| method | amp1p0s | amp0p5s |
|---|---|---|
| B1 onset step centre - csv onset, sim truth (sim_ground_truth dvz/dt) | +0.03 | -0.03 |
| B1 same, raw sensor_accel z (800 Hz) | +0.05 | -0.02 |
| B2 end-of-profile step (wrench to 0), truth / sensor_accel | +0.04 / +0.01 | -0.01 / -0.04 |
| C feedthrough regression (unit gain on d known, gz motor lag 33 ms), all / per 10 s period mean (sd) | +0.40 / +0.72 (0.35) | +0.86 / +0.85 (0.06) |
| C model variants (motor tau 26/40 ms, extra delay 0-2.5 ms) | -0.81 .. +0.98 | +0.04 .. +0.79 |
| D sensor_accel vs truth (0.3-20 Hz xcorr) | +1.14 | +0.63 |
| D vehicle_acceleration vs sensor_accel | +7.60 | +7.62 |

- B: the first csv row is a nonzero force (1.04 and 0.52 m/s2), so the profile starts with a step, and it ends with a step to 0. In both truth (sim-time stamped) and raw sensor_accel the whole jump (fraction 0.96-1.02) lands in the single sample stamped one tick after the csv row, with nothing before it. That is exactly the wrench held over (t, t+1 tick]; the centroid-based sub-tick centre is within +-0.05 ms. Four events per signal, two runs, all agree. The loop cannot react within one tick, so this is model-free.
- C: a_truth - d(t-tau)/m = LP33ms(thrust from actuator_motors) fit, tau = argmin of the residual RMS (parabolic). Result +0.4..+0.9 ms = the half-tick expected from linear interpolation of a ZOH force (+0.63 ms); model variants spread +-1 ms. Independent of B and uses the whole 50 s. Residual RMS 0.31 (amp1p0s) and 0.07 (amp0p5s) m/s2; the poorer amp1p0s fit is why its per-period spread is larger.
- D: the raw IMU path is the truth +0.6..1.1 ms (sensor sampled at the end of the step). vehicle_acceleration is behind sensor_accel by 7.6 ms = group delay of a 2nd-order 30 Hz low-pass (7.58 ms, IMU_ACCEL_CUTOFF 30), which is the filter the scorer divides out. timestamp_sample is a faithful sample time.
- Not used as evidence: the phase slope of A/D at 3-8 Hz (-20 / -31 ms, |A/D| 0.3-4.8). The accel loop is active over the whole 0.2-8 Hz band, so that phase is the closed-loop S(f), not a delay (kept in the script, selftested, flagged).

## Re-score
The offset is zero within 1 ms, so no correction. Control check (scratch copy, scorer on amp1p0s): unshifted PM 53.07 / GM 18.55 / |T| 1.45 (= README); csv shifted +1.25 ms (one tick) PM 53.03 / GM 18.33 / |T| 1.47, coherence min 0.867 both. The scorer is insensitive at the 1 ms level. (Scratch under /tmp, not kept.)

## Not verified / side notes
- Not tested: the publish stamp of indi_control_status (c) against a, a controller-latency question that the scorer's delay-margin accounts for, not a csv alignment issue. Only z axis, seed 1, nominal plant, binary at /tmp/indi_pr_control (not rebuilt).
- Sim time = ulog time only via the px4 clock synced to the gz clock on every clock message (gz_bridge clockCallback); B proves it in practice on these two runs, not under other speed factors than 4.
- Side observation, not a timing matter: |A/D| (accel response to d/m) exceeds 1 above ~4 Hz and depends on amplitude (8 Hz: 2.4 at 1.0 m/s2, 4.8 at 0.5 m/s2). Consistent with README Finding 4 (amplitude-dependent |T|).

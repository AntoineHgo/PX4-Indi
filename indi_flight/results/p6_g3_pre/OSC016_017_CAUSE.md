# G3 pre-test item 2: why INDI 016 and 017 show a "sustained oscillation" (PID does not)

Log analysis only, no flights, no firmware/param/scorer change. Script: `indi_flight/bench/osc_cause_016_017.py` (spec / trace / loops modes).
Logs: `build/g3p6/pre/run_01{6,7}_sampled.ulg` (INDI), `build/g3p6/pid_ref/run_01{6,7}_sampled.ulg` (PID). Times are ulog seconds
(PX4 time - 13.7 s; INDI entry 43.0, traj 69.0-86.9, hold 86.9-121.9).

## Cause (two different mechanisms, both flagged at the detector's lower band edge)

Every flagged line is at exactly **2.00 Hz = the lower edge of the 2-40 Hz band** (`checks_016/017.json` item2_oscillation, `lines`). The detector takes
the argmax of the band, so a peak at the edge means the energy is below 2 Hz and the 2 Hz bin only sees the skirt. The "peak > 20 x median" test is
trivially true in the noise-free sim (max ratio 1e5-2e7 on all runs); the only discriminating test is line RMS (peak +-0.5 Hz) >= 5 deg/s.

- **016 (q): manoeuvre content, not an oscillation.** Flagged windows are 76-82 s, inside the lemniscate (traj 69-87 s). Truth q reaches +-123 deg/s
  (PID 70). The spectrum decays monotonically with no peak (q amplitude per 0.5 Hz bin, window 76-80: INDI 53/33/17/6.9/2.8/0.5 deg/s for 0-3 Hz;
  PID 42/21/2.5/0.4/0.1/0.1). INDI's skirt at 1.5-2.5 Hz is 7-17x PID's, so line RMS 5.7-7.5 deg/s vs PID ~0.4. The rate profile is sharper
  (INDI q 20 Hz trace: plateau of 5 deg/s then 6 -> 123 deg/s in 0.5 s; PID rises smoothly). Hover/hold windows of 016 are clean (0 flags).
- **017 (p and q): a real, continuous 1.5 Hz limit cycle from INDI entry**, amplitude ~6.5 deg/s RMS per axis (line RMS 5.2-6.9, threshold 5, so
  marginal), present in hold with no manoeuvre. Peak bin 1.5-1.75 Hz: truth p 5.2, q 5.5 deg/s (window 100-108); PID 0.9 at the same frequency.
  The 1.5 Hz component exists in **both stacks before INDI** (POSCTL, 30-40 s: q 1.2 deg/s at 1.5 Hz, PID identical 1.1-1.2 through the whole flight).
  INDI engagement at 43 s raises it x5.5 (42-44 s window 2.9, 44 s on 5.5-6.3 deg/s, flat to 120 s). So 017 = an existing weak 1.5 Hz forcing/mode
  that the INDI loop amplifies, not generated from nothing.

## Evidence

| item | 016 INDI | 017 INDI | PID ref |
|---|---|---|---|
| detector line | q, 2.0 Hz (edge), 6 windows from 76 s | p: 6 lines, q: 5 lines, all 2.0 Hz edge; flagged 46/41 of 105 windows | 016, 017: 0 flagged windows; 018: p 10.25 Hz (real, both stacks) |
| time structure | bursts only during traj, 76-82 s | continuous 45-121 s (hover, wind rise, traj, hold) | |
| rate RMS in flagged window | 55-70 deg/s (0-2 Hz), 2-5 Hz 1-3, 5-40 Hz 0.5 | 6.6 (0-2 Hz band, 1.5 Hz peak), 5-40 Hz 0.2 | 1.3 |
| visible in vehicle_angular_velocity | yes, identical to truth (52.8 vs 53.1 at 0-0.5 Hz) | yes, identical (5.2/5.5 truth = meas) | |
| gust / wind | gusts 46.0, 58.0 s skipped by detector; flags later at 76+ | no change at gust onset, steady level before and after | |
| sag | ramp 46-56 s, scale 0.903; no flag until traj | none (sag off) | |
| motor saturation | actuator_motors 0.14-0.27 (hover 0.17), never 0 or 1 | 0.17-0.19 | |
| allocator `saturated`, `thrust_unachieved` | 0 / 0.00 in all flagged windows | 0 / 0.00 | |
| rpm stale mask | 0 | 0 (note draw has 19 % eRPM dropout, 2-frame latency, 1 s freeze; mask never set) | |
| tilt | 46.6 deg max (manoeuvre) | hold tilt std 0.73 deg, 1.5 Hz amplitude ~1 deg peak | PID 0.13 deg |

## Which loop (017)

- 1.5 Hz is far below the rate-loop crossover (tens of Hz), above the 0.4 Hz acceleration-loop crossover, about the closed-loop bandwidth of the
  attitude P loop (P 6.5 1/s ~ 1 Hz). Rate-loop motor signals only carry the 1.5 Hz at 0.0008 of full scale (motor_command rms) so the inner rate/allocator
  loop is not hunting at high frequency; no 5-40 Hz energy (0.2 deg/s).
- `acceleration_setpoint` xy (outer loop) carries 1.5 Hz at 0.021-0.024 m/s2 rms, which is only ~1/5 of the lateral acceleration implied by the
  measured 0.7 deg tilt (0.12 m/s2). Truth acceleration at 1-2 Hz (d vx/dt): 0.037 m/s2 in PID throughout and in INDI before 43 s, 0.19 m/s2 in INDI hold.
  So the tilt/rate amplitude is larger than the outer loop commands: the response is set between accel setpoint and attitude (attitude P, jerk/rate
  feedforward, measured-acceleration feedback), not by the 0.4 Hz outer loop alone. INDI measures acceleration through a 10 Hz filter
  (`measurement_cutoff_hz`), so a 1.5 Hz acceleration disturbance is fed back at near full gain and INDI tilts to cancel it, where PID ignores it.

## Unverified

- INDI mode does not publish vehicle_rates_setpoint or vehicle_attitude_setpoint (rate setpoint absent), so "outer driving the rate setpoint vs only the
  measured rate" cannot be separated from logs. Needs a status field or a no-wind / lower-tilt run.
- Source of the common 1.5 Hz forcing (1.2 deg/s in stock POSCTL): plant/sim, vibration injection (draw 2.6x), or stock EKF/pos loop. Not identified.
  vehicle_local_position ax/ay show 0.09 m/s2 at 1.5 Hz identically in INDI and PID hold; sensor_accel 1-2 Hz is only 0.004 and does not match the truth
  acceleration, so the truth-derived acceleration (velocity derivative) may be partly numerical noise. Not resolved.
- Whether a 016-type result also appears in other draws with aggressive trajectory: 000-006 passed item 2, so it is draw-dependent (016: tau_down x2.17, delay 10 ms).
- Phase between p and q (circular vs linear) not computed. 017 limit cycle at 5.2-6.9 deg/s is within 1.4x of the 5 deg/s threshold.
- No flights were made (step 4 not needed to separate the two mechanisms; a no-wind 017 run would test the forcing origin).

## Classification (hypotheses for the owner, nothing implemented)

- **016: test/scorer issue plus a real INDI behaviour difference.** The detector's 2-40 Hz band starts at 2 Hz, which is inside the lemniscate's
  rate spectrum, so any tracking that is sharper than PID's smooth skirt is flagged "sustained" (line at the band edge, 6 consecutive windows because the
  manoeuvre lasts 18 s). PID passes only because its skirt is 10x smaller. The INDI-specific decision behind the sharper skirt is the jerk
  feedforward -> body rate feedforward (`jerk_feedforward{true}`) with no setpoint smoothing between accel setpoint and attitude. Hypothesis:
  a band-edge guard (peak must be interior, not at the first bin) or a manoeuvre-window skip in the detector, and/or jerk-feedforward shaping in the mode.
- **017: INDI-specific design.** A 1.5 Hz hold limit cycle that PID does not amplify: the INDI acceleration feedback (measured acceleration through a
  10 Hz filter with an 0.4 Hz crossover loop, 30-34 deg PM at nominal delay) turns a small ambient 1.5 Hz acceleration into 5x more tilt. The
  draw has GNSS latency 190 ms, fast motors (tau x0.51, ACT_TC drawn 0.0157), mass x1.27, inertia x1.18, eRPM dropout 19 %: the margins at 1.5 Hz
  were not covered by the G2 rate PM or the 0.4 Hz loop analysis. Hypotheses for the owner: (a) lower measurement_cutoff_hz or add an acceleration-feedback notch
  near 1.5 Hz; (b) add a G2 check of the attitude+acceleration loop sensitivity at 1-2 Hz under the 017 plant; (c) a no-wind or no-vibration 017 re-fly to
  find the forcing source.

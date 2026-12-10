# P8.2.f1: velocity-step stall diagnosis and overshoot-window fix (S421, 2026-12-10, no flight)

Q59 owner item 1. Tool: `vstep_diag.py` (`--selftest` passes: known stall 0.70-1.00 s at 10 % delivery, no false stall on the smooth
response, known drag k = 0.5, z dip 5 cm at 0.8 s). Run it with `/usr/bin/python3` (the PATH python3 is the indi_interval venv without pyulog).
Raw output: `build/p82f1_vstep_diag/*.txt` (per-50 ms tables); summaries `diag_*.json`; figures `fig_*.png` (one per stack/config, 2 seeds each).

## Cause (numbers from truth; set B = att P 10 / XY_P 0.6 / XY_VP 2.4, seeds 1/2)

The plateau (vx 1.82 m/s from 0.72 to 0.97 s, then creep to 2.0 at ~1.9 s) is NOT a limit and NOT the thrust path.
- Nothing saturates: `saturated` = 0 and `thrust_unachieved` = 0 over the whole step; motor commands 0.119-0.155 of 1.0 (hover 0.137);
  tilt max 28.5 deg against MC_INDI_TILT_MAX 45; collective moves 0.136-0.147.
- Commanded acceleration is small by construction and is exactly the stock velocity P law: `a_c = 2.4 (2 - vx)` (residual rms 0.035 m/s2,
  no feed-forward in this scenario, position setpoint NaN so XY_P is not in the path). In the plateau a_c = 0.47-0.48 m/s2 (10 % of its 4.8
  initial value); the tail of a pure Kv = 2.4 law has tau = 0.42 s, so 95 % comes at ~1.2 s by itself.
- On top of that the delivered acceleration undershoots: truth d(vx)/dt = 0.03-0.04 m/s2 in the plateau (7 % of a_c). Drag identified from
  steady flight (tilt 5.75 deg at 2.0 m/s): k = 0.49 1/s, and a = g tan(tilt) - k vx fits the delivered accel within ~0.2 m/s2.
  The INDI thrust-vector demand is right (attitude setpoint 7.8 deg vs 8.0 deg needed for a_c against drag) but the achieved tilt is 6.5 deg,
  1.4-1.5 deg (0.25-0.26 m/s2, about half of a_c) short: the attitude loop undershoots its setpoint after the 22 deg fall in 0.5 s
  (tilt 28.5 at 0.35 s -> 6.0 at 0.87 s, setpoint 7.8). Speed lost against the P law: (0.48 - 0.03) x 0.25 s = 0.11 m/s.
- The delivered accel also leads at the start (peak 5.5 vs a_c 4.8, delay behind a_c 182 ms), which is why vx gets to 1.8 at 0.7 s; the
  undershoot is the mirror of that overshoot of the attitude/accel loop.
- The z dip is a bystander: vz minimum -0.14 m/s at 0.55 s, i.e. 0.17 s BEFORE the plateau starts; z change -4.2 / -6.9 cm drifts slowly to 2.4 s;
  no thrust limit is active (above). It follows from the tilt (cos 28 deg) and the slow z loop, it does not cause the x plateau.
- Dependence on att P (the lower the att P, the more the tilt lags and the accel overshoots, which hides the P-law tail):

| config (att P / XY_VP, build) | tilt delay | a_gt peak [m/s2] | plateau (stall) | vx@0.8 s | t95 [s] | tilt shortfall in plateau |
|---|---|---|---|---|---|---|
| frozen (6.5 / 2.4, 56a25bc633) | 265 ms | 4.5 | none (vx 2.03 at 0.9 s) | 1.97 | 0.74 | none (tilt above need: 16.9 vs 8.6 deg at 0.7 s) |
| A (8 / 2.0, f360337378) | 250 ms | 4.2 | none (smooth, slow) | 1.73 | 1.32 | none |
| F (9 / 2.4, 46dc60edf1) | 217-227 ms | 5.2 | 0.77-1.05 s at 1.87 | 1.88 | 1.17-1.18 | 1.1-1.3 deg (0.20-0.22 m/s2) |
| B (10 / 2.4, f360337378) | 207-210 ms | 5.5 | 0.72-0.98 s at 1.82 | 1.82 | 1.16-1.20 | 1.4-1.5 deg (0.25-0.26 m/s2) |

Reading: the fast frozen response is not "better gains" but a slower attitude loop whose lag over-delivers accel (2.08 m/s2 at 0.7 s against
a_c 0.62) and carries vx to the setpoint; with a faster attitude loop the response is set by the small P-law demand plus the 1-1.5 deg tilt
undershoot. F at att P 9 has the same shape, milder (plateau 1.87, shortfall 1.1-1.3 deg).

PID reference (same tool, `fig_pid_*.png`): stock PID (att P 8, XY_VEL_P_ACC 1.8) and tuned PID (att P 12, 3.0) do not stall like this; their commanded
accel is larger (1.0 / 1.8 m/s2 in the shortfall interval) but the tilt setpoint is only the kinematic one (5.8 deg for a_c 1.0, no drag term), so drag
eats it: plateau at vx 1.88 (tuned) / 1.89 (stock) until the step-down, no settle in 5 s. This is the known P-only offset ("vel step no settle").

## Overshoot window (scorer defect, reason iv "measures the wrong quantity")

Scorer: `indi_flight/results/p82e3_training/track_metrics.py` (wrote m_vstep_*_B.json and p82f2_confirm/m_vstep_s1_F.json). Defect: window
t00 .. t00 + 5.0 s with t00 = first vx > 0.1, but the setpoint steps 2 -> 0 at t00 + 4.75-4.83 s, so the window ran 0.17-0.25 s past the step-down
edge; the vx spike after the edge (2.02-2.12 m/s) was reported as step overshoot. Fix: the window ends at the step-down edge read from
`trajectory_setpoint` (event `vhold` as fallback) for overshoot, vx_peak and settle; the old values stay in the JSON as `*_old`. Self-test
`track_metrics.py --selftest`: synthetic step with 3 % true overshoot plus a 6 % spike at the down edge: old window 6.0 %, fixed 3.0 % (also a 0 %
case). `bench/metrics.step_metrics` (G5.5, window = step duration) is not affected. Re-scored with the same function, `rescore/m_*.json`:

| run | overshoot old [%] | overshoot new [%] | vx peak old / new [m/s] | settle [s] (old = new) |
|---|---|---|---|---|
| INDI set B s1 / s2 (e3) | 5.96 / 5.70 | 1.20 / 0.93 | 2.119 / 2.024, 2.114 / 2.019 | 0.93 / 0.97 |
| INDI frozen s1 / s2 / s3 | 3.36 / 4.41 / 4.03 | 1.53 / 1.97 / 1.89 | 2.067 / 2.031, 2.088 / 2.039, 2.081 / 2.038 | 0.49 / 0.50 / 0.50 |
| INDI set F s1 / s2 (att P 9) | 4.95 / 5.64 | 0.76 / 1.20 | 2.099 / 2.015, 2.113 / 2.024 | 0.95 / 0.96 |
| PID stock s1 / s2 / s3 (G5.5 logs) | 1.02 / 0.89 / 0.53 | -5.41 / -5.54 / -5.81 | 2.020 / 1.892, 2.018 / 1.889, 2.011 / 1.884 | 4.80-4.82 (never settles) |
| PID tuned (att 12) s1 / s2 | 2.98 / 2.51 | -5.96 / -6.48 | 2.060 / 1.881, 2.050 / 1.870 | 4.80-4.82 (never settles) |

Negative new overshoot = the PID never reaches the step (plateau 1.87-1.89 m/s); its old positive values were also the down-edge spike. Both
stacks go through the same function. After the fix B overshoots 0.9-1.2 % against 1.5-2.0 % frozen: the regression the owner saw is the stall
(settle 0.93 vs 0.49 s, unchanged), not overshoot.

## Unverified / limits
- Frozen logs are build 56a25bc633, A and B f360337378, F 46dc60edf1 (adds the collective-from-thrust-axis fix); the frozen comparison confounds
  build and gains. Support for att P as the driver: A (att P 8) and B (att P 10) are the same build and differ in stall (XY_VP also 2.0 vs 2.4);
  the tilt delay is monotonic in att P across all builds (265, 250, 217-227, 207-210 ms).
- "Attitude loop undershoot" is inferred from tilt traces (truth attitude vs controller attitude setpoint); rate-loop internals were not examined.
  The frozen logs carry no attitude setpoint (tilt_sp NaN): there the need-vs-achieved comparison uses the drag model only.
- Drag k = 0.48-0.51 comes from steady flight at 2 m/s; a = g tan(tilt) - k vx matches to ~0.2 m/s2 (truth derivative, 40 ms window).
- Frozen early z (collective +0.013 at the step, z up 6 cm) vs B/F (z down 4-7 cm) is not explained here (builds differ).
- No fix was flown. Candidate levers (unverified, model margins decide): raise XY_VP (larger a_c in the tail, costs xy PM), or lower att P (the stall shrinks 10 -> 9 -> 8, but
  lower att P lowers the xy PM, Q59 trade-off), or accept the 0.93 s settle as a limit.
- The scorer-window record is in GATES.md ("Scorer fix 2026-12-10") and DECISIONS.md (D-VSTEP-WINDOW, S419). The GATES heading does not
  yet carry the "Owner amendment 2026-12-08 <row>" form the amendment rule asks for (open, key-2 MINOR). Notes quoting vel-step overshoot
  (PID_TUNING_RESULTS.md, results/p83c_pid/*.md, results/p82f2_confirm/README.md) now give the new-window value with the old one in brackets;
  pidz s1 (ZRETUNE.md) has no new-window value and is marked "old window, not re-scored".

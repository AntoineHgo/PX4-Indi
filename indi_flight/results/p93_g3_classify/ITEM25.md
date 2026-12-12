# G3 B150 items 2 and 5: classification of the failing draws (read-only, existing logs)

Scope: owner directive 2026-12-12 item 3. No flight, no code change, no commit. Sources: build/g3p6/b150 (run json, .ulg.zst), build/g3p6/final_partial/{b150,pid60}/checks
(final key 1 with --skip-nav-change, key 2), TALLY_FINAL.md, ITEM2_KEYS_S395.md. Scratch scripts /tmp/g3c25 (not committed). Firmware tree /tmp/indi_pr_control (freeze 8bd32ce9 tree
as in ITEM1.md). [V] = verified on a log or in code, [I] = inferred. Key times are seconds from the scorer origin (about ulog time minus 23 s on the draws checked: key t 44-46 = ulog 67-70 = trajectory start);
own-window columns use my re-computation (4 s Hann, 1 s step, band 2-40 Hz, peak > 20x median, line RMS >= 5 dps), which reproduces the key peak RMS values (e.g. draw 30: 27.8 vs key 29.3; draw 10: 18.4 vs 18.4).
Population: 150 draws (0-119 LHS, 120-149 corners C1-C6); the PID60 reference exists only for draws 0-59. On draws 0-59 INDI fails item 2 on 4 draws (3, 10, 30, 34) and item 5 on 7 (12, 18, 26, 36, 46, 47, 49); PID60 passes item 5 on all 60 and item 2 on all but draw 21 (key 1 only, 11.25 Hz, 3 windows). No drawn factor is shared by all: all fail draws are position mode, no sag, no saturation.

### Item 2 (19 draws; all mode = position, no sag, no saturation; speed 1)

| grp | draw | tau up/down | delay ms | weak motor | mass | vib m/s2 | wind/gust m/s | tel fault | k1 / k2 first flag (axis, Hz, t) | own windows flagged p/q (rms>=5) | PID60 same draw |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3 | 0.53/1.52 | 1 | - | 1.23 | 1.9 | 0.5/3.8 | - d0.2 | q 2.0 Hz t87 / q 2.0 Hz t90.0 | 9/18 | pass |
| A | 65 | 0.5/0.73 | 3 | 0.93 | 1.28 | 1.0 | 1.0/4.6 | - d- | p 2.0 Hz t70 / p 2.0 Hz t41.0 | 25/1 | - |
| A | 90 | 0.98/1.31 | 3 | - | 1.23 | 3.9 | 5.0/6.3 | - d0.01 | p 2.0 Hz t23 / p 2.0 Hz t23.0 | 63/61 | - |
| A | 104 | 0.5/0.54 | 3 | 0.74 | 1.22 | 2.1 | 1.6/9.7 | - d0.06 | p 2.0 Hz t23 / p 2.0 Hz t24.0 | 63/65 | - |
| A | 142 | 0.5/0.5 | 5 | - | 1.23 | 5.0 | 1.0/5.8 | frz d0.2 | p 2.0 Hz t23 / p 2.0 Hz t26.0 | 55/58 | - |
| A | 146 | 2.46/3.0 | 5 | 0.7 | 1.28 | 1.1 | 3.1/4.5 | - d- | p 2.0 Hz t24 / p 2.0 Hz t25.0 | 41/37 | - |
| B | 10 | 0.5/0.53 | 3 | - | 0.99 | 3.7 | 1.8/8.8 | - d0.09 | pass / p 2.0 Hz t26.0 | 3/2 | pass (2 Hz line 0.05-0.8 dps) |
| B | 30 | 0.75/1.06 | 4 | - | 0.8 | 1.1 | 6.4/8.0 | - d- | p 2.0 Hz t45 / p 2.0 Hz t46.0 | 6/4 | pass (2 Hz line 0.05-0.8 dps) |
| B | 34 | 1.77/1.41 | 0 | - | 0.89 | 1.1 | 1.3/5.5 | - d0.15 | p 2.0 Hz t43 / pass | 2/4 | pass (2 Hz line 0.05-0.8 dps) |
| B | 74 | 0.71/1.59 | 1 | - | 0.76 | 1.7 | 3.5/6.4 | - d0.06 | q 2.0 Hz t44 / pass | 4/4 | - |
| B | 82 | 0.93/1.12 | 0 | - | 0.73 | 2.8 | 0.4/6.2 | - d- | q 2.0 Hz t44 / pass | 5/2 | - |
| B | 88 | 0.67/0.79 | 4 | - | 0.77 | 1.2 | 3.4/10.9 | - d0.13 | q 2.0 Hz t44 / pass | 4/4 | - |
| B | 92 | 0.66/0.94 | 0 | - | 0.74 | 2.5 | 7.9/9.2 | - d0.09 | q 2.0 Hz t44 / q 2.0 Hz t45.0 | 4/3 | - |
| B | 114 | 0.52/1.43 | 4 | - | 1.15 | 1.2 | 1.9/3.4 | frz d0.0 | q 2.0 Hz t52 / q 2.0 Hz t53.0 | 0/3 | - |
| B | 123 | 1.24/3.0 | 5 | - | 1.24 | 1.1 | 1.9/3.8 | - d0.12 | q 2.0 Hz t55 / q 2.0 Hz t55.0 | 0/5 | - |
| B | 138 | 0.89/1.66 | 4 | 0.84 | 0.99 | 3.0 | 8.0/10.6 | frz d- | q 2.0 Hz t50 / q 2.0 Hz t50.0 | 6/13 | - |
| C | 75 | 0.5/0.58 | 3 | - | 0.8 | 1.2 | 3.2/5.8 | - d0.19 | p 12.5 Hz t9 / p 12.5 Hz t10.0 | 25/16 | - |
| C | 107 | 2.53/1.5 | 5 | - | 1.3 | 3.2 | 4.6/7.6 | - d- | p 3.25 Hz t10 / p 3.25 Hz t11.0 | 18/1 | - |
| C | 143 | 0.5/0.5 | 4 | - | 0.9 | 5.0 | 1.0/6.5 | frz d0.2 | p 11.25 Hz t11 / p 11.25 Hz t12.0 | 35/36 | - |

### Item 5 (21 draws; all position mode; PID60 passes item 5 on all 60 draws 0-59)

| grp | draw | tau up/down | delay | weak motor (step at t0) | mass | wind/gust | tel | fault event: peak pos m / peak tilt deg, A, B | gust event: A, B, B-window peak pos (tilt where B fails) | PID same draw (fault peak m) |
|---|---|---|---|---|---|---|---|---|---|---|
| 5-1 | 12 | 1.08/2.4 | 1 | 0.75 | 1.05 | 2.9/10.6 | - | 0.7/21.2 aB | AB 0.09 | 0.19 |
| 5-1 | 36 | 2.05/2.81 | 3 | 0.88 | 1.24 | 0.2/10.7 | frz | 0.33/9.0 ab | Ab 0.14 m, tilt 5.4 | 0.07 |
| 5-1 | 46 | 1.4/1.94 | 2 | 0.73 | 0.86 | 0.3/4.3 | - | 1.31/39.9 aB | AB 0.07 | 0.26 |
| 5-1 | 47 | 0.5/1.14 | 3 | 0.74 | 1.24 | 4.8/8.9 | - | 0.98/30.3 aB | AB 0.12 | 0.18 |
| 5-1 | 78 | 0.5/1.04 | 2 | 0.74 | 1.1 | 4.4/12.0 | - | 0.54/16.9 aB | AB 0.09 | - |
| 5-1 | 99 | 1.24/2.64 | 1 | 0.91 | 1.27 | 0.7/3.7 | - | 0.38/10.5 aB | AB 0.08 | - |
| 5-1 | 102 | 0.5/1.38 | 0 | 0.82 | 0.85 | 1.1/6.9 | frz | 1.1/32.2 aB | AB 0.22 | - |
| 5-1 | 104 | 0.5/0.54 | 3 | 0.74 | 1.22 | 1.6/9.7 | - | 0.61/18.7 aB | AB 0.07 | - |
| 5-1 | 108 | 0.98/2.72 | 1 | 0.75 | 0.97 | 4.1/7.8 | - | 0.88/30.4 aB | AB 0.1 | - |
| 5-1 | 138 | 0.89/1.66 | 4 | 0.84 | 0.99 | 8.0/10.6 | frz | 0.76/27.9 aB | AB 0.07 | - |
| 5-1 | 145 | 2.15/3.0 | 5 | 0.7 | 0.85 | 2.3/6.9 | frz | 0.96/31.4 aB | AB 0.09 | - |
| 5-1 | 146 | 2.46/3.0 | 5 | 0.7 | 1.28 | 3.1/4.5 | - | 1.09/29.1 aB | AB 0.08 | - |
| 5-1 | 149 | 1.14/3.0 | 5 | 0.7 | 0.81 | 4.8/6.1 | - | 1.39/45.1 aB | AB 0.09 | - |
| 5-2 | 18 | 1.79/2.76 | 4 | 0.93 | 0.94 | 2.7/7.2 | frz | 0.57/8.4 ab | ab never in band | 0.12 |
| 5-2 | 100 | 1.08/2.12 | 1 | 0.86 | 0.76 | 2.5/6.0 | - | 0.77/11.2 ab | ab never in band | - |
| 5-2 | 113 | 0.67/1.02 | 5 | 0.92 | 0.99 | 2.0/6.8 | - | 0.69/9.6 ab | ab never in band | - |
| 5-3 | 26 | 1.45/2.97 | 3 | - | 1.25 | 0.3/8.2 | - | no fault | Ab 0.15 m, tilt 3.3 | pass |
| 5-3 | 49 | 2.13/2.25 | 2 | - | 1.26 | 3.6/9.0 | - | no fault | Ab 0.09 m, tilt 3.6 | pass |
| 5-3 | 96 | 0.5/0.56 | 2 | - | 1.26 | 1.1/4.5 | - | no fault | Ab 0.10 m, tilt 3.9 | - |
| 5-3 | 123 | 1.24/3.0 | 5 | - | 1.24 | 1.9/3.8 | - | no fault | Ab 0.11 m, tilt 3.6 | - |
| 5-3 | 147 | 3.0/1.5 | 5 | 0.7 | 1.24 | 3.7/5.1 | frz | 1.03/31.7 Ab (tilt 4.4) | Ab 0.13 m, tilt 4.6 | - |

## Groups and classes

| item | group | draws | n | class | one-line reason |
|---|---|---|---|---|---|
| 2 | A persistent 2.0 Hz roll/pitch line during nav 23 | 3, 65, 90, 104, 142, 146 | 6 | F | INDI-only lightly damped 2 Hz mode; RMS 5.0-12 dps (0.5 deg) |
| 2 | B 2 Hz burst after trajectory start / event onset | 10, 30, 34, 74, 82, 88, 92, 114, 123, 138 | 10 | F (mode) + T (scoring of 5 of them) | transient of the same mode, 11-28 dps for 3-5 windows; keys disagree on 10, 34, 74, 82, 88 (grid phase) |
| 2 | C stock-PID phases scored as INDI | 75, 107, 143 | 3 | T (iv) | all flagged windows lie before nav 23 or after its exit (11-12.5 Hz at 125-176 dps, 3.25 Hz) |
| 5 | 5-1 weak-motor step: peak excursion > 0.3 m at t0, B passes | 12, 36, 46, 47, 78, 99, 102, 104, 108, 138, 145, 146, 149 | 13 | F (gain-limited rejection); A is a peak test | INDI peak rate 103 vs 28 dps for PID, tilt 38 deg vs 4; recovers inside 2.5 s |
| 5 | 5-2 steady offset after a mild weak motor, never back in band | 18, 100, 113 | 3 | F | 0.5-0.8 m offset held 10 s, gain not learned, no position integral |
| 5 | 5-3 B tilt error against a stale q_d (position error 0.09-0.15 m) | 26, 49, 96, 123, 147 | 5 | T (iv) | INDI publishes no vehicle_attitude_setpoint; logged q_d constant at 0.5 deg |

## Evidence (one page)

**Item 2, shared signature [V].** Every INDI flag in groups A and B sits at 2.0 Hz (1.75-2.25), independent of tau (0.5/0.5 to 2.5/3.0), delay (0-5 ms), vibration (1-5) and weak motor
(table). Draw 104 hold (95-115 s): truth q 6.8 dps and p 6.2 dps at 2.0 Hz, 0.54 deg pitch amplitude, motor commands carry 0.001-0.002 at 2.0 Hz, `vehicle_rates_setpoint`, `trajectory_setpoint`
and position carry none; truth position oscillation 0.001 m. The same draws on PID60 (10, 30, 34), same windows: 2 Hz line q/p 0.05/0.03, 0.5/0.2, 0.8/0.4 dps against INDI 2.4/11, 5.0/17.7, 6.3/13.1 dps
(10x to 100x). The harness therefore does not inject the line; it is INDI-specific. Group B: the burst starts at the trajectory start (ulog 66.8-68 s; draws 10, 30 also after the wind onset)
and lasts 3-5 windows; group A is the same mode excited all through nav 23 (104: 6 dps RMS from 42 s to 122 s, 1.7 dps in the stock hover 30-40 s before). The G2.STEP_RP raw step already showed
16 % overshoot, i.e. a lightly damped acceleration/attitude response of set F, consistent but not proven as the cause. Mass >= 1.2 is only a weak correlate (8 of 36 fail vs 11 of 114) and
tau is not (5 fast-tau draws both fail and pass). Code path of the mode: not isolated [unverified]; candidate IndiPositionLoop (acceleration/tilt loop, velocity integral gain zero, 10 Hz measurement
filter) or the attitude P in IndiRateLoop; both would be firmware tuning/structure and set F gains are frozen. Draw 3 the Q35 hypothesis (slow motors, ACT_TC) is not supported by 104/142 (tau 0.5/0.5).
**Group B scoring.** Of the 10, the keys agree FAIL on 30, 92, 114, 123, 138 and disagree on 10, 34, 74, 82, 88 (own windows: 11-18 dps at 67-72 s, i.e. above the floor, so the disagreement is the
window grid phase of ITEM2_KEYS_S395 cause 2 plus whether the burst spans 3 windows; [V] for 30, 34, 10 vs PID, [I] for 74/82/88). **Group C [V]:** flagged ranges 143 18-45 s and 120-136 s,
75 25-44 s and 124-136 s, 107 22-27, 30-43, 123-136 s; nav 23 is 41.6-122.8, 40.8-122.6, 43.1-124.1 (navs.json); item 2 is scored over the whole airborne span including stock takeoff and the
stock return. No PID counterpart exists (draws > 59), so (ii) cannot be shown; reason (iv) holds (quantity measured on the wrong flight phase), same time window can be applied to PID.

**Item 5 group 5-1 [V on 46].** Weak motor 2 steps to 0.728 at t0 = ulog 44.68. INDI: rates reach -103/-96 dps (p/q) by +0.28 s, tilt 38.6 deg at +0.52 s, 1.21 m offset at +1.0 s, motor-2 command only
0.12 -> 0.16 over 0.3 s, gain estimate 0.73 learned by +1 s, back inside 0.1 m at +2.5 s and quiet to +10 s. PID60 same draw: rates -28 dps, tilt 3.8 deg, 0.26 m peak. Peak 0.33-1.39 m
(0.38-0.7 for scale >= 0.82) against 0.07-0.26 m on PID for 12, 36, 46, 47. Cause: the rate loop at set F (K 8.5, frozen) rejects the one-motor torque step too slowly, [I] from K and from the command ramp; torque
log columns are stale in INDI logs (see 5-3) so the rate loop law itself was not traced. **Scorer reading [V in code]:** g3_checks.py 336-348 and key 2 line 335-343 set t_rec = first sample at or after t0 in the band;
at t0 the error is 0.03 m so t_rec = 0.0005-0.0008 s in 20 of 21 rows (not 147, see 5-3; 36 gust 0.18 s) and pass A reduces to "peak error <= 0.3 m over 5 s". B (position and tilt in [t0+5, t0+10]) passes on all 13 (position 0.05-0.22 m),
so INDI does recover; A is the fail. This reading is the owner's Q34 text, not a defect under (i)-(iv), but note PID passes it on the same draws.
**5-2 [V on 18, I on 100, 113].** Draw 18 (weak 0.93, steady wind 2.7): offset 0.26 m at +1 s, 0.5-0.57 m from +2 s to +8 s with tilt 0.3-1.6 deg; motor gains stay 1.00 (the 7 % step is not learned,
motor-1 command 0.14 vs 0.13); the position integral is zero by design (IndiPositionLoop.cpp:62, relies on the collective blend), so a persistent offset is not removed, and the gust window never gets back
into 0.3 m. PID has the integral and recovers (0.12 m).
**5-3 [V on 49].** Truth tilt 1.6-3.7 deg fighting 3.6 m/s steady wind; `vehicle_attitude_setpoint` q_d tilt is constant 0.5 deg over -2..+10 s around the gust; truth vs estimate 0.1 deg. mc_indi_control publishes
no attitude setpoint (GATES.md 456, 901, already treated under rule B for G5.7 and G2-STEP), so B measures steady wind tilt against a stale setpoint, not control error; position error is 0.09-0.15 m. 147 fails B on both events the same way (tilt 4.4/4.6). Side effect [I from the key JSON, not read in the log]: key 2 requires the tilt error vs the stale q_d in band too, so in 147 the vehicle is not "in band" at t0 (wind tilt over 3 deg), t_rec falls after the 1.03 m peak and A passes, while 20 of 21 rows have t_rec = 0 and A is a pure peak test. The stale q_d therefore also makes A inconsistent between draws.

## Proposed fixes and amendments (no action before the owner answer)
1. Item 5 B for INDI (T iv, 5 draws, same criterion both stacks): replace the tilt-vs-q_d term by position error <= 0.3 m plus truth-tilt rate or settled tilt against the model's own attitude command if a topic is added;
   minimal: drop q_d from B for the INDI mode, as done for G5.7. PID unaffected.
2. Item 2 phase (T iv, 3 draws): score item 2 on the same window for both stacks, event hover start to hold end (nav 23 for INDI), not the stock takeoff and return. Applies to PID60 identically.
3. Item 2 groups A and B and item 5 groups 5-1, 5-2 (F): firmware work with gains frozen: (a) damping of the 2 Hz mode (structure, not K), (b) faster weak-motor disturbance rejection and gain learning
   rate, (c) position integral or drag/offset estimate in IndiPositionLoop for 5-2. Each needs break-checked unit tests, second key, new freeze, and the re-fly rule.
4. Item 2 key disagreement (5 draws): the grid phase fix of ITEM2_KEYS_S395 (type a) before any re-score.

## Unverified
- Code path of the 2 Hz mode (A, B) not traced; mass/tau factor attribution is only correlational. 74, 82, 88 and 123, 114 checked from the key JSON and my windows only, not read in logs.
- 5-1 cause (rate-loop gain) inferred; 5-2 verified on draw 18 only; 147 A reading from JSON only; 36 is a 0.33 m vs 0.3 m marginal A fail (also B tilt 4.6).
- Key time origin differs from ulog time by ~23 s on most draws and about 0-2 s on draw 3 (cause not explained); phases above use my own ulog-time windows.
- PID60 comparison exists for draws 0-59 only: 4 of 19 item 2 and 7 of 21 item 5 failing draws.

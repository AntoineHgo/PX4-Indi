# G3 B150 item 4 (tracking RMS): classification of the 19 failing draws (read-only, existing logs)

Scope: owner directive 2026-12-12 item 3, last item. No flight, no code change, no commit. Sources: build/g3p6/b150 (run json, .ulg.zst), build/g3p6/final_partial/{b150,pid60}/checks
(key 1 and key 2), TALLY_FINAL.md, GATES.md (item 4 at 267, S208/S211/S243 amendments 758, 769; Q25 B at 600). Scratch /tmp/g3c4 (not committed). [V] = verified on a log or in the check JSON,
[I] = inferred. Population: 121 INDI draws scored (29 early exits not scored), PID60 on draws 0-59 (48 of them also INDI-scored).

**Definition correction [V].** Item 4 is not a steady-state error. g3_checks.py item4_tracking / key 2 tracking(): horizontal RMS <= 0.5 m and vertical RMS <= 0.3 m of truth (sim_ground_truth)
against the time-matched trajectory_setpoint over the main segment (lemniscate ax 5 m, ay 2.5 m, w 0.85 rad/s, 17.8 s, 2 laps, 3 s ramp; reference speed RMS about 4.2 m/s). Steady-state is item 3 (121/121 pass).
Window = main segment only (S243), identical in both keys. **No key disagreement: both keys fail the same 19 draws with identical values.** Vertical RMS 0.03-0.09 m everywhere (limit 0.3): the fail is horizontal only.

### Failing draws (INDI h RMS m; k1 = k2). est-sp = RMS of the EKF estimate vs setpoint, te = truth vs estimate, 1st 8 s / rest = truth-sp RMS (my recomputation reproduces the key value)
Group G = EKF GNSS delay set below the real latency by 20-50 ms. Group W = weak-motor carry-over. All position mode, no saturation. Columns: tau up/down, delay ms, weak motor scale, mass, vib, wind/gust m/s, tel/sag, GNSS latency/EKF-delay mismatch ms.

| grp | draw | tau u/d | dly | weak | mass | vib | wind/gust | tel/sag | GNSS lat/mism | INDI h | PID60 h same draw | est-sp / te | 1st 8 s / rest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G | 24 | 0.96/1.57 | 6.2 | - | 0.94 | 1.4 | 1.8/8.1 | -/- | 89/-42 | 0.524 | 0.806 (fail) | 0.49/0.30 | 0.40/0.61 |
| G | 28 | 0.77/0.85 | 5.0 | - | 1.21 | 2.1 | 0.2/5.2 | -/- | 233/-35 | 0.605 | 0.770 (fail) | 0.54/0.26 | 0.49/0.68 |
| G | 32 | 0.50/1.36 | 7.5 | - | 1.13 | 3.9 | 3.1/5.9 | -/sag | 132/-41 | 0.592 | 0.789 (fail) | 0.54/0.27 | 0.46/0.68 |
| G | 47 | 0.50/1.14 | 5.0 | 0.74 | 1.24 | 1.0 | 4.8/8.9 | -/- | 102/-33 | 0.606 | 0.762 (fail) | 0.54/0.25 | 0.49/0.69 |
| G | 89 | 0.50/1.40 | 8.8 | - | 1.12 | 2.5 | 5.7/7.9 | -/sag | 201/-36 | 0.554 | - | 0.51/0.26 | 0.44/0.63 |
| G | 96 | 0.50/0.56 | 3.8 | - | 1.26 | 2.7 | 1.1/4.5 | -/- | 162/-37 | 0.686 | - | 0.62/0.27 | 0.56/0.77 |
| W | 100 | 1.08/2.12 | 2.5 | 0.86 | 0.76 | 1.4 | 2.5/6.0 | -/- | 241/+0 | 0.532 | - | 0.51/0.06 | 0.77/0.18 |
| G | 110 | 0.61/0.92 | 2.5 | - | 0.98 | 3.5 | 1.4/11.1 | frz/- | 128/-40 | 0.522 | - | 0.48/0.27 | 0.40/0.60 |
| G | 114 | 0.52/1.43 | 8.8 | - | 1.15 | 1.2 | 1.9/3.4 | frz/sag | 125/-44 | 0.660 | - | 0.60/0.32 | 0.49/0.77 |
| G | 116 | 0.56/1.23 | 8.8 | - | 1.06 | 1.7 | 6.0/11.2 | drop/- | 165/-48 | 0.615 | - | 0.56/0.31 | 0.47/0.71 |
| G | 118 | 0.75/1.90 | 7.5 | - | 0.93 | 2.9 | 6.2/10.8 | -/sag | 198/-47 | 0.547 | - | 0.51/0.30 | 0.40/0.64 |
| G | 123 | 1.24/3.00 | 10.0 | - | 1.24 | 1.1 | 1.9/3.8 | drop/- | 202/-28 | 0.547 | - | 0.49/0.22 | 0.45/0.61 |
| G | 125 | 1.14/0.73 | 5.0 | - | 1.30 | 1.8 | 3.6/7.5 | -/sag | 242/-24 | 0.569 | - | 0.50/0.21 | 0.46/0.65 |
| G | 131 | 0.55/1.39 | 2.5 | - | 1.30 | 1.0 | 6.6/12.0 | frz/- | 170/-20 | 0.515 | - | 0.45/0.16 | 0.44/0.57 |
| G | 135 | 0.79/1.06 | 8.8 | - | 0.94 | 1.7 | 8.0/9.7 | frz/sag | 250/-50 | 0.585 | - | 0.55/0.33 | 0.45/0.68 |
| G | 136 | 0.61/0.83 | 1.2 | - | 1.14 | 2.9 | 8.0/9.0 | -/- | 250/-50 | 0.724 | - | 0.65/0.35 | 0.55/0.84 |
| G | 137 | 0.50/0.65 | 7.5 | 0.99 | 1.04 | 1.9 | 8.0/9.5 | -/- | 250/-50 | 0.655 | - | 0.60/0.34 | 0.48/0.77 |
| G | 138 | 0.89/1.66 | 7.5 | 0.84 | 0.99 | 3.0 | 8.0/10.6 | frz/- | 250/-50 | 0.644 | - | 0.61/0.35 | 0.47/0.76 |
| G | 146 | 2.46/3.00 | 10.0 | 0.70 | 1.28 | 1.1 | 3.1/4.5 | -/- | 210/-24 | 0.535 | - | 0.48/0.20 | 0.46/0.59 |

## Findings

**PID guard (Q35 C), applied as written [V].** PID60 fails item 4 on 60 of 60 draws (h 0.72-0.94 m, median 0.80, both keys). On the 4 failing draws that have a PID60 flight (24, 28, 32, 47) INDI is better
(0.52-0.61 vs 0.76-0.81): **not counted, 4**. **15 remain counted** (89, 96, 100, 110, 114, 116, 118, 123, 125, 131, 135, 136, 137, 138, 146), all on draws >= 60 where no PID flight exists, so the guard cannot be applied to them.
(GATES S243 quoted 0.418/0.834/0.553 m for draws 0, 2, 3: those were the earlier campaign; B150 PID60 draws 0, 1, 2 are 0.78, 0.77, 0.75.)

**INDI against PID60 [V].** On the 48 draws with both: INDI worse on 0, median 0.24 vs 0.80 m (ratio 0.30), INDI max 0.61. INDI passes on 44 of the 48 draws where PID60 fails; the other 4 are the guarded draws.
No PID draw is anywhere near 0.5 m, matched or mismatched GNSS (PID median 0.78 matched, 0.80 mismatched, r with mismatch 0.28), so the stock PID cannot pass the limit as built under any of the drawn
conditions: reason (ii) for the limit itself. INDI reaches it: 102/121 pass, median 0.26 m.

**Driver [V statistically, I mechanism].** 18 of 19 fails have the EKF GNSS delay set 20-50 ms below the true latency (SENS_GNSS0_DELAY vs drawn latency, Q24 B range +-50 ms). Among the 26 scored draws with
mismatch <= -20 ms, 18 fail (median h 0.55 m); among the 59 matched draws 1 fails (draw 100, other cause), median 0.22 m. Linear fit h on mismatch and mass: R2 0.63; mass (r 0.40, heavy corner draws) adds a little; tau,
delay, vibration, wind, weak motor, telemetry, sag have |r| <= 0.13 (sag draws: 6 of 19 fails, but mean h is not higher with sag on). Wind steady 4-8 m/s: 9 of 41 fail vs 3 of 40 for 0-1.6, but this is confounded with the
corner draws C4 (135-138, mismatch -50, wind 8). So wind without an xy integral is not the driver here.

**Is it a steady offset or a window artefact [V on all 19 via the batch, plots-free]?** No steady offset: |mean(truth-sp)| over the window is 0.01-0.07 m for the 18 group-G draws (draw 100: 0.36 m). Error is
dynamic lag/oscillation along the lemniscate, growing with time: first 8 s 0.40-0.56 m, remaining 9.8 s 0.57-0.84 m (draw 136: 0.45 m at +2 s, 1.0 m at +8 s, sign of the mean error alternates with the lobes). The 3 s ramp is not
the issue (RMS 0.15-0.25 m). Setpoint-truth timing is not the issue: shifting the setpoint by up to 1.5 s improves RMS by only 0.00-0.04 m (best shift 0.05 s, checked on 24, 100, 136). The estimator is part of it: the estimate itself is 0.45-0.65 m from the
setpoint (est-sp, vs 0.20 m median on matched draws) and truth is a further 0.16-0.35 m from the estimate (te, median 0.06 on matched draws, 0.26 on mismatched); sum in quadrature reproduces the truth value.
The scorer measures the truth against the setpoint, so the estimator error is included by design (as for items 3 and 5). Why INDI's own estimate-vs-setpoint error doubles under delay mismatch (position/velocity estimate lag fed into
the acceleration loop) is not traced [unverified].

**Draw 100 (group W) [V].** Weak motor 0.86 plus steady wind 2.5 m/s: truth is 0.7-0.9 m from the setpoint for the first 8 s of the main segment (mean offset dx -0.6, dy -0.3..-0.7), te only 0.06 m (real offset, estimator correct),
then 0.1-0.2 m; RMS 0.77 first 8 s, 0.18 rest. This is the carry-over of the item 5 class 5-2 offset of ITEM25.md (draws 18, 100, 113: gain not learned, no xy integral, IndiPositionLoop.cpp:62): same draw, same mechanism, class F.
Draws 47, 138, 146 (weak motor) and 96, 123 (item 5 5-3) also fail item 5 but their item 4 is group G (mismatch -33, -50, -24, -37, -28) with no offset.

**Q25 B precedent [V in GATES 600].** The absolute 0.5 m limit on a moving trajectory was ruled a test defect for G5.5 (H_lim = max(0.5, tau_att x v_rms), about 0.53 m for the lemniscate). Item 4 is the same lemniscate and the same limit.
At 0.53 m INDI fails 16 (24, 110, 131 pass), counted after the guard 13. PID60 still fails 60/60. So the formula alone does not settle it.

## Classes

| class | draws | n | counted | reason |
|---|---|---|---|---|
| L (plant/harness) with T(ii) on the limit | 24, 28, 32, 47, 89, 96, 110, 114, 116, 118, 123, 125, 131, 135, 136, 137, 138, 146 | 18 | 14 (24, 28, 32, 47 guarded) | EKF GNSS delay 20-50 ms short; PID fails the same limit on all 60 draws |
| F | 100 | 1 | 1 | weak-motor offset with no xy integral, same as item 5 5-2 |

Per-draw class is the same inside each group (table). Not T under (i): 0.5-0.72 m is far above the noise level. Not T under (iii): runs valid, both keys agree.

## Proposed actions (no action before the owner answer)
1. **Amendment candidate (ii), same criterion both stacks:** the item 4 limit as built is failed by the stock PID on 60 of 60 draws; the Q35 C guard already treats this as a test defect for the draws where a PID flight exists. Two ways:
   (a) extend the guard to all draws by the rule "PID60 population fails at 0.5 m, so the limit is replaced"; the replacement limit is the owner's choice (Q25 B formula 0.53 m, 3 more draws pass, 13 counted),
   or (b) keep 0.5 m and report 15 counted fails, 14 explained by the F-3 requirement band (GNSS delay within 50 ms; mismatches 20-50 ms are inside it by Q24 B). I do not propose a number: no value derived from first principles is at hand.
2. **Stated limit (L):** INDI position tracking degrades from 0.22 m (matched) to 0.55 m (median, 18 of 26 fail) when the EKF GNSS delay is 20-50 ms short; a bring-up item (set SENS_GNSS0_DELAY within about 15 ms) and a G8 limit. Test for it: a matched/mismatched split of the item 4 verdict.
3. **Firmware (F), draw 100 only:** xy integral or offset estimate in IndiPositionLoop (same fix as ITEM25.md 5-2 proposal 3c); no separate work for item 4. Gains stay frozen.

## Unverified
- Mechanism of the doubled estimate-vs-setpoint error under GNSS delay mismatch (EKF lag into the INDI position loop) not traced in code; the effect size (R2 0.63) is statistical.
- Time bases: scorer window origin compared with the ulog only through the run json timeline (key 2 window 82.76-100.57 s PX4 clock = key 1 window 69.0-86.8 s ulog, same duration); my RMS reproduces the key values to 3 decimals on 24, 100, 136.
- PID60 comparison exists for draws 0-59 only; guard cannot be applied to 15 counted draws. One flight per stack and draw, no spread estimate.
- Reachability for other stacks beyond PID60 is not assessed.

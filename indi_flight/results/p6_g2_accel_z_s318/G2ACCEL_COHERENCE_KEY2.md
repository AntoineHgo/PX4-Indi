Key 2 review of keyed commit `b4e8fe22d1` (g2_accel_cell.py + test_g2_accel_cell.py), against GATES.md G2 "Estimator" (l.117-119) and D-AUTO-B-G2ACCELZ (DECISIONS.md l.1780).

Checks
1. Window and thresholds: OK. Drop window |log10(f/fc)| <= 1 (g2_accel_cell.py:44, :349-350) with coherence < 0.9 (:43, :351), over both gain and phase crossovers; same as margins_est._finish (near_decade=1.0, thr_near=0.9). The 0.8 base keep (K.COH_MIN, :341) is unchanged.
2. Validity and loop: OK. Valid requires >= 2 kept lines below and above each crossover inside fc/sqrt10..fc*sqrt10 (:369-372), matching the DECISIONS text. The loop (:347-356) either breaks or removes at least one line from `keep` per pass, so it ends in at most len(f)+1 passes. Drops are `keep & near & both<0.9`, so only lines inside the one-decade window of the current crossovers are dropped. The half-decade window sits inside the final decade, so every counted line has coherence >= 0.9.
3. Nothing else changed: GM_MIN_DB 6 / PM_MIN_DEG 45, XCHK_MAG_DB 1.5, XCHK_PHASE_DEG, the T_peak limit and the pass logic are untouched in the diff.
4. Tests: run with `python3 test_g2_accel_cell.py` because pytest is not installed. Result 16/16 on b4e8fe22d1. With the parent scorer and the new test file in a scratch copy, 14/16: both new tests fail, so they discriminate. They assert the dropped line (count, frequency, coherence < 0.9), kept = clean-1, valid and pass, margins against the known values within the stated bounds, and the INVALID flag text for 1 line per side.

Findings
BLOCKER: none.
MAJOR: none.
MINOR g2_accel_cell.py:390: the cross-check population changed from "coh >= 0.8" to `keep`, so dropped lines are no longer judged against the 1.5 dB limit. The limit is unchanged, but the population is narrower than the parent's. This is consistent with "dropped" and is not in GATES, so the re-score note should say it. The worst_*_all_bins fields stay available.
MINOR g2_accel_cell.py:347-356: a dropped line stays dropped even if a later crossover shift moves it out of the decade (monotone, no restore). This is conservative and terminates, and margins_est uses a single pass on the raw crossovers. Differences are possible only in edge cases.
MINOR g2_accel_cell.py:347-349: if the crossover list is empty (no crossover found) nothing is dropped and the validity loop does not run. The "no coherent bins" and no-crossover rules decide that case, as before the change.
MINOR test_g2_accel_cell.py (new tests): there is no test of the iteration itself, where a drop moves the crossover and exposes a new line to drop. Only the single-pass behaviour is covered.

Verdict: the change applies the GATES coherence text without changing limits; no BLOCKER or MAJOR, its two new tests fail on the parent and pass on b4e8fe22d1, so the re-scores may count as gate evidence.

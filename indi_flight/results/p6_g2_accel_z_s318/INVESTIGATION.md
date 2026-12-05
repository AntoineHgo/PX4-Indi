# S318 G2.ACCEL z: why INVALID (investigation, not committed)

Coherence per line = min(c-d, a-d) coherence across periods 2..5; only the lines below 0.9 are listed (all other 20-22 lines >= 0.94, most 0.99+).
Excited lines (all seeds, Tp 10 s, fmin 0.2, fmax 8): 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1.0 1.2 1.3 1.5 1.7 2.0 2.2 2.5 2.9 3.3 3.7 4.2 4.8 5.5 6.2 7.0 8.0 Hz (25).

| run | coh < 0.9 lines (min coh, kept/drop) | n_kept |
|---|---|---|
| seed1 | 0.2 Hz 0.531 drop; 0.3 Hz 0.824 kept | 24/25 |
| seed2 | 0.2 Hz 0.089 drop; 0.3 Hz 0.717 drop | 23/25 |
| seed3 | 0.2 Hz 0.080 drop | 24/25 |
| seed1 amp x2 | 0.2 Hz 0.791 drop; 0.3 Hz 0.817 kept | 24/25 |

The failing coherence is always the a-d coherence (cc >= 0.87 except seed3 0.2 Hz) on the lowest 1-2 lines.
README says 23/25 for all; the json gives 24/25 for seeds 1 and 3 (seed 2 is 23/25).

## 1. Flag rule
bench/g2_accel_cell.py:345-350. For each gain crossover (0.67-0.69 Hz) and phase crossing (3.38-3.40 Hz): window = excited bins with
fc/10 <= f <= fc*10 (line 346), flag if min(min(cc,ca)) over ALL excited bins in the window (kept or dropped) < COH_NEAR 0.9 (line 43).
Gain crossover window 0.067-6.7 Hz: contains 0.2/0.3 Hz, so it fires on every seed. Phase crossing window 0.34-34 Hz does not contain them.
Keep rule at line 336: both coherences >= K.COH_MIN (0.8, bench/margins_est.py).
Versus GATES 114-130 ("kept only where coh >= 0.8, and >= 0.9 within one decade of each crossover"): same intent, but stricter in two readings:
(a) the test looks at dropped bins too (a bin already discarded below 0.8 still fails the window); (b) "one decade" is taken as fc/10..fc*10 (two decades wide);
GATES does not say symmetric or one-sided. Not verified: whether GATES intends the window around fc to be [fc/10, fc] or [fc, 10 fc].
Also note the band starts at 0.2 Hz, so fc/10 = 0.067 Hz is never excited; the lowest 0.2-0.3 Hz lines are the only ones that can fail.

## 2. xcheck column
It is NOT a PM/GM difference. It is the worst per-line |20log10 ratio| and |arg ratio| of (-gcd/gad) (measured c->a) against the analytic outer law
F = kv (kp + s)/s^2 (kp 1.0, kv 4.0 from MC_INDI Z_P/Z_VP), over kept lines <= 3 Hz (lines 361-374; tol 1.5 dB / 10 deg, lines 44-46).
The two maxima come from different lines. Reproduced per line (scratchpad script, scorer functions unchanged):
- seed1: 2.02 dB at 0.4 Hz; 32.6 deg at 0.3 Hz (coh 0.824). Every line from 0.5 to 2.9 Hz is within 0.2 dB / 1.1 deg.
- seed3: 3.23 dB at 0.3 Hz (-3.23 dB); phase max 7.1 deg. Lines 0.6-2.9 Hz within 0.12 dB / 1.5 deg.
- seed2: 0.54 dB / 7.2 deg, no breach.
The GATES cross-check (PM within 10 deg, GM within 3 dB of the linear model, GATES ~line 129) is a different quantity and is not evaluated in
these scores (no model PM/GM here), so it is neither breached nor shown met. The scorer's xcheck is its own, tighter check on the lowest kept lines.

## 3. Amplitude x2 fly (seed1, amp 2.0, seed1_amp2/, fly_seed1_amp2.log rc=0; scored score_seed1_amp2.{json,md,log}; binary not rebuilt)
Command: run_wt_control.sh ... drive.py 4 seed1_amp2 1 z 10 2.0 (argv[6] is --accel-amp, drive.py line 63 area).
Result: INVALID, same coherence flag; xcheck cleared (0.25 dB / 7.4 deg). GM 16.52, PM 61.7, crossover 0.68 Hz, DM 252.8 ms.
a-d coherence at 0.2 Hz rose 0.531 -> 0.791, 0.3 Hz stayed 0.824 -> 0.817, so doubling the amplitude did not lift the lines to 0.9.
Linearity x1 vs x2 (L2/L1, lines 0.4-6.8 Hz): max 1.81 dB at 0.4 Hz (the seed1 x1 outlier line), 5.2 deg at 0.5 Hz. Lines 0.3-6.8 Hz: 39.7 deg at 0.3 Hz.
GATES criterion (1 dB / 5 deg around crossover) NOT met, although mostly because of the single x1 outlier at 0.3-0.4 Hz.
Not strictly amplitude-limited: coherence does not rise with amplitude at 0.3 Hz, so a/d is not noise-limited there; a is small because the loop rejects d at low f
(or the low line is contaminated by hover drift / EKF at 0.2-0.3 Hz, unverified).

## Unverified
- GATES intent of the decade window (see 1). - Cause of the low a-d coherence at 0.2-0.3 Hz (drift vs noise). - Run-to-run scatter (seed1 vs seed3 xcheck outliers) not repeated.
- Per-line values come from a scratchpad wrapper calling g2_accel_cell.frf_accel; json has no per-line coherence.

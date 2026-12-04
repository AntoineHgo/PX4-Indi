# G2 acceleration-cell scorer, second key (S294)

Under review: `indi_flight/bench/g2_accel_cell.py` (key 1 `d76411c132`), its self-test `bench/tests/test_g2_accel_cell.py`
(7/7 pass, re-run), against the firmware field of `9d52af48d5` (pr/indi-control). Spec read first:
`MODE_GATE_AMENDMENTS.md` rows 13-21, `GATES.md` G2 (l.103-135, Q13 l.551), `disturbance.py` force-multisine and
`FORCE_MULTISINE_KEY2.md`. Key 1 notes (G2ACC_KEY1.md) were NOT read. No file of the repo was edited; own tests sit next
to this note:
- `key2_synth.py` (+ `key2_synth_output.txt`): synthetic closed loops pushed through csv -> `load_disturbance` ->
  `commanded_accel(status)` -> `score_cell`, compared with margins from a dense grid of the analytic loop.
- `key2_refusals.py` (+ `key2_refusals_output.txt`): refusal and validity paths, Q13 plateau case.
Run both with `python3 -I <file>` from the repo root.

## Verdict: REJECT (1 BLOCKER, 2 MAJOR, 6 MINOR). The code is arithmetically correct; the loop it measures is not the loop
## the firmware has, and a missing crossover counts as a pass.

## What was checked and found correct
| Item | Result |
|---|---|
| Sign of L | `L = -G_yd/G_xd` with x = c + d, y = c is positive for negative feedback (K.frf returns `-Gyd/Gxd`). Test 1 (d at the command input) returns the right phase; a flipped c (R8) gives PM -56 deg and FAILs. |
| ENU -> NED | `g2_accel_cell.py:43-45` (N = fy, E = fx, D = -fz) is the inverse of `disturbance.py` `MS_ENU` (x N -> gz +y, y E -> gz +x, z D -> gz -z). Test path writes a gz csv with fz = -m a, recovers D = +a. OK. |
| Mass | `:52` divides the force by mass; mass read from `disturbance.log` regex `mass X kg` which `disturbance.py:463` writes. OK. A wrong mass is not caught (see BLOCKER 1, R12). |
| Status field | firmware `msg/IndiControlStatus.msg`: `float32[3] acceleration_setpoint`, NED, m/s^2. Scorer reads `acceleration_setpoint[0..2]` (pyulog array naming), units m/s^2, on `status.timestamp` = `hrt_absolute_time()` at publish (McIndiControl.cpp:460-463), same base as the ULog; `timestamp_sample` (gyro sample) is correctly not used. NaN before the first accepted position cycle: lands in the window only at mode entry; R7 (2 s NaN inside the window) gives valid=False, "no coherent bins", not a pass. |
| Rate of c | status is published at most every 10 ms (`kStatusInterval_us = 10000`), so c is at most 100 Hz. The scorer's gate `c rate >= 8 x fmax = 64 Hz` accepts 100 Hz and refuses the debug-profile 20 Hz logging (`logged_topics.cpp:347`, interval 50 ms; test 4a: valid=False). The runner already logs the topic at interval 0 (`run_scenario.py:90`). |
| Interpolation | d (1 kHz csv) is linearly interpolated onto the c timestamps (`:177`); c is never held or resampled. A ZOH position loop (c recomputed at 50 or 100 Hz, sampled at 100 Hz) changes PM by +0.1 to +0.5 deg on a PM 54 loop (Test 3). |
| Excited bins / period | K.frf bins `nb/Tp`, `|D| > 0.1 max`, 0.2-8 Hz; periods 2..NP; same bin set as `disturbance.multisine_bins` (FORCE_MULTISINE_KEY2 check 1). With explicit `--Tp` all good. Wrong Tp (9.5, 10.4) -> valid=False (by coherence and the periodicity residual flag). |
| Crossover / PM / DM units | `K.margins`: PM in deg from log-f interpolation of unwrapped phase; DM = PM_rad / (2 pi f_c) in seconds; `dm_min = 2/rate_hz + latency_ms*1e-3` in seconds, compared with `dm_s`. Units consistent. |
| Accuracy on a known loop (Test 1) | L = K e^{-sT}/s, K = 2 pi, T = 0.1 s, d at the command input, 30 bins, 100 Hz jittered c, noise 3e-3: analytic PM 54.00 deg, GM 7.96 dB, DM 150.0 ms; scorer PM 54.14 (+0.14 deg), GM 8.00 (+0.04 dB), plateau GM 8.01, DM 150.6 ms (+0.6 ms), crossover 0.9986 Hz. With F = Kv(Kp+s)/s^2 and T = lag + 20 ms delay (structure A) the PM error is within 0.3 deg and GM within 0.9 dB over 8 plants (Test 2, rows A). |
| Refusals | status field absent with `--c-source status`: clean SystemExit (also existing test). Mass missing: SystemExit. c < 64 Hz: invalid. Gap > 3 periods or coherence < 0.9 within a decade of any crossover: invalid (R9). No disturbance on an axis: SystemExit. |

## BLOCKER

### B1. The measured L is not the loop transfer of this firmware (g2_accel_cell.py:4-8, :178-179; spec rows 14-15)
`x = c + d`, `L = -c/(c+d)` equals the loop gain only if the force disturbance enters the plant at the same point as the
command c, i.e. `a = T (c + d)` (structure A, the old v1 G2 injection at the stage input; Test 1/2 rows A are exact).
The firmware does not have that structure. `src/lib/indi_accel_control/indi_accel_control.cpp:427` computes
`t_c = t_f + (a_c - a_f)` with `a_f` rebuilt from the measured specific force (`:409`); the sim force d is part of the
specific force, so the incremental law cancels d up to its measurement filter: `a = T c + (1 - T) d` (structure B), where
T is the c -> a response and `1 - T` is small below the inner-loop bandwidth. With c = -F a, F = Kv (Kp + s)/s^2 (the
stock P-PI law, `accel_only`), the quantities the scorer forms are
`G_cd = -F (1-T)/(1+F T)`, `G_xd = 1 + G_cd`, so `L_scorer = F (1-T) / (1 + F (2T - 1))`, whereas the true loop is `L = F T`.
Numbers (Test 5, z gains Kp 1, Kv 4, inner lag 5 Hz + 20 ms): true |L| = +12.2 dB at 0.2 Hz, -1.9 dB at 0.8 Hz
(crossing about 0.7 Hz, PM about 64 deg); the scorer formula gives -22 dB at 0.2 Hz, -11.5 dB at 0.8 Hz, never exceeds
-10 dB, phase +83 deg at 0.2 Hz falling to -77 deg at 8 Hz. Through the real code path (Test 2, rows B) all 8 plants (z and xy gains, inner lag 2-20 Hz)
return PM = NaN, GM = NaN, valid = True, pass = True. For a plant without the rejection (structure C, d at the output of
T, `a = T c + d`, an open-loop thrust path) the scorer overestimates PM by +3.5 to +9.3 deg (non-conservative) and has no GM.
So the scorer's number cannot be tied to any loop margin of the INDI mode, and its own frame check
(`:206-213`, expect Re(a_gt/(c+d)) about +1) would read about 0 on structure B (a follows c, not c + d), contradicting the
"expect" text, i.e. the plausibility line is also written for structure A.
The amendment row 14 ("d at the plant, c = commanded acceleration, L = -G_yd/G_xd") reproduces this assumption, so
the fault is first in the gate definition, then in the script. Options for the owner (not decided here):
(a) a test-only injection at a_c (the alternative named in amendments risk 1), with the exact old formula;
(b) keep the plant-force injection but estimate with the true acceleration a (sim_ground_truth or the accelerometer):
under structure B, `a - d = T (c - d)` and `c = -F a`, hence `L = -c (a - d) / (a (c - d))` per bin
(`= -G_cd (1 - G_ad)/(G_ad (1 - G_cd))`). Test 5 shows this equals F T to 5e-16 analytically; it was not run through
noisy signals and relies on B holding (T identical for c and d, a measurement filter ignored), so it needs its own
verification before use;
(c) a loop at the plant-output break, `L_a = -(a - d)/a`, which includes the INDI inner loop as well.

### B2. A missing gain crossover or phase crossover is a PASS (g2_accel_cell.py:200-205)
`ok_pm = np.isnan(mg["pm"]) or mg["pm"] >= PM_MIN_DEG` and the same for GM and DM; `valid` stays True. R12 (the same
good loop scored with d doubled, i.e. a wrong mass or a wrong force scale) gives PM = NaN, GM = NaN, valid True,
pass True. With B1 this is the mode in which the real flights would "pass". The existing test
`test_mass_and_sign_matter` only asserts that the margins differ, not that the verdict fails. A gate scorer must treat
"no gain crossover inside 0.2-8 Hz" as invalid (the crossover of this loop is expected at 0.3-1 Hz) and report
`no_gain_crossover` in the flags, not as an OK. The flag exists in `res["checks"]` but nothing reads it.

## MAJOR

### M1. No minimum on the number of scored periods (g2_accel_cell.py:154-166, K.frf)
`--np 2` scores a single period (R6: valid True, pass True). With one period the cross-period coherence
`|Z D*|^2/(|Z|^2 |D|^2)` is identically 1, so the coherence rule cannot reject anything. GATES G2: NP >= 3 with the
first discarded, i.e. at least 2 scored periods. `--np 1` crashes with `ValueError: zero-size array` (`:186`, R5) instead
of refusing. Refuse `np_ < 3`.

### M2. Run-validity conditions of GATES G2 "Validity of each run" are not implemented for this cell
Nothing reads `indi_control_status` `mode_active`, `setpoint_hold`, `allocator_valid` or saturation, `vehicle_land_detected`,
the constant trajectory setpoint (only the recon path checks it, `:100-109`), or the two-amplitude linearity pre-test.
A saturated allocator or a stale-setpoint hold inside the window breaks the linear-loop assumption and is not flagged;
the periodicity residual flag (`:164-165`) does not set `valid=False` by itself (only the coherence check did in R1-R4).
The sim-hole check (result unchanged when windows with a hole are left out) is also absent. At minimum: require
mode_active and not setpoint_hold over the window, fail on allocator saturation share above a stated limit, and make the
periodicity flag invalidating.

## MINOR
- m1 `g2_accel_cell.py:51`: `t = px4_time_s + clock_offset`, but `disturbance.py:455` already writes `px4_time_s = t - CLOCK_OFFSET_S`.
  A nonzero `--clock-offset` double counts it. Inert today (`CLOCK_OFFSET_S = 0.0`, `disturbance.py:108`, "measured"), but
  the flag should be removed or documented as an extra residual shift.
- m2 `:89`, `:260`: `--c-source auto` silently falls back to the offline recon (stock-law replay, no velocity clamps) when the
  field is missing, e.g. a log from firmware before `9d52af48d5` or a wrong binary. Gate evidence should use `status` only;
  make `status` the default or print the c source at the top of the verdict line (it is in the markdown header today).
- m3 time base is not verified in the script: a 50 ms shift of c moves PM by only +1.7 deg and still passes (R10), 200 ms
  gives PM -71 (R11). Only the 5 ms level (position-loop ZOH, status sampling) was checked to be harmless (Test 3,
  plateau GM moves 8.0 -> 6.9 dB with a 5 ms stale c: conservative). The first gz run must check csv `t_a` against the
  trigger onset (FORCE_MULTISINE_KEY2 MINOR 2); add a check on `t_a - onset` or a coarse delay estimate.
- m4 Q13 A (GATES l.551, bins with |L| > 1 within 10 deg of -180 deg judged by the gain-reduction margin 20 log10 |L| >= 6 dB):
  `K.margins` plateau uses `-20 log10 |L|` over every bin within 10 deg, so |L| = 9.5 dB at -176 deg gives plateau GM
  -9.5 dB and a FAIL where Q13 A passes (R-case Q13). Conservative direction, inherited from the v1 scorer (reused
  unchanged) but not the rule on file. Unlikely in 0.2-8 Hz for the default gains (phase of F at 0.2 Hz is about -132 deg).
- m5 `:221-223`: `gt_acceleration` differentiates `sim_ground_truth` velocity with `np.gradient` on the publish `timestamp`; fine
  for a plausibility line, but its expectation text (about +1) only holds for structure A (see B1).
- m6 Default `--Tp = window/NP` (`:160-161`) is short by one csv tick / NP (FORCE_MULTISINE_KEY2 MINOR 1). Make `--Tp`
  mandatory for gate runs (a truncated injection with the default Tp shows a wrong Tp, R3, and is only caught by the
  coherence rule). `rate_hz` default 800 is only right if the gate means the rate-loop period; state it in the output.

## Test results in numbers
- Test 1 (exact, A): PM +0.14 deg, GM +0.04 dB, DM +0.6 ms error. Test 2 A rows (z and xy gains, inner 2-20 Hz): |dPM| <= 0.3 deg, |dGM| <= 0.9 dB; one xy cell (inner 2 Hz) valid=False (coherence near crossover under noise), correctly not a pass.
- Test 2 B rows (real INDI structure): 8/8 NaN margins, pass True. C rows: dPM +3.5..+9.3 deg, GM NaN, pass True.
- Test 3: c stale by 5/10 ms or ZOH 50/100 Hz: dPM +0.1..+0.5 deg, DM +4..+9 ms, GM -0.3..-0.5 dB, plateau GM -1.1 dB.
- Test 4: c at 20 Hz -> invalid. R-series: see `key2_refusals_output.txt`.

## Conditions to lift the REJECT
1. Resolve B1 with the owner (injection point or estimator, row 14-15 text amended), and show on a synthetic plant with the
   firmware structure B (not only A) that the chosen estimator returns the known PM, GM and DM within the same bounds
   (0.5 deg / 1 dB). My `key2_synth.py` Test 2 B rows are a ready failing case.
2. B2: no crossover -> invalid, with a break-checked test (wrong mass must not pass). M1: refuse `np_ < 3`. M2: add the status validity checks.
3. Re-run my two scripts; they must change from the behaviours listed above.

Verdict: **REJECT**

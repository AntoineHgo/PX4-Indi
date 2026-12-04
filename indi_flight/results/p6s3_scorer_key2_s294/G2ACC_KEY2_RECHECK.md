# G2 acceleration-cell scorer, second key re-check (S295)

Under review: `indi_flight/bench/g2_accel_cell.py` and `bench/tests/test_g2_accel_cell.py` at `2e41bc2c81`, against D-G2ACC-EST
(DECISIONS.md l.1647-1660), row 14 of MODE_GATE_AMENDMENTS.md, GATES G2 and the previous REJECT (G2ACC_KEY2.md).
Repo tests re-run (13/13), break_check.py re-run (OK), tree clean afterwards. G2ACC_FIX.md was read only after this verdict.
Own scripts (python3 -I, repo root): `key2_synth_v2.py` / `_output.txt` (independent structure-B synthesis through csv ->
load_disturbance -> commanded_accel -> accel_ned_from_log -> score_cell), `key2_refusals_v2.py` / `_output.txt` (R0-R21,
structure-B data; writes only `_v2_output.txt`). The v1 scripts and outputs are untouched.

## Verdict: REJECT (1 MAJOR, 6 MINOR). Narrow: the estimator and all five old findings are closed; the flown mass is not.

## Old findings
| Finding | State | Evidence |
|---|---|---|
| B1 wrong loop | closed | `L = -c(a-d)/(a(c-d))`, c, a, d per bin. My structure-B synthesis (z/xy gains, kv 2-8, inner 3-20 Hz, 20 ms delay, 30 Hz 2nd-order measurement filter, own a stamps) noise-free: worst dPM 0.19 deg, dGM 0.13 dB, dDM 2 ms (16 loops). Test `test_structure_B_known_margins`, `test_old_key1_formula_would_fail`. |
| B2 no crossover = pass | closed | `:352-354` invalid; GM bound rule `:356-362`. R17 (a dead), R4: invalid. Tests `test_no_gain_crossover_is_invalid`, `test_no_phase_crossover_rule`. Wrong d scale: only x<1 and sign caught, see F1. |
| M1 NP | closed | R5, R6 clean SystemExit; main refuses too; `test_fewer_than_three_periods_refused` (break-checked). |
| M2 run validity | closed for what the log carries | `run_validity`: mode_active, setpoint_hold, allocator_valid, saturated/thrust_unachieved (1 % share), rpm masks, landed; missing topic = failure; periodicity and gap invalidate. Not checked, by design: two-amplitude linearity, hole leave-out, d == generator (F6). |
| m1, m2, m6 | closed | `--clock-offset` removed; `--c-source` status default, no `auto`; `--Tp` required. |
| m3 time base | closed in effect, see F5 | |
| m4 Q13 plateau, m5 | m4 open (F6), m5 gone | `K.margins` unchanged; `gt_acceleration` removed. |

## MAJOR
### F1. The d scale comes from the generator's mass, not the flown mass; d too large passes silently (g2_accel_cell.py:60-77; disturbance.py:261, :463; run_scenario.py:1086)
`d = F / mass`, `mass` from `disturbance.log` = `af.mass` of the BASE SDF, the same number that built the force
(`force = af.mass * amp * ms`), so d equals the generator amplitude whatever the number is. The physical acceleration is
`F / m_flown`. `run_scenario.py` spawns `disturbance.py` without `--sdf`, so every `--model-variant mass=k` run (GATES l.280, C2/C3
corners, G6 "G2 from 2 corner starts") has generator mass != flown mass (x500: only base_link scales, rotors do not; quad5in:
all four rotor links too). Scorer-side d = k_s * d_true, k_s = m_flown / m_base (1.3 at +30 %).
Effect (key2_synth_v2 section D, R12; z defaults true PM 64.2, xy 57.7): k_s 1.3 -> PM +2.4 / +2.3 deg, plateau GM 31 dB (true 22);
k_s 2 -> +5.6 / +4.4 deg, GM "> 18 dB" bound; k_s 3 -> +7.7 deg. Always valid=True, pass=True, T_peak = 1.00, cross-check 0.4 dB.
k_s < 1 is caught only below about 0.7 (T_peak > 1.25; k 0.8 gives -2.6 deg, conservative). Not detectable from c, a, d
(`-c/a` and the T_est modulus/phase at 0.2-2 Hz do not move enough, checked analytically). Severity: MAJOR. It is
non-conservative, silent, and reached by a gate plan path (mass corners); nominal-mass cells (log mass = flown mass) are
unaffected, and a 5 deg bias on a 64 deg PM does not flip a verdict by itself, which is why it is not a BLOCKER.
Close: `find_mass` takes the flown total from run metadata (run.json `model_variant` new base_link + rotor masses, or parse the
variant SDF dir) and refuses when no flown mass is available or `disturbance.log` mass differs by > 1 %; or fix
disturbance.py to be given the variant SDF so the log line is the flown mass. Test: run dir with log mass 2.064 and variant
mass 1.3 -> refusal (or d scaled by 1.3), break-checked; `test_wrong_mass_or_force_scale_not_pass` must assert the x2 case too.

## MINOR
- F2 cross-check breach on high-gain loops is noise, not structure. Noise-free (a and c clean): kv 4, 12, 20, 40 give 0.02 / 0.02 / 0.02 / 0.12 dB and 0.0 / 0.2 / 0.4 / 2.0 deg, PM exact. With a-noise 0.003, c 0.001: 7 / 9 / 15 / 13 deg and up to 1.7 dB at kv 4-40, and the all-bin worst reaches 30-48 deg above 3 Hz. Cause: a = G_ad d with |G_ad| about 1/|F| in the band, so SNR of a falls with gain and `-c/a` has the variance of a coherence-0.8 bin (phase std about 0.2 rad over 4 periods) while the tolerance is a hard 10 deg MAX over about 15 bins. It breaches also at the defaults (kv 4, a-noise 0.03: 16 deg; z seed 3: 12 deg). Real MC_INDI defaults: xy Kp 1.2 Kv 2.4, z Kp 1.0 Kv 4.0, max 10/20 (pr/indi-control params.yaml); crossover about 0.7 Hz there, so kv 20-40 is at or beyond the parameter limit, not the shipped region. Conservative direction only (false INVALID). Close: tolerance from coherence (or rms/median over bins, or only bins with coherence >= 0.95); test: noise-free kv 40 stays valid, structure-B kv 4 with a-noise 0.003 over 10 seeds breaches in <= 1. Also untested on a real log: EKF/ZOH lag of c at 2-3 Hz (50 Hz ZOH = 11 deg at 3 Hz > tolerance); `ctrl_delay_s` is never passed by `main`.
- F3 noise sensitivity of the score and of validity. Same sweep with a-noise 0.003 (d rms 0.08): 24 of 48 runs invalid (coherence < 0.9 near the crossover; a is about 0.3 of d there), and valid z-lo/xy runs err by 0.6-3.0 deg (pure noise, bias is 0.19 deg). The scorer prints no uncertainty. The real vehicle_acceleration noise at hover is not measured here; if it is of this order the cell needs a larger `--accel-amp` or more periods. Close: report PM +- from coherence; first real run decides.
- F4 `test_structure_B_known_margins` compares plateau GM with the true plateau and only checks GM where both exist; acceptable, but the 0.5 deg bound holds for the tests' noise (0.001-0.003 with 0.5 m/s2 amplitude, not 0.08).
- F5 time base. c (publish stamp), a (`timestamp_sample`), d (`px4_time_s`, offset 0.0) are all interpolated (`np.interp`), never held; c < 64 Hz or a < 64 Hz refuses (R15, R16). No onset check on the csv (m3 residual), but errors that matter are caught: c, a late 20 ms -> cross-check 21 / 20 deg INVALID; d late 20 ms -> T_peak 1.37 INVALID; 5 ms: c late -1.1 deg PM, a late +0.9 deg (non-conservative, small), d late 0.07 deg. Close: add a test for each shift above (none exists).
- F6 open items: Q13 plateau rule (m4: |L| 9.5 dB at -176 deg gives plateau GM -9.5 dB, conservative); linearity pre-test, hole leave-out and d == generator are not in this scorer and must be listed in the G2 cell checklist so they are not skipped. `accel_ned_from_log` evaluates `va["timestamp"]` eagerly as the `.get` default (KeyError without it; real logs have it); the "gap > 3 periods" flag text means 3 samples.

## After reading G2ACC_FIX.md
Agrees on the x2 limit and the high-gain breach (there "cause not investigated"; F2 gives it: noise, not gain). Differs on the
remedy for scale: "mass must come from disturbance.log" is the faulty source for variant runs (F1). New: my filter is 2nd-order
Butterworth 30 Hz (the repo test uses first order), divided out correctly. Still not run by anyone: `read_ulog`/`main` on a real
ULog (rotation, `vehicle_land_detected` semantics, parameter names); run it on the first pre-test log before any verdict from it.

## Conditions to lift
1. F1 closed with its test. 2. Re-run `key2_synth_v2.py`, `key2_refusals_v2.py`: R12a/R12c (d x2, x1.3 with the flown mass wired) must change to refusal or correct margins.
3. F2 tolerance revisited before the first real log is judged by it (a false INVALID costs a flight, not safety).

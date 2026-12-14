# Figure plan S478: ~15 new INDI-vs-PID figures for report v3 (survey only, nothing flown)

Directive: QUESTIONS.md "Owner directive (2026-12-14)". Chapters: 06_analysis (06), 07_validation (07), 08_limits (08).
Paths below are relative to the repo root. `exists` = checked on disk (S478 survey).

## What the logs are (read this first)

| set | stacks | flights | binary / params | raw path | truth topics |
|---|---|---|---|---|---|
| G3 B150 (lemniscate + LHS wind/fault draws, draws 0-149) | INDI and PID, **paired by draw** | 150 + 150 | freeze 3d97667b, PID = stock (`g3p6_run.py --stack pid`, MC_INDI_EN=0) | `build/g3p6/p98_b150/run_III_*.ulg` and `build/g3p6/p98_pid/run_III_*.ulg` (150 ulg each, ~200 MB each) + run json | yes (`vehicle_local_position_groundtruth`, `sim_ground_truth`, `vehicle_attitude_groundtruth`, `trajectory_setpoint`) |
| G5 refly (G5.2, G5.3M/H, G5.5 o1-o7, vstep), 3 seeds | INDI only | 33 | 3d97667b | `build/p98_g5/<cell>/flight.ulg` | yes |
| G2/G4 refly (accel, rate, step yaw, G4 profiles) | INDI only | 47 | 3d97667b | `build/p98_g2g4/<cell>/flight.ulg` | yes |
| G2.STEP_RP R5 | INDI only | 8 | 3d97667b | `build/p98_r5_step_rp/<run>/flight.ulg` | not checked |
| P8.5 refly (G5.2/3/5, G2) | INDI and **tuned PID**, 3 seeds | INDI 3x(G5), PID 3x(G5) | **old freeze 7dd93a74**, PID = `quad5in_pid_tuned.params`, not stock | `build/p85/{indi,pid}_*/flight.ulg` | yes |
| P8.4 campaign (lem 3/5/6 m/s, wind 3/6 m/s, gust_hover18, corner_sq, payload12, vstep) | INDI and tuned PID, 3 seeds | 60 | old freeze 7dd93a74, tuned PID | `build/p84b/<cell>_{indi,pid}_s<N>/flight.ulg`; metrics `results/p84b_campaign/m_*.json` | yes (flight.ulg, same recorder) |

Consequences. (1) Only G3 has PID and INDI on the same final binary with stock PID; it is the only fully clean paired set.
(2) Every G3 draw has wind on (no wind-off draw) and the wind strength, mass, delay etc. vary per draw (LHS), so "seeds" there
are 150 different draws, not repeated seeds of one condition. Spread = across draws. State this on each figure.
(3) The "nominal vs disturbed" figures with a clean no-wind reference exist only in P8.4 (old freeze, tuned PID) or INDI-only G5.5.
(4) Ground truth is logged in every set checked (peeked topic lists of G3, G5.5 INDI and PID, G4). Use truth minus `trajectory_setpoint`
for tracking error, not the EKF estimate.
(5) Raw logs for all sets are still on disk under `build/` (untracked). The frozen binary at `/tmp/indi_pr_control_f5/` is needed only for new flights.

## Candidate figures (ranked by usefulness; E = from existing logs alone, E* = existing but with a caveat, F = needs flights)

| id | rank | reader question | plot | stack | scenario | seeds / draws | data (exists) | PID cpart | chapter | cost |
|---|---|---|---|---|---|---|---|---|---|---|
| F01 | 1 | Does INDI follow the path more tightly than PID, and how repeatable is it? | x, y, z error (truth - setpoint) vs time on the lemniscate, mean line + 5-95 % band per axis, INDI vs PID, 3 rows | both | G3 lemniscate, wind on | 150 draws each | G3 p98_b150, p98_pid (yes) | yes, same draws, stock | 07 sec. G3 | E |
| F02 | 2 | Which axis does each stack track best, and is the gap robust? | per-axis RMS error (x, y, z, horizontal): paired boxplot + per-draw dots, INDI vs PID | both | G3 | 150 paired | same | yes | 07 G3 | E |
| F03 | 3 | Is the INDI advantage in the typical case or only in the tails? | ECDF / histogram of horizontal and vertical error, pooled over all samples, log-y tail | both | G3 | 150 | same | yes | 07 G3 | E |
| F04 | 4 | How fast does each stack degrade as wind gets stronger (continuous nominal -> disturbed)? | per-draw RMS error vs draw wind speed (LHS factor in run json), scatter + binned mean +/- std, one curve per stack | both | G3 | 150 | same (draw_factors in json; check field names) | yes | 07 G3 / 08 sec. lim_g3 | E |
| F05 | 5 | What does INDI cost in actuator effort for that accuracy? | per-draw motor command std (and peak) vs RMS error, INDI vs PID scatter (accuracy-effort plane) | both | G3 | 150 | `actuator_motors` in the same ulg (yes) | yes | 07 G3/G4 | E |
| F06 | 6 | Does the inner loop track attitude/rate better? | roll/pitch/yaw attitude error and rate error RMS vs setpoint (`vehicle_attitude_setpoint`, `vehicle_rates_setpoint`), per axis, paired | both | G3 | 150 | same (yes) | yes | 06 sec. interp or 07 | E |
| F07 | 7 | How do both stacks degrade under a motor fault vs no fault? | RMS error, fault draws (about 20 + corner C4/C6, 33 total) vs fault-free (about 117), per stack, boxplots | both | G3 faults | 33 vs 117 | same, `motor_fault` in json | yes | 07 G3 / 08 lim_g3 | E |
| F08 | 8 | Same lemniscate, no wind vs wind vs payload: how much does each stack lose? | grouped bars of horizontal RMS (nominal lem6, wind3, wind6, payload12), seed dots, INDI vs PID | both | lem6, wind3_o1lem, wind6_o1lem, payload12_lem | 3 | p84b (yes) | yes but tuned PID, old freeze | 07 or 08 | E*: valid with caveat; clean version 20 flights (M1+M2 below) |
| F09 | 9 | Mean xyz trajectory over seeds, nominal vs gusty, both stacks | x/y/z vs time, mean + min-max band over seeds, 2 columns (lem6 / o3 lemniscate gust), INDI and PID overlaid | both | o1 lem6, o3 gust | 3 | INDI: `build/p98_g5/lem6_indi_s*`, `indi_g55_o3_*` (freeze); PID: `build/p85/pid_g55_o3_*`, `build/p84b/lem6_pid_*` (tuned, old) | yes, tuned | 07 sec. G5 | E* ; clean = M1/M3 |
| F10 | 10 | Hover gust response: how big is the excursion and how long to recover? | horizontal deviation vs time after the 18 m/s 1-cos gust, mean + band, INDI vs PID | both | gust_hover18 | 3 | p84b `gust_hover18_{indi,pid}_s*` (yes, old freeze, tuned PID) | yes, tuned | 07 G5 or 08 | E*; clean = M3 |
| F11 | 11 | After a velocity step, who rises faster and overshoots less? | vx(t) after 0 -> 2 m/s, mean + band, INDI vs PID | both | offb_vel_step | 3 | INDI `build/p98_g5/vstep_indi_s*` (freeze); PID `build/p84b/vstep_pid_s*` (tuned, old) | yes, tuned | 07 G5 | E* ; clean = M1b |
| F12 | 12 | Position hold: how much does the vehicle drift (G5.2 / G5.3)? | hold error histogram + time series, 3 seeds, INDI vs PID | both | g52, g53m, g53h | 3 | INDI `build/p98_g5/indi_g5*`; PID `build/p85/pid_g5*` (tuned, old) | yes, tuned | 07 G5 | E* |
| F13 | 13 | What does the roll/pitch acceleration step look like (overshoot limit)? | attitude/rate step overlay, jerk 4 and 8, 3 seeds + shaded limit | INDI | G2.STEP_RP shaped | 8 | `build/p98_r5_step_rp/*` (yes; truth not checked) | **no** (no PID step driver, noted in results/p85_verdicts) | 08 sec. lim_step | E (INDI only) |
| F14 | 14 | How does command chatter grow with vibration level? | motor command spectrum / std, hover and cruise, quiet, typical, harsh, 3 seeds | INDI | G4 profiles | 18 | `build/p98_g2g4/indi_g4_*` (yes) | no (the G4 driver is INDI-only, see Missing) | 07 sec. G4 | E (INDI only); PID version = M4 |
| F15 | 15 | Where does the INDI advantage vanish (draws where PID is better)? | scatter INDI RMS vs PID RMS per draw with the y=x line, coloured by wind/fault factor | both | G3 | 150 | same | yes | 08 lim_g3 | E |
| F16 | 16 | G5.5 injected-fault scenarios (o2 circle z, o4 payload, o5 CoM shift, o6 mass, o7 lag): RMS per scenario | grouped bars, per-scenario horizontal and z RMS, seed dots | both | o2-o7 | 3 | INDI `build/p98_g5/indi_g55_*` (freeze), PID `build/p85/pid_g55_*` (tuned, old) | yes, tuned | 07 G5 | E*; clean = 18 new PID flights (M5, optional) |
| F17 | 17 | Do margins agree with time-domain behaviour (Bode overlay)? | loop-break frequency response overlay, INDI vs PID | both | G2 accel/rate | 3 | `results/p98_refly/g2g4_refly/r2,r4` json + `results/p85_g2_pid` | yes, tuned | 06 | **unverified**: json may hold only margins, not curves; low rank |

Doable from existing logs alone: **F01-F07, F15** (G3, clean, 8 figures, all one dataset), **F13, F14** (INDI-only, clean) = 10 clean.
Doable with a caveat (PID tuned, old freeze 7dd93a74 vs INDI on 3d97667b): F08, F09, F10, F11, F12, F16, F17 (7 figures).
F01-F07 + F15 + F13 + F14 + one caveated pick (F08 or F09) already gives 12; with M1-M3 below the caveats of F08-F11 are removed (15+).

## Flights missing (to remove the caveats; all on binary 3d97667b, stock PID, no tuning)

Runner: pattern of `results/p98_refly/g5_refly/g5_loop.sh` (wrapper `results/p98_refly/run_wt_f5.sh`, binary check 3d97667b) calling driver
`results/p84b_campaign/drive.py <scenario> <run> <seed> indi|pid` with env `WIND_STEADY/WIND_PEAK/MASS` as in `results/p84b_campaign/CAMPAIGN.txt`.
Note `results/p84b_campaign/fly.sh` hard-codes the old binary and `quad5in_pid_tuned.params`; do not reuse it as is. A new loop script is
needed (copy of g5_loop.sh, no `PID_PARAMS` for PID). Unverified: that `drive.py ... pid` runs correctly with the stock PID params and the f5 wrapper.

| id | scenario, seeds, stacks | flights | runner |
|---|---|---|---|
| M1 | lem6 (o1_lemniscate, no wind), seeds 1-5, INDI + PID | 7 new (INDI s1-3 exist in `build/p98_g5/lem6_indi_s*`, so INDI s4-5 + PID s1-5) | new loop from g5_loop.sh + `p84b_campaign/drive.py` |
| M1b | vstep (offb_vel_step), seeds 1-3, PID only (INDI exists) | 3 | same |
| M2 | wind6_o1lem (WIND_STEADY=6 WIND_PEAK=7.5), seeds 1-5, INDI + PID | 10 | same |
| M3 | gust_hover18 (gust_x, WIND_STEADY=3 WIND_PEAK=18), seeds 1-5, INDI + PID | 10 | same |
| M4 (optional) | G4 hover/cruise x quiet/typical/harsh, seeds 1-3, PID | 18 | `p6_g4_pretest_s319/drive.py` hard-codes INDI; needs a PID variant (not verified to exist) |
| M5 (optional) | G5.5 o2-o7 seeds 1-3, PID stock | 18 | `p84b_campaign/drive.py` via the same new loop |

Required for the main caveat removal (M1, M1b, M2, M3): **30 flights** at 420 s timeout each (~7-8 min, strictly sequential per the earlier batches), roughly 4 h wall-clock,
well under 1 session. M4 + M5 would add 36 flights; not needed for the ~15 target.
No flight is required for F01-F07, F13-F15. Post-processing cost is the real work: G3 is 300 ulg of about 200 MB, so scripts should cache per-draw
arrays (npz, outside git) and test the cache reader on 2 draws.

## Unverified / flags
- "Same seed" in G3 means same draw index (the paired draw list is identical, checked by kind counts: 100 lhs, 20 lhs+fault, 30 corners in both).
  Whether the INDI and PID draws are identical in the wind realisation (gz seed) was not checked beyond the run json fields.
- G3 trajectory time alignment: use `g3_timeline.event_t0_us` / lemniscate start in the run json; not tested.
- Whether the freeze ID in the directive (ba446c3a, a git commit) corresponds to binary 3d97667b for all re-flown G3/G5 data: the README says so, not re-checked.
- Truth topics in `build/p98_r5_step_rp` and in `build/p84b` were not peeked (peeked G3, p98_g5, p98_g2g4, p85 PID only).
- INDI-only gate rows (G2.STEP_RP, G4) have no PID counterpart by design (PID reference was never flown there).

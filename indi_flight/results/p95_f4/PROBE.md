# P9.5 F4 probe: MC_INDI_GAIN_TC 0.2 vs 0.1, G3 B150 draws 46 and 149 (INDI, speed 1, one flight each)

Binary /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (checked before flying; run.json binary_sha256 matches for all 4). Raw logs (untracked): build/g3p6/f4probe/ (tc02 flights) and build/g3p6/f4probe/tc01/, scores in build/g3p6/f4probe/checks/.
Override: no bench file edited. /tmp/indi_pr_control_f5/f4_run.py (mounted in the container) imports run_scenario, sets rs.BASE_PARAMS["MC_INDI_GAIN_TC"] = $F4_GAIN_TC, then runpy's the unchanged g3p6_run.py; fly() sends BASE_PARAMS through sim.set_param before the logger restart. Ulog initial params: MC_INDI_GAIN_TC 0.2 (tc02) and 0.1 (tc01), verified on all 4. Baseline flown through the same wrapper (explicit 0.2 = default).
Flights: `timeout 900 /tmp/run_wt_f5.sh -n f4probe_I_tcNN -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control_f5/build/px4_sitl_indi -e F4_GAIN_TC=T -- python3 /tmp/indi_pr_control_f5/f4_run.py --samples build/g3p6/b150_samples --index I --out-dir build/g3p6/f4probe[/tc01] --speed 1` (wrapper /tmp/f4probe_tc01.sh; 2 in parallel).
Scoring: /tmp/f4score.sh = g3_checks_early_exit.py (key 1, --skip-nav-change, --wind from run json) + g3_checks_key2_early_exit.py (key 2), PYTHONPATH=/tmp/f1_pydeps. Fault-event numbers: /tmp/f4an.py (my ad-hoc script on the ulog, NOT a repo scorer): truth xy vs trajectory_setpoint over [t0, t0+5], rates and tilt from sim_ground_truth, motor_gain[weak motor] from indi_control_status.

Weak-motor fault event (motor 2 on draw 46 with scale 0.728, draw 149 final gain 0.70):
| draw | GAIN_TC | peak xy err m (at +s) | peak rate dps (p-q) | peak truth tilt deg | t90 of weak-motor gain | item 5 A / B (fault), gust A/B | items 1-5, key 1 = key 2 |
|---|---|---|---|---|---|---|---|
| 46 | 0.2 | 1.22 (+1.29) | 188 | 28.8 | 0.75 s | F / F, P / P | P/P/P/P/F |
| 46 | 0.1 | 0.94 (+1.18) | 202 | 29.1 | 0.61 s | F / P, P / P | P/P/P/P/F |
| 149 | 0.2 | 1.28 (+1.38) | 170 | 27.7 | 0.98 s | F / P, P / P | P/P/P/P/F |
| 149 | 0.1 | 1.01 (+1.28) | 181 | 27.5 | 0.67 s | F / P, P / P | P/P/P/P/F |
t90 = first time motor_gain reaches pre + 0.9 (final - pre); pre 1.0, final = median over [t0+8, t0+10] (0.73 / 0.70 / 0.73 / 0.70). Item 5 A failing value (max quiet-window err): 1.25 -> 0.96 (46), 1.30 -> 1.03 (149); limit 0.3 m.

Verdict: onset peak xy lowered by 23 % (46) and 21 % (149), about 22 % on average; weak-motor gain t90 shortened by 19 % / 32 %. Item 5 A still FAILS on both draws (0.96 / 1.03 m against 0.3 m); draw 46 B moves F -> P (B window max pos 0.326 -> 0.239 m, limit 0.3; draw 149 0.299 -> 0.230). Peak body rate rises 6-7 %, tilt unchanged.
Item 2: no new sustained-oscillation flag at tc 0.1 (key 1 and key 2 pass). The key 1 PSD detector shows one flagged (not sustained) window per draw at tc 0.1 against 0 at tc 0.2; gain-estimate std in [t0+5, t0+10] is <= 0.0008 on every motor in both settings (no visible noise).
Unverified / caveats: n = 2 draws, one flight each (no repeat variance; draw 46 baseline t0 in ulog differs between runs by about 1 s of start offset only). My peak rate (170-202 dps) and tilt (28 deg) are larger / smaller than ITEM25 lines 85-90 (about 100 dps, 38.6 deg on 46 with PID comparison): different window and quantity (truth angular_velocity norm over t0..t0+3, tilt from truth q over t0..t0+5), so compare only within this table. Items 1-5 outside the fault event, the gust at +12 s, and whether 0.1 harms other draws (noise in G2/G4 or the PSD flag above) were not tested. params_read_back in run.json is None for the override (it only reads p["params"]); the ulog initial params are the proof.

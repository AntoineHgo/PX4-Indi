# P6.G2.ACCEL pre-test, axis z (S296)
Binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt), airframe quad5in (mass 0.61 kg from disturbance.log), speed 4, seed 1, nominal plant (SIM_GZ_GPS_DLY 110, SENS_GNSS0_DELAY 110). Multisine z, Tp 10 s (default for z), NP 5 (50 s), bins 0.2-8 Hz (25 bins). No stray containers at start. Not committed.
Driver drive.py (from the S295 drive.py): take-off 3 m, POSCTL 20 s, DO_SET_MODE INDI (nav_state 23), 5 s settle, injector spawned, 8 s, trigger onset = sim.t + 2 s, 55 s, POSCTL, land. Arg 4-6 = axis, Tp, amp.

## Flights (4, all driver OK, disarmed)
- amp0p5, amp1p0: first version, no trajectory_setpoint in INDI mode -> setpoint_hold true on every status sample (entry capture), scorer INVALID for that reason (see Findings 1).
- amp0p5s, amp1p0s: drive.py now writes sim_schedule.txt (`0 anchor nav_state=23` / `500000 sp_hold`): sim_scenario_player streams a held trajectory_setpoint (50 Hz) from INDI entry; setpoint_hold false in the window. These two are the evidence.

## Reproduce
    indi_flight/bench/run_wt_control.sh -n s296_amp1p0s -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_accel_pretest_s296/drive.py 4 amp1p0s 1 z 10 1.0   # and 0.5 with name amp0p5s
    # ulg = larger file of <name>/rootfs/fs/log/*/ ; copied to z_amp*_seed1_hold.ulg (git-ignored by *.ulg)
    # scorer needs run.json + disturbance.log NEXT TO the ulg (flown_mass_check): hard-linked ulg + stub run.json {} into <name>/ for scoring only (removed after)
    indi_flight/bench/run_wt_control.sh -n s296_sc -t 600 -- python3 indi_flight/bench/g2_accel_cell.py <name>/z.ulg --axis z --Tp 10 --dist-csv <name>/disturbance.csv --mass 0.61 --out-json score_<..>.json --out-md score_<..>.md
    chk.py <ulg> <disturbance.csv>   (rates, nav_state, setpoint_hold in the excitation window)

## Log checks (amp1p0s; same layout in the others)
- Excitation px4 window 76.89-126.89 s; nav_state 23 throughout (+-1 s); mode_active true, setpoint_hold false on all samples.
- Rates in window: vehicle_acceleration 266.6 Hz (max gap 11.3 ms) OK; indi_control_status 99.8 Hz (max gap 12.5 ms) = BELOW the 200 Hz asked; c is therefore sampled at 100 Hz (module publishes it at 100 Hz, as in S294).
- Time origin: disturbance.py CLOCK_OFFSET_S = 0, csv px4_time_s = gz sim time; trigger onset in ulog time (sim.t) and the log shows the wrench starts at the trigger (+-1 tick). Not independently proven: see Findings 3.

## Scorer results (Tp 10, mass 0.61)
| run | valid | PM deg | GM dB | DM ms (thr 2.5) | crossover Hz | kept/exc bins | coh min kept | xcheck mag dB / deg | flags |
|---|---|---|---|---|---|---|---|---|---|
| amp0p5 (hold-flag) | INVALID | 66.84 | 14.60 | 313.7 | 0.59 | 24/25 | 0.839 | 2.94 / 16.5 | setpoint_hold 4989/4989; coh<0.9 near crossover; |T|=3.52>1.25; xcheck breach; mass check (no run.json) |
| amp1p0 (hold-flag) | INVALID | 58.74 | 18.05 | 482.9 | 0.34 | 24/25 | 0.809 | 0.43 / 7.5 | setpoint_hold 4990/4990; coh 0.809; |T|=1.46; mass check |
| amp0p5s | INVALID | 62.59 | 14.57 | 286.6 | 0.61 | 23/25 | 0.919 | 1.37 / 7.7 | coh<0.9 near crossover 0.61 Hz (min kept 0.919, a bin near crossover below 0.9); |T|=3.54>1.25 |
| amp1p0s | INVALID | 53.07 | 18.55 (plateau 17.98) | 454.4 | 0.32 | 25/25 | 0.867 | 0.69 / 7.0 | coh<0.9 near crossover 0.32 Hz; |T|=1.45>1.25 |
Per-bin coherence is in score_*.json/md. PM >= 45, GM >= 6, DM > 2.5 ms hold in all four if the validity flags are ignored; no run is a pass or a gate number.

## Findings
1. Scorer main() runs end to end on a real ULog (rotation with vehicle_attitude, status c, period-averaged FRFs, land-detected "landed" false) with no crash and no wrong field found; xcheck -c/a vs F is within 1.5 dB / 10 deg at amp 1.0 (0.69 dB / 7.0), 1.37 dB / 7.7 deg at 0.5. Not a scorer defect: the INDI mode only sees a fresh setpoint if a publisher exists (S294: trajectory_setpoint 0 Hz in the window), so without the player setpoint_hold is true and every run is INVALID by design. The G2 cell driver must provide a setpoint stream (sim_scenario_player rows as above).
2. Not a scorer defect, a layout requirement: flown_mass_check needs run.json and disturbance.log in the ulg's directory; run_scenario-less drivers must write run.json (or the scorer needs a --run-dir). Without it "flown mass undeterminable: INVALID" even with --mass.
3. Time alignment unverified and sensitive: shifting px4_time_s by -50 ms / +50 ms changes the amp 1.0 result to GM NaN (no phase crossover), |T| 3.4 / 3.0, PM 54.7 / 51.8; unshifted GM 18.5, |T| 1.45. Needs an independent check (e.g. onset vs first d-correlated response, or injected d on timestamp_sample, which the scorer lists as not checkable on the log).
4. |T| peak depends on the amplitude: 3.5 at 0.5 m/s2 vs 1.45 at 1.0 m/s2, crossover 0.6 vs 0.3 Hz (the linearity pre-test the GATES list as "second run" is not passed: two amplitudes disagree). Coherence at the crossover is < 0.9 in both; higher amplitude has more of it near 0.3 Hz (low-frequency bins carry little d power).
5. Not checked: other axes (x, y), 3 seeds, allocator saturation outcome beyond the scorer's 1 % share test (passed, no flag), 800 Hz status logging.

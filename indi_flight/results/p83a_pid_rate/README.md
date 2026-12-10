- step1: autotune flight 1 started
- step1: flight 1 failed: autotune not started because rc.mc_apps skips it with MC_INDI_EN=1; driver fixed to MC_INDI_EN=0 (run args: speed OUT seed RATE)
- step1: flights 2,3: module idle: Run() only woken by parameter_update, so DO_AUTOTUNE_ENABLE not read. Driver now nudges MC_AT_RISE_TIME after command (flight 4 = retry; owner brief said stop after 3 failed, flights 1 was an arg typo)
- step1: flight 4 (wake nudge) also failed: autotune_attitude_control_status never published, gains unchanged (MC_ROLLRATE_P 0.03/I 0.06/D 0.0006, MC_ROLL_P 8 = stock defaults), `mc_autotune_attitude_control status` shows 0 events in 4 flights (module alive, vehicle_command 220 param1=1 param2=0 received per listener, vehicle_torque_setpoint published at ~800 Hz, MC_INDI_EN=0, MC_AT_EN=1). Cause unresolved: Run() never reaches perf_begin. STOPPED per brief (3+ failed flights). Steps 2-4 NOT done. Flight outputs in build/p83a/at1..at4.
- Next idea (not tried): flight with `mc_autotune_attitude_control` restarted after arming, or start via MAVLink COMMAND_LONG with confirmation, or px4-listener vehicle_torque_setpoint rate check, or debug prints in a throwaway build (stock source must stay unchanged).

## Tuned gains (S415)
Gains: `bench/params/quad5in_pid_tuned.params` (K 1, P 0.025, I 0.06, D 0.0009, MC_ROLL_P/MC_PITCH_P 8). Flown with `-e PID_PARAMS` (passed through run_wt_control.sh `-e`; drive_pid.py applies the file after the defaults, no fix needed). Verified in all 6 ulg initial parameters: MC_ROLLRATE_P/MC_PITCHRATE_P 0.025, MC_ROLLRATE_D/MC_PITCHRATE_D 0.0009, K 1, I 0.06, MC_ROLL_P 8. JSON: `key1_tuned/*.json`; raw logs `build/p83_pid_tuned/` (untracked). Commands: PID_RATE_SWEEP.md.

Valid flag: the scorer says valid=false for every cell, and so it does for the stock-gain flights (s333). The only flags are the three INDI-mode checks (indi_control_status missing, nav_state 2 not 23 at the window start, nav_state left 23), which do not apply to a PID flight (posctl, nav_state 2). Measurement quality is good: 18/18 bins kept, min kept coherence 0.9966-0.9998, holes check pass (roll s1). Treat as "valid for PID, INDI flags expected".

| cell | PM deg | GM dB | delay margin ms | crossover Hz | valid flag | stock s333 (PM / GM / DM ms / fc) |
|---|---|---|---|---|---|---|
| roll_800_s1 | 51.7 | 7.28 | 19.9 | 7.23 | false (INDI flags only) | 40.9 / 8.87 / 17.6 / 6.47 |
| roll_800_s2 | 51.5 | 7.29 | 19.8 | 7.22 | false (INDI flags only) | not flown |
| roll_800_s3 | 51.6 | 7.27 | 19.9 | 7.22 | false (INDI flags only) | not flown |
| pitch_800_s1 | 53.9 | 7.85 | 22.3 | 6.71 | false (INDI flags only) | 42.1 / 9.45 / 19.2 / 6.08 |
| pitch_800_s2 | 54.0 | 7.86 | 22.4 | 6.69 | false (INDI flags only) | not flown |
| pitch_800_s3 | 54.0 | 7.86 | 22.4 | 6.70 | false (INDI flags only) | not flown |

GM is the scorer headline (plateau) value; roll classic GM 8.25 dB, plateau 7.28 (s1). Model predicted PM about 47 / 50, GM about 7.8 / 8.4 dB: measured PM is about 4 deg better, GM about 0.5 dB lower on roll and 0.5 dB lower on pitch than predicted.

Result: every cell meets PM >= 45 deg (min 51.5) and GM >= 6 dB (min 7.27). All 6 cells pass on the numbers; the scorer's formal valid/pass flag stays false only because of the INDI-mode run checks.

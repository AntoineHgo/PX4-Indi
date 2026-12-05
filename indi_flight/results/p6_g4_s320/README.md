# P6 G4.PROFILES batch (S320): 18 INDI flights, noise profiles x hover/cruise x seeds 1-3

Script: `indi_flight/results/p6_g4_s320/batch_g4.sh` (launched detached, PID in the S320 report).
Driver, binary and runner are the S319 pre-test ones (`results/p6_g4_pretest_s319/README.md`): binary
`/tmp/indi_pr_control/build/px4_sitl_indi` (sha256 prefix 57625a30ac26d5b8, checked), `drive.py`, `bench/run_wt_control.sh`
with `-t 420`. Only profile and seed change. Every flight runs in Docker via the runner. No firmware, bench or scorer edits.

## Flights (order: seed, profile, kind)
Seed 1: hover_quiet_s1, cruise_quiet_s1, hover_typical_s1, cruise_typical_s1, hover_harsh_s1, cruise_harsh_s1
Seed 2: same six with `_s2`
Seed 3: same six with `_s3`

Noise (drive.py PROF): quiet (IMU_NSC 1.0, VIB_ACC 0.5), typical (4.0, 10), harsh (4.0, 27). Cruise is the o1 lemniscate, 4 laps.
Hover_typical_s1 and cruise_harsh_s1 repeat the S319 pre-test flights in the batch layout (no value taken from the pre-test folder).
PID guard / reference flights are NOT in this batch: they belong to P6.G4.CHATTER (Q20 guard), and `drive.py` is INDI-only.

## Command (one flight; the script runs exactly this, per flight name)
    indi_flight/bench/run_wt_control.sh -n g4_NAME -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- \
        python3 indi_flight/results/p6_g4_pretest_s319/drive.py KIND PROFILE SEED ../../../build/p6_g4_s320/_work/NAME

The NAME argument is the only change from the pre-test command. The driver writes its folder under `build/p6_g4_s320/_work/`,
and the script moves its files out and removes the folder, so `results/` gets no folder per run.
Before each flight the script removes stray `px4-indi-*` containers. Flights run one at a time, about 2.5 min each.

## Outputs
Raw files in `build/p6_g4_s320/` (gitignored `build/*`), one set per flight, named after the parameters:
- `NAME.ulg` (about 200 MB each, about 3.5 GB for 18)
- `NAME.run.json` (meta: profile, imu_nsc, vib_acc, seed, exit_status, t_window_start_us, t_end_us, trajectory)
- `NAME.driver.log`, `NAME.px4.log`

## Progress
    tail -n 5 indi_flight/results/p6_g4_s320/batch_status.txt
    tail -n 3 indi_flight/results/p6_g4_s320/batch.log

`batch_status.txt` gets one line per finished flight: `timestamp NAME exit_status rc=... wall=...s path.ulg`.
The last line is `batch done attempted=N` when all 18 are done. `exit_status` is `ok`, `failed` or `nofile`.
`batch.log` holds the driver's console output and the `skip` lines.

## Resume after an interruption
Rerun the script. Any flight whose `NAME.run.json` has `"exit_status": "ok"` is skipped (logged to batch.log). Others are flown again.
Check first that no container is still running (`docker ps --filter name=px4-indi-`); the script removes strays itself.
    cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi && setsid nohup indi_flight/results/p6_g4_s320/batch_g4.sh >> indi_flight/results/p6_g4_s320/batch.log 2>&1 < /dev/null &
`LIMIT=N` in front of the command stops after N attempted flights.

## Scoring (after the batch is done; PROFILES metrics only, chatter waits for a new scorer)
The scorers read a folder holding `flight.ulg` and `run.json`. Stage one per flight with symlinks (no copies), then score in Docker:

    NAME=hover_typical_s1
    mkdir -p build/p6_g4_s320/score/$NAME && ln -sf ../../$NAME.ulg build/p6_g4_s320/score/$NAME/flight.ulg && ln -sf ../../$NAME.run.json build/p6_g4_s320/score/$NAME/run.json
    indi_flight/bench/run_wt_control.sh -n score_$NAME -t 600 -- "python3 indi_flight/results/p6_g4_pretest_s319/checks.py build/p6_g4_s320/score/$NAME > indi_flight/results/p6_g4_s320/checks_$NAME.json"
    indi_flight/bench/run_wt_control.sh -n score_$NAME -t 600 -- "python3 indi_flight/bench/g4_metrics.py build/p6_g4_s320/score/$NAME/flight.ulg --t0 T0 --t1 T1 --json > indi_flight/results/p6_g4_s320/g4m_$NAME.json"

- `checks.py` prints the entry edge (`t_entry`, `t_end`) and the INDI-active check. Take T0 and T1 from it:
  hover T0 = entry + 3.3 s, T1 = T0 + 60 s; cruise T0 = entry + 3.3 s, T1 = T0 + 32.6 s (the pre-test used hover 51.4 to 111.4 s and cruise 51.8 to 84.4 s for entry 48.1 s and 48.5 s).
- Limits to check (GATES G4 profile rows): R20 <= 1.5 % (hover typical, R20 limit), R20 <= 3 % (cruise, x1.5 for harsh = 4.5 %), R4, C20, clip. Pre-test values all passed with margin.
- Run `checks.py` and `g4_metrics.py` for every flight, then tabulate the G4 rows in one file.
- Do NOT run `bench/g4_chatter_skip_key1.py` or any chatter scorer. Its entry-edge skip is not implemented (pre-test README, caveat (a)/(b)); it waits for the new scorer.

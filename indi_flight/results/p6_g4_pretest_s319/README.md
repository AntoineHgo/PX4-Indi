# P6 G4 pre-test (S319): INDI-mode hover typical s1, INDI-mode cruise harsh s1

Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 57625a30ac26d5b8afd7c777c31912c1948e337b46f10fd05ff7ff685fd0e5fa (prefix matches). Not rebuilt.

## Noise path (step 1)
Flags reach the sim as env vars PX4_PARAM_SIM_GZ_* on `sim.env` (bench/run_scenario.py Sim; set after `sim.load_env()`, before `start_px4`), not via run_wt_control.sh
itself. The S311/S318 drivers do not set them, so `drive.py` here sets SIM_GZ_IMU_NSC, SIM_GZ_VIB_ACC, SIM_GZ_VIB_GYR=0, SIM_GZ_VIB_RPM=9540, SIM_GZ_VIB_NB=3, SIM_GZ_SEED=seed, SIM_GZ_ESC_FB=2.
px4.log confirms (cruise harsh): IMU_NSC 1 -> 4, VIB_ACC 0 -> 27, VIB_RPM 7000 -> 9540, VIB_NB 2 -> 3. bench/ untouched.
Profiles: quiet (1.0, 0.5), typical (4.0, 10), harsh (4.0, 27) as noise_profiles.md.

## Commands (one at a time, docker ps empty before each)
    indi_flight/bench/run_wt_control.sh -n NAME -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g4_pretest_s319/drive.py hover typical 1 hover_typical_s1
    ... drive.py cruise harsh 1 cruise_harsh_s1
    scoring (docker, scipy is not on the host): checks.py RUN; g4_metrics.py RUN/flight.ulg --t0 --t1 --json; g4_chatter_skip_key1.py out.md RUN...
Timeline (drive.py, from S311): stock take-off 5 m, POSCTL 15 s, 2 s position pre-stream, DO_SET_MODE nav 23, 3 s settle, then hover = 60 s position hold /
cruise = o1 lemniscate with laps 4 (32.6 s; S311 has 2 laps, 17.8 s, too short for a 2 s-edge filter window), 2-3 s hold, back to POSCTL, land (stock). Wall time per flight ~2.5 min.
Both flights: exit_status ok, landed, driver.log OK. Entry edge at log 48.07 s (hover), 48.45 s (cruise).
Windows scored: hover [51.4, 111.4] (settle 3 s excluded, 60 s), cruise [51.8, 84.4] (lemniscate segment).

## Metrics vs GATES limits (R/C on actuator_motors and esc_status instance 1 = rotor truth, rotor_speed_is_truth true)
| quantity | hover typical s1 | limit typical | cruise harsh s1 | limit harsh (cruise x1.5 for R20, C20) |
|---|---|---|---|---|
| R20 | 0.065 rad/s = 0.0065 % hover | <= 1.5 % | 0.397 rad/s = 0.037 % | <= 3 % (x1.5 = 4.5 %) |
| R4 | 0.205 rad/s = 0.021 % | <= 4 % | 3.55 rad/s = 0.335 % | <= 6 % |
| C20 | 1.04e-4 | <= 0.006 | 9.27e-4 | <= 0.012 (x1.5 = 0.018) |
| C4 | 1.72e-4 | (no limit stated) | 2.31e-3 | (no limit stated) |
| clip | 0 | 0 | 0 | <= 0.1 % |
All pass with large margin (values 1-3 orders below limits).

## Chatter (g4_chatter_skip_key1.py as is, args only; chatter_asis.md)
- hover typical s1: no CHATTER; worst non-skipped line 20.8 Hz x21, 4.93e-4 (threshold 5e-4, marginal), window 114.8-118.8 (after INDI exit, stock position mode).
- cruise harsh s1: CHATTER. Flagged windows 55.8-86.8 s at 33.3 Hz (7.8e-4), inside the INDI lemniscate; this equals the 33.3 Hz MAVLink trajectory_setpoint rate (driver streams setpoints at 33 Hz), so it is probably the setpoint stream, not a loop oscillation (UNVERIFIED). Also 89.8-95.8 s at 20.0 Hz (1.0e-3) around the INDI exit edge (exit 92.8 s) and band edge.
- The PID guard (stock position mode, same scenario, seed, profile) was not flown here, so whether the 33 Hz line is INDI-only is open.
- Scorer assumptions found: (a) it scores the whole airborne span (h > 1 m, from stock take-off at 23.8 s), not the INDI window; (b) its skip is only the old Q18 touchdown interval (the airborne span ends before it, 0 windows skipped); the amended entry-edge skip (3 s around nav_state 23 edge) is not implemented. For these two flights the entry edge (48.1 / 48.5 s) fell in no flagged window, so the verdict did not change, but the scorer needs an entry-skip and an INDI-window span argument before the batch (not changed here).

## Checks (checks.py; checks_*.json)
- INDI active through window: nav_state 23 from the entry edge to exit (hover 48.07-117.08, cruise 48.45-92.78); vehicle_status shows no other value inside (the 1 non-23 sample is the exit sample itself, mask inclusive). indi_control_status ~99.7 Hz present from 0.2 s after entry to 0.01 s before exit.
- Noise profile visible: sensor_accel 800 Hz, 30 Hz high-pass RMS x/y/z during INDI: hover typical 7.06 / 7.06 / 3.53 m/s^2, cruise harsh 21.3 / 21.3 / 10.7 m/s^2 (ratio 3.0 vs amplitude ratio 2.7, both include NSC 4 noise). Z half of x/y matches the hook definition (thrust axis half amplitude).
- Logged rates: actuator_motors 800 Hz, esc_status[1] 800 Hz, sensor_accel 800 Hz (g4_metrics needs only a rate well above 2 x 20 Hz).

## Unverified / caveats
- R20 here (0.4 rad/s harsh cruise, 0.06 rad/s hover typical) is far below the S64 pre-look floor (about 8 rpm = 0.8 rad/s quiet); reason not examined (new sim v2 truth, rotor lowpass). Limits look non-binding for INDI at these profiles.
- Only 1 seed, 2 of 6 profile/flight cells. No quiet profile, no PID reference flights.
- Hover pos setpoint is streamed over MAVLink at 33 Hz (the "player" in S311), same as cruise.
- Raw .ulg and px4.log/gz.log are gitignored; rootfs dirs removed. Nothing committed.

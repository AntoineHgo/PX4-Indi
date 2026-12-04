# G3 wind corner, stock PID, one seed (S293)

Verdict line (8 m/s steady + 12 m/s gust, owner range after the coordinator correction):
**PID flies the corner: yes**

## Wind mechanism
`bench/disturbance.py --profile gust_x` (existing, unmodified): air-relative drag wrench F = 0.5*rho*CdA*(w-v)|w-v| applied at the CoM
through gz ApplyLinkWrench (already loaded by server.config of the pr/indi-sim branch), CdA 0.012 m^2 for quad5in (UNVERIFIED assumption
in the file, not measured), mass 0.61 kg. Wind direction +x. The gz model has no body drag, so the whole drag comes from this wrench.
Time shape: disturbance.py's own shape has a fixed 10 s steady hold. To get ~30 s without editing it, `wind_wrap.py` imports it and
replaces `wind_speed` in memory: ramp 0->steady 2 s, steady 30 s, 1-cosine gust to peak over 1 s, ramp down to 0 over 2 s, then calm
15 s (wrench ~0; air-relative drag of the vehicle's own tiny velocity remains). Onset at hold + 0.5 s.

## Flights (3 allowed, 2 flown, both clean, speed factor 1, seed 1)
Command (cwd repo root), flight f2 (verdict) and f1:
`indi_flight/bench/run_wt_control.sh -n s293_pid2 -t 1300 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/g3_wind_corner_pid_s293/drive.py <OUT> 8 12`
(f1: `10 15`). Driver drive.py: arm, takeoff 3 m, Position mode (POSCTL, centred MAVLink sticks), 8 s hover, wind trigger, 52 s, land.
INDI mode never selected (nav_state main 3 throughout). Params: run_scenario BASE_PARAMS, MIS_TAKEOFF_ALT 3, SIM_GZ_ESC_FB 2. Analysis: ana.py
(sim_ground_truth topic for tilt/position, actuator_motors for motors, disturbance.csv for force). Raw .ulg: build/g3_wind_corner_pid_s293/{f1,f2}/ (untracked).
Build: /tmp/indi_pr_control pr/indi-control, HEAD f65b3a6227, px4 binary dated 07:33 (not verified that it was built from that exact HEAD).

## Numbers, 8 m/s + 12 m/s (f2), truth from simulator, wind onset t=50.5 s
| window | max tilt deg | max horiz err m | max motor cmd | frac time at 1.0 | max wrench fx N |
|---|---|---|---|---|---|
| steady 2-32 s | 4.96 | 0.30 | 0.143 | 0 | 0.476 |
| gust 32-35 s | 8.49 | 0.29 | 0.146 | 0 | 1.027 |
| calm 35-50 s | 0.86 | 0.39 (drift back) | 0.137 | 0 | 0 |
Loss of control: no (max tilt 8.5 deg whole flight, max altitude deviation 0.33 m, landed and disarmed). Hover motor cmd ~0.137, gust max 0.146: far from saturation.
Wind really applied: disturbance.csv fx rises to 0.476 N steady (8 m/s: 0.5*1.225*0.012*64 = 0.47 N) and 1.027 N at the gust peak; 0 updates without velocity.
Horizontal error is against the truth position mean over the 2 s before onset; the steady-phase error is the PID position hold leaning against drag.
Altitude deviation 0.33 m is mostly the hold point still settling at 2.67 m vs 3 m target (takeoff just ended), not wind.

## Extra line, above the owner range: 10 m/s + 15 m/s (f1, flown before the correction)
No LOC. Steady: tilt 7.76 deg, max horiz err 0.50 m, fx 0.747 N. Gust: tilt 12.89 deg, err 0.39 m, fx 1.591 N. Max motor 0.149, saturation 0. Max altitude deviation 0.046 m. Calm: err 0.52 m max (drift-back).

## Not verified / limits
- CdA 0.012 m^2 and cop_z 0.02 are the repo's assumed values, so the real force at 8 m/s could differ (a larger CdA scales force linearly).
- One seed, no sensor noise or delay corners; wind only along +x; no yaw/wind-direction variation.
- Gust shape is the repo's 1 s 1-cosine; the 2 s ramp-down and the 0 m/s calm are my choice of "calm".
- Hold point at onset is the 2 s truth mean, vehicle already moving slightly after takeoff.

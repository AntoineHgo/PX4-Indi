# INVALID pitch_400hz_s1 (key 1, R3F re-fly, binary 688d81b6)

Log: build/r3f_688d/g2g4/indi_g2rate_pitch_400hz_s1/z.ulg (= rootfs/fs/log/2026-12-17/04_34_23.ulg). Read-only analysis with pyulog.

## 1. Where
- esc_status gap 102.5 ms: 87.08125 -> 87.18375 s (PX4 time; median period 2.5 ms, so 41 periods).
- Injection window (disturbance_trigger onset 76.822, duration 30 s) = 76.82..106.82 s. The gap is INSIDE the window, about 10.3 s after onset.
- It is the largest esc_status gap inside the window that key 1 flags. (Larger ones, 165 ms at 107.29 and 122.5 ms at 52.80, are outside the window.)

## 2. Logging gap, not a publication stall
- ulog dropout record: t=87.08375 s, duration 102 ms (matches the gap to 1 sample).
- Every high-rate topic is missing in the same interval: sensor_gyro (87.0725 -> 87.1775), vehicle_angular_velocity (87.08375 -> 87.18625), actuator_motors (87.08125 -> 87.18625), vehicle_attitude and sensor_combined (87.08125 -> 87.18625), indi_control_status (87.07375 -> 87.19375).
- esc_status.counter goes 29188 -> 29229 across the gap (+41 = 102.5 ms / 2.5 ms): the publisher kept publishing, only the log lost the records.
- Same window has other dropouts (78.53 s 42 ms, 99.53 s 7+17 ms, 105.0 s 8 ms): the logger buffer is overrun in this cell. The log file is 88 MB (whole-flight log of esc_status at 400 Hz).

## 3. Controller view
- Not a stall, so the question is moot, but checked: indi_control_status.motor_rpm_stale_mask is 0 for the whole flight (and in the window). Motors commands (about 0.14-0.155) and pitch rate (vehicle_angular_velocity y, ramps through about -1.7..+1.6 rad/s, window max |q| 2.04 rad/s) are smooth across 87.08-87.19 s; only the records are missing.
- Not verified: the live controller internals during the gap (only the logged topics are available); the stale mask is a logged-sample check, and indi_control_status itself has no samples in the gap.

## 4. Classification and recommendation
- Harness/logging artefact (ulog dropout), same family as A-84 (indi_control_status holes) but affecting the high-rate gate topics too: here vehicle_angular_velocity, actuator_motors, sensor_gyro all have the 102 ms hole. Not a controller-relevant event.
- Note for A-84 reopen trigger: "a hole on a gate topic" is met here (logger dropout, 102 ms, inside window). The key-2 scorer uses commanded torque from actuator_motors, which has the same 102 ms hole (one 100 ms hole in a 30 s window); key 2 still valid, PM 51.18.
- Recommendation: count key 2 (PM 51.18 / GM 8.12 / DM 40.7 ms; key 1 numbers 50.95 / 8.15 / 40.6 agree within 0.25 deg) and log the cell as a logger dropout. Re-fly only if a clean key 1 row is required for the set; a re-fly costs one cell and may meet the same logger overrun (5 dropouts in this window).

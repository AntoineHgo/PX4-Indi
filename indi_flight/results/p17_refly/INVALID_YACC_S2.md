# INVALID indi_g2accel_y_amp1.0_s2 (firmware ac424d5c20, binary 47b8d27a)

Log: build/p17_refly/g2g4/indi_g2accel_y_amp1.0_s2/z.ulg. Read-only analysis with pyulog. Scorer: "gap 70.0 ms > 3 periods in c".

## 1. Where
- indi_control_status (c) gap 70.0 ms: 134.63625 -> 134.70625 s (median 10 ms). Only status gap > 30 ms in the 76.39..176.39 s scored window.

## 2. Logging gap, not a publication stall
- ulog dropout records: t=134.637 (0 ms), 134.639 (26 ms), 134.664 (38 ms), all over this interval; no other dropout in the log.
- All high-rate topics lose the same interval: sensor_gyro/accel 134.6300->134.6963, actuator_motors and vehicle_angular_velocity ~134.638->134.704, esc_status 134.6363->134.7025 (66 ms), EKF topics (11 ms median) 134.630->134.709.
- esc_status.counter +53 across 66.25 ms (= 53 x 1.25 ms): the publisher kept publishing, only the log lost records.

## 3. Controller view
- motor_rpm_stale_mask and frozen_mask 0 for the whole flight. Roll rate 0.005 -> 0.010 rad/s and motor 0 0.139 -> 0.138 across the gap (no jump); vy 0.077 -> 0.116 m/s (window max 0.82).
- Not verified: controller internals during the gap (no samples).

## 4. Classification
Logging/host artefact (logger dropout), same kind as D-AUTO-C-G2RATE-P400S1. Why the host or logger stalled is not identified. Action: re-fly this one cell once.

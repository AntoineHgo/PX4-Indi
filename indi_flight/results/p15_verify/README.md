# P15: Gazebo check of the INDI touchdown (PR #4 findings 2 and 3), yaw step, fast entry

Tree `new` = `/tmp/indi_upstream_c` (HEAD 65a0faf934), gz_x500 headless, default parameters of `bench/p15_fly/fly.py`,
2026-12-27. Commands run in `indi_flight/bench/p15_fly`; ulgs in `build/p15_fly/`.

| Command | ulg | Result |
|---|---|---|
| `./run.sh td1 new --scenario touchdown` | td1.ulg | landed, auto disarm |
| `./run.sh td2 new --scenario touchdown` | td2.ulg | landed, auto disarm |
| `./run.sh yaw1 new --scenario yaw_step` | yaw1.ulg | stayed in INDI, converged, landed |
| `./run.sh fast1 new --scenario fast_entry` | fast1.ulg | entry refused, stayed in OFFBOARD, landed |
| `./run.sh smoke1` | smoke1.ulg | default scenario after the fly.py change: pass |

## Numbers

Touchdown (times from the first ground_contact; z setpoint ramp with position + vz, accepted; no Land, no climb):

| | td1 | td2 |
|---|---|---|
| maybe_landed / landed / disarm (s) | 0.48 / 0.82 / 2.83 | 0.48 / 0.82 / 2.83 |
| motor mean, 0-0.5 s / 0.5-1 s / after 1 s | 0.088 / 0.027 / 0 | 0.084 / 0.021 / 0 |
| motor max, contact to disarm | 0.225 | 0.202 |
| max tilt, contact to disarm (deg) | 0.02 | 0.03 |
| max upward speed after contact (m/s) | 0.0 | 0.0 |

- yaw1: end position error 0.047 m, end yaw error 0.002 deg, max tilt in INDI 39.4 deg.
- fast1: INDI requested at 31 deg tilt (entry limit 20 deg), COMMAND_ACK result 1 (temporarily rejected). In the next
  10 s: still OFFBOARD and armed, max tilt 43.4 deg, max speed 10.9 m/s, z -2.66 to -2.33 m, reached the +20 m target.
  Hold error 0.05 m.
- smoke1: end error 0.015 m, max tilt in INDI 41.4 deg.
- `vehicle_local_position`: logged at 125 Hz in all five, largest gap 0.012 to 0.020 s; no logger dropouts in td1, td2,
  fast1 (not checked in the others).

## Reading

- The claim of D-P15-TOUCHDOWN holds in Gazebo, 2 of 2: ground_contact, maybe_landed, landed, motors to 0, disarm by
  COM_DISARM_LAND, each flag set once, no bounce. The overturn condition (landed not reached) did not occur.
- The disarm is 2 s after landed; the collective is already 0 for that time.
- Not covered: flat ground and nominal hover thrust only; no false ground contact in flight, slope, wind or roll trim.
- fast1 shows the refusal only. The request came while the tilt was rising; no console text gives the reason, so tilt
  as the cause (rather than rate, limit 1 rad/s) rests on the 31 deg value. An accepted fast entry is not tested.
- The 39-41 deg tilt on a 3 m step is high; not compared with the `old` tree or the stock controller.

# G3 B150 re-fly (freeze 95a59131): rc 1 draws, classification

Source: build/p12_chain_g3.log (loop log, per-draw blocks ending `b150_<i> rc=N`), build/p12_b150/run_*.json and *.ulg, status.txt. 48 of 150 draws rc 1.

Class for all 48: mode entry refused by PX4 (DO_SET_MODE for INDI, MAV_CMD 176, ack False, vehicle_command_ack result 1 = TEMPORARILY_REJECTED), surfaced as `RunError: wall timeout (30s) in phase 'indi_entry'` 30 s later. Not harness error, not loss of control, not scoring error (scorers say `INVALID exit_status 'failed'` only because the run never entered INDI). Every rc-1 draw has exactly one `INDI DO_SET_MODE ack False` and one `FAILED` line in its loop-log block; no other rc 1 cause exists.

| draw | class | evidence (loop log: sim_t of ack False; ulg: |omega| max / tilt max in 2 s before reject) | key factors (tel_dropout prob, gnss ms, tau, wind, vib acc) |
|---|---|---|---|
| 3 (lhs) | entry refused | ack False sim 57.08; ulg reject 57.08; omega 0.05 rad/s, tilt 0.5 deg | drop 0.1978, gnss 157, tau 1.524416, wind 0.541684, vib 1.912831 |
| 4 (lhs) | entry refused | ack False sim 56.75; ulg reject 56.75; omega 0.06 rad/s, tilt 0.4 deg | drop 0.099637, gnss 178, tau 0.653451, wind 0.182943, vib 1.84337 |
| 8 (lhs) | entry refused | ack False sim 55.75; ulg reject 55.76; omega 0.02 rad/s, tilt 0.3 deg | drop 0.13355, gnss 236, tau 1.681524, wind 2.60159, vib 4.447726 |
| 10 (lhs) | entry refused | ack False sim 55.47; ulg reject 55.48; omega 0.02 rad/s, tilt 0.2 deg | drop 0.092827, gnss 83, tau 0.530739, wind 1.808774, vib 3.66853 |
| 11 (lhs) | entry refused | ack False sim 56.38; ulg reject 56.39; omega 0.04 rad/s, tilt 0.2 deg | drop 0.097849, gnss 173, tau 2.485476, wind 0.851577, vib 1.979711 |
| 18 (lhs) | entry refused | ack False sim 55.56; ulg reject 55.56; omega 0.02 rad/s, tilt 0.3 deg | drop 0.068715, gnss 122, tau 2.762041, wind 2.742935, vib 1.200076 |
| 21 (lhs) | entry refused | ack False sim 55.83; ulg reject 55.83; omega 0.03 rad/s, tilt 0.2 deg | drop 0.17365, gnss 86, tau 0.563777, wind 6.483483, vib 3.79753 |
| 23 (lhs) | entry refused | ack False sim 56.20; ulg reject 56.20; omega 0.03 rad/s, tilt 0.2 deg | drop 0.083642, gnss 107, tau 1.463735, wind 2.32668, vib 3.373664 |
| 27 (lhs) | entry refused | ack False sim 54.35; ulg reject 54.36; omega 0.02 rad/s, tilt 0.3 deg | drop 0.157797, gnss 95, tau 0.84123, wind 0.000499, vib 3.279095 |
| 29 (lhs) | entry refused | ack False sim 55.23; ulg reject 55.24; omega 0.02 rad/s, tilt 0.2 deg | drop 0.14666, gnss 165, tau 2.680985, wind 3.680235, vib 1.497497 |
| 31 (lhs) | entry refused | ack False sim 54.87; ulg reject 54.88; omega 0.02 rad/s, tilt 0.2 deg | drop 0.189818, gnss 105, tau 2.298908, wind 4.90506, vib 2.755568 |
| 34 (lhs) | entry refused | ack False sim 55.04; ulg reject 55.05; omega 0.01 rad/s, tilt 0.1 deg | drop 0.151106, gnss 221, tau 1.768397, wind 1.298402, vib 1.120199 |
| 35 (lhs) | entry refused | ack False sim 54.76; ulg reject 54.77; omega 0.02 rad/s, tilt 0.3 deg | drop 0.10592, gnss 219, tau 1.969161, wind 2.452702, vib 2.289876 |
| 43 (lhs) | entry refused | ack False sim 54.57; ulg reject 54.58; omega 0.02 rad/s, tilt 0.3 deg | drop 0.161674, gnss 230, tau 1.007698, wind 3.288432, vib 3.114666 |
| 46 (lhs) | entry refused | ack False sim 55.03; ulg reject 55.03; omega 0.02 rad/s, tilt 0.2 deg | drop 0.137455, gnss 117, tau 1.940454, wind 0.30189, vib 1.152537 |
| 55 (lhs) | entry refused | ack False sim 54.49; ulg reject 54.49; omega 0.02 rad/s, tilt 0.4 deg | drop 0.155568, gnss 110, tau 0.631454, wind 4.498329, vib 2.379621 |
| 56 (lhs) | entry refused | ack False sim 55.83; ulg reject 55.84; omega 0.02 rad/s, tilt 0.3 deg | drop 0.080771, gnss 239, tau 1.282564, wind 5.601452, vib 2.209242 |
| 64 (lhs) | entry refused | ack False sim 55.46; ulg reject 55.47; omega 0.03 rad/s, tilt 0.3 deg | drop 0.141463, gnss 136, tau 1.388587, wind 0.340768, vib 2.949201 |
| 66 (lhs) | entry refused | ack False sim 55.83; ulg reject 55.83; omega 0.02 rad/s, tilt 0.2 deg | drop 0.113277, gnss 125, tau 1.54977, wind 1.52148, vib 4.663635 |
| 67 (lhs) | entry refused | ack False sim 56.44; ulg reject 56.45; omega 0.02 rad/s, tilt 0.2 deg | drop 0.139261, gnss 225, tau 2.561396, wind 0.427705, vib 1.029084 |
| 69 (lhs) | entry refused | ack False sim 55.77; ulg reject 55.78; omega 0.02 rad/s, tilt 0.2 deg | drop 0.165303, gnss 197, tau 0.549214, wind 4.23644, vib 1.71167 |
| 70 (lhs) | entry refused | ack False sim 56.82; ulg reject 56.83; omega 0.08 rad/s, tilt 0.5 deg | drop 0.081789, gnss 141, tau 1.270483, wind 5.849154, vib 4.039106 |
| 75 (lhs) | entry refused | ack False sim 55.15; ulg reject 55.16; omega 3.09 rad/s, tilt 2.4 deg | drop 0.1903, gnss 189, tau 0.582572, wind 3.16033, vib 1.224513 |
| 76 (lhs) | entry refused | ack False sim 56.34; ulg reject 56.35; omega 6.28 rad/s, tilt 5.2 deg | drop None, gnss 235, tau 0.501597, wind 0.754177, vib 1.252916 |
| 80 (lhs) | entry refused | ack False sim 54.89; ulg reject 54.90; omega 0.02 rad/s, tilt 0.2 deg | drop 0.031605, gnss 233, tau 1.501842, wind 0.09363, vib 3.027861 |
| 87 (lhs) | entry refused | ack False sim 56.96; ulg reject 56.96; omega 0.04 rad/s, tilt 0.3 deg | drop 0.13543, gnss 145, tau 0.985544, wind 3.601281, vib 1.005222 |
| 88 (lhs) | entry refused | ack False sim 54.77; ulg reject 54.78; omega 0.01 rad/s, tilt 0.3 deg | drop 0.1315, gnss 250, tau 0.785975, wind 3.410608, vib 1.182777 |
| 92 (lhs) | entry refused | ack False sim 54.35; ulg reject 54.35; omega 0.02 rad/s, tilt 0.2 deg | drop 0.087033, gnss 138, tau 0.941972, wind 7.910848, vib 2.530258 |
| 93 (lhs) | entry refused | ack False sim 54.82; ulg reject 54.83; omega 0.03 rad/s, tilt 0.1 deg | drop 0.107786, gnss 174, tau 0.726203, wind 2.621963, vib 4.911694 |
| 103 (lhs) | entry refused | ack False sim 54.30; ulg reject 54.31; omega 0.02 rad/s, tilt 0.2 deg | drop 0.154575, gnss 149, tau 0.969528, wind 2.619569, vib 1.936845 |
| 109 (lhs) | entry refused | ack False sim 57.11; ulg reject 57.12; omega 0.06 rad/s, tilt 0.3 deg | drop 0.182256, gnss 153, tau 0.868737, wind 0.413062, vib 2.601209 |
| 110 (lhs) | entry refused | ack False sim 55.77; ulg reject 55.78; omega 0.02 rad/s, tilt 0.1 deg | drop 0.122732, gnss 128, tau 0.918059, wind 1.358895, vib 3.521562 |
| 112 (lhs) | entry refused | ack False sim 55.20; ulg reject 55.21; omega 0.02 rad/s, tilt 0.3 deg | drop 0.096499, gnss 115, tau 1.812435, wind 4.362709, vib 1.349633 |
| 113 (lhs) | entry refused | ack False sim 55.93; ulg reject 55.93; omega 0.02 rad/s, tilt 0.3 deg | drop 0.128145, gnss 208, tau 1.023454, wind 1.968393, vib 2.423455 |
| 116 (lhs) | entry refused | ack False sim 55.74; ulg reject 55.75; omega 0.02 rad/s, tilt 0.1 deg | drop 0.126106, gnss 165, tau 1.234124, wind 5.99327, vib 1.738143 |
| 119 (lhs) | entry refused | ack False sim 56.77; ulg reject 56.79; omega 0.10 rad/s, tilt 0.5 deg | drop 0.078437, gnss 98, tau 1.988272, wind 1.139709, vib 3.766008 |
| 121 (corner_C1) | entry refused | ack False sim 55.34; ulg reject 55.34; omega 0.02 rad/s, tilt 0.3 deg | drop 0.11733, gnss 179, tau 3.0, wind 2.048927, vib 2.547492 |
| 123 (corner_C1) | entry refused | ack False sim 56.58; ulg reject 56.59; omega 0.02 rad/s, tilt 0.3 deg | drop 0.119864, gnss 202, tau 3.0, wind 1.908197, vib 1.070411 |
| 128 (corner_C2) | entry refused | ack False sim 56.96; ulg reject 56.97; omega 0.07 rad/s, tilt 0.4 deg | drop 0.19341, gnss 193, tau 0.565625, wind 1.603221, vib 2.241023 |
| 131 (corner_C3) | entry refused | ack False sim 56.56; ulg reject 56.57; omega 0.06 rad/s, tilt 0.3 deg | drop 0.136952, gnss 170, tau 1.385363, wind 6.617662, vib 1.036175 |
| 133 (corner_C3) | entry refused | ack False sim 57.76; ulg reject 57.76; omega 0.10 rad/s, tilt 0.4 deg | drop 0.19283, gnss 99, tau 1.767796, wind 5.272555, vib 3.752245 |
| 139 (corner_C4) | entry refused | ack False sim 55.20; ulg reject 55.20; omega 0.02 rad/s, tilt 0.2 deg | drop 0.185469, gnss 250, tau 2.773874, wind 8.0, vib 3.32828 |
| 140 (corner_C5) | entry refused | ack False sim 55.68; ulg reject 55.69; omega 0.03 rad/s, tilt 0.2 deg | drop 0.2, gnss 106, tau 0.5, wind 5.234385, vib 5.0 |
| 141 (corner_C5) | entry refused | ack False sim 55.84; ulg reject 55.85; omega 0.03 rad/s, tilt 0.2 deg | drop 0.2, gnss 211, tau 0.5, wind 5.643718, vib 5.0 |
| 142 (corner_C5) | entry refused | ack False sim 56.67; ulg reject 56.68; omega 0.07 rad/s, tilt 0.5 deg | drop 0.2, gnss 129, tau 0.5, wind 1.025373, vib 5.0 |
| 143 (corner_C5) | entry refused | ack False sim 56.15; ulg reject 56.16; omega 4.39 rad/s, tilt 3.8 deg | drop 0.2, gnss 203, tau 0.5, wind 1.01893, vib 5.0 |
| 144 (corner_C5) | entry refused | ack False sim 57.15; ulg reject 57.16; omega 0.08 rad/s, tilt 0.4 deg | drop 0.2, gnss 93, tau 0.5, wind 5.486428, vib 5.0 |
| 149 (corner_C6) | entry refused | ack False sim 54.57; ulg reject 54.58; omega 0.02 rad/s, tilt 0.3 deg | drop 0.081479, gnss 108, tau 3.0, wind 4.801464, vib 1.653237 |

Notes: ulg time = sim time here (reject time equals loop-log sim_t). Entry reject sim time 54.3 to 57.8 s, FAILED 30 s later (85 to 88 s). Reason code is not visible: the ulgs contain no arming_check_reply and the logged `event` entries (ids 17154777, 18691879, 19087298, 27825120) carry arg0 = 0 or 8 at 40 and 55 s, both also in accepted runs, so they do not decode a not-ready reason. Mapping to code reading only.

## Pattern
- Tilt/rate bound explains only 3 draws (75, 76, 143): omega 2.2 to 6.2 rad/s at the command (bound 1 rad/s), tilt 2 to 5 deg (bound 20). Same 3 draws were rc 1 on the previous freeze (p98 status.txt: the only rc 1 there), reason from RC1_75_76_143.md.
- The other 45 refused at near-zero rate (0.01 to 0.1 rad/s) and tilt below 0.5 deg: NOT the entry bound. They were rc 0 in p98_refly/status.txt, so this is new on the new freeze (readiness checks).
- Factor: ESC telemetry dropout (SIM_GZ_ERPM_DRP > 0). Dropout draws: 60 of 150, 47 rc 1; draws without dropout: 90, 1 rc 1 (draw 76, a rate case). Reject rate by drop prob: 0.001-0.05: 1/9 (draw 80, 0.032 is the only one below 0.05), 0.05-0.10: 11/15, 0.10-0.15: 16/17, 0.15-0.25: 19/19.
- Not associated: tel_loss, tel_frozen, weak motor, sag, saturation (none on in any rc-1 draw), wind, gnss delay, tau, mass, G1 mult, loop delay (means rc1 vs rc0 within noise). Corner draws: C5 5/5, C1 2/5, C3 2/5, C2 1/5, C4 1/5, C6 1/5, LHS 36/120; this follows each draw's dropout value, not the corner type.
- Unverified mechanism: the new readiness check (McIndiControl::evaluateReadiness) refuses entry when the inactive mode has no valid rotor speed (MeasuredRotor: stale >20 ms, frozen rpm, failed-frame). With dropout the sim holds the last rpm and bumps errorcount; failed frames are skipped. In ulg draw 3 the rpm of every motor is bit-identical for 760 to 1550 consecutive log samples before the command, so the frozen-rpm detector is the likely trigger, but frozen/valid state is not logged and I did not confirm it. Consecutive failed-frame runs were only 2 to 5 frames (about 5 ms), so a pure stale >20 ms is unlikely.

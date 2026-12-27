# Report v4: statements made out of date by freeze 4d47c8d3

Files are in `report/pdf_v4/chapters/`. "p16/" = `results/p16_refly/`. TBD = still flying (all G3 numbers, G5 N2 rpm-loss cells).
Firmware: binary cdb0d9c4 (v4: 84a82071 / 688d81b6). Verdicts: `GATE_STATUS.tsv` v5.*; `GATES.md` line 1107 to end.

## Common values (referenced below as [ID], [RATE], [ACC], [STEP], [G4], [R1], [R6], [G7])
- [ID] freeze 4d47c8d3 (4d47c8d3b3), binary cdb0d9c4. Source: GATES.md D-FREEZE-4d47c8d3.
- [ID2] after S523: pr/indi-control 7e34cc404b, pr/indi-sim 2602241f76 (simulator-only DShot fix, used by the g3b and N2 L re-flights).
- [RATE] 15/15, no re-fly. Roll PM 48.24-51.74, GM 8.37-8.98, DM 37.1-39.7. Pitch 48.31-51.67, 8.42-9.00, 37.0-39.6.
  Yaw 57.14-58.36, 13.26-14.60, 38.2-43.0. Holes 4/15 cells, 331-542 ms. p16/SCORES_R4_G2RATE.md.
- [ACC] PASSED xy 7/7: PM 45.31-47.34, GM 8.04-8.19, DM 311.4-360.2. z 4/4: PM 60.31-61.89, GM 14.42-15.95, DM 242.1-256.9.
  Lowest: y_amp1.0_s3 45.31. Cross-check breaches 8/11 cells: 13 xy bins 0.20-0.35 Hz, 1 z bin (A-86). Pre-test x_amp1.0_s3 44.75 (not evidence).
  p16/SCORES_R2_G2ACCEL.md, GATES.md.
- [STEP] RP NOT PASSED 0/6: OS 14.10-23.68 %, gap -6.24 to -7.18 %, settle k1 never on 5/6 and 1450 ms (roll s3), k2 700-984 ms;
  jerk 8 OS roll 46.38, pitch 43.72 %. Yaw 3/3: OS 0.09-0.27 %, settle 1018.75-1035.00 ms; truth 1261.2 / nan / 1138.8 ms.
  p16/SCORES_STEP_RP.md, SCORES_R4_G2RATE.md.
- [G4] 18/18 and 18/18. Hover worst R20 0.006978, R4 0.0178, C20 1.27e-4. Cruise worst R20 0.03212 (k2 0.03223), R4 0.1288 (k2 0.1292),
  C20 8.0e-4. Cruise line 33.3 Hz 9/9, RMS 6.76e-4 to 6.96e-4. p16/SCORES_R3_G4.md.
- [R1] 33/33. G5.2 z os <=0.017 m, x os <=0.100, x settle <=0.003 s. Hold RMS 0.041-0.059, max 0.070-0.101 m. Mission wp k1 0.033-0.083,
  k2 0.018-0.063 m, vmax 5.216-5.236. G5.5 H 0.2455 (scorer H_lim 0.5685 for o2), V 0.0593; o5/o6 H 0.0520; vstep rms3 0.132/0.124/0.139,
  end 0.070/0.079/0.077 m/s. p16/SCORES_G5_R1.md.
- [R6] G5.7 thrust 1.6-2.6 %, tilt 1.11-1.17 deg. RC exit 0.010 s, excursion <=0.037 m. Link key 2 3/3, 0.010 s, 0.041-0.062 m;
  old reference 0/3 (1.0125/1.0175/1.0188 s). N4 9/9, latency max 233.8, median 201.2 ms. N1 moving thrust 1.06-1.44 %, tilt 0.72-1.16,
  dip 0.070-0.089 m, stop 0.388/0.330/0.340, overshoot 0.898/0.934/0.917 m. N3 hold 0.038-0.129 m, tilt B 14.1-14.6. N5 overshoot -0.085 to
  -0.051, vz 0.697-0.715, RTL 0.050-0.094. Kill 0.00 ms, first second 0.01 %; same items not computed as v4. p16/SCORES_R6.md.
- [G7] PASSED: zero diff, astyle clean, 12/12 binaries 408 cases, F-10 0 BLOCKER, fmu-v5x +51.2 kB (22.8 kB left), v6x not built.
  GATES.md "G7 re-check", results/p16_carry/.

## 00_summary, 01, 02
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 00:5 | freeze 84a82071; G2, G3, G6 not passed | [ID]; G2.ACCEL/ATT/RATE/STEP_YAW passed, STEP_RP not passed; G3, G6 TBD | id, verdict DONE |
| 00:6 | accel not passed, 44.96; step 0/6 | accel PASSED, at the limit (45.31) [ACC]; step 0/6 stays | verdict DONE |
| 00:7 | G3 fails items 2 and 5 | TBD (g3b) | verdict DONE |
| 00:8 | G5 not passed, N4 8/9, 285 ms | N4 9/9, max 233.8 ms [R6]; G5 verdict TBD (N2 L) | verdict DONE |
| 00:19 | rate 49.47 / 7.82 / 37.6 | 48.24 / 8.37 / 37.0 [RATE] | number DONE |
| 00:20-21 | z >=58.46; xy 6/7, 44.96-47.94 | z >=60.31; xy 7/7, 45.31-47.34 [ACC] | number, verdict DONE |
| 00:23-24 | 0.076 RMS; 0.090 m, 5.226; 0.2468 / 0.1135 | 0.059; 0.083, 5.236; 0.2455 / 0.0593 [R1] | number DONE |
| 00:25 | 2.30 %, 1.23 deg; entry 1.26 %, 1.10 deg | 2.6 %, 1.17 deg; 1.44 %, 1.16 deg [R6] | number DONE |
| 00:27-28 | R6 rows other than N4 pass; G5 not passed | N4 passes; G5 TBD | verdict DONE |
| 00:31-35 | G3 counts and comparison | TBD | number DONE |
| 00:36 | overshoot 13.8-24.0 % | 14.1-23.7 % [STEP] | number DONE |
| 00:38 | no demonstrated behaviour after rpm fault | indi.md: one Gazebo rpm loss gave Return in 0.2 s; re-check wording (commit 041d77fb58) | design DONE |
| 01:46 | G3 and G6 not passed | TBD | verdict DONE |

## 03_architecture
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 03:37 | reasons include landed, missing rotor speed | landed only checked while not active or disarmed; ready needs every motor measured (4b5ce2f6ab, 4f6fc6e58b) | design DONE |
| 03:37 | invalid parameters | also MPC_THR_HOVER outside MIN..MAX and bad loop parameter while inactive (indi.md, 13e4f18563) | design DONE |
| 03:40-41 | unavailable; levels with hover thrust | stays unavailable until another mode is selected (a81da0b9bb); hover command x mean gain (2a22765d8a) | design DONE |
| 03:59 | publishes collective of allocated motor state as thrust setpoint | publishes the commanded collective (2a22765d8a) | design DONE |
| 03:110 | velocity and accel feedforward zero in hold | also no rate feedforward and no yaw rate (71a680a5c9) | design DONE |
| 03:182-199 | exit: two events end the mode | add: motor command silent 100 ms -> failsafe (9f99f72aa9) | design DONE |
| 03:201-204 | no touchdown logic; ground contact stops increment; user lands in stock mode | two-stage touchdown on commanded descent (4b5ce2f6ab, 99308cf47d, indi.md) | design DONE |

## 04_inner_loop
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 04:90-94 | increment bounded by MC_INDI_INC_MAX | parameter and bound removed; output clipped to [-1, 1] only (d605874322) | design DONE |
| 04:131-132 | landed or ground contact: zero feedback torque and increment | only landed, or touchdown stage 2 (maybe_landed); IndiControlCycle.cpp:408 | design DONE |
| 04:175 | increased error counter = failed frame | only when the ESC reports DShot (b15502d1e1) | design DONE |
| 04:247-264 | increment on filtered base; base shapes command in saturation; diagram | allocator gets absolute torque/thrust from zero base (36c1c29ac7) | design DONE |
| 04:300-311 | allocator receives increments and adds them to the base | same commit; also searches largest feasible roll/pitch scale instead of 0 | design DONE |
| 04:281-283 | recovery ramp from model state of the ramp's first cycle | from the current motor model (5748fb91c9) | design DONE |
| 04:342, 357 | gain held when model state below 0.15 | floor is 0.3 x hover thrust at entry (5e948a8f31) | design DONE |
| 04:412 | MC_INDI_INC_MAX 800 in table | remove (mc_indi_control_params.yaml) | design DONE |

## 05_outer_loop
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 05:105-110 | hover thrust = thrust balancing gravity | it is a command; x mean motor gain where delivered thrust is needed (2a22765d8a) | design DONE |
| 05:228 | integral cleared while landed | add: horizontal integral held in touchdown stage 1 (99308cf47d) | design DONE |
| 05:252 | min/max collective MPC_THR_MIN/MAX | limits apply to the motor command (scaled by mean gain) (19b34a8cc4) | design DONE |
| 05:286 | each roll/pitch feedforward limited to 3 rad/s | also rotated to current body frame and summed rate limited (71a680a5c9) | design DONE |
| 05:345 | jerk feedforward follows the limited demand | zero while tilt/thrust limit cuts the vector (790b32b196) | design DONE |
| 05:375 | levels at hover thrust after 1 s | hover x mean gain; feedforward dropped when position loop stops (a6b6eecfab) | design DONE |
| 05:400 | MC_INDI_POS_LPF default 10 | default unchanged; max now 40 Hz (42aaf0c918, yaml) | design DONE |

## 06_analysis
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 06:52, 64 | values from 688d81b6 / 84a82071 | [ID] | id DONE |
| 06:54 | pitch 400 Hz s1 invalid, re-flown | no invalid cell, no re-fly [RATE] | number DONE |
| 06:58 | shifts vs ba446c3a (PM +4..9, DM +12..14, GM -1.0..1.9) | recompute from p16/SCORES_R4_G2RATE.md | number DONE |
| 06:66-83 | rate margin table | all 15 cells changed [RATE] | number DONE |
| 06:84-85 | worst 49.47, 7.82, 37.6 | 48.24 (roll), 8.37, 37.0 (pitch) | number DONE |
| 06:89 | worst roll/pitch 49.75 / 49.47, 4.5 above | 48.24 / 48.31, about 3.2 above | number DONE |
| 06:107-108 | accel row not passed, 6/7, 44.96 | PASSED 11/11, at the limit [ACC] | verdict DONE |
| 06:110 | xy 44.96-47.94 | 45.31-47.34 | number DONE |
| 06:114 | breach 8 of 11, as on 95a59131 | 8/11; new bin split [ACC] | number DONE |
| 06:118-139 | accel table and summary (z >=58.46, GM >=16.05) | z >=60.31, GM >=14.42; xy >=45.31 [ACC] | number DONE |
| 06:143 | figure g2_margins from old data | regenerate | number DONE |
| 06:157-165 | step results, keys differ on 5 of 8 rows | current values [STEP]; 06:160 quotes 95a59131, recheck which freeze is meant | number DONE |
| 06:170 | yaw OS 0.15 %, settle 1040 ms | 0.27 %, 1035 ms [STEP] | number DONE |

## 07_validation
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 07:4 | 84a82071 verdict list | [ID]; only G2 step r/p not passed so far; G3, G5, G6 TBD | verdict DONE |
| 07:5 | 247 suites, +49.9 kB, G7_MECH_84a82 | [G7] | number, id DONE |
| 07:52 | rate worst PM 49.47 | 48.24 [RATE] | number DONE |
| 07:53-54 | G2 att / accel not passed, 6/7 | passed 7/7 and 4/4 [ACC] | verdict DONE |
| 07:55-56 | step r/p and yaw numbers | [STEP] | number DONE |
| 07:57 | G3 row | TBD | verdict DONE |
| 07:58-59 | G4 R20 0.03211/0.03219; RMS 6.7-6.9e-4 | [G4] | number DONE |
| 07:60-63 | G5.2, G5.3, G5.5 values | [R1] | number DONE |
| 07:64-67 | G5.7-G5.9 values | [R6] | number DONE |
| 07:69, 71 | N1 1.12-1.26; N3 0.027-0.127 | [R6] | number DONE |
| 07:70 | N2 9/9 | L cells TBD; F/G cells pass | verdict DONE |
| 07:72 | N4 8/9, 285 ms, not passed | 9/9, 233.8 ms, passed | verdict DONE |
| 07:81-85 | accel margins do not pass | passes, at the limit [ACC] | verdict DONE |
| 07:94-101 | rate: re-flown cell, per-axis ranges | [RATE] | number DONE |
| 07:105 | 49.75 / 49.47 | 48.24 / 48.31 | number DONE |
| 07:120-131 | accel not passed, values, D-V4-G2ACCEL, att not passed | [ACC] | verdict, number DONE |
| 07:133-137 | 17 bins, 15 explained + 2 (A-86) | 13 xy + 1 z (A-86) | number DONE |
| 07:157-161 | yaw step numbers | [STEP] | number DONE |
| 07:172-177 | step r/p numbers | [STEP] | number DONE |
| 07:182-389 | G3 section, tables, figures | all TBD (p16/g3b) | number DONE |
| 07:396 | G4 on 84a82071 | [ID] | id DONE |
| 07:406-408 | worst R20/R4/C20 | [G4] | number DONE |
| 07:422 | cruise RMS 6.7-6.9e-4 (84a82071) | 6.76-6.96e-4 | number DONE |
| 07:412, 435 | G4 figures | regenerate | number DONE |
| 07:442-445 | 84a82071; G5 not passed (N4) | [ID]; N4 passes; G5 TBD | verdict, id DONE |
| 07:456-467 | velocity, hold, mission numbers | [R1] | number DONE |
| 07:473-481 | offboard and vstep numbers | [R1] | number DONE |
| 07:485-497 | G5.7, G5.8 numbers; old ref 1/3 | [R6]; old ref 0/3 | number DONE |
| 07:516-524 | re-flown on 84a82071; N4 not passed | [ID]; N4 passed | verdict, id DONE |
| 07:529-532 | N1 numbers | [R6] | number DONE |
| 07:536 | N2 9/9, thrust <=0.059, tilt <=0.49 | TBD (L cells) | number DONE |
| 07:541-542 | N3 numbers | [R6] | number DONE |
| 07:546-550 | N4 8/9, 285/137.5 ms, stated limit | 9/9, 233.8/201.2 ms; cause still not shown; close to the limit | verdict, number DONE |
| 07:555 | N5 numbers | [R6] | number DONE |

## 08_limits
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 08:8-9 | accel/att not passed, 44.96 | passed, at the limit [ACC]; section becomes a limit of a passing row | verdict DONE |
| 08:12-13 | xy and z margins | [ACC] | number DONE |
| 08:30-31 | 0.04 below; lowest passing 45.69; GM >7.3 | 0.31 above; spread exceeds it (44.75 pre-test); GM >=8.04 [ACC] | number DONE |
| 08:32-33 | rate 49.47/7.82/37.6; re-flown pitch cell | [RATE] | number DONE |
| 08:36 | 17 bins, 2 unexplained | 14 bins, 1 unexplained (z) | number DONE |
| 08:41 | accel and attitude rows do not pass | they pass | verdict DONE |
| 08:53-55 | step numbers on 84a82071 | [STEP] | number DONE |
| 08:70-72 | p10_vstep on 688d81b6 | old-binary illustration; say so or regenerate | id DONE |
| 08:76-80, 85-87, 100 | G3 fails items 2, 5; draw lists | TBD | verdict, number DONE |
| 08:103-106, 112 | item 5 on 12/119; draws 46, 149, 100 | TBD | number DONE |
| 08:119-124, 128, 136 | item 4, item 3, refused draws, 28 of 150 | TBD | number DONE |
| 08:176 | RMS 6.7-6.9e-4 | 6.76-6.96e-4 [G4] | number DONE |
| 08:186 | x settle 0.08 s | 0.003 s [R1] | number DONE |
| 08:193 | vstep rms 0.104-0.120 | 0.124-0.139 [R1] | number DONE |
| 08:200 | hole report 8/15, 280-804 ms | 4/15, 331-542 ms [RATE] | number DONE |
| 08:204-208 | N4 285 ms, not passed, G5 not passed | passes, max 233.8, median 201.2; latency still a limit | verdict DONE |
| 08:215 | old ref 2/3 over at 1.012/1.016 | 0/3, 1.0125-1.0188 s [R6] | number DONE |
| 08:222 | moving entry 1.12-1.26 % | 1.06-1.44 % [R6] | number DONE |
| 08:240-241 | mode flies only in the air; landing in stock modes | touchdown in mode; take-off unchanged (indi.md) | design DONE |

## 09_bringup, 10_conclusion
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| 09:18-21 | reason 1 causes; reason 4 landed | hover thrust range; landed only when not active or disarmed (indi.md) | design DONE |
| 09:30 | loss <100 ms bridged, longer gives reason 3 | add: motor unmeasured for 150 ms also; ESC about 100 Hz (indi.md) | design DONE |
| 09:92 | first status up to 285 ms | 233.8 ms [R6] | number DONE |
| 09:94-95 | return to stock mode to land; no touchdown logic | two-stage touchdown; needs commanded descent >=1.1 LNDMC_Z_VEL_MAX (indi.md) | design DONE |
| 10:13 | 84a82071; G2, G3, G6, G5 not passed | [ID]; G2: only step r/p not passed; G3, G5, G6 TBD | verdict, id DONE |
| 10:14-16 | 49.47; xy 6/7, 44.96, not passed | 48.24; xy 7/7, 45.31, passed at the limit | number, verdict DONE |
| 10:18-19 | N4 not passed, 285 ms | 9/9, 233.8 ms; G5 TBD | verdict DONE |
| 10:20-22 | G3, G6 results | TBD | verdict DONE |
| 10:23 | overshoot 13.8-24.0 | 14.1-23.7 | number DONE |
| 10:25, 32 | xy passed 7/7 on ba446c3a; margin "on the limit" | still on the limit; reword the 6/7 contrast | number DONE |
| 10:34-35, 45 | 28/150, draws 75/76/143, G3 item causes | TBD | number DONE |

## A, B, C
| file:line | present statement | new statement / value (source) | kind |
|---|---|---|---|
| A:40 | MC_INDI_INC_MAX row | removed (yaml) | design DONE |
| B:61-118 | freeze history ends at 84a82071 | add PR #4 fixes, D-FREEZE-4d47c8d3, D-OWNER-Q71, re-fly, DShot sim fix | id DONE |
| B:88 | freeze that this report describes | [ID] | id DONE |
| C:9, 14 | R3F / 84a82071 as final freeze | p16/ and [ID] | id DONE |
| C:28-31 | RATE 49.47; ACCEL/ATT NOT PASSED; yaw path | [RATE], [ACC]; p16/ paths | verdict, number, id DONE |
| C:32-35 | STEP_RP 13.8-24.0; G4, G5 R1, R6 paths | [STEP]; p16/ paths | number, id DONE |
| C:36-37 | N4 NOT PASSED; G5 NOT PASSED (v4.G5) | N4 passed; v5.G5 open (TBD) | verdict DONE |
| C:38-39 | G3, G6 NOT PASSED | TBD | verdict DONE, G3/G6 filled (S525) DONE |
| C:40-41 | G7 247 suites, +49.9 kB; freeze row | [G7], [ID] | number, id DONE |
| C:122-123 | src/lib/indi_rate_control, src/lib/indi_accel_control | src/modules/mc_indi_control/IndiRateControl/, IndiAccelControl/ (d5134c8581) | design DONE |
| C:143, 159-163 | current freeze D-FREEZE-84a82071; D-V4-G2ACCEL | D-FREEZE-4d47c8d3; older rows become history | id DONE |

## Design statements to check by reading the code
- 03:170-180 entry seeding and latching: order of attitude reference after heading reset (312b08256e), MC_REF_* now read (140a032a47). DONE
- 03 / 04 attitude loop: any mention of a fixed reference model; MC_REF_W_N, MC_REF_FF, MC_REF_FF_MAX are not in appendix A as far as grepped. DONE
- 04:131-133, 242-243: blend and lead behaviour in touchdown stage 1 and 2 (TouchdownState.hpp). DONE
- 04:289 "missing for more than 100 ms" against indi.md "not measured for 150 ms". DONE
- 04:306 "repeats the last command" when allocation unusable; "allocator_valid" now means a solution with at least one measured motor. DONE
- 04:346 0.6 s gain restore and 04:362 stored state: unchanged assumed, not checked. DONE
- 05:364 heading reset handling; 05:410-433 parameter/constant lists (new touchdown constants, MPC_MANTHR_MIN, LNDMC_Z_VEL_MAX). DONE
- 09:69-72 stock parameter list the mode reads: add MPC_MANTHR_MIN, LNDMC_Z_VEL_MAX, COM_DISARM_LAND, MC_REF_*. DONE
- Any description of IndiControlStatus fields: new `fault`, `measurement_in_use` (9c0d9c80ba); status also published on exit (6db8683afc). DONE
- K / rate bandwidth statements (04, 06:88): indi.md now says stable to 16 rad/s, loss of control at 18+ in a host model (2dd8c60f47). DONE
- 02 and appendix B design text: read against 03-05; one sentence on u_0 without measurement corrected in 02. DONE

## Design rows: corrections to this list
Code: /tmp/indi_pr_control at 7e34cc404b.
- 03:110: 71a680a5c9 drops rate feedforward and yaw rate on a held position-loop OUTPUT (IndiPositionLoop.cpp holdOutput), not in the setpoint hold. The setpoint hold zeroes velocity, acceleration feedforward and yaw rate (SetpointHold.cpp). Written so: hold in 03, held output in 05.
- 09:69-72: the mode does not read COM_DISARM_LAND (commander parameter). It is named in the touchdown text only.
- 04:247-264: the filtered base still exists in the rate loop, only for the logged thrust_increment (IndiControlCycle.cpp updateRate).
- Not in the list: the acceleration loop keeps using the motor state while at least one motor is measured (IndiControlCycle.cpp, _mean_u_valid = measured_any); 03 said it stopped.
- indi.md omits that the position-loss hover thrust and the touchdown contact thrust are scaled by the mean motor gain (IndiControlCycle.cpp updateRate).
- Still out of date, not edited here: 06_analysis.tex:59 and :96 describe the "synchronised base state of C1", which no longer reaches the motor commands. Checked later: the text is no longer in 06. DONE


# P6.G5.8 pre-test: RC loss and data-link loss while in the INDI mode (S303)
Pre-test, 1 seed per row (seed 1), not the 3-seed verdict. Binary /tmp/indi_pr_control/build/px4_sitl_indi (pr/indi-control e544a526e2), quad5in, speed 4, Docker via bench/run_wt_control.sh.
Row (MODE_GATE_AMENDMENTS line 70): fault injected in INDI (nav_state 23); commander failsafe leaves INDI <= 1 s after its timeout; excursion <= 1 m from fault until exit + 3 s; no LOC. GATES.md has no further G5.8 amendment text for Q39/Q41-Q45 (only the Q8 add.3 / S144 definitions: timeout reference = firmware time; line 1001: if commander does not leave INDI the row records stock behaviour).
## Flown (`drive.py`, from p6_g5_9_s301/drive.py)
Stock take-off 3 m, POSCTL 15 s, DO_SET_MODE INDI (nav 23), hold 10 s, fault, log 15 s, then RC/heartbeat resumed, land.
- rc: stop `rc_channels_override` (50 Hz), GCS heartbeat keeps going. link: stop GCS heartbeat only; the RC override keeps going (isolated link-loss; in the sim both ride the same MAVLink connection, but a combined fault would raise RC loss 0.5 s first and mask the DL row).
- Failsafe params set after the GCS link is up (else preflight "No connection to the GCS" blocks arming): NAV_RCL_ACT 1 (hold), NAV_DLL_ACT 1 (hold), COM_RC_LOSS_T 0.5, COM_DL_LOSS_T 3, COM_DLL_EXCEPT 0, COM_RCL_EXCEPT 0, COM_OBL_RC_ACT 5. COM_RC_OVERRIDE absent in this build (skipped, as before).
- Scorer `score_g58.py RUN_DIR` (new; synthetic `--selftest` passes; existing g5_rows_check.g58 not reused because it measures excursion to entry+5 s from the event, not exit+3 s). Timeout reference as GATES S144: rc = flag rise - COM_RC_LOSS_T; link = last telemetry_status gcs heartbeat before the exit + COM_DL_LOSS_T. Excursion = 3D ground-truth distance from the position at the fault.
## Results (g58.json per run)
| run | fault (sim s) | failsafe flag | exit nav 23 -> | exit - (fault + timeout) | max excursion | LOC | verdict |
|---|---|---|---|---|---|---|---|
| rc1 (timeout 0.5) | 69.947 (last override 69.928) | manual_control_signal_lost 70.415 | 70.425, nav 4 (hold) | +0.010 s PASS | 0.036 m PASS | no (tilt 0.4 deg, alt loss 0.02 m) | PASS |
| link1 (timeout 3) | 69.143 (last heartbeat sent 68.633) | gcs_connection_lost 73.906 | 73.916, nav 4 (hold) | +1.0175 s FAIL by 17.5 ms (S144 reference); +0.010 s after the flag | 0.068 m PASS | no (tilt 0.4 deg, alt loss 0.0004 m) | FAIL (marginal, reference artefact) |
## Does the scenario do what it claims
- rc: yes. INDI is left 10 ms after the flag, to hold, flag 0.487 s after the last override.
- link: the injection works (commander leaves INDI to hold on the data-link loss, so the mode does not stay in INDI on link loss). The 17.5 ms miss comes from the reference: the last heartbeat_type_gcs stamp in telemetry_status is 69.899 s (instance 1), 1.27 s after the last heartbeat the driver sent (68.633 s; the firmware receive path stamps late/re-stamps, the S144 note says up to ~2.5 s). The commander's own flag rose at 73.906, i.e. 5.27 s after the last sent heartbeat, and it exits 10 ms later. Whether the row should use the telemetry_status stamp (FAIL by 17.5 ms) or the flag (PASS) is a definition choice for the 3-seed set; the data show the commander timing itself is not the failure (S144 line 538 (ii) says reference the firmware's own flag).
## Unverified
- One seed each; seed = Gazebo noise only. Hover case only (3 m/s not flown here). Actions only hold tested (RTL/land not). Behaviour after the exit (hold quality, G5.3/G5.4 limits) not scored; the log continues 15 s with nav 4. No separate check that the INDI module stopped publishing at the exit.
- Wall-clock vs sim: sim.t timestamps equal ulg timestamps (assumed as in g5_events).
## Reproduce
    indi_flight/bench/run_wt_control.sh -n g58rc1 -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_8_s303/drive.py 4 rc1 1 rc     (link: ... link1 1 link)
    python3 indi_flight/results/p6_g5_8_s303/score_g58.py indi_flight/results/p6_g5_8_s303/rc1
Raw flight.ulg, rootfs, px4.log, gz.log, sends.csv are git-ignored.

## Key 1 fixed S305
- score_g58.py changed on the three KEY2_S304.md points only: excursion is horizontal (x,y), tilt comes from sim_ground_truth
  quaternion over [fault, exit + 3 s] (was vehicle_attitude estimate to end of log), LOC altitude-loss threshold 1 m (was 2 m).
- Self-test passes (`score_g58.py --selftest`), with new cases per fix that fail on the old code (z-only excursion, 3-4-5 horizontal,
  1.5 m sink LOC, tilt inside / after the window / before the fault).
- rc1 re-scored (rc1/g58.json regenerated). Key 1: lag 0.010 s (flag), excursion 0.0332 m, alt loss 0.0206 m, max tilt 0.368 deg, LOC no, PASS.
  Key 2 (score_g58_key2.py): lag 0.010 s (flag), excursion 0.0332 m, alt loss 0.0207 m, max tilt 0.368 deg, LOC no, PASS. Agree: yes
  (alt loss differs 0.1 mm: key 1 uses the first sample at/after the fault, key 2 an interpolated fault point).
- link1 NOT re-scored and its g58.json untouched: blocked by open owner question Q47 (reference definition).

## rc row seeds 2-3 (S306)
Same command as rc1 (`run_wt_control.sh -n g58rcN -t 600 -e PX4_INDI_BUILD=... -- python3 .../drive.py 4 rcN N rc`), flown serially, hover only. Outputs rc2/, rc3/, run_rc2.out, run_rc3.out. Key 2 scored with `score_g58_key2.py RUN --variant rc --json RUN/key2.json`. Neither script edited.

| seed | key1 verdict | key1 exit - timeout (s) | key1 excursion (m) | key2 verdict | key2 exit - timeout (s) | key2 excursion (m) |
|---|---|---|---|---|---|---|
| 1 (rc1) | PASS | +0.010 | 0.0332 | PASS | +0.010 | 0.0332 |
| 2 (rc2) | PASS | +0.010 | 0.0177 | PASS | +0.010 | 0.0177 |
| 3 (rc3) | PASS | +0.010 | 0.0394 | PASS | +0.010 | 0.0393 |

Keys agree on all three seeds (verdict, exit lag, excursion within 0.05 mm). Not verified: link row not flown; RTL/land and the 3 m/s case not flown.

## Link row (Q47 C, S310)
Driver change only: `drive.py` appends `telemetry_status` to `rs.LOG_TOPICS` (logger_topics.txt interval 0 = every publication). Flown serially, hover, seeds 1-3, same command as rc rows with `-n g58linkqN ... drive.py 4 linkqN N link`; folders linkq1..linkq3 (link1, the S303 run, untouched). Scorers unchanged: key 1 (score_g58.py) already uses the last logged hb_gcs>0 sample before the exit as reference; key 2 (score_g58_key2.py) reports the same log reference as `lag_log` next to its flag-derived `lag_flag`. Self-tests of both pass. Raw ulg/rootfs/logs/.out are git-ignored (checked).

Check flight (linkq1): telemetry_status is published by the firmware at ~1 Hz per instance, so "full rate" = 1 sample/s per instance (instance 1, the GCS link, gaps 1.0-1.26 s); the log has every publication. Last hb_gcs=1 sample + 3 s vs gcs_connection_lost rise:

| seed | last hb=1 sample | next hb=0 sample | sample + 3 s | flag rise | flag - (sample + 3) |
|---|---|---|---|---|---|
| 1 | 69.909 | 71.159 | 72.909 | 73.9175 | 1.009 s |
| 2 | 69.750 | 71.010 | 72.750 | 73.755 | 1.005 s |
| 3 | 70.001 | 71.261 | 73.001 | 74.010 | 1.009 s |

Reading of the check: the flag minus 3 s (the commander's own reference) lies after the last logged hb=1 sample and before the first hb=0 sample in all 3 seeds, so it is bracketed by the actual sample gap (1.25-1.26 s). It is NOT within 1.0 s: it is 1.005-1.009 s after the last hb=1 sample, i.e. slightly more than one nominal period, because the log has no sample with hb=1 in that final gap. The Q47 check therefore holds only with the observed gap as the "sample period" (judgement; flagged for the orchestrator).

| seed | fault (sim s) | last hb sent | flag rise | exit (nav 23 -> 4) | exit - (ref + 3) (key 1) | key 2 log / flag lag | exit - flag | excursion k1 / k2 (m) | LOC | last sent -> flag | key 1 | key 2 (log ref) | key 2 (flag ref) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 68.903 | 68.645 | 73.9175 | 73.9275 | +1.0188 | +1.0187 / +0.010 | 0.010 | 0.0484 / 0.0485 | no | 5.273 s | FAIL | FAIL | PASS |
| 2 | 68.935 | 68.496 | 73.755 | 73.765 | +1.0150 | +1.015 / +0.010 | 0.010 | 0.0656 / 0.0657 | no | 5.259 s | FAIL | FAIL | PASS |
| 3 | 69.186 | 68.736 | 74.010 | 74.020 | +1.0188 | +1.0187 / +0.010 | 0.010 | 0.0870 / 0.0870 | no | 5.274 s | FAIL | FAIL | PASS |

Keys agree on every number (lag within 0.1 ms, excursion within 0.2 mm); they differ only in which reference their verdict uses (key 2 primary = flag). Failsafe (hold, nav 4) entered 10 ms after the flag in all seeds; no LOC; excursion <= 0.09 m.
Row verdict (Q47 C, reference = last logged hb_gcs sample + 3 s, limit 1 s): FAIL, 0/3 seeds pass by 15-19 ms. By the flag reference (option B metric, exit - flag = 0.010 s) 3/3 pass; the log reference adds the ~1.0 s between the commander reference (flag - 3 s) and the last logged hb=1 sample. Stock behaviour to report: ~5.26-5.27 s from last heartbeat sent to gcs_connection_lost.
Unverified: one hover case, hold action only, 3 seeds = Gazebo noise only; "full rate" is the topic's own publication rate (~1 Hz), not faster.

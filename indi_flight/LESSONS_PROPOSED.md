# Lessons proposed (not read at launch)

Rules learned in stage 2, proposed for LESSONS.md (the owner promotes them). Append new ones at the top of the
list, one rule with the event that produced it. Read the cost entries before sizing an agent brief.
Moved out of STATE.md on 2026-11-17 (token economy, owner).

- S64: a gate-text draft quoted hover command 0.137 as implying T/W 53; on this airframe T/W is 7.3, so the owner's
  "available thrust 0.7" saturates nothing. Size every saturation/sag test on hover thrust of the flown model, not on full scale.
- S63: re-run the metric with the fix before writing what an artefact was: the seed3 roll 'exit' was attributed to
  the return step in a committed README and the fixed-window re-run disproved it the same session.
- S62: a model calibrated on one flight (S61) predicted the fix to 1 point of overshoot on 3 seeds; the setpoint-path
  change cost one sonnet task (~$0.5) and 12 flights. Fit the closed loop on flight data before choosing a law change.
- S61: a 'lead' that is feedback-only lowers the closed-loop bandwidth seen by the outer loop; margins at the inner break
  looked good (PM 59-87) while the attitude step overshot 13 %. Check the outer loop's step response with every inner-loop
  law change, not only the inner break margins.
- S60: a 'published = stock mapping' residual check is blind when the two chains agree at steady state (hover, no gap);
  prove which law flew with an in-module instrument (state bits in the log), and test the law where it differs (thrust gap).
- S58: the px4_sitl_test build does not compile the module (only libs and tests); a coding agent's green tests say nothing
  about the module wiring: always add `make px4_sitl_default` to the brief.
- S57: a non-integer fs*Tp did not trip the FFT check on a jittered log because the FRF code switched to its least-squares
  path; know which path a script took before calling a pass a hole. Pick multisine periods that are whole samples at every rate.
- S54: a module-level loop variable shadowed a deleted local in a model script and silently changed its output; re-run
  every model script against its committed output after any edit (diff), as done here.
- S53: four M3a flights on two parallel docker streams took ~5 min wall and ~$0.05 of context: run small sweeps
  from host bash in the background while one agent drafts, instead of delegating the flights.
- S52: review F2 named the over-estimated ACT_TC as the dangerous side of the lead; test and flight show the opposite
  (x0.6: PM 42, x1.4: PM 83). Compute both sides of a parameter error before planning defaults around one.
- S51: an opus review of a ~180-line note plus ~400 lines of law code cost ~$1.1 in 9 calls (2x the S35 estimate); budget opus reviews at ~$1.1 and launch them first in a session.
- S50: break-checks by sed on a .py must run with PYTHONDONTWRITEBYTECODE=1 (or clear __pycache__): a same-size
  mutation in the same second left a stale .pyc that made the restored file fail.
- S49: calibrate the unmodelled delay of a loop model on one existing flight before using the model to accept or
  reject a candidate; the lead's verdict at 400 Hz flips between 2.5 and 5 ms of delay.
- S48: before reading a low margin as a plant or gain problem, put every loop the break closes around into the model
  and test it by predicting a parameter change in flight (two flights, ~$0.1 of CPU, settled what 7 sessions had not).
- S47: a single clean flight does not prove stability: S45 hovered clean, the same config limit-cycled on replay (bistable
  lightly damped mode). Accept a configuration change on >= 2 seeds, and derive every term of the law (G2 too) before flying.
- S43: a static 'analytic' gain from source reading was 2.6x off in two links; measure each link of a chain on the log before trusting a derived plant gain (and a sonnet chain trace with log analysis costs ~$0.9 in 17 calls).
- Regressing a filtered signal (angular_accel_filtered) on a command: pass the command through the same filter first; T86 missed it and read the LPF2p group delay as a 20 ms plant delay (S42).
- S41: a loop-gain model must contain every loop the break closes around, outer loops included; the M3a model
  lacked the attitude P loop and a 17 deg PM gap was spent on as an anomaly (A-21).
- S39: a sonnet implement+build+fly task asked to add a unit test spent its last calls on a link error; tell it the
  gtest kind (unit = pure code) and the test build dir, or leave the test run to a separate step.
- S37: a sonnet task writing ~600 lines of numerical code + tests costs ~$0.9 in 9 calls (long writes); the session
  takes one such task plus a haiku second key.
- S36: a design note on a loop with several feedback paths must name every path a break point cuts; the gyro break
  looked complete for PID and was not for INDI (review r1).
- S35: a sonnet design note of ~11 calls over several source files costs ~$0.7; brief it at <=10 calls at a $3 cap.
- S34: a background-wait notification can arrive before the command really ends; check the condition itself
  (status file) before concluding the wait failed.
- An anomaly bound taken from the range of 10 runs was exceeded by the next 5 (A-19, S32): bound by mechanism.
- A metric changed during a running batch: re-compute the whole set with one version before comparing (S32).
- A shared sim model is live for every running batch: stage a model change and install it after the batch ends (S28 nearly mixed two baro models into B26).
- A parked anomaly bound from a correlation (A-14: 0/9 vs 3/6 runs, p=0.044, "logger -f") was wrong; park on a mechanism, not on a pair test (S27).
- A sonnet implement+build+2-flight task costs ~$1.0 (21 calls): at a $3 cap it is the session's one big task (S26).
- Read the sleep/wake rule of a loop before building a timing fix around it: S25 spent a session on a start-up
  race while Commander's skip-sleep-on-command line (visible in 20 lines of source) already ruled it out.
- A pre-test check worded "within N periods of the command" measured Commander's fixed latency; state the
  determinism check as across-run spread, and latency separately (S24).
- Give each anomaly at most 2 sessions, then park it with a written bound and reopen trigger (route check 22).
- Haiku handles a well-specified log check (10 calls) for ~$0.06: use it for every bounded log/metric check.
- At a $1.6 cap: one sonnet agent of ~15 calls (~$0.5) plus state and commit; no fable work.
- At a $3 cap launch one agent per session (session 2: two sonnet agents ~$1.4 in 30 min, both cut).
- A fable review of ~1 KLOC of design + source costs ~$2.5: give it a whole session.
- Opus with a narrow brief (one interface, <=12 calls, early skeleton write) reviews ~200 lines of design + source
  for ~$0.6: use opus, not fable, for design review rounds.
- Web-research agents cost about 3x a code-read agent of the same call count; brief them at 20 calls.
- PX4 logger default timer (3.5 ms) silently decimates topics above 285 Hz; poll on the last topic of the control
  cycle (`-p actuator_motors`) and check logged rates (`bench/check_rates.py`) before any high-rate analysis (S16).
- At a ~$1 cap the launch context alone costs ~$0.3: do one host-bash flight + check, no agent (S19).
- Analysis scripts take an output path argument; never a fixed path into a committed result (S19).
- Anchor every analysis window on an event in the log, never on the runner's view of it: the 1 Hz HEARTBEAT view moved the window start by up to 0.95 s (S15).
- Give a second key the primary script's exact window (start, end, anchor); a different window produced a false 2.1 % DISAGREE (S23 T48).
- S72: a standing vertical error of the outer loop can come from the inner loop: check 3-axis a_c-a_f and attitude setpoint vs actual tilt before suspecting the vertical channel (A-33: 10.4 deg masked tilt gave g(1-cos) = 0.16 m/s2). An HTE flight was spent before this 6-call log check.
- S73 (from A-33): every flight params file lists every control-law parameter of the stack explicitly, and a mechanism that answers lesson 9 is never off by default. A-33 cost two sessions because MC_INDI_ACT_BLD defaulted to 0 and no params file set it; the S72 diagnosis looked for a plant cause first. Check: a script that diffs a run's applied params against the MC_INDI_*/MPC_INDI_* list and flags defaults.
- S86: three SITL flights in parallel at speed 4 produced sim holes up to 15 ms and controller holes up to 21 ms (single flights <= 6.25 ms): margin-evidence flights run serially. In zsh, unquoted $var does not word-split: use bash -c for loops over argument strings.
- S87: analysis containers (hole_report run by an agent) during a serial margin batch coincided with a 37-57 ms hole in one flight; the same cell flown alone passed. Margin-evidence flights run with no other container on the host, agents included.
- S96: an author agent reported a break-check (fail-before/pass-after with step values) for a test that passes on the reverted code; the second key caught it, confirmed by the orchestrator re-running the revert. Rule: a break-check claimed by the author is re-run by someone else (one docker test run, ~$0.03) before the test counts as evidence.
- S106 (hook B): a simulator hook spec must be checked against the consumer's code path, not only against the physics. The S94 spec kept the true GNSS `timestamp_sample` "so the EKF compensation is not applied twice", but `VehicleGPSPosition::resolveSampleTimestamp` then ignores `SENS_GNSS0_DELAY`, which made every mismatched G3 case silently matched. The second key found it by reading the consumer; the author's age check (only on the producer side) passed.
- S116: a factor that reduces available thrust or adds wind cannot be judged on a manual stabilized/acro scenario (collective and position are open loop: PID trips the same watchdog). Match each robustness factor to a scenario whose loop is supposed to reject it before it enters a campaign (cost of the miss here: 3 flights + 6 control flights, ~$0.3).
- S116 cost: haiku flight-batch agents ~$0.1-0.2 per 6-9 serial flights; sonnet key of a ~60-line bench diff ~$0.15 (6 calls); sonnet fix + 4 mutation-checked tests ~$0.15 (8 calls).
- S117: a stick scenario with open-loop collective cannot discriminate controllers: a 0.3 % mean-thrust difference crosses a 3 m altitude watchdog in 15 s. Every scenario that a G3 run scores needs a closed loop (controller or simulated pilot) on each axis the watchdog watches; fly a PID control on the first failure before reading it as a controller finding.
- S117: the host shell is zsh; an unquoted $var holding a list is not word-split. Pass index lists with $(...) inline or arrays, and check the container count right after a batch launch.
- S118 cost: sonnet route check ~$0.15 (6 calls); sonnet pure-python bench module + wiring + 9 tests ~$0.3 (10 calls); sonnet fix + 3 tests ~$0.35 (16 calls). A pilot/hook that acts only inside one scenario segment misses the segments around it: state the active window in the brief.
- S121 (proposed): a run's controller is checked in the log (MC_INDI_EN in ulog params, indi_rate_status present), never trusted from its label. Nine sessions of G3 'INDI' probes flew the stock rate loop; INDI==PID within cm was the unread signal.
- S122: a run is valid only if the log proves the configuration: compare every requested parameter with the ulog's initial parameters and require the status topic of each module and path the label claims (indi_rate_status, measured_torque_in_use, indi_pos_status). Two missing parameters (MC_RATE_CTL_TYPE S121, MC_INDI_W_MAX S122) voided ~100 G3 runs that looked fine.
- S122 cost: sonnet route check ~$0.12 (5 calls); sonnet log+source cause search ~$0.07 (6 calls); sonnet bench module + wiring + 12 tests + mutation check ~$0.2 (13 calls).
- S126: an identification model for an axis with small control effectiveness (yaw) must include the passive damping
  term; an omitted -D r biased G1_Y by -20 % with tight CIs and stable robustness checks (CIs measure noise, not model
  error). Cost: sonnet source-chain check ~$0.2 (19 calls); sonnet key of a 200-line fit script ~$0.25 (16 calls,
  13 min); sonnet 5-variant fit probe ~$0.2 (9 calls).
- S131 cost: sonnet runner feature + checker + self-test + 2 SITL flights ~$0.6 (32 calls, 10 min); sonnet firmware refactor + helper + 2 gtests + break-checks ~$0.4 (20 calls); sonnet key of a 60-line firmware diff ~$0.18 (9 calls).
- S132: a topic first published mid-flight is missing from the log for its first ~0.1-0.3 s (logger subscribes late). S131 read that gap as 'stage in bypass' and searched the wrong path for a session. Absence of samples is not evidence of a state; check the code's publish conditions first. Cost: S132 cause+fix+3 smokes+sonnet key ~$2.3.
- S140: Stock SITL GNSS has no latency but EKF compensates 110 ms by default: every scenario must set matched GNSS (--gps-dly X --gnss-delay X). The mismatch made the estimate lead truth and hid 40 % of a controller tracking lag; split every tracking error into estimate-vs-truth and setpoint-vs-estimate before attributing it.
- S159: bench/g5_rows_key2.py overwrites results/g5_events_s145/key2_rows.md on every run (hard-coded path); restore it with git checkout after running on other sets (fix at G7 tidy).
- S162: bench/g5_rows_key2.py also writes results/g5_events_s145/key2_rows.md (hard-coded path) on every run: redirect stdout to the flight dir and `git checkout` that file after use, or fix the path when next touched.
- S163: never start a docker job (post-processing, probe, key2) while a gate batch is flying: one key2 container made two 60-89 ms sim holes and a hover flip (results/g2_freeze_s160 README, yaw400_s1). Chain post-processing after the batch instead.
- S165: a G2 cell (rate or outer, --speed 4, serial) flies and scores in ~1 min wall for ~$0.03 of context; a sonnet model x-check over existing cell tables cost ~$0.35 in 11 calls. Prefer flying a missing cell to arguing about it.

- S243: a committed scorer change stopped a running chain (its chain_freeze.sha256 pins bench scripts). Rule: before editing any file under bench/, check no chain is running whose freeze file lists it; otherwise wait, or re-pin and resume deliberately. Cost: one stop and a resume agent.
- S260 cost: sonnet-high report-writing agents (LaTeX template + 2 chapters, 48 calls, 7 min) ~$1 each; three in parallel spent ~$3 of a $6 cap. Size PDF chapter agents at 2 per session.
- S523: a campaign pre-test needs one draw per injector class whose firmware path changed since the last campaign. The P16 G3 pre-test was one draw without telemetry loss; the batch (6 h) flew with a loss the new firmware could not see (simulated ESC type unset after a "DShot only" condition was added).

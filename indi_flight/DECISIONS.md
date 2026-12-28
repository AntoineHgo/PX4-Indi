# Decisions

Each entry: decision, alternatives, reason, what would overturn it. Owner decisions (F-, O-) are not re-opened by
the orchestrator; if one looks like the cause of a bad result, ask the owner (`QUESTIONS.md`).

## Owner decisions (from MISSION.md and review section 0, 2026-11-15)

- **F-1 No PID fallback.** INDI runs alone. Robustness is shown by measured margins (G2) and the robustness
  campaign (G3). An oscillation detector that logs and reports is allowed as an instrument only.
- **F-2 Every mode.** The INDI stack serves manual, acro, altitude, position, hold, mission, return, land,
  take-off, offboard and their failsafes. Offboard-only is not the end state.
- **F-3 Generic design, one reference airframe.** Architecture for any quadcopter with eRPM telemetry plus a short,
  justified requirements list. Development and gate evidence on one 5-inch quadcopter of about 600 g, simulated
  from sourced data (stage 1). Other airframes (x500, ~1 kg, >5 kg) flown once at the end as an outlook (G6).
- **F-4 Archive.** `indi_project/` is never modified. Corrections go to `results/errata.md` and the new report.
- **F-5 PID is a reference, never a pass condition.** No gate is a ratio to PID.
- **F-6 The outer loop replaces `mc_pos_control`**, started instead of it by parameter, serving every mode it serves.
- **O-5** Actuator state from measured rotor speed, modelled fallback when telemetry is missing.
- **O-6** Inversion on u = omega^2.
- **O-11** Separate modules behind Kconfig, started from `rc.mc_apps` by parameter; `mc_rate_control`,
  `mc_att_control`, `mc_pos_control`, `control_allocator`, the control-allocation library and commander at zero
  diff against `main`.
- **O-12** Prune bad candidates early, abort bad runs.
- **O-13** A scenario is flown once with the reference controller before it enters a validation set.
- **Identified, never tuned:** physical parameters come from identification.

## Orchestrator decisions

Open, to be written before code (MISSION "Decisions that are yours"):
1. Outer-loop architecture (design project, `design/outer_loop_*`, owner confirmation before stage 5).
2. Steady command/output gap remedy per loop (also absorbs battery sag).
3. Identification concept on an unknown airframe, and behaviour before identification (owner question).
4. Airframe-independent defaults.
5. Yaw from measured rotor acceleration (after the simulator rotor inertia fix).
6. Filter matching at real rates.

### D-1 Reference airframe is a new gz model, not a re-parametrised x500 (2026-11-15)
- Alternatives: scale the x500 SDF parameters in place; use an existing PX4 small-quad model if one fits.
- Reason: every gate result is on this airframe; a separate model with its own sourced values table keeps the
  x500 untouched for the G6 outlook and makes each value traceable.
- Overturn: if an existing PX4 gz model already matches the 5-inch class within 20 % on every value of the table.

### D-2 Reference-airframe model lives in `indi_flight/sim/models/`, served via `PX4_GZ_MODELS` (2026-11-15)
- Alternatives: add it to `Tools/simulation/gz/models` (a submodule: PX4-gazebo-models, a change there is an
  upstream PR to another repo); generate it per run from x500 (the archive's `model_variant.py` approach).
- Reason: no submodule diff, versioned with the evidence, and the runner already overrides `PX4_GZ_MODELS` per run.
  A SITL airframe file (`ROMFS/.../init.d-posix/airframes/4xxx_gz_<name>`) is still needed to start it; it carries
  the `CA_*` geometry and is part of the firmware-side branch only if it is offered upstream (decide at stage 7).
- Overturn: if the overlay path breaks model resolution for nested includes, or upstream later wants the model.

### D-3 Reference-airframe simulation values after the second key (2026-11-15, session 2)
- Values: those of `design/ref_airframe_data.md` with the corrections of `design/ref_airframe_check.md`:
  maxRotVelocity 2700 (14.8 V loaded; battery sag is a later scale on it); rollingMomentCoefficient 5e-8
  (inertia-scaled from x500, keeps the effect at x500 relative size); rotor link izz 5e-5 (= 10 x J_r 5e-6, compensates
  rotorVelocitySlowdownSim 10 so the reaction torque is the physical J_r dw/dt), ixx=iyy 2.5e-5, subtracted from
  base_link; legs and collision box resized to a 5-inch frame; `SIM_GZ_EC_MIN` 0, `THR_MDL_FAC` 1 (exact
  linearisation since w = w_max s), `MPC_THR_HOVER` ~0.13.
- Alternatives: keep x500 rolling moment 1e-6 (20x larger relative disturbance); slowdown 1 (rejected: 446 Hz joint
  speed aliases at a 4 ms physics step); EC_MIN 150 or 600 (idle thrust 36 % of weight at 600, an ESC property the
  INDI loop sees only through telemetry; idle is added later as a plant variant if needed).
- Overturn: a gz run showing the rotor reaction torque does not scale as izz x d(w/10)/dt (sign or size), or J_r
  sources disagreeing by more than 2x once the web re-check is done (J_r is ASSUMED today).


# Index of decisions from D-start-fallback on (full text: DECISIONS_ARCHIVE.md, grep the id; "## D-OWNER-Qnn" lines are read by plan.py)

## D-start-fallback (session 12, from review r3 R3-8)  [archive]
## D-G1.6 (session 13): determinism criterion  [archive]
## D-outer-arch (session 13): architecture A confirmed by the owner (Q1), plus A18 flatness feed-forward  [archive]
## D-G1.6-speed (session 14): batch speed factor = 4  [archive]
## D-SIM-STEP (session 15): one physics step for every run, 1.25 ms, IMU 800 Hz  [archive]
## D-SCHED (session 23): G1.6(a) remedy = sim-time scenario player inside PX4 (sim-only module)  [archive]
## D-A17 Commander loop phase: start gz paused, unpause after PX4 start-up (S25, 2026-11-16)  [archive]
## D-A14 Sim baro consistent with the world altitude (S28, 2026-11-16)  [archive]
## D-EFFORT-BW Motor effort metric at a fixed bandwidth (S29, 2026-11-16)  [archive]
## D-RATE267 (S35): G2 "250 Hz reported" is flown at 266.7 Hz  [archive]
## D-G2-BREAK (S36): INDI rate-loop margins are measured at the torque-setpoint break  [archive]
## D-G2-INJ (S39): M3a excitation is generated inside `mc_indi_rate_control`, bench parameters, off by default  [archive]
## D-G1-DERIVE (S45): rate-loop G1 is derived from airframe data, never regressed from a closed-loop log (provisional, part of decisions 3 and 4)  [archive]
## D-G2Y-DERIVE (S47): yaw spin-up term G2_Y derived from rotor inertia, not left at 0  [archive]
## D-RATE-LEAD (S48, PROPOSED for stage 3, not implemented): rate-prediction lead in the INDI rate law  [archive]
## D-G1.7 Provenance check (S50, 2026-11-17, from owner answer Q4)  [archive]
## D-YAW-INV (S54, IMPLEMENTED S56): yaw inversion consistent with the actuator lag  [archive]
## D-G2-DEFER (S57): rate-loop margin table stops at anchors until the stage-6 freeze  [archive]
## D-G2-OUTER-DEFER (S58): outer-loop break measurements wait for stage-5 code  [archive]
## D-S3-LANDED (S58): landed vs maybe_landed in the INDI rate law (stage-3 item 1)  [archive]
## D-S3-FROZEN (S58): frozen rotor-speed detection (stage-3 item 4)  [archive]
## D-S3-SPTO (S58): rate-setpoint timeout (stage-3 item 3, coded later)  [archive]
## D-S5-SLICE (S60): stage-5 hover slice scope, parameter name, archive pointer  [archive]
## D-S3-ATT-STEP (S61): attitude step overshoot under INDI -> rate-setpoint lead (owner note N1 B)  [archive]
## D-GAP (S70, PROPOSED; S71 opus r1 BLOCKING `design/dgap_review_r1.md`, amended below; sonnet r2 `design/dgap_review_r2.md` OPEN on wording, fixed S ...  [archive]
## D-RATE-BLD (S73, ACCEPTED S79; precondition 2 settled S75 by D-RATE-BLD-EDGE): decision 2 for the rate loop = the existing complementary blend, ON  ...  [archive]
## D-RATE-BLD-EDGE (S75, DECIDED): rate blend restarts at the instantaneous gap; D-GAP keeps its freeze  [archive]
## D-G2-PINJ (S82): outer-loop break injected at the INDI stage input, bench parameters MC_INDI_PINJ_*, off by default  [archive]
## D-HOLE-EXCESS (S88): log-hole limit per topic, as excess over the nominal period (tool-spec fix, G1/G2 evidence)  [archive]
## D-HOLE-FREEZE (S89)  [archive]
## D-GATES-G3G8 (S94)  [archive]
## D-ALTCTL-Z (S97): INDI serves climb-rate-only modes (ALTCTL) on the vertical axis only  [archive]
## D-G7-HARNESS (S98): module-level tests of mc_indi_pos_control via extracted pure helpers, SITL for wiring  [archive]
## D-G3-SAMPLER (S108)  [archive]
## D-G3-SAMPLER-K108 (S109): resolution of K108 MAJOR findings  [archive]
## D-G3-STICK-FACTORS (S117)  [archive]
## D-G3-STICK-PILOT (S117; implemented S118 880a83c63b; pre-test T118 PASSED S119, decided)  [archive]
## D-IDENT (S119 proposed, S120 DECIDED: owner Q6 answer B): identification concept (decision 3) and default set (decision 4)  [archive]
## D-IDENT-J (S125): Hansen J is a reported diagnostic, not an acceptance gate of the ident fit  [archive]
## D-IDENT-STOP (S126, from RC126): identification frozen until stage 5 has multi-mode code  [archive]
## D-DEFAULTS-FW (S128): firmware defaults and ident-status gate (implements D-IDENT "full gains gated by an ident-status parameter")  [archive]
## D-STAGE-STALE (S130, F-1, closes the in-flight bypass of g5_build_list.md section 0)  [archive]
## D-HANDOVER (S132, closes the cause of A-45): bumpless transfer of a_ref at bypass -> INDI  [archive]
## D-F7-GROUND (S134, F-7): INDI law from arming; ground and ramp handled by the modelled specific force  [archive]
## D-KY (S137, decision 4, fixes the G5.1 acro yaw failure): default MC_INDI_K_Y 10 -> 20 rad/s  [archive]
## D-A18-REOPEN (S140, 2026-11-20): G5.5 trajectory failure re-opens A18 (flatness jerk feed-forward)  [archive]
## D-A18-SOURCE (S143, 2026-11-20): G5.5 residual lag re-opens the A18 feed-forward model (drag), not the jerk source  [archive]
## D-GAP-G510 (S150, 2026-11-21): G5.10 altitude-loss failure re-opens D-GAP (blend TB and bound), not the test  [archive]
## D-PREFREEZE-R1 (S153, 2026-11-21): disposition of review r1 F2-F8 (design/prefreeze_r1_stage5.md)  [archive]
## D-PREFREEZE-R2 (S154, 2026-11-21): disposition of review r2 (design/prefreeze_r2_stage3.md, opus, ACCEPT WITH FIXES)  [archive]
## D-PREFREEZE-R3 (S155, 2026-11-21): disposition of review r3 (design/prefreeze_r3_parity.md, sonnet checklist)  [archive]
## D-FREEZE-6 (S155, 2026-11-21): stage-6 freeze definition  [archive]
## D-VIB-HOOK (S155, 2026-11-21, fixes A-49 before the G5 re-fly; implement S156, key2)  [archive]
## D-NOISE-PROF (S156, 2026-11-21): G4 profile values after key2 (design/noise_profiles_key2.md)  [archive]
## D-T10-RESET (S161, 2026-11-21): estimator reset clears only the jerk history  [archive]
## D-G3-SPAN (S171, 2026-11-21): span of G3 item 2 "whole flight" (closes A-55)  [archive]
## D-JFF-SOURCE (S171, 2026-11-21): jerk feed-forward source (A-56). DECIDED, code next session  [archive]
## D-JFF-OFFB (S172, 2026-11-21): rate feed-forward in offboard only (re-opens D-A18 scope; A-56)  [archive]
## D-OWNER-Q8-Q15 (S175, 2026-11-21): owner-approved test-defect fixes after first test  [archive]
## D-JFF-KEEP (S175, 2026-11-21): keep post-freeze commits 20b4a41b22 and aa4fd2654a (owner request)  [archive]
## D-OFFB-POSVEL (S176, 2026-11-21): INDI module owns its xy pos/vel gains (G5.5, Q11 B)  [archive]
## D-FREEZE-7 (S177, 2026-11-21): freeze-7 declared (Q11 B code complete)  [archive]
## D-G4-STEPBACK (S179, 2026-11-21): G4 chatter at freeze-7, decisions under the two lines; re-open  [archive]
## D-OWNER-Q17-Q18 (S180, 2026-11-21): owner-approved test-definition fixes  [archive]
## D-FREEZE-8 (S181, 2026-11-21): freeze-8 declared  [archive]
## D-G510-SAT-SETUP (S181, 2026-11-21): G5.10 SAT part reaches the scale before its 5 s window  [archive]
## D-XY-TRADE (S182, 2026-11-21): xy gains trade G2 inner spot margins against G5.5 tracking  [archive]
## D-XY-PICK (S183, 2026-11-21): MC_INDI_XY_VP default 3.6 -> 2.4 (XY_P 1.2 kept)  [archive]
## D-FREEZE-9 (S183, 2026-11-21): freeze-9 declared  [archive]
## D-OWNER-Q19 (S183, 2026-11-21): Q15 A skip on the G4 command-chatter check, with PID guard  [archive]
## D-G3-ZREF (S186): zero of truth height in G3 item 3  [archive]
## D-OWNER-Q20-Q22 (S187, 2026-11-21): owner answers to Q20, Q21, Q22 (test definitions, not re-opened)  [archive]
## D-FREEZE-9-GAP (S188, 2026-11-21): G5.1, G5.2, G5.7 re-fly at freeze-9 before the G5 verdict  [archive]
## D-AF-ALIAS (S189, 2026-11-21): outer-loop measured acceleration aliased by stage decimation (G3 cause)  [archive]
## D-G57-FF (S189, 2026-11-21): G5.7 cause shown on log = rate FF off outside offboard (aa4fd2654a)  [archive]
## D-OWNER-Q23 (S191, 2026-11-21): revert aa4fd2654a (rate FF in every mode again), owner answer B  [archive]
## D-FREEZE-10 (S192, 2026-11-21): freeze-10 declared (Q23 revert + D-AF-ALIAS)  [archive]
## D-G7-NUTTX-BUILD (S195): NuttX compile fix under FREEZE-10  [archive]
## D-G7-DEFAULTS (S195): what "firmware defaults are a validated configuration" means for INDI  [archive]
## D-G7-F-TEXT (S196): G7(f) checklist findings, text-only firmware edits under FREEZE-10  [archive]
## D-OWNER-Q24 (S197, 2026-11-22): G3 GNSS mismatch range +-50 ms, pre-test re-run plan  [archive]
## D-OWNER-Q25 (S197, 2026-11-22): G5.5 horizontal limit from trajectory speed and attitude time constant  [archive]
## D-F10-NEUTRAL (S200, 2026-11-22): F-10 clean-up is behaviour-neutral by construction and shown per unit  [archive]
## D-OWNER-Q27 (S208, 2026-11-22): identify ACT_TC first; S53 round-up rule overturned  [archive]
## D-ACTC-IDENT (S208): ACT_TC identified by an output-error per-motor fit on the existing multisine manoeuvre  [archive]
## D-G6-ITEM7-SET (S212, 2026-11-23): G6 item 7 flies the 60 corners un-identified: ID_OK 0, ACT_TC 0.05, no r  [archive]
## D-OWNER-Q31 (S218, 2026-11-23): draw-264 factor restoration with an escalation route  [archive]
## D-BINARY-GZFIX (S218, 2026-11-23): gate binary 903eae63 = FREEZE-10 sources + GZBridge parameter fix  [archive]
## D-OWNER-Q30 (S214, 2026-11-23): G3 item 3 on the written window, >= 20 s hold, last 10 s  [archive]
## D-OWNER-Q29 (S211, 2026-11-23): G3 re-fly 300 fail-fast; G6 item 7 corners only  [archive]
## D-OWNER-Q28 (S211, 2026-11-23): ACT_TC rule A and G3 controller-ACT_TC box r [0.88, 1.02] x tau_mean  [archive]
## D-ACTC-RULE (S209, accepted S211 by D-OWNER-Q28): ACT_TC = identified tau_sym, G3 box r x tau_mean, r [0.88, 1.02]  [archive]
## D-RATE-BLD-2 (S223, PROPOSED; re-opens D-RATE-BLD under D-OWNER-Q31): rate-loop gap remover after the draw-264 LOC  [archive]
## D-OWNER-Q32 (S226, 2026-11-25): bounded re-freeze of the rate-loop gap remover  [archive]
## D-G3-KEYS-S227 (S227): one reading of G3 items 2, 5, 6 for both keys (results/q30_tooling_s226/RECONCILE_S227.md)  [archive]
## D-OWNER-Q33 (2026-11-25): G3 item 5 on a static pre-event reference  [archive]
## D-RATE-BLD-2-C1 (S231): candidate (i) value and how step (c) is split  [archive]
## D-RATE-BLD-2-C2 (S232): candidate (i) misses the pass line; (ii)/(iii) solver brief fixed  [archive]
## D-RATE-BLD-2-C3 (S236): candidate (iii) bounded rate integrator misses the pass line; route B  [archive]
## D-OWNER-Q34-Q35 (S243, 2026-11-26): G3 final NOT PASSED; item 5 "A and B"; item 4 PID guard  [archive]
## D-ID-OK-LIMIT (S246, 2026-11-26): un-identified start is a reported limit, not refuse-to-arm (closes STATE action 4)  [archive]
## D-F10-PUBLIC-NAMES (S248): public names flagged by the whole-branch F-10 review  [archive]
## D-F10-NEUTRAL-S249 (S249): public-name and comment fixes invalidate no gate row  [archive]
## D-F10-NEUTRAL-S251 (S251, 2026-11-27): esc_status and sp_source helper extraction invalidates no gate row  [archive]
## D-OWNER-Q36 (S258, 2026-11-27): R1 enforced, INDI blocks arming without fresh eRPM on every motor  [archive]
## D-OWNER-Q37 (S259, 2026-11-27): INDI also refuses arming while its measured path is disabled  [archive]
## D-OWNER-PDF (S260, 2026-11-28): professional PDF report, LaTeX on the host  [archive]
## D-PR1-REFACTOR (S271, 2026-12-02): owner-review refactor of PR #1 (owner Q38, plan 7355967856)  [archive]
## D-OWNER-Q39 (S278, 2026-12-03): INDI-mode design note and gate table accepted, N3 hold at the stale point  [archive]
## D-ALLOC-CLAMP (S280, 2026-12-03): measured motor state clamped to [0, 1] before allocation  [archive]
## D-MODE-SETPOINTS (S288, 2026-12-04): INDI mode requests offboard setpoints  [archive]
## D-OWNER-Q40 (S291, 2026-12-04): retest option B with harsher wind; N1 tilt jump (a); PRs now  [archive]
## D-N4-TILT (S293, 2026-12-04): N4 exit tilt uses the same truth-tilt step as N1  [archive]
## D-G2ACC-EST (S294, 2026-12-04): G2 acceleration cell estimates L with the measured acceleration  [archive]
## D-G52-SP (S299, 2026-12-04): G5.2 step = velocity plus its position integral, then hold  [archive]
## D-OWNER-Q41 (S302, 2026-12-04): N2 frozen case = frozen while the motor commands vary  [archive]
## D-OWNER-Q42 (S302, 2026-12-04): G2 acceleration cell z NOT PASSED as written; artefact check first  [archive]
## D-OWNER-Q43 (S302, 2026-12-04) and D-OWNER-Q44: one shaped setpoint for G5.2 and G5.3M  [archive]
## D-OWNER-Q44 (S302, 2026-12-04): see D-OWNER-Q43 (shared shaping)  [archive]
## D-OWNER-Q45 (S302, 2026-12-04): kill and disarm handling in mc_indi_control  [archive]
## D-OWNER-Q46 (S309, 2026-12-04): G5.2 / G5.3M shaped setpoint gets acceleration feed-forward  [archive]
## D-OWNER-Q47 (S309, 2026-12-04): G5.8 link row reference instrument fixed, definition kept  [archive]
## D-OWNER-Q48 (S310, 2026-12-04): G5.8 link reference = gcs_connection_lost rise  [archive]
## D-THRMIN-5IN (S315): INDI thrust floor of the reference airframe = its MPC_THR_MIN (0.05)  [archive]
## D-THRHOV-5IN (S318): INDI hover thrust of the reference airframe = its MPC_THR_HOVER (0.137)  [archive]
## D-OWNER-Q49 (S334, 2026-12-05): G5.11 xy re-flown with a persistent EKF reset  [archive]
## D-OWNER-Q50 (S334, 2026-12-05): re-fly every P6 INDI row flown with MC_INDI_THR_HOV 0.5  [archive]
## D-AUTO-B-G2ACCELZ (S334): G2.ACCEL z coherence rule applied as written (owner directive 2026-12-05, rule B (i), Q51 A)  [archive]
## D-AUTO-A-G4CHATTER (S334): G4 command chatter cruise NOT PASSED (owner directive 2026-12-05 item 6, Q52 A)  [archive]
## D-AUTO-B-G57 (S334): G5.7 INDI edges scored with the N1 truth-tilt jump (owner directive 2026-12-05, rule B (ii)+(iii), Q53 A)  [archive]
## D-AUTO-A-G2RATE (S334): G2.RATE roll/pitch PM below 45 deg in both stacks (owner directive 2026-12-05, rule A, Q54 A)  [archive]
## D-OWNER-ACTC-TUNE (S335): ACT_TC fix, then K_R/K_P 7.0 for roll/pitch margins (owner directive 2026-12-05 evening)  [archive]
## D-FREEZE-S335: new freeze for the P6 re-fly (owner directive 2026-12-05 evening, item 1) [SUSPENDED S336, see D-OWNER-K-RESPONSIVE]  [archive]
## D-OWNER-K-RESPONSIVE (S336): highest K meeting PM 45, tracking pre-test before the freeze (owner 2026-12-05 13:10)  [archive]
## D-AUTO-B-G2RATEYAW (S336): G2.RATE yaw loop break at Ue (owner directive 2026-12-05 rule B (i), A-69)  [archive]
## D-AUTO-C-G2RATECOH (S337): G2.RATE coherence rule applied as written (owner directive 2026-12-05, rule C per D-AUTO-B-G2ACCELZ)  [archive]
## D-REFLY-PROVISIONAL (S338): fly the frozen re-fly chain on the K 8.5 candidate before Q55 is answered  [archive]
## D-AUTO-B-HOLEREPORT (S338): hole_report.py numpy-2 uint8 crash (owner directive 2026-12-05, rule B (i))  [archive]
## D-FREEZE-K85 (S340, 2026-12-05): freeze declared at K_R = K_P 8.5 (owner Q55 answer)  [archive]
## D-G57-POSTB (S340): G5.7 re-flown with the shipped MC_INDI_POS_TB  [archive]
## D-Q49-FALLBACK-B (S342, 2026-12-05): G5.11 xy closed FAILED as written (D-OWNER-Q49 fallback B)  [archive]
## D-AUTO-B-G2STEPYAW (S343, 2026-12-05): yaw step scored from trajectory_setpoint (owner directive 2026-12-05, rule B (ii))  [archive]
## D-G3P6-PRE (S344, 2026-12-05): P6 G3 tooling and pre-test set  [archive]
## D-AUTO-B-G3EXIT (S345, 2026-12-05, owner directive 2026-12-05 rule B (iii))  [archive]
## D-AUTO-C-G3ITEM2 (S346, 2026-12-05, owner directive 2026-12-05 rule C, per D-OWNER-Q34-Q35)  [archive]
## D-OWNER-Q56 / D-OWNER-Q57 (S347, 2026-12-06): one unfreeze for two firmware fixes  [archive]
## D-Q56-ENTRY (S347, 2026-12-06): jerk-limited acceleration demand after mode entry  [archive]
## D-Q57-GAP (S347, 2026-12-06): per-motor command gain estimate in IndiAllocator (Q57 step 2)  [archive]
## D-Q56-ENTRY-DEFAULT (S347, 2026-12-06): MC_INDI_ENT_JERK default 30 m/s^3 kept  [archive]
## D-GAIN-TC-DEFAULT (S361)  [archive]
## D-AUTO-C-G4AGREE (S369): REFLY2 G4 key agreement judged as in S337 (rule C, precedent)  [archive]
## D-AUTO-A-G52 (S372): G5.2 s1 x settle fails in both stacks, rule A (owner directive 2026-12-05 item 1)  [archive]
## D-OWNER-G4CHATTER (S379): G4 cruise chatter PASSED with a stated limit (owner directive 2026-12-06 evening item 2)  [archive]
## D-G3P6-SEED (S387, 2026-12-07): B150 master seed 20261207  [archive]
## D-G510-COVER (S388): G5.10 saturation coverage under option B  [archive]
## D-AUTO-B-G3NAVSKIP (S395, 2026-12-07, owner directive 2026-12-05 rule B (i))  [archive]
## D-AUTO-C-G3ITEM2KEYS (S395, 2026-12-07, owner directive 2026-12-05 rule C)  [archive]
## D-AUTO-C-N4HOLES (S397, 2026-12-07, owner directive 2026-12-05 rule C)  [archive]

## D-OWNER-Q58 (S403, 2026-12-09): step 2 order, owner answer A amended
Freeze D-FREEZE-0986b4b7 lifted for tuning (directive 2026-12-08 step 2). Order of work:
1. Settle G2.ACCEL PM 31 vs ~59 deg first; 31 deg is taken as real until shown otherwise. Suspect: the lemniscate plant
   (gain 0.91/0.97, delay 25-38 ms) was seen through the jerk->rate ff, which is built from the ff part of a_c only;
   feedback content sees the full tilt lag (~0.2 s). Check by identifying G on the feedback part and/or a ~0.2 s
   attitude-lag model reproducing the break point. No model-based gain before this is reported (P8.2.a).
2. z fix: collective c = projection of t_c on the measured thrust axis (c = -t_c . z_b, NED), replacing c = |t_c|.
   Unit-tested with a break check, two keys. Claim only what step and disturbance flights show (P8.2.b).
3. Attitude P (with rate ff / blend settings) joins the step 2 gain set, same 3-5x separation and margin rule (P8.2.d).
4. x 91 % cause search: one bounded session (P8.2.c).
5. Feed-forward lead/gain compensation (option B) only as fallback, stated as a tuned plant correction.
Rest (PID via mc_autotune_attitude_control, budgets, comparison set, step 5) as the directive.
Overturned by: the owner.

## D-TUNE-E2-SETB (S407, 2026-12-10): xy outer gain set B picked for the training set
Choice: set B (MC_INDI_ROLL_P = PITCH_P 10, XY_P 0.6, XY_VP 2.4). Evidence design/tuning/TUNING_RESULTS.md e2: both sets
PM 48.5-51.5 deg on all cells (frozen 30.5-33.9), B crossover 0.38-0.41 vs A 0.30-0.34 Hz, GM 8.9 vs 10.2 dB.
Alternatives: A (more GM/DM, slower), keep frozen gains (PM < 45). Reason: same PM, more bandwidth; owner preference
for responsiveness (D-OWNER-K-RESPONSIVE, rule C). Overturned by: B failing the e3 training set or the e4 +-20 %
sensitivity (PM < 45 or a cliff) -> set A.

# Current freeze, full text (kept live)

## D-FREEZE-0986b4b7 (S385, 2026-12-06): new freeze after the Q56/Q57 re-fly (D-OWNER-Q56, D-OWNER-Q57 item 3)
Binary: pr/indi-control f360337378, SITL sha256 0986b4b7 (K_R=K_P 8.5, ACT_TC 0.033, W_MAX 2700, THR_HOV 0.137, entry
demand rate limit, allocator gain remover MC_INDI_GAIN_TC 0.2). Supersedes D-FREEZE-K85. Hashes:
results/p6_refly2/chain_freeze.sha256. Flown = shipped on all 16 follow-up logs plus the first re-fly log
(results/p6_refly2/FREEZE_CHECK.md, DEFAULTS_DIFF.md; only MC_INDI_EN allowed; the yaml-vs-g5_freeze_s157 lines of the
script are the v1 reference set, not a flight mismatch). REFLY2 verdicts on this binary: RATE PASS 15/15, G4 PASS,
ACCEL FAILED (xy PM 30.5-32.8), STEP FAILED (STEP_RP 6/6 never settle, YAW PASS), G5A FAILED (G5.2 s1, rule A), G5B
FAILED (G5.11 xy, D-Q49-FALLBACK-B), N1 PASS 3/3. These REFLY2 leaves supersede the s337 evidence of the P6.G* rows for
v2. No firmware change is pending (none of the failed rows has a log-shown fix). Next: P6.G3.B150 and P6.G3.PID60 on
this binary. Overturned by: a gate failure with a cause shown on a log that needs a firmware fix.

## D-TUNE-E4-Q59 (S412, 2026-12-10): D-TUNE-E2-SETB overturn condition met, not applied; owner asked (Q59)
e3 (vel-step settle regression) and e4 (attitude-loop model PM 42 at att P +20 %) meet the overturn condition of
D-TUNE-E2-SETB ("-> set A"). Not applied: set A has the same XY_P 0.6 (suspected settle cause; e1 settle 1.09 s, worse)
and lower att P, which lowers the xy PM at -20 % (SENS_MARGINS.md). The step-2 flight budget is used and the +-20 %
margin target is not met by any tested set: per D-OWNER-Q58 step 2d this goes to the owner (Q59, recommendation att P 9).
Overturned by: the owner answer.

## D-P83-RATE-MARGIN (S413, 2026-12-10): PID rate loop tuned to the margin targets, not by autotune
mc_autotune_attitude_control never started in SITL: 4 flights (results/p83a_pid_rate/README.md); the module is
alive and receives command 220, but Run() never executes, cause not found. Directive 2026-12-08 step 3a allows
"autotune or the same margin targets". Chosen: rate/attitude gains from bench/pid_outer_model.py (P8.3.b) to
PM >= 45, GM >= 6, then confirmed by the s333 PID rate break-point cells (drive_pid.py, keyed scorer), seeds 1-3.
Alternatives: more autotune debugging (restart after arming, command with confirmation, debug build); a session
or more on tooling that no gate needs (F-9). The tuning method is reported as "model + measured margins".
Overturned by: a cheap shown cause of the autotune start failure, or measured rate margins that the model misses.

## D-P83-ATTP (S415, 2026-12-10): PID attitude P chosen like INDI's (highest value meeting the margins)
Pre-test (results/p83c_pid/LEMNISCATE_GAP.md): tuned PID lemniscate h_rms 0.644 m vs INDI 0.213 m; no clipping, no
harness unfairness; cause is structural (stock PositionControl ignores jerk ff; acceleration ff passes the attitude
loop at stock P 8, ~110 ms lag vs INDI ~30 ms). P8.3.b held MC_ROLL_P/PITCH_P at stock 8 (rate/att 5.5-5.9).
Chosen: re-select the PID outer set with att P free, highest round value keeping rate/att >= 3.3, PM >= 45 after the
measured model bias, GM >= 6 (same rule as D-OWNER-K-RESPONSIVE for INDI), so the reference gets equal care.
Alternatives: keep stock att P 8 (under-tuned reference, unfair to PID); add jerk ff (stock code change, forbidden).
Overturned by: the re-selected set failing the measured margins in P8.3.c, or the owner preferring stock att P.

## D-P83-Z (S416, 2026-12-10): re-tune the PID z loop instead of reporting it below target
Measured PID z break point (results/p83c_pid/GAPS.md) PM 42.2-42.8 deg < 45 at Z_P 1.2 / Z_VEL_P_ACC 5 (set kept
from stock in P8.3.b, model only). Directive step 3 asks the same targets for PID as INDI, and a shortfall is fixed by
tuning. Chosen: re-pick z gains from bench/pid_outer_model.py after measuring its z bias on these 3 cells, fly z s1-3,
re-check vel step and H1 if z moves them. Alternatives: report PID z below target (reference not tuned with equal
care); copy INDI z gains (different law, not comparable). Overturned by: no z set reaching PM 45 with GM 6 in the
model and the flights (then report it as a PID limit).

## D-OWNER-Q59 (S418, 2026-12-10): final INDI gain set att P 9 / XY_P 0.6 / XY_VP 2.4 (owner answer A)
Owner picked A over B (B's attitude loop is 44.0/42.5 deg after the model bias, below 45 at nominal gains) and C
(12-flight search not granted). Order: (1) no-flight diagnosis of the B vel-step stall (vx plateau ~91 % 0.5-0.8 s,
coincides with the 9-12 cm z dip; tilt/thrust coupling first suspect, unverified) and fix of the track_metrics
overshoot window (peak at ~4.9 s before step-down, both stacks; amendment reason iv); (2) ~6 confirming flights;
(3) <= 4 extra flights only if (1) names a cause and att P 9 still stalls; (4) freeze. Limits stated in the report:
+-20 % margin shortfall (structural), any remaining vel-step settle regression. Supersedes D-TUNE-E4-Q59.
Overturned by: the confirming flights showing att P 9 below PM 45 on a measured xy break point (then ask).

## D-DIAGDIFF-LOST (S418, 2026-12-10): S402 diagnostic diff lost with /tmp; fly the confirming set without it
The host /tmp was cleared (uptime since 2026-12-10 12:34): the worktree, its build and the uncommitted
IndiControlStatus diagnostic diff (extra fields, 400 Hz status; "not for merge") are gone. 46dc60edf1 survived in
the object store; local pr/indi-control now points to it. Chosen: rebuild from pr/indi-control as committed and fly
P8.2.f2 on it, which is also the code the freeze will deliver. The e-series logs (with the extra fields) stay
analysable. Alternatives: re-create the diff from memory (unreviewable, not the delivered code). Overturned by: a
confirming-flight scorer needing a lost field (then derive it from a logged topic in the bench, or ask).
- D-VSTEP-WINDOW (S419, per D-OWNER-Q59): vel-step overshoot window ends at the step-down edge, both stacks; GATES
  "Scorer fix 2026-12-10"; results/p82f1_vstep_diag. Overturn: second key finds the edge detection wrong.

## D-FREEZE-F = D-FREEZE-8bd32ce9 (S421, 2026-12-10): freeze gain set F (att P 9 / XY_P 0.6 / XY_VP 2.4) per D-OWNER-Q59 step 4
Step 3 (results/p82f3_vp_test, 4 flights): XY_VP 2.88 (+20 %) removes the vel-step plateau (t95 0.59 vs 1.18 s,
t90 0.33 vs 0.44 s) at overshoot 2.4-2.9 % (F 0.8-1.2), z dip 15 vs 11-13 cm, xy bp s2 PM 48.0 (F 49.0-49.6), GM 7.3
(F 8.6-8.8), crossover 0.46 Hz. Chosen: freeze F, the owner's pick. Reason: with F final, its +20 % sensitivity
point is now measured and holds margins (directive 2026-12-08 step 2c); with 2.88 final, the +20 % point (3.46)
extrapolates to GM ~6 dB, untested, and the flight budget of step 3 is spent. Plateau (vx 1.87 m/s 0.77-1.05 s,
structural: P-law tail + 1.1-1.3 deg attitude undershoot) and its measured remedy go to the report limits.
Alternatives: freeze 2.88 per the responsiveness precedent D-OWNER-K-RESPONSIVE (needs 2 more seeds and a 3.46
sensitivity point). Firmware: airframe 4040 defaults bc212d2c7f on pr/indi-control + pre-freeze MINOR closures;
binary sha in results/p82f3_freeze/README.md. Overturned by: the owner preferring 2.88 (digest line), or P8.5 G2
xy margins on 3 seeds below PM 45 / GM 6.

### D-P85-NOREUSE (S426): P8.5 re-flies every cell on the frozen binary
Gate rows of step 5 use only runs whose run.json/README states the freeze binary 7dd93a74 (INDI) or the tuned PID params
file, at the scenario parameters GATES states (e.g. the G2 xy Tp of the row). P8.2.f2 (binary 43fbe784), P8.3.c (c7a23bd9)
and Tp 20 xy cells are not reused as gate evidence; they stay tuning evidence. p84b logs (freeze binary, sha in README)
may be re-scored for G5.5 if P8.5.a shows the scorer runs on them. Alternative: reuse to save ~1 h CPU; rejected, the
binary mismatch would need its own equivalence proof (more tokens than the CPU saved). PID drivers that ignore
PID_PARAMS (drive_shaped.py, p6_g5_3h drive.py, p6_g5_5 drive.py, G4 driver) get PID_PARAMS support (bench change,
F-9: needed for the "both stacks" rows). Overturned by: a shown sha equivalence of 43fbe784 and 7dd93a74 builds.

### D-AMEND-G52-XYBAND (S428, 2026-12-11): G5.2 xy settle band = max(2 % of d, 0.10 m), decided before re-scoring
Applies directive 2026-12-08 "Rules for changing a test", known candidate G5.2 xy band. Reason (ii): the tuned PID fails
the 2 % x band in the same conditions (P8.5.a pre-test s1 x settle 6.0 s; P6 PID 4.30 s; limit 4 s). Reason (i)
(band at the hover-error level) to be shown by the pre-step calm hover xy truth error of the P8.5 G5.2 logs; P8.4
gust_hover18 pre-gust dh max 0.072/0.062 m was in 3 m/s wind, not calm, so it is supporting only. Same rule both stacks,
same as z (Q10 B). Overshoot and settle limits unchanged. Both keys report the old 2 %-of-d x settle beside the new one;
GATES "Owner amendment 2026-12-08 G5.2". Alternatives: keep 6 cm (fails both stacks, measures hover noise rather than
the step response); 2 % only with rule A (closes NOT PASSED without testing the step). Overturned by: the owner, or
calm pre-step hover xy error well below 0.06 m with PID passing the 2 % band on seeds 2-3 (then reason ii alone, flagged).

### D-AUTO-C-P85HOLES (S428): P8.5 G2.RATE hole-report FAILs are indi_control_status only (rule C, per D-AUTO-C-N4HOLES)
7/15 rate cells fail hole_report.py only on indi_control_status (one 281-748 ms gap at mode entry window); every GATES
topic passes (results/p85_g2/rate_holes_*.stdout). Same mechanism as D-AUTO-C-N4HOLES: G2.RATE margins 15/15 stand.
Overturned by: the owner, or a GATES-named topic over its hole limit in any P8.5 cell.
D-AMEND-G52-XYBAND, S428 update: reason (i) shown. Calm pre-step hover xy truth error (3 s before the step, INDI,
results/p85_g5_indi/SCORES.md) max 0.056/0.042/0.074 m, RMS 0.043/0.032/0.061 m: the 6 cm band is at hover-error
level. The amendment changes no INDI verdict (original-band x settle worst 0.63 s, limit 4 s).

### D-P85-STEPRP-NOAMEND (S429): no STEP_RP steady-gap amendment before P8.5.f
The known candidate (directive 2026-12-08, reason iv: steady gap is specific force vs kinematic acceleration under drag)
is not applied. On freeze 8bd32ce9 every cell fails on overshoot alone (15.8-17.0 % vs 5 %, both keys,
results/p85_g2/SCORES.md), so the amendment cannot change the verdict and the rule says decide only what is needed.
STEP_RP stays NOT PASSED as written. Overshoot rose from 4-5.5 % (P6 freeze) to ~16 % with gain set F: a tuning
shortfall, reported to the owner with the report v3 scope question (firmware change after freeze = still ask).
Overturned by: the owner, or an overshoot <= 5 % on a later freeze (then the gap question returns).

### D-AUTO-C-P85ACCELZ (S429): G2.ACCEL z s2 INVALID -> row NOT PASSED as written (rule C, per D-AUTO-B-G2ACCELZ)
z amp1.0 s2 fails the cross-check magnitude (2.34 vs 1.5 dB); its margins would pass. Same mechanism as the P6 s1/s3
cells under D-AUTO-B-G2ACCELZ (coherence/cross-check rule applied as written, not waived). Same seed re-fly is
deterministic, so no re-fly. G2.ACCEL z NOT PASSED as written (3/4 valid PASS). Overturned by: the owner.

### D-OWNER-STEPRP-SHAPED (S430, 2026-12-12): G2.STEP_RP on a jerk-limited step, post-result (owner directive item 1)
The raw Q55 step is replaced as pass test by a 4 m/s^3 jerk-limited ramp to a_sp, settle from ramp end against the
final value (GATES "Owner amendment 2026-12-12 G2.STEP_RP (post-result)"). Chosen after the P8.5 results by the owner;
the report says so. Orchestrator details: band = a_f +- 2 % |a_f|; t_re from the logged setpoint (tolerance 1e-3);
overshoot window from ramp start. Alternatives: Q61 Part 2 A/B (superseded). Overturned by: the owner only; a fail on
the new definition is NOT PASSED (no second redefinition).

### D-OWNER-G511-REMOVED (S430, 2026-12-12): G5.11 removed, xy and yaw (owner directive item 2)
Reason (iii) under D-Q49-FALLBACK-B; history kept in GATES. PLAN P6.G5.11 -> SKIPPED (removed by owner, not PASSED).
Overturned by: the owner.

### D-P91-STEPRP-VERDICT (S430, 2026-12-12): shaped G2.STEP_RP NOT PASSED on overshoot
0/6 at jerk 4, overshoot 14.9-25.0 % both keys (agree 0.01 pp). Settle key disagreement (A-75) does not decide it.
Per the directive no second redefinition; no firmware change (freeze stays). Overturned by: the owner.

### D-OWNER-Q60 (S432, 2026-12-12): report v3 = results-first rewrite (option B)
Around the INDI vs tuned-PID comparison, ~5 sessions, v2 review economy (one tech reviewer, one fix pass, targeted
re-check of BLOCKER/MAJOR). Written after the G3 re-fly verdict (Q62) and the Q61 Part 1 re-score; no DONE between.

### D-OWNER-Q61 (S432, 2026-12-12): G2.ACCEL z cross-check to the GATES text (Part 1 A); no unfreeze
Scorer: PM within 10 deg and GM within 3 dB; a per-bin breach is reported and explained in ANOMALIES.md before the
cell counts (not INVALID). Re-score P8.5 z logs both stacks (P6 z as history), no flight; code review = second key;
GATES "Owner amendment Q61 G2.ACCEL z" with original criterion and result beside. Part 2 superseded (P9.1).

### D-OWNER-Q62 (S432, 2026-12-12): G3 checkpoint, recommended set plus F4, item 4 A
Fixes on pr/indi-control, set F gains unchanged, each with break-checked unit tests and a second key, then one new
freeze: F1 stale rpm -> modelled state for that motor at once; F2 re-entry after a recent exit keeps motor gains and
rate trim, entry refused above a tilt/rate bound; F3 one bounded session tracing the INDI-only 2 Hz roll/pitch mode,
then structural fix (no K change) or stated limit; F4 motor-gain learning-rate change, effect measured on the 5-1
draws, stated limit if they still fail; F5 slow xy offset estimate in the position loop (all position-mode rows
re-flown). Amendments T1 (item 2 window), T2 (item 5 B drops q_d for INDI), T3 (item 2 key grid phase), same criterion
both stacks, re-scored from logs. Item 4 A: no amendment, PID on counted item-4 draws >= 60, Q35 C guard as written.
Re-fly: G3 B150 full (master seed 20261207) + PID60 + PID item-4 draws; rows passed on 8bd32ce9 per the directive's
three-part rule. The G3 verdict stands as flown, no further redefinition. Then report v3. Overturned by: the owner.

### D-P94-G2ACCELZ-VERDICT (S432, 2026-12-12): G2.ACCEL z PASSED on the Q61 amendment
P8.5 logs re-scored (results/p94_g2accelz/SCORES.md, scorer 39ce3f13c2, key 2 1dfe6dca80): INDI 4/4 (PM 59.5-61.6 deg,
GM >= 16.2 dB, DM >= 238 ms); tuned PID 3/3 reported. Per-bin breaches (INDI s2 0.30 Hz, P6 s2, PID s3) explained from
coherence/bin position in SCORES.md. Original result kept in GATES (3/4, NOT PASSED as written). Overturned by: owner.

### D-P95-F2-DESIGN (S433, 2026-12-12): F2 re-entry keeps learned motor gains and rate trim; tilt/rate entry bound
Per D-OWNER-Q62 F2 (draws 58, 140: LOC 0.3-0.7 s after re-entry with gains reset to 1 and trim 0, 140 entered at 25 deg).
(a) Keep: on exit the module stores the allocator per-motor gains and the rate-loop trim with the exit time; an entry
while still armed and within 10 s of that exit restores them instead of resetGain/zero trim. A disarm, or an exit older
than 10 s, resets as before. Alternatives: keep for the whole armed period (simpler, but a stale learned set after a
long stock segment is not re-validated), latch the mode off after an rpm-loss exit until reselection (changes the
commander-facing behaviour, not asked). (b) Bound: entry is refused (arming-check not ready) when truth-free estimates
give tilt > 20 deg or |body rate| > 1 rad/s; above normal hover/cruise entry, below the 25 deg / high-rate entries seen.
Constants, no new parameter (F-9). Set F gains unchanged. F1 key-2 MINORs (recursive blend vs stated linear 100 ms
ramp, unpinned implausible mapping and gain-during-blend) closed in the same coding pass, separate commits.
Overturned by: the F2 fix probe (draws 58, 140) still LOC after re-entry, or a G5 in-motion switch refused by the bound.

### D-P95-F3 (S433, 2026-12-12): 2 Hz roll/pitch mode, trace session done, no confirmed path
Bounded session per D-OWNER-Q62 F3 (results/p95_f3/TRACE.md): hover-only coning at 1.66-2.25 Hz, 7-11 dps, roll/pitch
equal and 90 deg apart, damping ~0.04, INDI-only (PID 0.1-1.8 dps); every chain signal coherent, no saturation, stale
rpm or gain-learning oscillation; no shared plant factor beyond a weak mass/G1 ranking. Suspect [I, low confidence]:
accel loop t_c = t_f + (a_c - a_f) filters/delays a_f but not t_f (lead on tilt rate); its linear model gives peaking
at 1.0-1.5 Hz, not an undamped 2 Hz mode. Freeze rule forbids a change on a hypothesis: no firmware change. One fix
probe is allowed (draw 104 plant, hover, t_f through the a_f filter and delay, built on top of F2): if the line drops
by >= 5x it becomes the F3 fix (unit test, second key); else the mode is a stated limit for G3 item 2.
Alternatives: stated limit now (cheaper, leaves a plausible cause untested); deeper tracing (bound spent).
Overturned by: the probe result.
Outcome (S436, results/p95_f3/PROBE.md): t_f through the a_f filter and delay lowers the 2 Hz line 1.08x (q) / 1.09x (p),
far from 5x: hypothesis rejected, the mode is a stated limit for G3 item 2; probe branch probe/f3-tf never merged.

### D-P95-M1 (S435, 2026-12-12): readiness offers the mode only when enterMode would succeed (F2 key 2 M1)
F2 key 2 (results/p95_f2/F2_KEY2.md M1, m3, m4): enterMode can return false after the commander has switched (rotor
speed invalid, geometry invalid, stale acceleration/attitude, invalid xy/z/v_xy/v_z, non-finite omega), leaving the
mode selected with no actuator output. Fix under D-OWNER-Q62 F2 scope (entry refusal moved to readiness): (a) one
shared predicate used by enterMode and by readiness while inactive, so the commander is never offered a mode that
cannot start; (b) while selected but not running for more than 100 ms (the existing rotor-loss window), report not
ready so the commander leaves the mode, as for rotor loss. Alternatives: stated limit only (leaves a no-output path in
a safety-critical mode); enter with partial estimates (weakens the entry contract). Set F gains unchanged; unit tests
break-checked; second key. Overturned by: a G5 in-motion switch or take-off entry refused by the shared predicate.

### D-P95-F5-DESIGN (S435, 2026-12-12): F5 slow xy offset estimate = clamped velocity-error integral
Per D-OWNER-Q62 F5 (5-2 draws 18, 100, 113: 0.5-0.8 m xy offset held 10 s; IndiPositionLoop has no xy integral by
design; PID recovers to 0.12 m with MPC_XY_VEL_I_ACC). Scheme: an integral of the horizontal velocity error added to
the acceleration setpoint, as the stock velocity loop does, so reviewers recognise it. Gain: one new parameter whose
default puts the integral zero about a decade below the measured xy velocity-loop crossover (PM cost <= ~6 deg; with
the set F velocity gain this is ~0.5 1/s^2, close to the stock I/P ratio 0.4/1.8). Clamped (acceleration magnitude,
<= 1 m/s^2 ~ 6 deg tilt), frozen while the acceleration setpoint is limited (anti-windup), reset when landed or disarmed,
kept over a short stock exit like the F2 motor gains. z unchanged (collective blend). Set F gains unchanged.
Alternatives: position-error integral (slower, less standard); drag/offset observer from measured specific force
(more code, the accel loop already rejects force disturbances, the gap is downstream); stated limit (owner chose fix).
Overturned by: G2 velocity/position re-fly PM < 45 deg, or 5-2 draws still out of band on the F5 binary.
Outcome (S436, results/p95_f5/PROBE.md): key 2 AGREES WITH MINORS, merged 51552f0957; probe: 5-2 draws still out of band
(max 0.51/0.69/0.55 m vs 0.3), lower peaks, item 2 new fails on 100/113. Overturn condition met: diagnose on the probe
logs (integral frozen by allocator saturation under a weak motor? too slow?) before any second change (P9.5.F5d).

### D-P95-F5D (S437, 2026-12-12): F5 probe diagnosis, clamp raise, 5-2 group re-read as onset peak
Evidence: results/p95_f5/DIAG.md (bench/f5_diag.py, self-tested). The xy integral is not frozen (no freeze condition
fires, allocator never saturated) and decays at the designed ~0.2 1/s. It reaches its 1.0 m/s^2 clamp on draws 100
(5.5 s) and 113 (7.6 s): held demand 1.04/1.42/1.23 m/s^2 leaves a floor 0.02/0.30/0.16 m. PROBE.md "never back in band"
misread the scorer: t_recover_s 0.001 (in band at the event instant), so part A's quiet window holds the onset peak
(0.51/0.69/0.55 m at 2.4-2.8 s), where the integral is only 0.4-0.7 m/s^2. Group 5-2 is therefore an onset-peak failure
like 5-1, plus the clamp floor on 100. Item 2 new fails on 100/113 are the known 2 Hz mode (also where integral ~0).
Decision: (1) raise the F5 clamp to 2.0 m/s^2 (~11 deg tilt), gain unchanged: cause shown on draw 100, small, in F5's
approved scope, no set F gain touched; probe draw 100. (2) No gain increase (PM cost ~9.5 deg, part A would need ~8x).
(3) Onset peaks on 13/18/100/113 go to F4 (P9.5.F4); if F4 does not remove them, stated limit per D-OWNER-Q62.
Alternatives: keep clamp 1.0 (floor 0.30 m stays on 100, item 4 offset carry); clamp + 2x gain (PM re-check, not needed
for the shown cause). Overturned by: draw 100 probe still floored, or G2 velocity/position re-fly PM < 45 deg.
Not shown: why one weak motor leaves a 1.0-1.4 m/s^2 steady xy residual in the accel loop (a_f, t_f not logged).
Outcome (S439): key 2 AGREES WITH MINORS (results/p95_f5b/F5B_KEY2.md); draw 100 probe: floor removed, gust event passes,
fault onset peak 0.68 m and slow convergence (0.28 m at +8 s) still fail item 5 -> F4 (results/p95_f5b/PROBE.md). Not overturned.

### D-P95-F4 (S439, 2026-12-12): F4 outcome, motor-gain filter stays 0.2 s, 5-1 onset peak is a stated limit
Evidence: results/p95_f4/PROBE.md (draws 46, 149, binary 3d97667b, one flight per cell, both keys). MC_INDI_GAIN_TC 0.1
vs 0.2: onset peak 0.94/1.01 m vs 1.22/1.28 m (-22 %), gain learned to 90 % in 0.61-0.67 s vs 0.75-0.98 s; item 5 A
fails at both values (limit 0.3 m); B passes at 0.1 on both draws (46 failed at 0.2 by 0.026 m).
Decision: per D-OWNER-Q62 ("if 5-1 still fails, it is a stated limit, K stays frozen"): 5-1 onset peak is a stated
limit of set F (rate gain K rejects a one-motor torque step too slowly), default MC_INDI_GAIN_TC stays 0.2 s, no firmware
change. Reasons not to ship 0.1 anyway: it is the parameter minimum; its estimator bandwidth (1.6 Hz) sits near the 2 Hz
roll/pitch mode (one non-sustained item 2 window flagged per draw at 0.1, none at 0.2); a default change would force G4
and G2.RATE re-flies for a gain that does not change any verdict. Report: limit + the 0.1 result as a user option.
Alternatives: 0.1 default (-22 % peak, B margin on 46); faster rate gain K (owner: frozen).
Overturned by: owner preferring 0.1 as default, or the re-fly showing B failures on 5-1 draws that 0.1 removes.

### D-FREEZE-ba446c3a (S439, 2026-12-12): new freeze for the G3 fixes (P9.7)
pr/indi-control ba446c3aa1 (unpushed) = 8bd32ce9b5 + F1, F2, M1, F5, F5b, all second-keyed; set F gains unchanged.
SITL binary /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4 sha256 3d97667b...1435a (rebuild if /tmp wiped).
Checks (results/p97_freeze/README.md): stock zero diff, 323 unit tests pass, astyle rc 0, F-10 grep 0 hits; anomaly
disposition there (A-71 closed, A-57/A-72 bounds watched in the re-fly, A-6/A-73/A-74 untouched paths).
Stated limits, no fix: F3 2 Hz roll/pitch mode (D-P95-F3), F4 weak-motor onset peak (D-P95-F4).
Rows invalidated (directive 2026-12-12 re-fly rule): G3 B150 (re-flown in full anyway); every position-mode row that
passed on 8bd32ce9 (F5 xy integral is on their path: G2 velocity/position margins, G5.2, G5.3H/M, G5.5, G4 profiles,
nominal tracking) is re-flown; rows on the rate/attitude/accel-input paths with no position loop (G2.RATE, G2.ATT,
G2.ACCEL, STEP_RP/YAW) may skip only with the three-part argument (F1/F2/M1 guarded by rpm loss, re-entry, readiness).
Overturned by: a re-fly failure caused by F1-F5b (then fix, key, new freeze).

### D-P96-T2-TILT (S439, 2026-12-12): reading of Q62 T2 "position error and truth tilt only"
T2 drops the stale q_d term from G3 item 5 for INDI (no attitude setpoint published). Truth tilt stays gated, as
settledness on part B: |tilt(t) - mean over [e+5, e+10]| <= 3 deg (original limit), because a gate against level would
fail legitimate steady-wind lean (3.3-4.6 deg on 26, 49, 96, 123, 147) and no gate at all would drop a tilt test the owner
named. Part A band: same q_d drop for INDI (rule C per T2). PID unchanged. Spec: results/p96_g3_amend/SPEC.md.
Alternatives: report-only truth tilt (key-1 first draft; weakens B); gate vs level 3 deg (fails steady wind by construction).
Overturned by: owner marking the digest line otherwise.

### D-P96-K2-SKIPTOL (S440, 2026-12-12): event-window skip at the T3 grid origin
Key 2 (results/p96_g3_amend/README_KEY2.md) agrees with key 1 on every verdict and number of draws B150 10/21/26/75 and
PID60 10/21/26 (new and --pre-q62). One difference without verdict effect: the grid origin is the first truth sample at or
after t_a (up to 1.25 ms late), so a strict reading does not "hold" the step start in window 0; SPEC T3 says window 0 holds
it and is skipped. Decision: skip a window when a step start lies within one truth sample of it (key 2 as written); key 1
gets the same tolerance before P9.6.RS (scorer conformance to SPEC, rule B (i)), and the gust-window skip is aligned the same
way. Alternatives: strict containment (contradicts the SPEC consequence line). Overturned by: a verdict that depends on it.

### D-P98P-PID150 (S445, 2026-12-13): PID reference flies all 150 draws, queued behind the INDI loop
Q62 A asks for PID60 plus PID on the counted item-4 draws >= 60. Which draws >= 60 count is known only after scoring the
INDI re-fly. Decision: fly the stock PID (g3p6_run.py --stack pid, as pid60_loop.sh) on all draws 0-149 with the freeze
binary 3d97667b, queued by results/p98_refly/pid_loop.sh to start when status.txt ends in DONE (~7 h CPU, no extra session).
Reported only for draws 0-59 and the counted item-4 draws >= 60; other PID draws are spare reference (F-5). Alternatives:
score first, then fly the item-4 subset (one more session and a CPU gap). First PID draw is the pre-test (stock stack, new
runner run_wt_f5.sh). Overturned by: a PID set-up fault on draw 0.

### D-P98-QUIET-REFLY (S472, 2026-12-13): cells flown under concurrent CPU load get one quiet-host re-fly
S472 flew 4 G2 hole cells while a G4 scorer container ran in parallel (STATE asked to stagger CPU jobs; orchestrator
error). Those flights logged sensor_gyro holes (50-88) and, in roll_400hz_s1, a 394 ms indi_control_status drop. The
quiet-host re-fly of roll_800hz_s1 and pitch_800hz_s2 gave clean logs and PM about 0.4 deg higher (45.2 -> 45.6).
Rule, fixed before the roll_400hz_s1 re-fly result was known: every cell flown under concurrent load is re-flown once,
alone; both values are reported. roll_400hz_s1 loaded flight: PM 44.87/44.89 (< 45, tuned PID 49.5); its quiet value
is recorded beside it. Which flight decides the G2.RATE verdict is put to the owner in the v3 checkpoint question
(directive item 4: options that could turn a FAIL into a PASS are asked), not decided here. Alternatives: count the
loaded flight (NOT PASSED as flown); count the quiet one. Overturned by: the owner's answer. Also states a G1 limit:
SITL margins near the limit vary by about 0.4 deg with host load.

### D-P98-R6 (S473, 2026-12-13): re-fly G5.7, G5.8, G5.9K/R, N1-N5 on freeze ba446c3a
Found by the P9.9.2 text agent (report/v3/G4G5N_TEXT_S473.md Unverified 2): these rows were last flown S373
(P6.REFLY2.G5B, pre set F), so they were never flown on set F (S421) nor on ba446c3a, and are absent from
results/p98_refly/ROWS_8BD32CE9.md. Same reason as the G3 re-fly in the 2026-12-12 directive (never flown on the
final gains); F2 entry bounds and F5 are on their path (mode entry, position loop). Decision: new leaf P9.8.R6,
re-fly them with the P6.REFLY2.G5B drivers and keyed scorers unchanged (results/p6_refly2/SCORES_G5B.md), INDI only,
pre-test 1 flight, alone on the host. Alternative: v3 cites the 0986b4b7-era numbers with the freeze named and an
Unverified tag (rejected: the final configuration is validated on the whole matrix, lesson 13). Overturn: an owner
answer that prefers the alternative, or a written three-part argument per row. Cost ~30 flights, one haiku agent.

## D-P10-FIGDATA (S478): figure data only from the freeze binary with stock PID
Directive 2026-12-14 figures. Choice: every INDI-vs-PID figure uses flights on SITL 3d97667b (freeze ba446c3a) with
stock PID: the G3 B150 paired set (F01-F07, F15), INDI-only G2.STEP_RP/G4 logs (F13, F14), and 30 new flights M1,
M1b, M2, M3 (results/p10_figflights) for the nominal/wind/gust/vstep figures F08-F11. Alternative: reuse P8.4/P8.5
logs (old freeze 7dd93a74, tuned PID), cheaper but compares a different INDI and a non-stock PID; rejected (F-5, the
reader would compare unlike stacks). Overturn if the new flights fail their pre-test or exceed ~2 sessions.

## D-OWNER-Q66 (S482, 2026-12-15): PR #3 fix plan approved
Owner answer to Q66: 1 A (C1-C9 of design/PR3_FIX_PLAN.md as written, with the "keep last valid allocation" and
"re-entry after kill release" adjustments; G2 rate margins right after C1+C2, before anything else); 2 A with
guardrails (if set F fails G2 after C1/C2: ONE re-tune on 4040 by the G2 procedure, highest K meeting PM 45 deg,
recorded here, before the new freeze, all rows re-flown; if no K meets PM 45 it is a stated limit); 3 A (report v4
replaces v3 after the re-fly, v3 archived, v3 figure scripts reused). Still in force: no GitHub replies, no thread
resolving, no push. Overturn: owner only.

## D-PR3-C1 (S482): rate-loop base state, specification for the C1 commit
Law: u_cmd = u_f + B^-1 [t_cmd - M_tau u_f ; T_sp - T(u_f)], with u_f the per-motor state (the existing measured/
model blend u_state) passed through the same delay (measured-path delay samples) and the same low-pass + lead chain
as the measured torque path of the rate law, and t_cmd the rate law's synchronised output (t_fb + increment, the
torque_cmd output, which the closed-loop unit test already uses). For a square quad M this makes the unsaturated
command independent of the per-axis filter choice for u_f; the base only shapes the saturation path (C2). Fault hold:
the increment is zero during the fault hold (the held absolute torque is used). One discretisation: the allocator's
actuator model uses 1 - exp(-dt/tc) like the rate model. Alternatives: (a) keep raw base and read t_cmd (rejected:
owner decision, base and a_f must be synchronised); (b) filter per-axis torque only and keep the raw per-motor base
(rejected: same as today under saturation). Overturn: G2 rate margins after C1+C2 below the gate with no K meeting
PM 45 (then D-OWNER-Q66 q2), or the second key finds the per-motor chain is not the a_f chain.

## D-PR3-C2 (S482): allocator saturation, specification for the C2 commit
Base: u_f (D-PR3-C1) clamped per motor into [0, gain_i] before allocation, so a measured state above the learnt
gain can never latch the increments at zero. Priority (stock ControlAllocationSequentialDesaturation, airmode off):
mirror mixAirmodeDisabled() + mixYaw() of that file: roll/pitch and the thrust request mixed together, the
collective only reduced (below the base collective if needed) to fit, then roll/pitch scaled, yaw mixed last with
its own desaturation. Position loop: thrust ceiling from MPC_THR_MAX (minimum MPC_THR_MIN), and a
horizontal margin MPC_THR_XY_MARG applied as stock PositionControl.cpp:168-180 does (vertical keeps priority but
leaves min(|t_xy|, margin) horizontal). Parameters read by the module, not copied into MC_INDI_*. Tests: latch case
(gain 0.8, u_meas 0.95, roll request is honoured), yaw step at full collective (roll/pitch kept, collective drops),
priority order, ceiling, xy margin; old order tests replaced. Alternatives: keep thrust-first (rejected, owner);
airmode-style collective increase only (rejected: stock default is airmode off). Overturn: G2/G5 saturation rows
fail on C2 while passing on ba446c3a, shown on a log.
- S482 C1 key 2 AGREE (results/p12_pr3/C1_KEY2.md, 0 BLOCKER). Its MAJOR (base follows the measured chain, not the
  blended/model t_f while the measurement is not in use) is kept: the owner asked for the measured state through the
  a_f delay and H, and the unsaturated command is base-independent. Re-open if P12.M shows saturation trouble on
  entry or measurement loss. Minors (indi_control_status .msg field meanings, missing invalid/landed/reset base
  tests, lines > 120 col) go to C8.

## D-PR3-C2F (S483): C2 key 2 MAJOR F1, one base for feedback and allocation
C2 key 2 (results/p12_pr3/C2_KEY2.md, AGREE WITH MINORS) MAJOR F1: the cycle forms the torque/thrust increments
against B * u_f (unclamped) while the allocator adds them to clamp(u_f, 0, gain). On a motor with u_f > gain the
unsaturated command misses the rate-law target by the excess, which breaks the invariant D-PR3-C1 and its kept MAJOR
rely on ("the unsaturated command is base-independent"). Decision: the clamped state is the one base; the measured
torque and thrust used to form the increments are B * clamp(u_f, 0, gain), so command = target when unsaturated.
Amends D-PR3-C2 item "torque_meas still B * unclamped u_meas". Alternatives: keep unclamped feedback (rejected:
command below target, silent); clamp only the allocation base and add the excess back (same result, more code).
Test: cycle test with u_f 0.95 > gain 0.8 asserting the delivered torque equals the target (break-checked).
Overturn: a log where clamped feedback hides a real over-gain motor that the gain learning then never corrects.
C2 key 2 MINORs F2-F8 go to C8 (F8 MPC_THR_* reads: covered by the P12.M SITL flights).

## D-PR3-C2F-THR (S484): position-loop thrust target keeps the unclamped measured state
- Choice: keep. The thrust increment is target minus B x clamped base, so delivered thrust equals the target whatever
  the base; no feedback/allocation mismatch in the thrust channel. thrust_unachieved on an over-gain motor shows a
  learned gain below the measured state, a real condition the unclamped status should expose.
- Alternatives: clamp the thrust-target state too (hides the low-gain condition from status).
- Evidence: results/p12_pr3/C2F_KEY2.md item 3 (key 2). Overturn if a SITL log shows a thrust step from an over-gain
  motor at entry (enter path :174 seeds from unclamped u_meas, MINOR F1, folded into C8).
- C2F key MAJOR (feedback clamp not break-checked by the new test) -> P12.C2FT, test-only commit after the margins
  build finishes (shared worktree).

## D-PR3-C3 (S484): landed handling (PR #3 review items 4, 14)
- While vehicle_land_detected.landed or .ground_contact: the rate loop's roll/pitch/yaw torque increments are zero
  (allocator base only, plus the existing integrator/lead resets); the collective still follows the thrust command so
  a take-off can lift the vehicle and clear the detector. Not landed: unchanged law.
- While the mode is active, publish vehicle_thrust_setpoint every cycle: xyz = (0, 0, -collective) with collective the
  allocated thrust normalised to full thrust (stock -z body convention, [0,1]); timestamp_sample from the gyro sample.
  Feeds the stock land detector (has_low_throttle, ground_contact, maybe_landed) and the hover-thrust estimator.
- Tests (break-checked): landed with a rate error gives zero torque increment, not landed gives non-zero; replace the
  lib test that asserts the increment is kept while landed; shell or cycle test that the thrust setpoint is produced
  while active with z = -collective.
- Alternatives: zero the thrust increment too (take-off could never clear the detector); land with a stock mode only
  (owner chose in-mode handling). Overturn: a G5 take-off/landing log with a thrust step at the landed edge.

## D-PR3-C4 (S485): stale-rpm bridge from the allocator's actuator model (PR #3 review item 5)
- While a motor's rpm is stale or unusable, its state u_state(i) is the allocator's modelled actuator state for that
  motor (the lagged, delayed sent command it already integrates every cycle), converted to state units with the same
  per-motor command-to-state convention the base clamp uses, instead of the previous allocated u_state (no lag).
- Add a const accessor on the allocator for the model state; no second model in the cycle. Healthy motors unchanged.
- Tests (break-checked): during a stale window a command step makes that motor's u_state rise with the model time
  constant (not instantly); the two existing "Modelled" tests (IndiControlCycleTest ~l.941/962) are rewritten to
  assert the model value; units check with a non-unit motor gain.
- Comments/docs that say "actuator model" become true; no doc edit beyond the touched lines (C9 does docs).
- Alternatives: keep the previous command (commanded-state INDI, contradicts the docs and the owner comment); a
  separate model in the cycle (duplicate state, two time constants to keep in step).
- Overturn: G3 telemetry-loss/frozen draws or the G5 stale-rpm row show a larger transient than on ba446c3a.

## D-PR3-C5 (S485): outer-loop specific force at sample rate, filters follow the position rate (review item 7)
- Feed every vehicle_acceleration sample to IndiAccelControl::sampleSpecificForce at its own rate (the native low
  pass then runs before the position-rate decimation, `_native_fed` true); the position-rate update reads the
  filtered value. Simplest wiring that feeds each sample once (agent states which); the entry-seed EMA may reuse it.
- Re-apply the filter design when the learned position period moves by more than 10 % from the designed one, not
  only at entry, with the filter state carried (no reset step). No other law change.
- Tests (break-checked): wiring test that a sample-rate tone above the position Nyquist is attenuated in the value
  the position update uses; a mid-mode period change re-designs the filter.
- Alternatives: leave as is and document (review PARTLY: input already low-passed at IMU_ACCEL_CUTOFF); averaging
  decimator (second filter path to key). Owner chose fix 1 (wire the native filter).
- Overturn: G2.ACCEL margins or G4 rows on the new freeze worse than the limits.

## D-PR3-C6 (S485): mode shell (review items 8-13, 15-20, S3); item list in design/C6_SPEC_DRAFT.md
- Accept the draft's per-item requirements and tests, with these choices (owner rulings in the comments are final):
  setpoint_config only after enterMode() succeeds, stock type sent on leave and kill (D1, D2); enterMode() checks the
  tilt/rate bound and landed, also on re-entry after kill (item 10); geometry and gains latched at entry, updates
  applied only while inactive; an invalid allocation is never published, the last valid one is held (D3, D4); stop
  refused while armed and active (D5); not-ready reasons through arming_check_reply events with an enum, no
  events::send (D6); Run() rate-limited while inactive, gyro rate restored before the first entry attempt (D7);
  rate gains validated (finite, positive), previous set kept (D8); position/velocity invalid while active: hold the
  last output for at most 1 s, then level attitude at the hover thrust estimate and report not-ready so the commander
  failsafe takes over (D9); entry settle by filter/delay reset to the settled value (add reset-to-value where a filter
  lacks one), not the 526-call loop (D10); fallback delay 30 ms < REQUEST_TIMEOUT, request_id random per boot (S3).
- Item 11: confirm C2 did not already gate publishMotors on allocation.valid before coding.
- Three commits as in the draft split, each with break-checked tests; one second key over the three.
- Alternatives per item in the draft (D1-D10). Overturn: any G5 entry/exit, kill/re-arm or link-loss row on the new
  freeze that fails where ba446c3a passed, traced to one of these choices.

## D-PR3-C7 (S486): parameters and defaults (review items 22-26); item list in design/C7_SPEC_DRAFT.md
- Accept the draft's per-item requirements, tests and 4-commit split (22 last), with these choices:
  D1 x500 G1/G2 defaults derived with bench/derive_g1.py from the x500 SDF (all links summed for mass and inertia,
  rotor inertia, motor constants) and the CA_* geometry; the derivation output file is committed in results/p12_pr3/.
  No number is typed by hand. D2 stock airframe 4001 is NOT edited (upstream reviewers would reject a changed actuator
  map for every x500 user): the x500 G1 is derived for the thrust-linear-in-omega^2 normalisation, and the docs page
  (C9) lists the exact x500 parameters to set (THR_MDL_FAC, EC_MIN/MAX as in 4040) before enabling INDI.
  D3 rate limits reuse MC_ROLLRATE_MAX/MC_PITCHRATE_MAX/MC_YAWRATE_MAX (owner ruling "reuse the stock vehicle
  limits"); 4040 pins the old 220/220/200 if the stock defaults differ. D4 hover thrust from hover_thrust_estimate
  when valid, else MPC_THR_HOVER, latched at entry. Hz cutoffs stay in Hz; delays and INC_MAX go to seconds.
- Alternatives: D1 neutral conservative yaml default; D2 add THR_MDL_FAC 1 to 4001; D3 hard-coded limits documented;
  D4 continuous tracking with slew limit.
- Check: effective-value diff on 4040 SITL (MC_INDI_*, MPC_*, MC_*RATE_MAX) old vs new head; any changed effective
  value on 4040 is listed and covered by the P12 re-fly.
- Overturn: derived x500 G1 outside x[0.5, 2] of a G1 identified on x500 at the G6 outlook; a G5/G2 row on 4040 that
  fails where ba446c3a passed, traced to an item-23 value change.
- S486 addendum (results/p12_pr3/C7_X500_G1.md): x500 defaults G1 176.5/175.7/12.43, G2_Y 0.1565 (yaw scaled by
  CA_KM 0.05 vs SDF momentConstant 0.016, because the module builds torque from CA_*); pipeline reproduces the 5-inch
  values within 0.15 %. Tilt limit is MPC_TILTMAX_AIR (no MPC_TILT_MAX). Stock rate/velocity/tilt defaults equal the
  old INDI values: item 23 changes no 4040 value except hover (yaml 0.5 -> MPC_THR_HOVER 0.137 / estimate). x500
  MC_INDI_ACT_TC: derive from the SDF up/down time constants by the rule 4040 used; the C7 coder records it.

## D-PR3-C7-U (S488): item 25 unit conversion details (C7 commit 2)
- Samples = clamp(lround(s / dt), 0, lib max 4), computed when the config is latched at entry, from the filtered gyro
  period at that moment (rate loop) and the fixed 0.01 s (position loop); held for the whole activation (no jitter).
- Defaults: MC_INDI_DELAY 0 s; MC_INDI_ERPM_DLY 0.0015 s (gives 1 sample at both 800 and 400 Hz, as the old default
  1 cycle; 0 samples at 250 Hz, which is reported only); MC_INDI_POS_DLY 0.01 s (1 sample at 100 Hz); MC_INDI_INC_MAX
  800 /s (1 per cycle at 800 Hz, never binding since u is in [0, 1]; same at 400 Hz). Max delay 0.005 s (4 at 800 Hz).
  Allocator delay clamp aligned to the rate-library maximum (was 15).
- Alternatives: convert per cycle with hysteresis (more code); keep cycles and document (owner asked for units).
- Overturn: a G2 rate margin at 400 Hz that differs from the C1-C6 head beyond seed spread, traced to the conversion.

## D-PR3-C7-ACT (S488): x500 MC_INDI_ACT_TC default
- 0.019 s = mean of the x500 SDF up/down time constants (0.0125/0.025), applied only if the yaml default was a 5-inch
  value (4040 pins 0.033 itself). Alt: the slower 0.025 (conservative for the blend), or leave the old default.
  Overturn: x500 ACT_TC identified at the G6 outlook outside x[0.7, 1.4] of 0.019, or an x500 SITL hover oscillation.

## D-PR3-C8 (S489): build/cleanup and key minors, split into a neutral commit and a behaviour commit
- C8N, behaviour-neutral (F-10 rule: never mixed with a behaviour change): review items 21 (Kconfig `depends on` the
  modules whose libraries mc_indi_control links), 33 (msg header comment; motor-count constant only if other PX4
  msgs do it), 34 (lib test file to CamelCase `*Test.cpp`), S1 (remove the unused API and its tests: setBlendHold,
  setAppliedThrust, resetJerkHistory, accel setGains, z_only, indiEffectiveGainK, setLandedSlew; the accel_only
  false branch only if every production caller passes true), and text-only key minors (lines > 120 cols, msg field
  comments, event text C7 MINOR-2, comment NITs). Proof: all unit suites pass (minus removed tests), `make format`
  clean, SITL build; per object file of the INDI libraries/module the disassembly of every kept function is
  identical before/after (differences only in removed symbols and string literals). Results: results/p12_pr3/C8N_IMPL.md.
- C8B, behaviour minors (separate commits, second key): C1_KEY2 1g, 5b; C2F_KEY2 F1, F3; C6_KEY2 MINOR-1, -2, -5;
  test-only additions C1_KEY2 6d, C2_KEY2 F2, F5; C35_KEY2 M1-M4 not text-only. Each gets fix or "accept" with a
  reason in design/C8B_SPEC.md before code.
- Alternative: one C8 commit with everything (rejected, F-10 forbids mixing). Overturn: a C8N disassembly diff in a
  kept function -> that change moves to C8B.
- Ruling S489 on design/C8B_SPEC.md: adopted as drafted. No firmware change in C8B. All logic minors (C1 1g, C2F F1,
  F3, C6 MINOR-1, -2, -5, C35 M1, M4) are ACCEPTED with the reasons the spec gives, and each one is stated in report v4
  limits/docs (C6 MINOR-2: reason 8 kept so the 100 ms start grace survives). Text items 5b and MINOR-5 go to C8N.
  The C8B commit is tests only (C1 6d, C2 F2, F5, C35 M3), with a break-check per test. C8K keys the tests against the
  spec. If M3 cannot be bounded, it becomes a limitation. Overturn this ruling if a C8K finding shows an accepted item
  can occur in a G3/G5 scenario.
- C8K outcome S490 (results/p12_pr3/C8_KEY2.md): AGREE WITH MINORS, 0 BLOCKER/MAJOR, 404 INDI + neighbour gtests pass,
  4 break-checks. A-83 closed ACCEPT (fault path only). F5(2) drop accepted (zero collective: no reduction to test).
  Two F-10 minors go to a neutral commit C8E: orphan one-word comment lines from the C8N rewrap, and the velocity
  arguments of IndiAccelControl::setLimits that are only validated (dead API, owner "remove the dead API").

### D-FREEZE-95a59131 (S492, 2026-12-16): freeze after the PR #3 fixes C1-C9 (P12.FZ)
pr/indi-control 95a591312a (unpushed, Q66) = ba446c3aa1 + C1-C9, every firmware group second-keyed; set F gains
unchanged (G2 rate 15/15 after C1+C2, no re-tune). SITL binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256
733fdd59...6647 (runner-container build only). Checks: stock zero diff (S492), 404 INDI gtest + neighbours,
check_format clean, F-10 grep 0 project ids, SITL pre-test PASS (results/p12_pr3/FREEZE_95a59131.md).
Rows invalidated: all INDI flight rows on ba446c3a (C1 rate dynamics, C2 allocator, C3 landed, C6 entry/exit, C7
defaults). Re-fly: G2 rate x3, G2 accel, STEP_RP/YAW, G4 18, G5 R1 + R6, G3 B150 INDI; PID60 and PID item-4 cells
reused (PID path unchanged). Open anomalies A-72, A-76, A-77, A-78, A-81 are checked in their rows' re-fly.
Alternatives: freeze before C8/C9 (rejected: C8/C9 neutral but would leave the freeze head differing from the PR head).
Overturned by: a re-fly failure caused by C1-C9 (fix shown on a log, key, new freeze).

## D-AUTO-B-N2DUP (S494, 2026-12-16, owner directive 2026-12-05 rule B (i))
N2 check b counted one actuator_motors interval < 0.5 x median on N2 F s2 (freeze 95a59131) as a second publisher; the
log shows an upstream SITL IMU repeated stamp (A-85) re-running the whole chain, allocator included. The scorer was
stricter than the row text ("0 module actuator_motors samples"). Change: an interval with a repeated stamp that
vehicle_torque_setpoint also carries twice is counted as upstream. Limits unchanged; self-test cases (pass/fail);
second key accept with minors (results/p12_refly/r6/N2_RULEB_KEY2.md). N2 8/9 -> 9/9, original kept in GATES.
Alternatives: re-fly the cell (rejected: the cell is valid and the defect is in the scorer); leave 8/9 (rejected:
scores a SITL timing artefact as a module output). Overturned by: evidence that the excused record came from the module.

## D-OWNER-Q67 (2026-12-16): eRPM dropout entry refusal, fix A amended (A')
Owner answer to Q67: fix, with the amendment below; B (count as failures) and C (mixed binaries) rejected.
Cause (results/p12_refly/g3/RC1_CAUSE.md): the inactive 100 Hz poll (C6, 1131d8eae5) spans about 8 ESC frames, and
MeasuredRotor.cpp:86-91 drops the newest report if esc_errorcount rose since the last look, so all 4 motors are
rarely valid and readiness reports RotorSpeedMissing. Firmware defect (real BDShot path behaves the same: about 3 %
refusal at 1 % frame errors, about 40 % at 5 %), not a sim artefact. The 100 Hz inactive limit stays (owner review
MINOR, McIndiControl.cpp:64).
Amendment found in owner review: the gz bridge never writes esc_status.counter, so the counter rule of option A alone
is a no-op in SITL.
Scope:
1. MeasuredRotor: on an error-count rise, accept the newest report when the esc_status.counter delta since the last
   look is larger than the error-count delta (at least one good frame in the interval); otherwise skip as today. A
   counter that does not move (driver without counter) gives today's behaviour (refuse = safe side). The accepted rpm
   is at most one poll interval older than its timestamp (10 ms inactive), inside kSampleMaxAge_us.
2. gz bridge GZMixingInterfaceESC.cpp: increment esc_status.counter on every publish, per EscStatus.msg and as DShot,
   uavcan and voxl_esc do. Belongs on pr/indi-sim (origin of the bridge); rebase pr/indi-control onto it locally. If
   the rebase is not clean, commit on pr/indi-control instead and record why. No push (D-OWNER-Q66 still in force).
3. Unit test, break-checked: 8 frames per look at 20 % loss -> valid; 8 of 8 frames failed -> skipped; counter
   static -> today's behaviour. Second key on the diff.
4. Before the B150: one SITL probe on G3 draw 3 (SIM_GZ_ERPM_DRP 0.1978) must enter INDI. If it does not, stop and
   ask; no B150 on an unproven fix.
5. New freeze. G3 B150 in full on it (same 150 draws, master seed 20261207, PID60 and PID item-4 cells reused).
   G2/G4/G5/STEP: three-part re-fly rule; the changed code runs only when esc_errorcount rises, so G5 R6 N2 L (the
   only row whose logs show increments) is re-flown. Draws 75, 76, 143 (rate bound) stay refused as designed.
Expectation (owner aware): G3 may still be NOT PASSED on items 2, 3 and 5; the verdict stands as flown.
Alternatives: B (rejected: books a firmware defect as a vehicle limit and leaves it in PR #3); C (rejected: mixed
binaries, against D-OWNER-Q62 "G3 in full on the final freeze"); revert the inactive rate limit (rejected: owner
review MINOR). Overturn: owner only.

## D-Q67-IMPL (S495, 2026-12-16): bridge counter commit placement
D-OWNER-Q67 item 2 asks for the bridge fix on pr/indi-sim and a local rebase of pr/indi-control. Chosen: commit on
pr/indi-sim and cherry-pick the same change onto pr/indi-control, no rebase. Reason: a rebase rewrites the 78
pr/indi-control commits whose SHAs are the evidence of PLAN.tsv P12.* leaves, key files and the freeze records; the
cherry-pick gives the same tree on both branches, and the duplicate drops out when PR #3 is rebased after PR #2 merges.
The owner's own fallback ("commit on pr/indi-control instead and record why") covers it. Alternatives: rebase (rejected,
breaks evidence), bridge fix on pr/indi-control only (rejected, PR #2 would keep the defect). Overturn: owner prefers
the rebase; then rebase once at the PR #3 refresh and re-point the evidence.

## D-FREEZE-84a82071 (S495, 2026-12-16): freeze after the Q67 fix
pr/indi-control 84a820713c = freeze 95a591312a + 2504b1d44a (gz bridge esc_status.counter, cherry-pick of a3764f9dab
on pr/indi-sim) + 7db450e039 (MeasuredRotor counter rule) + 84a820713c (wrap test, header comment). Binary
/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 688d81b6...8e74 (runner-container build). Parameters and
ROMFS unchanged from 95a59131. Evidence: results/p12_pr3/FREEZE_84a82071.md, Q67_IMPL.md, Q67_KEY2.md (AGREE WITH
MINORS), Q67_PROBE.md (draw 3 enters INDI). Invalidates: G3 (B150 in full on this freeze, results/p12_refly/g3_q67/);
G2/G4/G5/STEP v4 rows stand only through the three-part rule (D-OWNER-Q67 item 5), R6 N2 L re-flown. Key minors not
fixed: counter reset on a driver restart may accept one held report; stale baselines after a long disabled run affect
the first look only (both bounded to one sample). Overturn: a B150 or R3P failure shown on a log to come from the fix.

## D-R3P-PART3 (S497, 2026-12-17): spot cells miss part 3, rows re-flown in full on 688d81b6
Directive 2026-12-12 re-fly rule part 3 (one spot cell within the old seed spread) is not met on any row
(results/p12_refly/r3p/R3P_SPOT.md): G2.RATE roll_400hz_s1 key 1 INVALID with hole report FAIL (the spot flights
overlapped in time, load suspected, not verified); G2.ACCEL z, STEP_YAW, G4 harsh, R1 vstep, R6 n2_F each have a
value outside the 3-seed spread (all pass their limits, most on the better side). The rule says such a row is
re-flown, so G2/G4 (47), R1 (33) and R6 (39) are re-flown in full on binary 688d81b6, strictly sequential, alone on
the host, with the unedited loops and scorers of the 95a59131 re-fly. N2 L s1-s3 (re-flown, 3/3) is kept.
Alternatives: sequential spot re-fly only (rejected: re-flying until a cell lands in the spread is selection);
read "better side" as within spread (rejected: not the rule's text). Overturn: none; owner may waive.

## D-R4-SCOPE (S498, 2026-12-17): report v4 data scope for STEP_RP and the illustration figures
STEP_RP (NOT PASSED 0/6 on 95a59131) was not in the R3P/R3F re-fly (the re-fly rule covers passed rows). For v4 the
6 INDI STEP_RP cells are flown once on 688d81b6 after the R3F chain ends (step_rp loop, sha changed), scored with
the keyed step_rp scorer, so every gate number in v4 is on the final freeze. Ch 2 and p10_* figures (owner figure
directive 2026-12-14: illustration only, no verdict) keep their ba446c3a/95a59131 data, each caption names the
freeze. Alternatives: report STEP_RP on 95a59131 with the R3P diff argument (rejected: part 3 never checked for
it, cost of 6 flights is small); re-fly all p10 figure flights (rejected: no verdict depends on them, F-9).
Overturn: STEP_RP on 688d81b6 differs from 95a59131 by more than the seed spread -> ANOMALIES row; owner asks for
final-freeze figures -> re-fly p10 set.

## D-V4-G2ACCEL (S500, 2026-12-17): G2.ACCEL on freeze 84a82071 (R3F) is NOT PASSED as flown
R3F re-fly (binary 688d81b6, results/p12_refly/r3f/SCORES_R2_G2ACCEL.md): z 4/4, xy 6/7; x_amp1.0_s3 PM 44.96 deg <
45 (valid, GM 8.08 dB, DM 319 ms). The same cell gave 46.65 on 95a59131; xy PM spans 44.96-47.94 here and 45.01-48.35
on 95a59131: the xy phase margin sits on the limit, and seed/binary spread (~1-2 deg) decides the cell.
Decision: the row is NOT PASSED as flown on the final freeze; no re-fly, no limit change. Precedent considered: Q63 q1
(count a quiet re-fly when host load was shown on the failing flight). Not applied: the R3F chain flew strictly
sequentially and no host-load evidence exists for this flight, so it is not the same mechanism (rule C needs it).
Report: the xy accel margin is stated as at the limit (worst 44.96 deg), with the 95a59131 pass beside it.
Alternatives: re-fly the cell (rejected: picking the passing sample), ask the owner to amend the limit for reason (i)
(rejected: chosen after the result; the owner may still overturn this entry).
Overturn if: the owner applies Q63 q1, or a log shows host load or a harness fault on that flight.

## D-AUTO-C-G2RATE-P400S1 (S500, 2026-12-17): re-fly R3F G2.RATE pitch_400hz_s1 (rule C, per D-OWNER-Q63 q1)
Key 1 INVALID: gap 102.5 ms in the measured-torque input. Cause shown on the log (r3f/INVALID_PITCH400_S1.md): a ulog
dropout record of 102 ms at 87.08 s inside the injection window; every logged topic loses the interval, esc_status.counter
advances +41 (publisher alive), stale mask 0. A logging artefact of the host, not a controller event; same kind as the
Q63 q1 case (host-load artefact on one flight; owner: count the quiet re-fly). Action: re-fly that one cell on 688d81b6
with nothing else flying, score with both keys, count the re-fly; the invalid flight stays listed beside it.
Alternative: count key 2 alone (rejected: the row text requires both keys valid). Overturn: owner overturns the digest line.
A-84 reopen trigger met (a hole on gate topics); row updated.

## D-OWNER-Q68 (S504, 2026-12-17): N4 first-status latency, option B
Owner chose B: one bounded session (S504) to find why the first indi_control_status sample in n1n4_fs1 comes 285 ms
after entry (limit 250 ms, INDI_START_US). If the cause is the logger start (subscription/log interval of a topic first
advertised at entry), amend the allowance under reason (iv) of the 2026-12-08 rules, same criterion for both re-flies
(95a59131, 84a82071), original criterion and result kept beside it. If the cause is the module (late first publish),
N4 stays NOT PASSED as flown (option A text). No firmware change. Evidence file: results/p12_refly/r3f/N4_CAUSE_Q68.md.
Overturn: the investigation is inconclusive in one session -> option A.
Outcome S504: INCONCLUSIVE (N4_CAUSE_Q68.md: module publishes only once active, shown; logger subscription delay
0-155 ms inferred, short of 265 ms). No amendment; v4.G5 NOT PASSED, N4 8/9 as flown; latency is a stated limit.

## D-F10N (S506, 2026-12-17): F-10 neutral clean-up after freeze 84a82071 (owner Q69 B)
Commit 03b1f01046 on pr/indi-control (parent 84a820713c): the 6 MINOR + 4 NIT rows of
results/p12_g7/F10_DELTA_84a82071.md (comments, field f_b_valid -> specific_force_valid, one test name, msg and
parameter text). Evidence results/p12_g7/F10N_IMPL.md: format clean, ctest 247/247, NuttX fmu-v5x instructions
identical (objdump diff: only literal-pool addresses shift by 0x48), .text 72 B smaller from the embedded ROMFS
image (g_cromfs_image, parameter/msg text); data and bss unchanged. Diff read by the orchestrator.
Consequence: no gate row is invalidated; the v4 flight results stand for 03b1f01046 (freeze binary 688d81b6 is
the same control law). Alternatives: leave the findings open (rejected by owner B); re-fly (unneeded, code identical).
Overturn: any instruction-level difference found in the NuttX or SITL binary.

## D-AUTO-C-P14-ESCRPM (S509, 2026-12-17): add the gz_bridge esc_rpm unit fix to pr/indi-control-upstream
Rule C (directive 2026-12-05), precedent: directive 2026-12-17 item 2 keeps the gz_bridge counter fix as "a stock bug
fix the measured-rotor path needs in SITL". Smoke A/B (results/p14_upstream/SMOKE_AB.md "Cause check"): stock
gz_bridge at 923020339e writes the motor speed in rad/s into EscReport.esc_rpm ([rpm]); INDI on B saw rotor speed
9.55x low and hovered with a 2 Hz collective oscillation (z std 0.068 vs 0.007 m). On 03b1f01046 the conversion sat
inside the sim-harness commit 8ddafbdb7c (dropped by the directive). Fix: own commit `fix(gz_bridge): report
esc_status rpm in rpm` (f5f970d4aa) after the counter fix; later commits cherry-picked, content otherwise unchanged
(tip a680ce5def, old tip kept as branch p14u_backup_f3ca58fc02). Same kind as the precedent: stock SITL bug, no
INDI code, no tuning. Alternatives: ask first (cost: a blocked session for a one-line unit fix); leave B broken and
document (smoke meaningless). Overturn: owner rejects it in the digest; then drop the commit and state the limit.

## D-OWNER-Q70 (owner, 2026-12-17, via Remote Control): accept the upstream stick override for INDI (option A)
Upstream c8c12a6213 makes stick movement above MAN_OVERRIDE_SPD switch an external mode that declares
mode_req_manual_control = false (INDI) to stock Position mode. Owner answer: A, no firmware change; docs sentence added to
the docs commit of pr/indi-control-upstream (S509), smoke checks no takeover message in INDI runs (0 in 12 runs, SMOKE_AB.md).
The S509 Q70 entry in QUESTIONS.md is the non-blocking completion report of the directive 2026-12-17.

## D-P15-ROUTE (S511): check and fix per group (route check 100)
Directive 2026-12-26 item 2 ("check first, then fix, no checkpoint in between") is applied per group: a group's fix
starts once its findings are checked, and the full check table is complete before the final review. Groups a and b
are already checked (rows 1-4). Alternative: check all 36 findings first (rejected: 2 sessions produced 4 rows, and
no fix waits for the docs rows). Further simplifications taken from route_check_100.md: second keys of groups a, b
and c as one review pass over the three commits (7 and 10 keyed separately, item 8); docs findings (group g) at
sonnet/medium; one flight batch (<=30, S1 inside) after groups a-e; each commit's full SITL build is checked at P15.v
(fix agents compile the changed sources through bench/pr4_review/build.sh). Overturn: a finding checked late
changes a group's fix that is already committed (then a follow-up commit, no rewrite).

## D-P15-TOUCHDOWN (S513, 2026-12-27): two-step touchdown in the INDI mode
- Context: the second key on group b (design/pr4_check/key_abcd.md) shows that ground_contact plus descent evidence, used
  alone, removes the attitude control on a false contact during a descent (light vehicle with roll trim 0.03: 85 deg after
  0.2 s, host simulation, flag forced).
- Decision: ground_contact with descent evidence keeps the rate loop closed at the minimum thrust; only maybe_landed on top
  of it ramps the collective to 0 and cuts the increments. The thrust limits are scaled by the mean motor gain, so that the
  land detector sees the minimum thrust it expects.
- Alternatives: keep one step (rejected, N2); a longer evidence time (does not cover a real descent).
- Status S514: implemented (e4724ecfb9, e5af8e399f, dd4eb90006), host programs only. The overturn condition was met in part:
  maybe_landed is not reached at MPC_THR_MIN (0.12), because the mode has no climb rate control flag and the land detector
  then needs MPC_MANTHR_MIN + 0.01. The ground contact stage therefore lowers the command to min(MPC_MANTHR_MIN,
  MPC_THR_MIN) = 0.08 at defaults, rate loop closed. Landed in 12 of 12 gain x hover cases (9 of 12 before). Still
  overturned if a Gazebo touchdown does not reach landed.

## D-P15-R1 (S516, 2026-12-27): position lost after landing
Review R1: a lost position estimate reset the touchdown, so a landed, still armed vehicle got hover thrust.
Chosen: skip that reset only while the land detector reports landed (0330cb9a88). Rejected: deleting the reset (reviewer's fix), which would
also drop the immediate thrust recovery for a false contact in flight. Limit: if vehicle_local_position stops altogether, the land detector
clears its flags too (lpos_available, 1 s) and the hover thrust still comes back on the ground. By code reading; build and one normal
touchdown flight only. Overturned by: a host or SITL case where a false landed flag in flight holds the thrust at zero after a position loss.
Re-check S517 (design/pr4_check/recheck_r1.md, host program bench/pr4_review/law/touchdown_position_lost.cpp): landed + position lost fails on
65a0faf934, passes on 82bfd5e4bb; a false landed flag gives the thrust back at once when it clears. The limit above is confirmed by code
reading (vehicle_local_position gone -> flags clear -> hover thrust on the ground). No second fix: the reviewer's variant has the same gap,
and holding zero thrust without a land detector would cut a false landing in flight. Stated in the reply draft and in Q71.

## D-OWNER-Q71 (S519, 2026-12-27): carry-over of the PR #4 fixes to pr/indi-control
Owner: push + replies (PR #4), keep the 37 commits for now, carry over to #3, re-fly G2/G4/G5 then G3 if they hold.
Chosen: one neutral commit that renames the parameter members, then 36 of the 37 commits cherry-picked in order on 03b1f01046; result
79c686503c, INDI code and message identical to ba46c98254 (`git diff`, test files and their CMake lines excepted). Left out: 1e6285f0d7 (board file
of the other base). The library move is included, so that both PRs hold the same files. Rejected: re-applying only findings 1 to 5 (two
code versions to maintain, and the gates would not describe #4's code). Commits between the first fix and the test commit do not pass
the old unit tests. No gate verdict transfers: v4 stays with 03b1f01046 until the new freeze is flown.
Overturned by: a build or flight failure on this base that ba46c98254 does not show.

## D-FREEZE-4d47c8d3 (S521, 2026-12-27): freeze for the P16 re-fly
Freeze: `pr/indi-control` 4d47c8d3b3, flown binary cdb0d9c4 (built at 2b6258fd9d; the commit after it changes one unit test file only).
Evidence: INDI code identical to PR #4 head ba46c98254, stock modules zero diff, format 41/41 clean, F-10 grep 0, 12/12 INDI test
binaries, 3 pre-test flights (results/p16_carry/PRETEST.md, FREEZE_CHECKS.md).
Open: the v5x NuttX build of this branch failed at the NuttX `olddefconfig` step, before any INDI file compiled, cause not known. The
same INDI code built for v5x on ba46c98254 (S518). The flights start anyway, because a NuttX set-up fault does not change the SITL
binary; the build must pass before P16.2.4 closes and before any G7 statement on this head.
Alternative rejected: wait for the build (idle CPU, no effect on the flown code expected).
Overturned by: a NuttX build error that needs a change in the INDI sources; the rows flown here are then invalidated and re-flown.
Closed S522: the v5x build of 4d47c8d3b3 passes (rc 0, 0 warnings, INDI +51228 B, 22788 B free). The failure was local build state (generated
Kconfig files copied from the main checkout with its absolute paths), no source change: the freeze and the rows flown on it stand.

## D-P16-HEAD (S522, 2026-12-27): commits on pr/indi-control after freeze 4d47c8d3 do not invalidate a row
1c8c6f6661 (unit tests only), d910f1b3a4 (docs only), 8051a3aede (three comments; preprocessed tokens identical). The flown binary cdb0d9c4
stays the evidence for the v5 rows. The same docs sentence is wrong on the PR #4 branch: fixed there only after the owner's push of
ba46c98254, because Q71 names that commit. Overturned by: a code token difference between 4d47c8d3b3 and the final head.

## D-P16-G3-D3 (S522): G3 draw 3 is flown by the batch, the pre-test flight is not counted
The pre-test log has a 0.336 s logger gap, flown during a host build. Every pass/fail item of both keys equalled v4, so the re-fly does not pick a result; it was
decided for the data quality. The batch result of draw 3 counts, whatever it is.

## D-P16-ESCTYPE (S523, 2026-12-27): simulated eRPM telemetry reports DShot, G3 flown again
Fact: G3 batch 1 on cdb0d9c4 injected telemetry loss that the firmware could not see (GATES "G3 on freeze 4d47c8d3, first batch"). v4 is not
concerned: its firmware counted errors for every ESC type.
Decision: one line in gz_bridge sets esc_connectiontype to DShot when SIM_GZ_ESC_FB = 2, as the DShot driver does. Re-fly the 150 draws. G2, G4 and
G5 rows stand if their logs show no rise of esc_errorcount (the field is read nowhere else in the module); a row that has one is re-flown.
Alternatives: (a) drop the DShot condition in the firmware: rejected, it fixes a real DroneCAN case and the defect is in the simulator;
(b) re-fly only the 76 affected draws: rejected, mixes two binaries to save CPU time only; (c) keep batch 1 with a note: rejected,
19 % of the draws did not test what the gate names.
Missed because the pre-test was draw 3, without telemetry loss. A pre-test of a campaign must include one draw per injector class whose
code path changed since the last campaign.
Overturned by: a real DShot log that shows another connection type or another meaning of the counter.

## D-OWNER-Q72 (S526, 2026-12-28): owner answer A, widened
Fix the jerk feedforward leftover, measure G2.STEP_RP at the centre of gravity, new freeze and re-fly by the re-fly rule, correct the report. G3 item 5
stays a documented limit (weak motor seen as delivered torque, slow learnt gain). Pushes of 2026-12-28 do not cover the new commits. Full text: QUESTIONS Q72.

## D-P17-JERK (S526, 2026-12-28): jerk from consecutive setpoint samples
Fact: the held difference stayed up to 100 ms after a ramp and was divided by 1 or 2 loop periods instead of the setpoint interval (3 or 6 m/s^3 for a
4 m/s^3 ramp). Second key: results/p17_step/KEY2_JERK.md, confirmed on 18/18 flights.
Decision: the position loop passes the setpoint timestamp; jerk = change / timestamp interval, zero at the first unchanged sample, held at most 100 ms if
the stream stops. A single change after a constant setpoint is a step and gives no jerk, as before (the attitude setpoint already jumps with it; a
pulse on top would drive the attitude twice). Cost: the feedforward starts one setpoint later than the ramp.
Alternatives: (a) shorter hold only: rejected, still depends on the phase; (b) trajectory_setpoint.jerk: rejected, "for logging only" and 0 in offboard;
(c) plain difference without the step rule: rejected, new pulse on every acceleration step.
Known limit: a source that repeats each acceleration value in two consecutive setpoints gets no jerk feedforward.
Overturned by: a pre-test step whose overshoot does not fall, or a trajectory row that gets worse in the re-fly.

## D-FREEZE-ac424d5c20 / D-P17-REFLY-ALL (S527, 2026-12-28): new freeze, every gate row re-flown
- Freeze: `pr/indi-control` ac424d5c20, binary sha256 47b8d27a, second key results/p17_step/KEY2_FIX.md (its MAJOR fixed). Not pushed (Q72 item 7).
- Decision: re-fly all rows (47 G2/G4 + 33 + 39 G5 flights, then the 150 G3 draws). The 8 STEP_RP cells of S526 were flown on this binary and count.
- Why: every moving setpoint source goes through the changed code (G4 cruise, G5, G3 lemniscate). Hover rows (G2 rate, accel, yaw step) could be argued out,
  but the argument needs a log check and a spot cell per row, which costs about as much as scoring the row; the flights cost only CPU.
- Alternative rejected: skip G2.ACCEL xy, which passed at the limit (45.31 vs 45). Skipping only the row that could turn would look like a choice of result.
- Overturned by: a firmware or simulator change after this freeze.

## D-P17-STEP-CG (S527, 2026-12-28): G2.STEP_RP scored at the centre of gravity, post-result
- Decision: per D-OWNER-Q72 item 3, both scorers move the truth to the centre of gravity with the offset of the model file (not fitted). Limits unchanged.
- Post-result: decided after 0/6 (14-24 %) was known. Old results stay beside the new ones in GATES and in the report.
- Result: ac424d5c20 overshoot 0.0-1.1 %, settle 566-631 ms vs 450 -> NOT PASSED. No tuning and no further change of the definition.
- Overturned by: a centre of gravity in the flown model other than 65 mm above the origin.

## D-AUTO-C-G2ACCEL-Y1S2 (S528, 2026-12-28): re-fly G2.ACCEL y_amp1.0_s2 once (rule C, per D-OWNER-Q63 q1 and D-AUTO-C-G2RATE-P400S1)
Scorer INVALID (70 ms gap). Cause shown on the log: ulog dropout, publisher counter +53 in 66 ms (results/p17_refly/INVALID_YACC_S2.md). Re-flown once,
PM 46.27, counted; the invalid flight (printed PM 45.75) stays listed. "No second flight" (Q72 item 4) is about a cell below 45 deg, which this was not.
Overturn: the owner overturns the digest line.

## D-AUTO-C-N4-V6 (S528, 2026-12-28): v6 N4 first-status latency 6/9 -> v6.G5 NOT PASSED, no cause search (rule C, per D-OWNER-Q68)
Same row, same mechanism as v4 (first status sample late, continuous afterwards). Owner answer then: one bounded search, if inconclusive as flown and a
stated limit; the search was inconclusive in S504. The jerk fix is not on the path of the first publish. Alternatives: re-fly the 3 cells (rejected: they
are valid flights) or a longer allowance (owner only). Overturn: a log that shows the module, not the logger, is late or on time at entry.

## D-P17-G3-JERK-CHECK (S529, 2026-12-28): the overturn test of D-P17-JERK is not met by the v6 G3 batch
D-P17-JERK is overturned by "a trajectory row that gets worse in the re-fly". Item 5 went from 7 fails to 8. Read as not met: the per-draw change over 119
draws is centred on zero (median +/-0.002 m), one draw moved from fail to pass and two from pass to fail (by 0.004 and 0.007 m), and all fails are weak-motor draws,
whose cause (Q72) is not the feedforward. Limit: one flight per draw. Alternative: repeat flights on 12, 46, 78, 147 (rejected: no verdict depends on
them, Q72 item 5). Told to the owner in Q73. Overturn: repeated flights of the same draws on both binaries that separate.

## D-OWNER-Q73 (S531, 2026-12-28): close the round as it is, 1 A, 2 yes, 3 yes
- G2 roll/pitch step, G3, G5 and G6 stay NOT PASSED on freeze ac424d5c20, with their data in report v5. No cause search on the settling time. DONE created.
- Pushed by the owner session, checked S531 against origin: `pr/indi-control` ac424d5c20 (PR #3), `pr/indi-control-upstream` 9ae56e5b04 (PR #4),
  `pr/indi-sim` 2602241f76 (PR #2). Later commits need a new answer.
- Raw logs of build/p16_refly deleted by the owner session (0 `.ulg*` left); scores, json and params kept. A re-score of the v5 rows needs new flights.
- Alternative rejected by the owner: B, one session on the step settling cause. Overturn: a new owner directive.

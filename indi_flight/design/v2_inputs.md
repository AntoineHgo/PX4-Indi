# Inputs for report v2 (P7) and the docs page, moved out of STATE.md (S396)

Facts and limits collected during P6 that v2 must state. Sources in the cited results folders.

## v2 limits
- RATE (S378, HOLE_CLASS_CHECK_S378.md): indi_control_status gaps 271-804 ms in 5 cells (fault bits unobserved
  there; torque from rpm, not the status topic). hole_report.py counts 2 extra topics in "controller" (not GATES);
  fix only with the next hole_report change.
- STEP_RP FAILED 6/6, accel never settles, steady gap 9-10 % under drag (results/p6_g2_step_rp_s343).
- Accel xy PM 30.5-33.9 deg (z ~60), crossover 0.4 Hz; G2.ATT and G2.ACCEL FAILED (S342).
- P6.G5.11 FAILED S342 (D-Q49-FALLBACK-B): INDI holds the reset frame.
- G3 B150 draw 070 LOC (A-72, LOC070_CAUSE.md): one stale motor rpm drops measured state for all 4 motors, the
  model-only law diverges in ~0.1 s before the failsafe exit. Frozen firmware: verdict input, no fix.
- G3 PRE: 016/017 item 2 counted INDI failures (D-AUTO-C-G3ITEM2, OSC016_017_CAUSE.md); 018 fails both -> rule A.
- G3 chatter sustained in every run = accepted G4 harness artefact (D-OWNER-G4CHATTER), not an item-2 failure.

## Docs page / v2 facts
- G5.8: last heartbeat -> flag 5.26-5.27 s in both stacks, 1 Hz status; key 2 needs `--variant rc`.
- Arm blocked unless failsafe params are set after the GCS link is up (driver does it); re-arm refused while INDI
  mode selected (select POSCTL first).
- N1 moving entry thrust step 7.9-9.1 % of the 10 % limit, peak tilt ~42 deg stopping from 3 m/s.
- Outlook: read the stock hover thrust estimate instead of MC_INDI_THR_HOV; setpoint interpolation for low-rate
  offboard streams (G4 chatter).
- Limits: tiltrotor/heli, reversed motors, backup cadence; GLOBAL_INT setpoints OFFBOARD-only; no offboard-loss
  failsafe in the mode, 200 ms stale hold only; calm-hover frozen rpm not observable (Q41).

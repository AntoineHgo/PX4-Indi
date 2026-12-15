# PR #3 fix plan (P11.2, S481)

Input: design/PR3_REVIEW_CHECK.tsv (39 items on head c797ef03d4 = freeze ba446c3a + docs: 31 CONFIRMED, 8 PARTLY,
0 WRONG). Owner decisions in the comments are taken as given (QUESTIONS.md directive 2026-12-14 later, item 2).
All commits go on `pr/indi-control`, F-10 style, each with break-checked unit tests; law groups get a second key.

## Commit groups

| # | Group | Items | Law/defaults? |
|---|-------|-------|---------------|
| C1 | Rate-loop base state: filter each motor's measured state through the same delay and H as a_f and use it as base; t_f path becomes live; fault hold zeroes the increment; one discretisation (exp) in allocator and rate model | 0, 6, S2 | **law** |
| C2 | Allocator: clamp base into [0, gain] (latch), stock priority roll/pitch > thrust > yaw, collective may drop below measured, thrust ceiling MPC_THR_MAX, xy margin | 1, 2, 3 | **law** |
| C3 | Landed: zero increments while landed/ground contact; publish vehicle_thrust_setpoint while active (land detector input) | 4, 14 | **law** |
| C4 | Stale-rpm bridge from the allocator's actuator model (accessor + gain conversion) | 5 | **law** (fault path only) |
| C5 | Position-rate accel: anti-alias (use the native sampleSpecificForce path), redesign filters on rate change | 7 | **law** (outer) |
| C6 | Mode shell: setpoint_config after enterMode() succeeds (also on re-entry after kill release), entry bounds checked in enterMode(), latch geometry+gains at entry and keep the last valid allocation (no invalid publish, no frozen output), refuse `stop` while armed+active, arming_check_reply events enum (13, 20), mode_req_prevent_arming, Run() rate while inactive, `now` after copies, entry dt, pos/vel loss time bound, entry settle bounded per cycle, fallback timer < REQUEST_TIMEOUT + random request_id | 8-13, 15-20, S3 | behaviour (G5 paths), not gains |
| C7 | Parameters: G1/G2 defaults for x500, 5-inch values into airframe 4040; reuse stock vehicle limits, MPC_THR_MIN/MAX, hover_thrust_estimate; reboot_required on MC_INDI_EN; delays/limits in seconds; description fixes | 22-26 | **defaults** |
| C8 | Build/cleanup: Kconfig depends, remove dead API (S1), test file naming, msg header | 21, 33, 34, S1 | neutral (show same .text / tests) |
| C9 | Docs: SITL example that enters the mode with exact x500 params, remove parameter tables, rpm-loss >100 ms behaviour, log profile note (indi_control_status stays in debug), title case, index.md entry, G2_Y 1/omega note | 27-32, S4, S2 doc | docs only |

Notes from the check: item 0's mechanism is true but "unstable" is not shown (estimate: loop |(1-H)M| <~0.5, peaking,
not divergence); item 11's "never publish invalid allocation" alone would freeze outputs (the mixer has no timeout),
so C6 keeps the last valid latched allocation; item 12 needs the `stop` refusal before `ModuleBase::main` handling.

## Re-verification

- Every group: unit tests (break-checked), `make format`, SITL build; C1-C5 second key (code to specification).
- C1-C5 and C7 invalidate freeze ba446c3a and every flight result. C6 touches every G5 path. C8/C9 are neutral.
- Pre-test (3 flights, reference airframe 4040): hover, rate step, take-off in stock mode -> INDI -> land in stock mode.
  C1 changes the rate-loop dynamics: G2 rate margins are measured right after C1+C2, before anything else is flown.
- New freeze after C1-C8, then re-fly: G2 (rate x3 rates, accel, step), G4 (18), G5 (R1 + R6 sets), G3 B150 INDI
  (PID60 and PID item-4 cells reused: PID stack and binary path unchanged, sha checked). Report v3 -> v4 numbers.

## Risk

Set F gains were tuned on the raw base. With the synchronised base the effective plant lag changes; if G2 rate
margins fail at set F, the gains need a change, which the freeze rules and Q62 ("K stays frozen") forbid without the
owner. Q66 asks for a standing answer.

## Cost (rough, from P9.8 history; ~$5 session cap)

Code C1-C9 with tests and keys: 4-5 sessions. Pre-test + G2 margins: 1. Re-fly G2/G4/G5: 2. G3 B150 + scoring: 3.
Report v4 + docs: 2. Total about 12-13 sessions (~$60), +2-3 if a gain re-tune is needed.

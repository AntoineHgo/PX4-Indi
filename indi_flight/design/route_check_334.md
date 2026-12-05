# Route check S334 (read-only review; STATE, PLAN, QUESTIONS Q49-Q54, DECISIONS tail)

State: P6 21/32 verified leaves, none gained in 12 sessions. Q50 A will send 12 DONE rows back to TODO (verified count
falls to about 9/32 until re-scored), so "gained" below is counted from that lower base.

## 1. Order by verified leaves per session of cost
1. P6.G4.CHATTER close (Q52 rule A, PID 33.3 Hz value already in CHATTER_SCORES): ~0.2 session, +1, no flight.
2. P6.G5.7 re-score (Q53 rule B, S327 logs, no flight; N1 jump was 0.55-1.05 deg): ~1 session, +1 if the PID P->Hold
   reference is also scored from existing/one flight. Exit-edge thrust NaN must be explained, not dropped.
3. P6.G2.ACCEL re-score (Q51 rule B(i), 4 logs, no flight) then P6.G2.ATT (reuses the accel cells, no flight):
   ~1 session, +2. Check first that ATT still holds (xy not flown) before counting it.
4. Q50 A re-fly, 12 rows x 3 seeds (about 40 flights, plus G5.2): 2-3 sessions, +12 (restores the base). Best total,
   but only restores what was lost; it is the critical path.
5. P6.G5.11 xy (Q49 A): 1 session (pre-test 2 flights, then 3 seeds), +1; yaw half already PASS 3/3 on 0.5 hover value,
   so it is inside the Q50 set anyway.
6. P6.G2.RATE (Q54 rule A): key-2 script ~1 session + yaw re-fly at higher amplitude, +1 for 2 sessions.
7. P6.G2.STEP_RP/YAW (+2), then G3 PRE/B150/PID60 (+3, 230 runs, longest wall-clock).

## 2. Root decision
D-THRHOV-5IN (S318): the airframe's hover thrust was never set and P6 flights proceeded before a parameter and
scorer audit of the INDI mode. Second cause: v1 scorers were not conformed to nav_state 23 / no attitude setpoint
until rows were flown (S327-S328). Q-per-row waiting (Q49-Q54) is the symptom, now addressed by rules A/B/C.

## 3. Fresh start on P6 would
Audit config (hover thrust, thrust floor, nav_state 23, stale topics) with a 1-flight smoke test before any scored
flight; conform all scorers in one pass; fly the PID reference cell in the same batch as every INDI cell (rule A then
needs no extra round trip); ask the owner one batched question list at P6 start.

## 4. Moved since route check S333
No leaf verified. G2.RATE PID reference cells landed (PID PM 40.9/42.1 vs INDI 43.4) and Q54 asked. Q49 A, Q50 A
answered; Q51-Q54 settled by the directive. Unblocked now: G4.CHATTER (close), G5.7 (re-score), G2.ACCEL (re-score),
G5.11 xy (re-fly), G2.RATE (key-2 script, in progress). 12 rows reopen to TODO.

## 5. What to cut or batch
- One detached CPU chain, serial (A-66), scripted scoring, no agent per row: Q50 12 rows + G5.2 + G5.11 xy pre-test and
  3 seeds + G5.7 PID P->Hold reference + G2.RATE yaw high-amplitude. Agents only for the key-2 reviews afterwards.
- Do the three no-flight re-scores (G4, G5.7, G2.ACCEL/ATT) while that chain flies: they share no CPU.
- Scripts ready (bench/ lists them; not run on the fixed binary or nav_state 23, so each needs a one-line check):
  g2_step_metrics.py (STEP), g3_run.py/g3_chain.sh/g3_checks.py/g3_checks_key2.py (G3, v1 wind option, B wind 0-8/gust 12
  must be confirmed). G2.ATT is a re-score, no tooling. New tooling: only the G2.RATE key-2 script (in progress).
- Batch G3 PID60 with B150 in the same chain (same seeds); fold PRE into the chain only by owner question (it is a row).
- Stop writing per-leaf cause notes and STATE trims beyond the Q-rules; log a digest line per use of A/B/C instead.

## 6. Owner rules
Nothing crosses: limits unchanged, no firmware change (re-fly is on the fixed binary), PID values only reported. Watch
Q51/Q53 scorer changes: second key plus self-test, dropped edges and lines reported, not silent.

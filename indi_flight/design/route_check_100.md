# Route check 100 (S419, 2026-12-10, supervisor: no verified DONE leaf in 2 sessions)

Read: STATE, PLAN.tsv P8*, JOURNAL tail 5, ANOMALIES head 60, DECISIONS D-OWNER-Q59 / D-VSTEP-WINDOW / D-TUNE, RC99 last 10 lines.

1. Shortest path? Yes, with one detour. The next leaf is f1 (key 2 of the scorer window fix + re-score into TUNING_RESULTS e5), a
   short no-flight job. f2 is DONE, so f1 is the only thing between here and f3 unless step (3) is run.
2. Current difficulty is a consequence of: D-OWNER-Q59 (final set att P 9 / XY_P 0.6 / XY_VP 2.4 with a diagnose-confirm-freeze order),
   on top of D-TUNE-E2-SETB / D-TUNE-E4-Q59 (set B chosen, then margins at +-20 % found unheld). The "no DONE" gap is only that
   f1 was left open when f2 was closed (S418 agents cut by session end), not a technical blocker.
3. Fresh start: write the scorer overshoot window fix and its self-test in the same commit as the diagnosis (one key, not a
   separate key 2 pass), and run the confirming flights only after the scorer was final, so that no README quotes the old
   window (f2 README says 4.95/5.64 old vs 0.76/1.20 new). Also keep the SITL worktree out of /tmp (lost at reboot, D-DIAGDIFF-LOST).
4. Blocks f1: only key 2 (diff + self-test of track_metrics.py, sonnet medium), then re-score B and frozen -> e5, update PID notes
   (PID_TUNING_RESULTS.md, p83c_pid) that quote the old window. Use /usr/bin/python3 (pyulog). Nothing blocks f3 technically beyond f1.
5. Moved since RC99 (S283, P4 era): P4 and P5 through P7 closed (v2 PDF S401); P8.0, P8.1.a-f, P8.2.a-e4 DONE, P8.3.a-f DONE
   (tuned PID), P8.2.f2 DONE. P8.2.f1 and f3, P8.4, P8.5 TODO. Gates: none moved in P8 yet; P6 verdicts (16 of 23 PASSED)
   stand until P8.5.
6. Drop / simplify to reach f3:
   - Step (3) (<= 4 flights) is conditional in Q59 text: "only if (1) names a cause AND att P 9 still stalls". Step (1) named a
     cause (small P command + 1.4 deg undershoot), but the owner's own gate is a stall; set F plateau 1.87 m/s is milder, vstep t90 0.44 s,
     settle 0.95 s, overshoot 0.76/1.20 %, and xy PM 48.4-52.8 holds (overturn condition not met). Recommend SKIP step (3): record
     D-AUTO-C-P8.2.f (precedent) that the residual plateau is a stated limit in the report, since the allowed fix (more att P / XY_VP)
     would move the set the owner just picked and re-open margins. If the owner wants it, it is <= 4 flights, not a new question.
   - f1: do key 2 as one reviewer pass, no extra review agents (F-10 economy); skip re-scoring any run not in e5.
   - f3: freeze text = D-FREEZE entry + limits list (+-20 % margin shortfall, vstep plateau); push pr/indi-control with it.
   - Do not touch P8.4 / P8.5 prep before f3; robustness work stays paused.

# Summary, introduction, conclusion on freeze ba446c3a (S476)

Row count: the 23/16/6/1 of v2 is replaced by 22 rows counted from tab:val_summary in 07_validation.tex (19 passed incl. "with limit"/"one scorer", 2 not passed: G3, G2 step r/p, 1 not tested: G5.10). G3 and G6 stated NOT PASSED at gate level (GATE_STATUS.tsv rows G3, G6).

## 00_summary.tex (all numbers from 07_validation.tex summary table and 08_limits.tex, which cite the ba446c3a score files)
- Gate counts 16/6/1 of 23 -> 19/2/1 of 22: 07 tab:val_summary.
- Added G3/G6 NOT PASSED, reason: GATE_STATUS.tsv G3, G6.
- Rate PM worst 46.24 -> 45.26; GM 9.10-11.49 -> 9.13-11.62; DM 24.0-31.8 -> 23.9-32.1 ms: 07 sec:val_g2 rate loop.
- Accel loop xy PM 45.52-48.40 (was 30.5-32.8 not passing): 08 sec:lim_pm.
- Hover RMS 0.062-0.083 -> 0.055-0.061; mission 0.061 m/5.28 -> 0.117 m/5.244 m/s; trajectory 0.235/0.096 -> 0.249/0.088: 07 table.
- Mode switch 3.3 %, 1.37 deg (G5.7); moving entry 1.68 %, 0.86 deg (N1, max of 1.45-1.68): 07 table.
- Link loss exit 0.010 s from flag; 1.011-1.018 s from heartbeat, 11-18 ms over: 08 sec:lim_passed.
- G3: 49/150 fail, 28 early exits, 3 refused, item 1 0/147, item 2 34/119 (33 INDI only), item 5 15/119 (14 INDI only), item 3 1 (draw 123), item 4 9 shared, none counted: 07 sec:val_g3, tab:val_g3_items.
- Step r/p overshoot 14.1-25.3 %, 0/6: 07 table, 08 sec:lim_step.
- Removed: PM 30.5-32.8, step does not settle, velocity step 4.06 s, 52 draws, 4 LOC, EKF reset 0.985-1.118 m (G5.11 removed, history).

## 01_introduction.tex
- Added two sentences under Acceptance gates: G3 and G6 NOT PASSED with reason, PID reference only (GATE_STATUS.tsv). No numbers changed.

## 10_conclusion.tex
- Same numbers as summary, plus 1.66-2.25 Hz hover oscillation on six draws, 0.52 deg reserve: 08 sec:lim_g3, sec:lim_pm.
- Four losses of control on the earlier campaign: 08 sec:lim_g3 (history, marked as earlier).
- Outlook: removed "missing margin in the horizontal accel loop" (now passes), added 2 Hz oscillation and step overshoot.
- Deleted "weaker recovery than stock on draws where both flew" (no ba446c3a source checked; replaced by item 2/3/5 INDI-only counts).

## 09_bringup.tex
- \ref{sec:lim_passed} still exists (08_limits.tex l.159); no change.

## Unverified
- Conclusion: whether the changes between freezes removed the draw-70 cause (same text as 08 sec:lim_g3, marked Unverified in conclusion).
- Intro "G6 requires G3": taken from GATE_STATUS.tsv, not re-read in GATES.md.

## Found outside scope, not edited
- 07_validation.tex l.4 still says "Of 23 gate rows, 16 passed, 6 did not pass and 1 was not tested", contradicting its own table (22 rows, 19/2/1).

## Orchestrator check (S476)
- Row count 22/19/2/1 re-counted from tab:val_summary verdict column: confirmed. 07_validation.tex line 4 fixed to the same count (was 23/16/6/1).
- "G6 requires G3": resolved, MISSION.md G6 text ("pass G2, G3 and G5"); no longer Unverified.
- indi_report_v3.pdf built before the 07 line-4 fix; rebuilt in P9.9.4.

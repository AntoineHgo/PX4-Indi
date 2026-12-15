# Fixes for REVIEW_FIGS_S479 (S480)
Files: report/pdf_v3/chapters/07_validation.tex, 08_limits.tex, bench/report_figs_v3/p10_flight_figs.py (re-run from cache, selftest OK), figures p10_*.pdf/png, indi_report_v3.pdf (87 pp, 0 undefined refs).
- MAJOR 1 (F11 PID cause): 08_limits.tex caption now says PID accel command stays near 0.9 m/s^2 while the vehicle does not accelerate, cause not investigated, MPC_ACC_HOR not the limit; "rise time" -> "measured rise time". Same not-investigated caveat added once in ch 07 intro before F08-F10. Unverified: I did not re-check the 0.9 m/s^2 figure against the logs, it is quoted from the review.
- MAJOR 2 (F10 take-away): 07_validation.tex: "back at pre-gust level" removed, replaced by "both stacks show a second bump, 0.07-0.10 m INDI, 0.13-0.15 m PID" (numbers from review, not recomputed).
- MAJOR 3 (F11 INDI settling): reworded to "still 4-5 % above 2 m/s at 5 s (2.08-2.10), no settled value claimed"; creep claim dropped. Plot not extended to vhold.
- MINOR 1: script legend label "setpoint (INDI seed 1)"; caption says setpoint height differs up to 0.08 m between runs.
- MINOR 2: y label "height above ground rest [m]" (script); caption states it.
- MINOR 3: F10 title now "gust_y (gust_hover18)"; caption says y deflection is observed, dir_deg mapping not verified.
- MINOR 4: F08/F09 captions say lem6 INDI seeds 1-3 are from the earlier run of the same freeze.
- MINOR 5: ch 07 intro and F11 intro (ch 08) say "3d97667b = sha256 of the SITL binary built from commit ba446c3a"; FIGS_P10_S479.md updated likewise.
- MINOR 6: note only, no change (figure uses ground-truth vx).
- "Earlier v3 figures": review lists none beyond F08-F11; nothing changed there.
Unverified: the claim that 3d97667b is the sha256 of the binary built from ba446c3a is taken from the task instruction, not checked.

## Re-check S480 (MAJOR 1-3)
- MAJOR 1 (F11 PID cause): FIXED. 08_limits.tex:72: "the PID acceleration command stays near 0.9 m/s$^2$ while the vehicle no longer accelerates; the cause is not investigated and MPC\_ACC_HOR is not the limit"; "measured 10 to 90% rise time of 1.9 s" (not a controller property). The 0.9 m/s^2 value was not re-read from logs in this check.
- MAJOR 2 (F10 take-away): FIXED. 07_validation.tex:381: "back at the pre-gust level" removed; now "after the peak both stacks show a second bump, 0.07 to 0.10 m for INDI and 0.13 to 0.15 m for PID".
- MAJOR 3 (F11 INDI settling): FIXED. 08_limits.tex:72: "still 4 to 5 % above 2 m/s at 5 s (2.08 to 2.10 m/s); the 5 % band is entered only near the end of the window and no settled value is claimed"; creep claim gone.

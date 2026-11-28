# Fixes for ch08_09_A_B_review.md

Build: /tmp/indi_pdf_fix89, no undefined reference, no error. Three box warnings (two underfull, one overfull of 1.25 pt) not located.

| Id | Result | What changed / source checked |
|---|---|---|
| B-1 | fixed | ch08 params list: ID_OK 0 is the identification start state, flown only in G6 (6 of 58 lost control, ref sec:lim_g6), healthy vehicle only, all margin and mode results at flag 1. Hover step 1 repeats it with pointer. Checked against ch06/ch07 text. |
| M-1 | fixed | ch08 params intro rewritten (two columns, do not load reference values). Added EN/POS_EN bullet and ACT_TC bullet (keep 0.05, 0.033 is simulated motor). Checked against appendix A tables. |
| M-2 | fixed | A: ID_OK reference "1 (flown); file holds 0"; Notes sentence added. |
| M-3 | fixed | B errata archive-2 now names scenario O6 (z-sine, mass +15 %, p = 0.010), as given by the review. Not re-read at external_review_s59.md. |
| M-4 | fixed | ch08 check 5 reads the rotor-speed rise time, compares with 0.033 s and sec:lim_g3; acceptable value added to open list. ch07 unchanged. |
| M-5 | fixed | ch08 identification: "this step of the chain", time constant only, roll axis, one airframe; yaw caveat added to step 4. |
| M-6 | fixed | ch09: "ready for free flight" wording and pointer to ch:bringup. |
| m-1 | fixed | "+60 ms" kept with note that the sign convention was not checked (not verifiable here). |
| m-2 | fixed | ref now sec:inner_guards (label exists); CA geometry and W_MAX 0 cases added. |
| m-3 | fixed | check 12: "Open: no numeric criterion"; in open list. |
| m-4 | fixed | check 4 qualified as firmware rule, hardware unverified. |
| m-5 | fixed | check 9 margin rates stated (800 Hz roll rate, 400 Hz outer loops and pitch attitude). |
| m-6 | fixed | frozen-telemetry sentence reworded as proposed. |
| m-7 | fixed | "Both modules read instance 0 only". |
| m-8 | fixed | development-trail wording removed. |
| m-9 | rejected | Review says no change needed (value verified). |
| m-10 | fixed | C1 row: five evidence limits, 0.15 m and 1.6 deg (checked in ch06 lines 87-88). |
| m-11 | fixed | "The stability limits that were measured are met". |
| m-12 | fixed | "A suggested order:"; code item says the position module lacks the frozen-value check. |
| m-13 | fixed | A and ch04:429 (one line outside the named files, same wording). |
| m-14 | fixed | "Delay of the actuator model." |
| m-15 | fixed | (a) SENS_GNSS0_DELAY moved to a sentence after the list; (b) acro/response parameters bullet added; (c) no change needed. |
| m-16 | rejected | Review says note only; units consistent inside the report. |
| m-17 | fixed | "no in-flight behaviour". |
| m-18 | fixed | G3 evidence now lists g3_campaign_f10/ and g3_refly_actc_s212/ (both exist in results). |
| m-19 | fixed | Intro sentence before stages table; Open points added to the chapter intro. |

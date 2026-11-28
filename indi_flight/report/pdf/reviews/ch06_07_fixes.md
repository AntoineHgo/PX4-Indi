# Fixes for ch06_07_review.md

Build: lualatex into /tmp/indi_pdf_fix67, no errors, no undefined references.
Review "ch06" = 06_validation.tex, "ch07" = 07_limits.tex.

| Id | Status | What changed / source checked |
|---|---|---|
| 1 | fixed | Gain-range paragraph rewritten: ratio of controller gain to plant gain inside 0.8-1.2; parameter 0.62-1.69 times because of the inertia scale. Factor table "(see text)" replaced. Source: review values (g3_draw.json range, not re-run). |
| 2 | fixed | Invalid pre-repair times (60.67, 60.91, 60.78, 61.03 s, "below 40 deg") removed from ch06 and ch07. Repaired-build result added: 60.59 s, peak 75 deg, PID 37 deg. Table rows, ch06 key result and ch07 text updated. Source: q31 README section 3 and table (checked). The sentence "a different time constant does not change the outcome" was removed, because it rested on the invalid runs. The old "counter-torque 55 to 80 %" measurement in ch07 was also pre-repair; replaced by the repaired-build pitch-rate peak (194 vs 102 deg/s, README section 4). |
| 3 | fixed | Four flights (draws 0 to 3), real time, saturation-weak-motor draws excluded; ch06 table, ch06 text, ch07. Source: route B campaign run_000..003, chain_speed 1, GATES (checked). markdown 04_limits has the same error (outside scope). |
| 4 | fixed | Cell is an acceleration cell on the x axis; both break points defined in the Flights paragraph. Source: G2_SCORES.md, GATES break-point table (checked). |
| 5 | fixed | Paragraph after the factor table (ch06) and one sentence in ch07. Source: GATES route B / S225 text (checked). |
| 6 | fixed | 3.9 %, delay +2.9 to +6.7 ms with telemetry delay; ch06 G6 table and ch07. Source: actc_grid README note and REFIT_INST0.md (checked). ch08 line 124 still says 3.7 % (not my file). |
| 7 | fixed | Arming-check paragraph in G7; table uses final-head values (244 tests; 75 files dropped; format and size at final head); "firmware-only branch" and "main line" defined/replaced. Source: GATES G7 verdict and note (checked). |
| 8 | fixed | G8 keyresult "PASSED, with limits": 6 of 7 pass, check 7 not applicable, 47 claims (20 checked), limits. "G8 is this report" reworded. Source: GATES G8 verdict (checked). |
| 9 | fixed, caveat | Entry "G2 inner-loop cells" added, and the 0.88-1.02 box added to the G3 controller time constant entry (GATES line 789 checked). The Q16 wording itself could not be verified (GATES only says "Spot (Q16 A)"); owner should confirm. |
| 10 | fixed | 22.5 ms gap, 11.25 ms over nominal, limit 10 ms (G2_SCORES.md checked). |
| 11 | fixed | Caption now key 1: 218/297 pass; either key: 213 pass, 84 fail. Figure code uses key 1 status. Counts recomputed from SCORES.tsv (218, 246, 213 pass). |
| 12 | fixed | Amended item 5 rule put in the list; duplicate sentence shortened. |
| 13 | fixed | Item 3 attitude-mode roll/pitch mean 1.0 deg added (GATES line 306); watchdog criteria added to item 1 (height below 0.3 m, tilt above 60 deg for 0.5 s; SCORES.tsv outcome strings). |
| 14 | fixed | "Saturation corner C3, ten flights". |
| 15 | fixed | Thrust 35.1 % of nominal, motor 3 limited to 70.9 % of nominal output (ch06 and ch07). |
| 16 | fixed | Blend time constant (MC_INDI_ACT_BLD, ch03) from 1.0 s to 0.10 s; default 1.0 s checked in ch03 table. |
| 17 | fixed | Caption says key 1. |
| 18 | fixed | "57 of 66 caught; new tests catch the other 9" (GATES G7 text: 9 survivors killed by later tests). |
| 19 | fixed | Margins 1.9 and 3.0 deg and "one key only" in the G2 table (46.9-45, 48.0-45). |
| 20 | fixed | Method section states the full campaign was flown on an earlier simulator build. |
| 21 | fixed | Amendment entry says the 20 % box leaves margin over the 10 % identification accuracy. |
| 22 | fixed | "Two measurements" sentence removed (see 2). The "counter-torque" axis could not be verified at source (GATES line 766 does not name the axis), so that claim is gone. |
| 23 | fixed, changed | Impact added with 25 % difference. The review's reasoning (25 % outside the box) is wrong: 164/205 is about 0.8, the box edge. Text says that, and that yaw rate margins were not flown at the final configuration. |
| 24 | fixed, unverified | Unit written as kg m^2 and impact sentence added, as the review proposes. The unit and the "no yaw test measures its error" statement are not in the source; owner to confirm. |
| 25 | fixed | "at the final configuration", plus impact (model of the actuator, no blend, margin effect unmeasured). |
| 26 | fixed | "not refused or flagged by the check" added. |
| 27 | partly checked | ch08 now exists: it has the time-constant fit, telemetry latency check and tethered start. It has no low-battery or sag test. ch07 gives the battery repeat as advice in its own sim-limits item, so left as is. |
| 28 | fixed | "in its source chapters" removed. |
| 29 | fixed | 19 of 19 corner failures added to ch07. |
| 30 | fixed | Pointer to the linear-model section of ch05 in ch07. |
| Chapter-level: jargon | fixed | "firmware-only branch" and "main line" defined/replaced. G1 symbol clash: ch07 already says "control effectiveness". |
| NOTES_G items | no text change | 79 of 297, 4 of 8 / 7 of 8, mass 1.3, G1.1 sign: ch06 already correct. |

# Design text for report v3 (S470): change list

Copy: report/pdf_v3 (from pdf_v2, no build/, no PDF; v2 -> v3 in build.sh, main.tex, preamble.tex titles). Compiles (latexmk lualatex, 66 pages, rc 0; build/ and PDF removed afterwards).
Firmware source: pr/indi-control ba446c3aa1 (worktree /tmp/indi_pr_control_f5).

| file | section | change | source |
|---|---|---|---|
| 04_inner_loop.tex | Checks on the rotor-speed data | "valid only if all four" replaced by per-motor treatment; entry still needs all four | p95_f1/README.md design 5, IndiControlCycle.cpp updateRate |
| 04 | Switching and blending | measurement valid while at least one motor usable | IndiControlCycle.cpp `torque_meas_valid = measured_any` |
| 04 | new sec:inner_motorloss | F1: flagged motor takes modelled state at once (20 ms sample age = debounce), 0.05 s hold + 0.1 s linear ramp (eq inner_recover), gain learns at share 1, all stale = model only | p95_f1/README.md, p95_f2/README.md item 5, IndiControlCycle.hpp kRecoveryHold_s, kRecoveryBlend_s |
| 04 | new sec:inner_reentry | F2: gains + rate blend state kept 10 s while armed, one entry only, disarm discards; entry refused above 20 deg tilt / 1 rad/s (constants) | p95_f2/README.md items 1-4, IndiControlCycle.hpp, DECISIONS D-P95-F2-DESIGN |
| 05_outer_loop.tex | Position and velocity controller | stock integral gain stays zero; pointer to xy integral | IndiPositionLoop.cpp |
| 05 | new sec:outer_xyint | F5/F5b: xy velocity-error integral, K_I = MC_INDI_XY_VI_Z * MC_INDI_XY_VP (0.48 1/s^2), clamp 2 m/s^2 (~11.5 deg), holds (entry jerk limit, allocator saturation, tilt limit, thrust limit, margin 1e-3), rejected cycle, cleared landed/entry, kept over 10 s exit | p95_f5/README.md, p95_f5b/README.md, IndiPositionLoop.cpp l.196-247, kLimitMargin |
| 05 | Limits (eq outer_collective) | z fix: collective = -T_c . z_b / g_t on measured attitude; tau still used for limits, z_b,d, feed-forward; projection <= 0 gives T_min | design/tuning/ZFIX.md, ZFIX_KEY2.md, indi_accel_control.cpp l.495 |
| 05 | Parameter table, constants | MC_INDI_XY_VI_Z row (0.2 rad/s, range 0..2); clamp listed as constant | mc_indi_control_params.yaml |
| 09_bringup.tex | reason codes, bench table, first flight | codes 6-8 (enum NotReady); entry-bounds row; per-motor switch and re-entry text; removed validation numbers (bumpless-entry %, "four of 150 draws") | McIndiControl.hpp NotReady |
| A_parameters.tex | table + intro | MC_INDI_XY_VI_Z row; constants without parameter listed | yaml at ba446c3aa1 (all other defaults equal the v2 table) |

Unverified / notes
- 4.8 deg phase cost of the integral is arithmetic (F5 README says not measured); chapter 5 states it as arithmetic, tagged \textit{(Unverified)} in the text.
- ZFIX: climb reduction on tilt steps not flown (ZFIX.md); chapter states the mechanism only.
- Entry bounds apply only while the mode is not active (entryAllowedAtAttitudeAndRate returns true when active). M1 details (shared predicate, not-ready after 100 ms selected-but-not-running) only listed as reason codes 7, 8.
- Chapter 9 still cites ch 8 (sec:lim_passed, sec:lim_g3 removed from 09) which is outside my scope.
- Contradictions with OUTLINE: none.

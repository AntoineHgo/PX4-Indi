# NOTES_H: chapters 08, 09, appendices A and B

Build: latexmk lualatex into /tmp/indi_pdf_w89, no figure step. Two passes, no errors, no undefined references.

## 08 Hardware bring-up
Sources: report/06_bringup_checklist.md (checks B1-B11, 6.4 first hover, 6.5 identification, 6.7 unverified), design/airframe_requirements.md (R1-R4), ch07 (notch filters, 50 Hz arming rule), yaml of the rate module (W_MAX 0 refuses arming).
- Checklist 6.2 still says W_MAX 0 "disables" the measured torque; the yaml and ch03/ch04 say it blocks arming. Ch08 follows the yaml.
- Identification accuracy "3.9 %" aligned to results/actc_grid_s209/README.md line 19 (tau <= 3.9 %; per-motor tau_up 3.7 %).
- Unverified: required telemetry rate, acceptable telemetry latency (ms), minimum loop rate and CPU limit, tachometer tolerance, real trip time of frozen detector, real DShot loss behaviour, second esc_status instance, guard values on hardware, identification on a real log. All carried from checklist 6.7 as "open".
- Unverified: check 12 acceptance wording ("vibration and electrical noise do not change the result") is mine; checklist B11 gives no criterion.
- Unverified: "400 or 800 Hz tested rates" from the checklist (G2 tested 800 and 400, 267 reported only).

## 09 Conclusion
Sources: GATE_STATUS.tsv, ch01 table, ch06/ch07 numbers (49.1 deg, 46.9 deg, 3.46e-4 vs 5e-4, 6 of 58, 47 unverified, v6x overflow 23.5 kB).
- Future-work list is assembled from ch07 limits; order of priority and the items "reduce flash use" and "extend position module to frozen-value checks" are my wording of stated limits, not a decision of the owner. Unverified as plan.

## A Parameters
Sources: src/modules/*/*_params.yaml (defaults, units, ranges, injection parameters), bench/params/quad5in_indi_defaults.params (reference values), rows copied from ch03/ch04 tables.
- Reference column for rows not set in the reference file equals the firmware default (as ch03 states).
- Units K: 1/s (ch03) while the yaml says rad/s; G2_Y rad/s as yaml.
- The comments in the .params file say "yaml default 320/210/30"; the yaml now has 1757/1640/205 (ch03 notes this). Yaml used.
- Unverified: the parameter file sets MC_INDI_ID_OK 0 but its comment says bench runs set 1; the reference value 0 follows ch03.
- Unverified: MPC_THR_HOVER 0.137 and MPC_THR_MIN 0.05 copied from ch04, not re-read from the airframe file.

## B Traceability
Sources: report/A_history_errata.md (history, errata, simulator defects), results/errata.md, DECISIONS.md headings (list of ids), GATE_STATUS.tsv (evidence), git log of gz_bridge, directory listing of src/lib and src/modules.
- Decision meanings are one-line readings of the headings only; I did not reread each entry. Unverified for: D-GAP, D-RATE-BLD, D-HANDOVER, D-KY, D-ALTCTL-Z, D-ID-OK-LIMIT.
- Code-map roles come from header comments of the helper units.
- Evidence column uses only folders named in GATE_STATUS.tsv; G1 lists none. The campaign folders (e.g. g3_campaign_f10, g3_refly_actc_s212) exist but are not in the evidence column and were not added.
- Turning-point session ranges follow A_history_errata.md; its own stage 5-7 ranges are flagged unverified there. The S260 "this report" and S258/S259 arming entries come from GATE_STATUS and DECISIONS headings.
- A_history_errata.md A.4 table is older than GATE_STATUS (G6-G8 "open"); GATE_STATUS used.
- Errata archive-2 wording ("hover-effort result ... 4 %") paraphrases "O6 significantly better, 4 %, p = 0.010"; the metric name was dropped.

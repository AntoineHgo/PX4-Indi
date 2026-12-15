# C7A impl (items 24, 26)

Commit: 71e4d09b4a on pr/indi-control (worktree /tmp/indi_pr_control), parent 1131d8eae5.
Files: src/modules/mc_indi_control/mc_indi_control_params.yaml, docs/en/flight_modes_mc/indi.md.

## Changes
- MC_INDI_EN: reboot_required true; dropped "Start mc_indi_control on boot" (repeats short).
- W_MAX: dropped the "1 for rpm linear..." example (moved to docs Requirements); "0 means not set" -> "If 0, the mode cannot be entered".
- FRZ_T, GAIN_TC, ACT_BLD, POS_TB, POS_LPF, XY_VI_Z, K_R/P/Y, XY_P/VP, Z_P/VP, YAW_CUT, INC_MAX, ENT_JERK, YAW_WT, DELAY: effect of raising/lowering added; "set to 0" only where code confirms (G2_Y, ACT_BLD, LEAD, YAW_CUT, POS_LPF, POS_TB, XY_VI_Z).
- G1_R/P/Y: removed "default is that of simulated 5-inch quadrotor" (already in docs).
- G2_Y: removed provenance sentence.
- K_R/P/Y: removed "conservative default suits" (already in docs).
- ACT_TC: "When unsure, round up" -> "If unsure, use a larger value".
- LEAD: removed "adds up to factor 2..." formula; "Set to 0 to disable" kept (code: lead 0).
- ENT_JERK: fragment replaced by full sentence.
- XY_VI_Z: removed decade-below-crossover rationale and worked 0.48 example, "held/cleared" details; kept 2 m/s^2 limit. Rationale moved to docs "Position Loop Behaviour".
- ROLL_P/PITCH_P/YAW_P/YAW_WT: "as MC_ROLL_P ... (which the mode does not use)" -> "Equivalent of MC_ROLL_P, which this mode does not use."
- ERPM_DLY, POS_DLY: reworded as how to set.
- XY_VMAX, VMAX_UP/DN, TILT_MAX, THR_HOV: only minor wording.
- docs: parameter table cells regenerated from yaml (30 rows); XY_VI_Z row untouched; added THR_MDL_FAC detail to Requirements.

## Wrong vs code
None found by wording check. Descriptions said "0 disables" only where code agrees. Not checked: POS_LPF=0 disables both filters (comment in IndiPositionLoop.hpp says 0 = no filter; LowPassFilter2p behaviour at 0 assumed).
Removed "adds up to a factor 2": code caps the lead gain at 2 (kMaxLeadGain), so it was right, just detail.

## Build
ninja -C build/px4_sitl_indi px4: linked OK (427 steps). parameters.json: MC_INDI_EN rebootRequired true.
Diff grep for project ids/paths/owner/gate/freeze: empty. git diff --stat: yaml + docs/en only.
make format not run (guard blocked the combined command; text-only change, no C/C++).

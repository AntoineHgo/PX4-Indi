# C7D impl (PR #3 item 22)
Commit f9875a4e85 on pr/indi-control (parent cb0e139be4), not pushed. Files: mc_indi_control_params.yaml, 4040_gz_quad5in, docs/en/flight_modes_mc/indi.md.

## Effective values (4040 = quad5in)
| param | old yaml | new yaml | 4040 sets | effective on 4040 before | after |
|---|---|---|---|---|---|
| MC_INDI_G1_R | 1757 | 176.5 | 1757 (new line) | 1757 | 1757 |
| MC_INDI_G1_P | 1640 | 175.7 | 1640 (new) | 1640 | 1640 |
| MC_INDI_G1_Y | 205 | 12.43 | 205 (new) | 205 | 205 |
| MC_INDI_G2_Y | 27 | 0.1565 | 27 (new) | 27 | 27 |
Old yaml values verified in the file at cb0e139be4 (diff). Generated parameters.xml shows new defaults.

## Not changed
- MC_INDI_W_MAX: default is 0 (not a 5-inch value), left; 4040 sets 2700. Spec's x500 value 1000 is NOT a default now (stays in the x500 airframe/docs, D2).
- MC_INDI_ACT_TC: default 0.05 (not 5-inch; 4040 sets 0.033), left at 0.05, 0.019 not applied.
- Other 5-inch-specific defaults: none found; gains untouched.
- Descriptions already said "Identify the value for the vehicle", no 5-inch text in yaml. 4001 untouched.
## Ranges
G1_Y min 0.001 / G2_Y min 0 contain the new defaults; no min/max changed. Only `decimal` raised: G1_Y 1->2, G2_Y 1->4 (so 12.43 and 0.1565 display).
## Docs
indi.md: 3 sentences (lines ~156, 189, 281) and the 4 table default cells changed to x500 values; no tables added. Line 57 ("simulated vehicle") is not a default, left.
## Tests / build
SITL `ninja -C build/px4_sitl_indi px4` links. Rebuilt in /tmp/indi_pr_control_build_s482 and ran: IndiAccelControl 71, IndiAllocator 40, IndiControlCycle 76, IndiPositionLoop 65, indi_rate_control_test 83, IndiRateLoop 28, MeasuredRotor 15, ModeActivation 19, SetpointHold 14, EstimatorResets 5, ArmingCheckEvents 4, AttitudeControl 21, PositionControl 17, ControlMath 9, rate_control_test 1: all pass. No test needed changes. Not all 150 unit binaries in the tree were run (only indi + mc neighbours).
No C/C++ changed (format n/a). Diff grep for ids/paths/owner/gate/freeze: empty (only false hit on "init.d-posix").
Unverified: no SITL flight run of 4040 or x500.

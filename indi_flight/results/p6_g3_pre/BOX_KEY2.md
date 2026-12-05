# Option-B G3 sampler and runner: independent check (reviewed commit e8e5315c1f)

Verdict: AGREES (no BLOCKER; one MAJOR needing an owner/orchestrator reading; MINORs below).
Read-only. Spec: RETEST_PLAN.md option B row + "Owner answer Q40"; MODE_GATE_AMENDMENTS.md "## G3"; GATES.md G3 factor table + Q22/Q24/Q27/Q28 box text.
Code: bench/g3p6_sample.py, bench/g3p6_run.py, bench/tests/test_g3p6_sample.py (g3_sample.py unchanged by e8e5315c1f; commit adds only the 3 new files).
PORT_README.md was not read before writing this.

## Checked and matching the spec
- Counts: campaign(150) = 120 lhs + 6 corners x 5 (split_counts(150), CORNER_FRAC 0.2). Pretest 20 = 15 extremes + 5 sampled.
- Wind: steady <= 8 (g3p6_sample.py:30,52), peak total <= 12 (:31,54), steady <= peak-1 (gust amp >= 1), peak lower bound 3 and direction unchanged (G3 table).
  Seed 7 campaign: max steady 8.0, max peak 12.0. C4 pins steady 8, peak U[9,12] (old 5 / U[6,9]); C3 gust pinned to 12.
- No saturation: sat_on is 1.0 in every LHS/corner point (g3_sample free_point/lhs_points); the only C3 pin that set it is removed (:34). Seed 7: 0 saturation runs of 150.
- No weak motor with sag: 0 of 150 and 0 of 20 draws; pinned-corner precedence is right (C6/x_weak keep the weak motor and drop sag; C2/x_sag keep sag and drop weak).
- G1 error x[0.8,1.2], tau x[0.5,3] with asymmetry, delay, mass, inertia, vibration, GNSS box (+-50 ms), ACT_TC r x tau_mean x 0.033 (r U[0.88,1.02]): all inherited unchanged from g3_sample; corners C1,C2,C4(G1),C5,C6 unchanged (CORNERS_P6 copies g3_sample, only C3 differs).
- Application (dry-run of runs 130/135/145, code read): wind -> disturbance.py --wind-steady/--wind-peak (peak is TOTAL, amp = peak - steady, m/s), duration covers event+traj+hold; onset at event-segment start = after INDI entry (+3 s settle).
  Sag -> SIM_GZ_THR_SC ramp 10 s from event start; weak motor -> SIM_GZ_EC_MAX scaling at event start; ERPM loss/frozen -> SIM_GZ_ERPM_LOSS/FRZ bit at event start + start_offset_s (1-5 s) with duration 2 s/1 s; all after entry (runner :210-256).
  G1 -> MC_INDI_G1_R/P/Y (k = e / I_scale, x airframe nominal), ACT_TC -> MC_INDI_ACT_TC in s (0.0173 for run 130 = 0.9859 x 0.5314 x 0.033 OK; build_run re-derives and refuses a stale actc block), set before arming. gz-side: delays, vibration, IMU noise, GNSS latency, SENS_GNSS0_DELAY, mass/inertia/tau variant at boot. `not_applied` empty in all three dry-runs.
- Flight order matches amendment + Q33: arm, stock take-off 3 m, POSCTL hover, INDI entry, settle 3, event hover 23, lemniscate via trajectory_setpoint, hold 35 (>= 20), no step_roll, 100 % INDI (mode "indi").

## Findings
MAJOR 1. Telemetry dropout (and latency) is applied from boot, not after INDI entry.
  g3p6_run.py:81 puts SIM_GZ_ERPM_DRP (and :99 boot_params SIM_GZ_ERPM_LAT) into the boot environment, so a 0-20 % dropout (40 % of runs) is active during take-off, POSCTL hover and the entry.
  MODE_GATE_AMENDMENTS.md "## G3", row "Telemetry dropout / loss ... AMEND: Same draws, applied after entry". Loss and frozen are applied after entry; dropout is not. GATES table says dropout is "whole flight", so the two texts conflict;
  either set SIM_GZ_ERPM_DRP at the event-hover start, or record the boot-time reading as a stated choice. Not changed by option B (same as v1 behaviour), so this is a port issue, not a box issue.
MINOR 2. Weak-motor share silently drops. Sag stays 40 %; weak motor falls from 30 % to about 18 % of LHS draws (weak is the factor dropped, g3p6_sample.py:42-47). Seed 7: 32 weak of 150 (corners incl.), 63 sag of 150. Spec says only "no weak motor together with sag" and does not fix which one gives way; the docstring (:9-12) states the rule but not the resulting share. State it in the G3 result (or drop sag instead if 30 % weak matters).
MINOR 3. Stale label: corners C2/C3/C4 still carry mode_forced = "position (D-G3-STICK-FACTORS)" (15 runs); mode is "indi". Cosmetic, no effect (g3p6_run forces build_run to "position" itself, :73).
MINOR 4. Import side effect: importing g3p6_sample mutates g3_sample globals (decode, CORNERS, MODE_MIX) for the whole process (:68-70). g3p6_run.py does not import it, so flights are unaffected; any script importing both and then using g3_sample (e.g. its refly()) would get the option-B box.
MINOR 5. Steady wind is drawn U[0, min(8, peak-1)] with peak U[3,12]: 8 m/s steady occurs only in C4/x_wind and rarely in LHS (needs peak >= 9). Within spec ("steady 0-8") and identical in construction to v1; reported so the result text does not claim uniform 0-8 steady.
MINOR 6. C3 redefinition (gust 12, mass +30 %, no sat) is a judgement the spec leaves open ("6 mild corners"); it keeps 6 corners and 5 runs each. Consistent with option B; should be named in the result.

## Does the self-test bite? (mutations of copies under the scratchpad, repo untouched)
- WIND_P6 max 9: FAILS (test_box_10000_draws). GUST_PEAK_P6 max 13: FAILS (same test).
- C3 saturation pin restored: test_box and test_pins pass, test_campaign_counts_and_corners FAILS (saturation check per run). OK because free_point never draws sat, so only the campaign test can catch the pin.
- Stacking rule removed: FAILS (weak together with sag). MODE_MIX reverted to position: FAILS (mode == indi).
- Not detected: mutating DIMS_FREE does nothing (sat is structurally off in free_point); no test pins the weak share or the C4 steady/peak lower bound 9 beyond the corner assert (that one is in test_campaign). Acceptable.
- Test run on e8e5315c1f: 4/4 PASS.

Known/not a finding: pretest index 8 x_saturation has saturation on (outside the box, not flown); the test exempts it explicitly (test_g3p6_sample.py:78-79).

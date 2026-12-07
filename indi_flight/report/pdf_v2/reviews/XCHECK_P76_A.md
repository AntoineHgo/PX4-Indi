# XCHECK_P76_A: chapters 00-05 against sources

Checked: chapter 00 verdict counts (23 rows: 16 pass, 6 not passed, 1 skipped, matches inventory) and every figure (margins, 0.062-0.083 m, 0.061 m, 5.28 m/s, 0.235/0.096 m, 0.37 %, 0.93 deg, 52 draws, 4 LOC, 0.985-1.118 m, 4.06 s, 30.5-32.8 deg); all parameter tables of ch 04 and 05 (defaults, units, airframe column) against the yaml and airframe 4040; constants in text (20 ms, 100 ms, 200 ms, 0.03 s, 1000 rad/s^2, 0.5/1.2, 0.15, 0.2 s, 0.6 s, 10 %, 0.05, 50 m/s^3, 3 rad/s, 0.1 s, 0.5, 0.1 ms to 0.5 s, 30 ms).

## Findings
1. MAJOR, 04_inner_loop.tex:318-320: unit of K_R/K_P/K_Y was "1/s", the parameter file says rad/s. Fixed to rad/s (same as appendix A).
2. MAJOR, 04_inner_loop.tex params text: K_Y flown. Airframe 4040 sets only K_R and K_P (8.5). results/p6_refly2/FREEZE_CHECK.md: flown-vs-shipped check, 0 unallowed mismatches in 16/16 logs, K_Y shown with no override, so yaw flew the firmware default 10 (the inventory header "K_R=K_P=K_Y 8.5" is wrong for yaw). Table already had "---"; added a sentence stating 8.5 roll/pitch, 10 yaw.
3. MINOR, 01_introduction.tex:~16: "tens of milliseconds" rotor lag, made concrete: time constant 0.033 s (the phrase was in chapter 01, not 02).

## FLAG resolutions
- 00_summary.tex:20 (link-loss 0.010 s vs 1.013-1.014 s on last heartbeat): statement verified (inventory G5.8, 3/3 on the flag reference, old heartbeat reference 1/3). Text kept; the heartbeat reference is stated in 07_validation.tex:280 and 08_limits.tex:184. FLAG comment deleted.

Gate table in ch 01 is descriptive (what each gate checks), no verdicts, consistent with the inventory.

unverified: ch05 "nominal period of 10 ms" (not found in firmware constants); equations/signs in ch 02-05 not re-derived; ch 03 architecture prose (topic names, mode flow) not checked against code beyond the timeouts; chapter 06 cross-reference \cref{ch:06_analysis} assumed to exist.

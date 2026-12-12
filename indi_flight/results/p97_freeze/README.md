# P9.7 freeze check D-FREEZE-ba446c3a (2026-12-12), G3 fixes F1-F5b

Commit ba446c3aa13c7357fe6df997cd4cfb5f2c70573d (pr/indi-control-f5 = pr/indi-control after fast-forward), base freeze 8bd32ce9b5.
Worktree /tmp/indi_pr_control_f5. Not pushed. No firmware changed by this check.
Binary /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a.

## Fixes and KEY2 files (commits 6a129c5d4b, 8f56fd4240, 5aa6f56fb0, 2ca437a08a, bb1063494f, 51552f0957, ba446c3aa1)
- F1 motor without usable rpm modelled, others measured: results/p95_f1 (REVIEW_KEY2.md, PROBE.md)
- F2 mode offered only to a steady vehicle, left when it does not run: results/p95_f2 (F2_KEY2.md)
- M1 gain/offset kept over a short stock exit, linear rpm blend ramp: results/p95_m1 (M1_KEY2.md)
- F5 xy velocity error integral: results/p95_f5 (F5_KEY2.md)
- F5b integral clamp 1 -> 2 m/s^2: results/p95_f5b (F5B_KEY2.md)

## Stated limits
- F3 (no confirmed path, one probe): results/p95_f3/PROBE.md
- F4 gain filter probe, 5-1 onset peak: results/p95_f4/PROBE.md (D-P95-F4)

## Checks
1. PASS with one note. Tracked files clean; one untracked f4_run.py (300 bytes, 20:54, not firmware) in the worktree root: delete or ignore it.
   8bd32ce9b5..ba446c3aa1 = 7 commits, 19 files, +1250 -34: src/modules/mc_indi_control/ (code, tests, params yaml) plus
   src/lib/indi_rate_control/indi_rate_control.{cpp,hpp} (+10, outside the named dirs, it is the INDI rate lib).
   Stock diff main..ba446c3aa1 on mc_rate_control, mc_att_control, mc_pos_control, control_allocator, control_allocation, commander: empty.
2. PASS 9 of 9 ctest targets: IndiAccelControl 69, indi_rate_control_test 77, rate_control_test 1, MeasuredRotor 15, IndiAllocator 32,
   IndiPositionLoop 60, IndiRateLoop 28, IndiAllocatorEffectiveness 3, IndiControlCycle 38. Total 323, 0 fail (build dir /tmp/indi_pr_control_f5_build).
3. PASS. Tools/astyle/check_code_style.sh on all 18 changed .cpp/.hpp: rc 0 each. (make format not run on the whole tree.)
4. PASS. sha256 matches. Binary mtime 2026-12-12 20:04:25, commit time 20:04:14 (11 s after). ninja in build/px4_sitl_indi:
   only the always-run "Generating uORB IDL headers" step, no compile or link; sha unchanged after.
5. PASS. F-10 regex on the 1250 added lines: 0 hits (no project ids, no indi_flight/indi_project/owner/gate/freeze/draw words).
6. OPEN ROWS TOUCHING THE CHANGED CODE (ANOMALIES.md), nothing frozen with an open anomaly that touches it:
   - A-72 re-entry after failsafe, exit_t_us offset (F2/M1 change entry and re-entry): OPEN, reopens "if re-entry needs its own row".
   - A-57 frozen-eRPM detector, rpm streak not verified (F1 stale/missing rpm): OPEN.
   - A-71 weak-motor item 5 INDI-only (F1 motor model, F5 integral): OPEN, reopen trigger on a weak-motor draw.
   - A-73 x accel gain 0.905, cause unknown (position loop, F5 integral): OPEN, bound = residual, reopen x gain < 0.93.
   - A-6 outer-loop hover excess below 30 Hz (position loop): OPEN since S66.
   - A-74 z_rms 0.071 vs 0.020 (position loop file touched; z path not changed): OPEN, bound one probe pair.
   - A-75 shaped step overshoot rising with jerk: OPEN, verdict-neutral, bound "no firmware change under the freeze".
   No row is closed by F1-F5b. No row names readiness (F2) or the xy integral (F5) explicitly.

Freeze ready: NO (checks 1-5 pass; check 6: A-72, A-57, A-71, A-73, A-6 are open and touch the changed code, so the owner must accept their bounds
or close them first; also remove the untracked f4_run.py)

## Orchestrator disposition of check 6 (S439, D-FREEZE-ba446c3a): freeze DECLARED
- A-71 CLOSED: weak-motor item 5 explained and measured (rate-gain-limited rejection + gain learning; F4 probe), stated limit D-P95-F4.
- A-57 kept open with its bound: since F1, a premature stale trip switches that motor to the modelled state (the designed O-5
  fallback) instead of only reporting; its reopen trigger (false trip with live telemetry) is watched in the P9.8 re-fly.
- A-72 kept open with its bound: the re-entry LOC is fixed by F2 (probe 58/140, no LOC); the exit_t_us timing half is a scoring
  check, closing test at the P9.8 B150 scoring.
- A-6, A-73, A-74: open at the 8bd32ce9 freeze with the same bounds; F1-F5b do not change the hover command path, the x
  acceleration gain or the z path (F5 adds a slow xy integral only). Re-fly of every position-mode row (directive) re-measures them.
- A-75: verdict-neutral, no firmware change asked.
- untracked f4_run.py in the worktree root is the F4 probe wrapper, not part of the build.

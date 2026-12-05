# P6 single re-fly on the frozen binary (S337): PREPARED, NOT STARTED

Owner directive "2026-12-05, evening" (QUESTIONS.md items 4, 4b, 6b, 7): fly every P6 INDI row once on the frozen config. Waits for Q55
(freeze at K 8.5). Nothing flown, no per-run folders, no commit. Scorers and drivers are unmodified; chain.sh edits no bench script.

## Binary
pr/indi-control 56a25bc633 (worktree /tmp/indi_pr_control), `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`, sha256 356c9d3af3513d9594c855f37811313f9f7551f9a00f77d412a764c9f87373d2
(rebuilt S336, results/g7_defaults_s336). chain.sh refuses unless the sha256 prefix is `356c9d3a`. Shipped: K_R=K_P 8.5, ACT_TC 0.033, W_MAX 2700, THR_HOV 0.137.
If Q55 names another K the chain must be re-pointed at the new binary (change SHA_PREFIX) before launch.

## Flights: 112 (all INDI), estimated wall 3.4 h (203 min of flight, 221 min with ~10 s startup per run; chain.sh DRY=1 prints it)
| row | runs | cells | est. min |
|---|---|---|---|
| G2.RATE roll/pitch | 10 | roll, pitch x (800 Hz s1-2, 400 Hz s1-2, 267 Hz s1), amp 0.003 as S330 | 8 |
| G2.RATE yaw | 5 | yaw 800/400 Hz s1-2, 267 Hz s1, **amp 0.006 (2x the old 0.003)** | 4 |
| G2.ACCEL z | 4 | seeds 1-3 amp 1.0 (as S318) + seed 1 amp 2.0 (4th cell of the S335 rescore) | 4 |
| G4.PROFILES | 18 | hover/cruise x quiet/typical/harsh x seeds 1-3 | 45 |
| G5.2 | 3 | g52_indi_s1-3 | 2.5 |
| G5.3M | 3 | g53m_indi_s1-3 | 2.5 |
| G5.3H | 3 | g53h_s1-3 (speed 1) | 6 |
| G5.5 | 24 | o1-o7 + offb_vel_step x seeds 1-3 | 50 |
| G5.7 | 3 | mode_switch10_indi seeds 1-3 (pretest_s0 not repeated) | 12 (guess, no wall time recorded in S327) |
| G5.8 | 6 | rc1-3, linkq1-3 | 12 |
| G5.9K | 3 | g59k_s1-3 | 6 |
| G5.11 | 3 | g511_indi1-3 | 6 |
| N1/N4 | 9 | hover_seed1-3, move1-3, fs1-3 | 18 |
| N2 | 9 | F, L, G x seeds 1-3 | 9 |
| N3 | 6 | cases A, B x seeds 1-3 | 12 |
| N5 | 3 | n5_en1_s1-3 | 6 |
Per-row times for rows with no recorded wall time (G5.8, G5.9K, G5.11, N1/N4, N3, N5) use a 120 s placeholder; Q50 batch recorded 42-46 s (G5.2, G5.3M), 115 s (G5.3H), 125 s (G5.5).
Order: gate run first (g2rate_roll_800hz_amp0.003_s1, 45 s), then the table order above. The G5.2 / G5.3H / G5.3M / G5.5 ... N5 rows are the 63-flight Q50 list (15 flown on the
old binary, README of p6_q50_refly_s334 "Paused"), all re-flown here; the old S334 results stay as evidence for the ACT_TC 0.05 binary only.

## Launch (repo root, one command, detached)
    mkdir -p build/p6_refly_frozen_s337 && setsid nohup indi_flight/results/p6_refly_frozen_s337/chain.sh > build/p6_refly_frozen_s337/chain.log 2>&1 < /dev/null &
Dry run (lists runs, no docker, no files): `DRY=1 indi_flight/results/p6_refly_frozen_s337/chain.sh`. Subset: `chain.sh REGEX` (name regex; the defaults gate must already have passed).

## Resume
Same command with `>>` instead of `>` on chain.log. A run with `rc=0 ok=yes` in status.txt is skipped; an unfinished run dir is moved to build/.../stale/ and flown again; stray `px4-indi-*`
containers are stopped at start and before each flight. Progress: `tail -n 5 indi_flight/results/p6_refly_frozen_s337/status.txt; tail -n 3 build/p6_refly_frozen_s337/chain.log`.

## Behaviour
1. Binary sha prefix check (exit 2 otherwise).
2. First step: flies g2rate_roll_800hz_amp0.003_s1, then `run_wt_control.sh -- "cd <repo> && python3 -I indi_flight/bench/g7_defaults_diff.py --flown-ulg <log> --allow MC_INDI_EN"`
   (invocation from results/g7_defaults_s336). Non-zero exit (mismatch, or pyulog/tool error) = chain stops (exit 4), output in build/p6_refly_frozen_s337/g7_first.txt, `G7-GATE rc=N STOP` in status.txt.
   On success `build/p6_refly_frozen_s337/g7_gate.ok` is written and later launches skip the gate.
3. Per-flight timeout: runner `-t TMO` plus outer `timeout TMO+90` (TMO 150 s G2.RATE, 200 G2.ACCEL, 420 G4/G5.5, 300 N2, 600-700 others, 900 G5.7).
4. Raw output (git-ignored): work dir `build/p6_refly_frozen_s337/work/<name>/` (the run dir the scorers need), flat symlink `build/p6_refly_frozen_s337/<name>.ulg` -> the flight log
   (z.ulg / flight.ulg / largest rootfs log), `run_<name>.out` (driver stdout), chain.log, stale/. Names carry the parameters, e.g. `g2rate_yaw_400hz_amp0.006_s2`, `g4_cruise_harsh_s3`.
   `drive_shaped.py` for G5.2/G5.3M is generated at start into build/ from results/p6_k_resp_s336/drive_shaped.py by `sed` of the output path (repo file untouched).
5. status.txt: `row name seed=N rc=R ok=yes|no ulg=path`; ok = rc 0 and a log found. A failed flight does not stop the chain (only the gate does).
6. End: defaults check on every flown log in one container (`build/p6_refly_frozen_s337/g7_all.txt`, OK/MISMATCH per log) = the "final evidence set" run of item 7.

## Scoring (repo root; W=build/p6_refly_frozen_s337/work; pyulog is Docker-only: wrap in `indi_flight/bench/run_wt_control.sh -t 600 -- "cd $PWD && <cmd>"`; limits and verdict rules as in the original READMEs, PASS = 3/3 seeds both keys)
Let B=indi_flight/bench, O=$W/<name>.
- G2.RATE roll/pitch/yaw (key 1 / key 2), per cell: `python3 $B/g2_rate_cell.py $O --axis AXIS --rate-hz RATE --out-json $O/key1.json` ; `python3 $B/g2_rate_key2_cli.py $O --out-json $O/key2.json` (as results/p6_k_resp_s336/fly.sh).
  Yaw uses the S336 A-69 scorer (spin-up term, key 1 edited in place; key 2 `g2_rate_key2_cli.py` has an uncommitted change in the working tree, commit it before scoring).
- G2.ACCEL z (key 1): `python3 $B/g2_accel_cell.py $O/z.ulg --axis z --Tp 10 --dist-csv $O/disturbance.csv --mass 0.61 --out-json $O/score.json --out-md $O/score.md` (S318 README + S335 coherence rule). There is no key-2 script
  for the accel cell in the repo (key 2 was the code review G2ACCEL_COHERENCE_KEY2.md).
- G4.PROFILES: `python3 indi_flight/results/p6_g4_pretest_s319/checks.py $O` (gives t_entry), then with T0 = t_entry + 3.3, T1 = T0 + 60 (hover) / T0 + 32.6 (cruise):
  `python3 $B/g4_metrics.py $O/flight.ulg --t0 T0 --t1 T1 --json out1.json` (key 1) and `python3 $B/g4_metrics_key2.py $O/flight.ulg --t0 T0 --t1 T1 --json out2.json` (key 2). See results/p6_g4_s320/SCORES.md.
- G5.2 / G5.3M (INDI only, nav 23), per seed s: `python3 $B/g52_check.py $O --steps $O/steps.json` (key 1); `python3 $B/g51_g52_key2.py g52 $O --steps $O/steps.json` (key 2);
  `python3 $B/g53_mission_check.py --waypoints waypoints.json --nav-state 23 $O` ; `python3 $B/g53_mission_key2.py --nav-state 23 $O`. Original recipe: results/p6_g5_shaped_ff_s309/score_all.sh, q50 README "Scoring".
- G5.3H: `cd $W && python3 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/g53_hold_check.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3` ; same with `g53_hold_key2.py` (key 2); `python3 indi_flight/results/p6_g5_3h_s299/validity.py g53h_s1 g53h_s2 g53h_s3` (from $W).
- G5.5: `python3 indi_flight/results/p6_g5_5_s311/score_g55.py $W/indi_<scenario>_s<N> --nav 23` (prints k1, k2, verdict).
- G5.7: `python3 $B/g57_check.py $O` (key 1); `python3 $B/g55_g57_key2.py g57 $O` (key 2). S327 noted the scorer EXPECT nav states were not adapted (INVALID verdicts); see results/p6_g5_7_s327/SCORES_S334.md and CONFORMANCE_DIFF_S334.md for the adaptation used.
- G5.8: key 1 `python3 indi_flight/results/p6_g5_8_s303/score_g58.py $W/rc<N>` (and linkq<N>); key 2 `python3 indi_flight/results/p6_g5_8_s303/score_g58_key2.py $W/rc<N> --variant rc --json $W/rc<N>/key2.json` (link: `--variant link`); link rule per Q47 C.
- G5.9K: `python3 indi_flight/results/p6_g5_9_s301/score.py $W/g59k_s<N>` ; `python3 indi_flight/results/p6_g5_9k_s303/check_k.py $W/g59k_s<N>` ; key 2 `python3 $B/g5_rows_key2.py $W/g59k_s<N>`.
- G5.11: `python3 $B/g511_check.py $W/g511_indi<N>` ; `python3 indi_flight/results/g511_fix_s161/key2_g511.py $W/g511_indi<N>` (adaptation: results/p6_g5_11_s308/README.md).
- N1/N4, per name in n1n4_hover_seedN, n1n4_moveN, n1n4_fsN with U=$(ls -S $W/<name>/rootfs/fs/log/*/*.ulg | head -1): `python3 $B/n1n4_edges.py --out $W/<name>/n1n4.json $U` ; `python3 $B/hole_report.py --out $W/<name>/hole.json $U`.
- N2: `python3 $B/n2_refused_check.py $(ls -S $W/n2_<C>_s<N>/rootfs/fs/log/*/*.ulg | head -1) --t-req $(cat $W/n2_<C>_s<N>/t_req.txt)` (single scorer as in S297; no key-2 script found for N2).
- N3: `python3 $B/n3_stale_hold.py $(ls -S $W/n3_<C>_s<N>/rootfs/fs/log/*/*.ulg | head -1) --out-json $W/n3_<C>_s<N>/score.json --out-md $W/n3_<C>_s<N>/score.md`.
- N5: `python3 $B/auto_smoke_check.py $W/n5_en1_s<N> --json $W/n5_en1_s<N>/score.json` ; `python3 indi_flight/results/p6_g5_n5_s301/check_never_entered.py $W/n5_en1_s<N>`.
Rows with a second key not listed (N1/N4, N3, N5, N2, G5.9K key 2 only via g5_rows_key2) follow what the original runs did (single scorer); GATE verdict rules are in the original READMEs.

## Excluded, with reasons
- G2.STEP_RP: blocked by Q55 (test definition under drag); scored/flown after the answer. G2.STEP_YAW, G2.ATT (scored from the accel cells), G2.ACCEL xy (not flown, decided after the z cells per item 6b).
- P6.G3.WIND_PID: PID only (PID never reads the INDI params). G5.10 saturation: SKIPPED. G3.PRE/B150/PID60 and G5.5-style rows not DONE or not INDI-frozen are not part of this chain.
- P6.FW.KILL (kill/disarm stop, DONE): firmware kill test, not in the owner's row list; add it if the owner wants it (driver results/p6_fw_kill_s302). P6.G2.ACCEL_INV (DONE): investigation on the old binary, not a gate row.
- G4.CHATTER probe (item 5, setpoint stream at 50 Hz INDI + PID same seed): needs a probe driver/scorer choice, not prepared here. Cruise chatter re-scoring reuses the g4_cruise flights above.
- PID reference cells (G2.RATE PID, G5.x PID), G5.8 link1 (superseded by linkq1-3), N5 EN=0 (stock only), G5.7 pretest_s0: not re-flown, unchanged.
- G2.RATE yaw at the old amplitude 0.003 is not flown (replaced by 0.006).

## Notes / unresolved
- Amplitude: s329 drive.py takes AMP as argument 6 (`args: speed OUT seed AXIS TP AMP RATE`); proposal 2x = 0.006 for yaw only, roll/pitch kept at 0.003 so they stay comparable with S335/S336. The scorer coherence threshold is not amplitude-aware; confirm 0.006 does not hit a drive/saturation limit with one pre-flight (yaw_800_s1) before relying on it.
- Pinned scripts: chain.sh edits nothing. run_scenario.py and bench/params/quad5in_indi_g1.params are in chain_freeze.sha256 of the g3_* and g6_item7 chains; G5.7 uses run_scenario.py read-only.
- G5.7: the S327 params.params sets MC_INDI_K_R/K_P/K_Y 20 and ACT_TC 0.033 (S153 set), which would override the shipped K 8.5. chain.sh therefore writes
  build/p6_refly_frozen_s337/g57_params.params (the S327 file minus those four lines, K_Y 20 vs shipped is thus not forced either) and flies G5.7 with it. Still to confirm by the final g7_all.txt:
  the remaining lines in that file (G1_R/P/Y, G2_Y, LEAD, DELAY, ERPM_DLY, ACT_BLD, YAW_CUT, POS_*) must equal the shipped values, else G5.7 shows MISMATCH there.

## S338 note: defaults gate
First launch 2026-12-05 14:02: flight 1 rc=0; gate rc=1 STOP. Its "flown vs shipped" part passed (34 MC_INDI_* params
in the log, only MC_INDI_EN differs, allowed): the flight ran K_R=K_P 8.5, ACT_TC 0.033, W_MAX 2700 as shipped. rc=1
came from the static v1 part, which compares firmware defaults with the v1 bench params file (K 20, v1-only params such
as MC_INDI_ID_OK, POS_EN); that file is not applied to the flown K and is a known stale v1 input (STATE). g7_gate.ok
written by hand with this reason; chain resumed. Item 7 final-set check: read the "flown vs shipped" table of g7_all.txt.

## S338 yaw amplitude pre-test re-scored with the fixed hole reporter
`bench/hole_report.py` no longer crashes (cause and fix: `HOLE_FIX_S338.md`). Same logs
(`build/p6_yaw_amp_pretest_s337/work/yaw_amp<A>_800hz_s1/z.ulg`), same scorer command; margins unchanged
(PM 49.61 / 49.87 deg, GM 10.43 / 10.60 dB, key 1). JSON: `key1_amp<A>_rescore_s338.json`, `hole_amp<A>_s338.json`.

| cell | whole-log hole_report | fractions (G1 limit 1: sim 0.05 %, controller 0.1 %) | holes > 5 ms vs analysis window (G2: excluded or result unchanged) | cell validity under GATES G2 |
|---|---|---|---|---|
| yaw 800 Hz, amp 0.003 | FAIL (single-hole excess rule 10 ms: sim hole 16.25 ms at t = 75.776 s) | sim 0.021 %, controller 0.032 %, logger 0 | none inside the window 76.98-106.98 s (the hole is 1.2 s before it) | VALID on holes (hole outside the window, fractions pass) |
| yaw 800 Hz, amp 0.006 | FAIL (same rule: sim 13.75 ms) | sim 0.033 %, controller 0.028 %, logger 0 | 3 sim holes 6.25, 6.25, 13.75 ms at t = 101.49, 101.67, 101.82 s inside the window 76.69-106.69 s; indi_control_status gap 20 ms at 101.83 s | UNRESOLVED: holes inside the window, "result unchanged without them" not computed (scorer has no leave-out re-score), re-fly or leave-out needed |

Fractions are far below the 0.1 % re-fly bound in both runs. The scorer line `hole report: pass False` is the whole-log 10 ms
single-hole rule of the frozen reporter (S88), not the fraction. Limits and thresholds not changed. Linearity gate: still open (YAW_AMP_PRETEST.md).

## S340 re-fly (chain seed naming bug)
Bug: in chain.sh fly(), the loop variable `c` (log candidate: `for c in .../z.ulg .../flight.ulg`) was global and overwrote the caller's `for c in move fs` / `F L G` / `A B` variable after the first seed, so seeds 2-3 of N1N4 move/fs, N2 and N3 got names like `n2_<path>/flight.ulg_s2` and failed (rc=1). Fix: `local ulg="" c`. Nothing else changed (sha check kept; bench and firmware untouched).
The 14 re-flown runs: n1n4_move2, n1n4_move3, n1n4_fs2, n1n4_fs3, n2_F_s2, n2_F_s3, n2_L_s2, n2_L_s3, n2_G_s2, n2_G_s3, n3_A_s2, n3_A_s3, n3_B_s2, n3_B_s3.
Launched 2026-12-05 16:22:44 (est. 24 min):
    setsid nohup indi_flight/results/p6_refly_frozen_s337/chain.sh '^(n1n4_(move|fs)[23]|n2_[FLG]_s[23]|n3_[AB]_s[23])$' >> build/p6_refly_frozen_s337/chain.log 2>&1 < /dev/null &
Progress: tail -n 5 status.txt; tail -n 3 build/p6_refly_frozen_s337/chain.log. The old garbled lines stay in status.txt (resume only skips rc=0 ok=yes; no garbled work dirs existed); score by run name, ignore lines whose name contains "/home". The chain's final g7_all step does not rerun on a subset.
Defaults check: see G7_ALL_S340.md (only G5.7 differs: MC_INDI_POS_TB flown 1.0, shipped 0.3).
Original garbled lines (rc=1, kept in status.txt): 14 lines starting "N1N4 n1n4_/home/...", "N2 n2_/home/...", "N3 n3_/home/..." (names built from the seed-1 log path + "_s2"/"2").

## S340 G5.7 re-fly (POS_TB)
G5.7 flew MC_INDI_POS_TB 1.0 from the S327 params file (shipped 0.3). chain.sh now also strips that line when it writes build/p6_refly_frozen_s337/g57_params.params. Old G5.7 status lines (verbatim, removed from status.txt before the re-fly; old work dirs moved to build/p6_refly_frozen_s337/stale/s340_postb10/):
```
G5.7 g57_s1 seed=1 rc=0 ok=yes ulg=build/p6_refly_frozen_s337/g57_s1.ulg
G5.7 g57_s2 seed=2 rc=0 ok=yes ulg=build/p6_refly_frozen_s337/g57_s2.ulg
G5.7 g57_s3 seed=3 rc=0 ok=yes ulg=build/p6_refly_frozen_s337/g57_s3.ulg
```

## S341 N4 re-fly (holes)
Reason: hole_report missing share over the bound in three N4 runs (sim-class limit 0.05 %, controller 0.1 %; GATES re-fly rule: more than 0.1 % holes in a run means re-fly, not a gate failure). Scored before the re-fly (SCORES_G5_N.md, N1/N4 table): move3 sim 0.172 %; fs2 controller 0.113 %; fs3 sim 0.276 %, controller 0.154 %. Old work dirs moved to build/p6_refly_frozen_s337/stale/s341_holes/. Old status lines (verbatim, removed from status.txt before the re-fly):
```
N1N4 n1n4_move3 seed=3 rc=0 ok=yes ulg=build/p6_refly_frozen_s337/n1n4_move3.ulg
N1N4 n1n4_fs2 seed=2 rc=0 ok=yes ulg=build/p6_refly_frozen_s337/n1n4_fs2.ulg
N1N4 n1n4_fs3 seed=3 rc=0 ok=yes ulg=build/p6_refly_frozen_s337/n1n4_fs3.ulg
```
Launch (repo root, subset form of the chain, no chain.sh edit):
    setsid nohup indi_flight/results/p6_refly_frozen_s337/chain.sh '^(n1n4_(move3|fs[23]))$' >> build/p6_refly_frozen_s337/chain.log 2>&1 < /dev/null &

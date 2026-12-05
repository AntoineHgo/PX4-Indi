# P6 Q50 re-fly (S334): INDI flights of the P6 rows on the fixed hover-thrust binary

Purpose: D-OWNER-Q50 A. Every INDI flight of the rows below was flown with MC_INDI_THR_HOV 0.5 (wrong). Airframe 4040 now sets 0.137
(commit 3f7ff4996f, pr/indi-control). Same drivers, scenarios, seeds (1-3) and limits as the original runs; only the binary differs.
PID reference cells are unaffected (PID never reads MC_INDI_THR_HOV) and are reused. NOT SCORED yet, nothing committed.

## Binary
- Worktree /tmp/indi_pr_control, branch pr/indi-control, HEAD 3f7ff4996f7c32c1637bc4de4e5a9edc26c84e46 (contains 3f7ff4996f; binary mtime is 31 s after the commit).
- /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 57625a30ac26d5b8afd7c777c31912c1948e337b46f10fd05ff7ff685fd0e5fa
- Pre-test g52_indi_s1: rc 0, driver OK, logged MC_INDI_THR_HOV = 0.137. status.txt records thr_hov read from every flight's log.
- Folder count before batch start (`find . -path ./build -prune -o -type d -print | wc -l`): 45236.

## Files
- chain.sh (this folder): serial, wall timeout per flight, resumable (skips names with rc=0 in status.txt), `chain.sh REGEX` runs only matching names.
- status.txt: one line per flight: `row name seed=N rc=R ok=yes|no thr_hov=X ulg=path`. Failed flights do not stop the chain.
- Raw output (git-ignored): build/p6_q50_refly_s334/work/<name>/ (run dir the scorers need; build/ is outside the folder count and watcherExclude),
  build/p6_q50_refly_s334/<name>.ulg (flat symlink to the flight log), run_<name>.out (driver stdout), chain.log, stale/ (a repeated flight moves its old dir here).
- drive_shaped.py: copy of results/p6_g5_shaped_ff_s309/drive_shaped.py with two lines changed (OUT now build/p6_q50_refly_s334/work/NAME,
  SPF points at the original setpoints files). Reason: the original hard-codes its output folder. All other drivers take a relative run name; chain.sh passes the path relative to the driver's folder, drivers unmodified.

## Flights: 63 (all INDI)
G5.2 3 (g52_indi_s1-3), G5.3M 3 (g53m_indi_s1-3), G5.3H 3 (g53h_s1-3), G5.5 24 (indi_<o1_lemniscate|o2_circle_z|o3_lemniscate_gust|o4_lemniscate_payload|o5_zsine_com_shift|o6_zsine_mass|o7_lemniscate_tau2|offb_vel_step>_s1-3),
G5.8 6 (rc1-3, linkq1-3), G5.9K/R 3 (g59k_s1-3), G5.11 3 (g511_indi1-3), N1/N4 9 (n1n4_hover_seed1-3, n1n4_move1-3, n1n4_fs1-3), N3 6 (n3_A_s1-3, n3_B_s1-3), N5 3 (n5_en1_s1-3, INDI module enabled).
Not re-flown: N5 EN=0 (module disabled, stock only), G5.8 link1 (S303 run, superseded by linkq1-3 for the verdict), N4 a64 (re-score of the move/fs flights only), G5.11 xy half is the same flights (scored later by a separate task), all PID cells.
Resume: `setsid nohup indi_flight/results/p6_q50_refly_s334/chain.sh >> build/p6_q50_refly_s334/chain.log 2>&1 < /dev/null &` (repo root).
Expected duration: pre-test flight 42 s wall at speed 4; speed-1 flights (G5.3H) longer; G5.5 batch averaged 1.8 min per flight. Estimate 1.5 to 2.5 h, started 12:30.

## Scoring (repo root; W=build/p6_q50_refly_s334/work, B=indi_flight/bench; pyulog is Docker-only, wrap with indi_flight/bench/run_wt_control.sh -t 600 -- "cmd" if the host lacks it)
Limits and verdict rules as in the original READMEs (PASS only if 3/3 seeds pass under both keys).
- G5.2 / G5.3M (limits z os <= 0.3 m, xy os <= 0.5 m, settle <= 4 s; waypoint <= 1.0 m, vmax <= 5.5 m/s), from s309 score_all.sh, INDI only (nav 23):
  for s in 1 2 3: `W=$W/g52_indi_s$s; python3 $B/g52_check.py $W --steps $W/steps.json` (key 1); `python3 $B/g51_g52_key2.py g52 $W --steps $W/steps.json` (key 2);
  `W=$W/g53m_indi_s$s; python3 $B/g53_mission_check.py --waypoints waypoints.json --nav-state 23 $W` (key 1); `python3 $B/g53_mission_key2.py --nav-state 23 $W` (key 2).
  (the `waypoints.json` argument is the file name inside the run dir, as in score_all.sh, which is run from the repo root.)
- G5.3H (hold RMS <= 0.3 m): run dirs g53h_s1..3 are in $W: `cd $W && python3 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/g53_hold_check.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3` (key 1);
  same with `g53_hold_key2.py --nav-state 23 ...` (key 2); validity: `python3 indi_flight/results/p6_g5_3h_s299/validity.py <dirs>` (from $W).
- G5.5 (H_lim = max(0.5, 0.125 v_rms), V <= 0.3 m; velocity step as s311): `python3 indi_flight/results/p6_g5_5_s311/score_g55.py $W/indi_<scenario>_s<N> --nav 23` (prints both keys: k1, k2, verdict as last JSON line; run in Docker).
- G5.8 rc / link: key 1 `python3 indi_flight/results/p6_g5_8_s303/score_g58.py $W/rc<N>` (and linkq<N>); key 2 `python3 indi_flight/results/p6_g5_8_s303/score_g58_key2.py $W/rc<N> --variant rc --json $W/rc<N>/key2.json` (link: `$W/linkq<N> --variant link`).
  Link row verdict rule per Q47 C: reference = last logged hb_gcs sample + 3 s, limit 1 s (see the s303 README "rc row seeds" / "linkq" sections).
- G5.9K / G5.9R: `python3 indi_flight/results/p6_g5_9_s301/score.py $W/g59k_s<N>` ; `python3 indi_flight/results/p6_g5_9k_s303/check_k.py $W/g59k_s<N>` (single scorer pair, no key 2 in the original).
- G5.11 yaw half (key 1 / key 2): `python3 $B/g511_check.py $W/g511_indi<N>` ; `python3 indi_flight/results/g511_fix_s161/key2_g511.py $W/g511_indi<N>`. Scorer adaptation for the INDI mode is described in results/p6_g5_11_s308/README.md.
- N1 / N4 (thrust step 10 % entry / 20 % exit, tilt 5 deg, dip 0.3 m): for each of n1n4_hover_seedN, n1n4_moveN, n1n4_fsN with U=$(ls -S $W/<name>/rootfs/fs/log/*/*.ulg | head -1):
  `python3 $B/n1n4_edges.py --out $W/<name>/n1n4.json $U` ; `python3 $B/hole_report.py --out $W/<name>/hole.json $U` (hole_report with the S297 arming fix, no key 2 in the original).
- N3 (cases A and B): `python3 $B/n3_stale_hold.py $(ls -S $W/n3_<C>_s<N>/rootfs/fs/log/*/*.ulg | head -1) --out-json $W/n3_<C>_s<N>/score.json --out-md $W/n3_<C>_s<N>/score.md` (single scorer).
- N5 (EN=1): `python3 $B/auto_smoke_check.py $W/n5_en1_s<N> --json $W/n5_en1_s<N>/score.json` ; `python3 indi_flight/results/p6_g5_n5_s301/check_never_entered.py $W/n5_en1_s<N>`.

## Paused S335 (owner directive 2026-12-05 evening, item 4)
Chain stopped after 15/63 flights (o7_s1 container stopped at start, not recorded). The remaining flights are folded into the single re-fly on the new frozen config (MC_INDI_ACT_TC fix); rows scored here stay as evidence for the 0.137 / ACT_TC 0.05 binary only.

# P8.5 gate re-fly plan (plan only, nothing flown; 2026-12-11)
Freeze: INDI D-FREEZE-8bd32ce9 (binary 7dd93a74, set F via 4040 defaults); PID = bench/params/quad5in_pid_tuned.params (att 12, XY 0.8/3.0, Z 0.8/6, rate P .025 D .0009). Runs: RUNS.txt (`f NAME TMO DRIVER ARGS`, raw build/p85/, one .ulg link per run). P6 evidence = PLAN.tsv P6.* rows; P6 runner = results/p6_refly2/chain.sh + chain_followup.sh (sha guard 0986b4b7: do not reuse as is). Time = est. wall of one container (P6 chain estimates).

| GATES row | cells (scenario x seeds x stack) | P6 flown by / scored by (keys) | evidence on new freeze | new runs, min |
|---|---|---|---|---|
| G2.RATE | roll,pitch 800/400 s1-2 + 267 s1, yaw (amp .006) same: 15 INDI; PID roll/pitch 800 s1-3, 400 s1-2 | p6_g2_rate_s329/drive.py; g2_rate_cell.py (k1), g2_rate_key2_cli.py (k2), hole_report.py; PID p83a_pid_rate/drive_pid.py | INDI none. PID 800 s1-3: p83a key1_tuned + p83c_pid/GAPS.md (att 12) reuse; PID 400 not flown | 15 INDI + 4 PID, 17 min |
| G2.ATT / G2.ACCEL xy | x,y amp1 s1-3 + x amp2 s1, INDI; PID x,y s1-3 | P6: p6_g2_accel_z_s318/drive.py (Tp 10); g2_accel_cell.py (one scorer + code-review key2) | INDI x,y s1-3 Tp 20: p82f2_confirm/score_*_setF.json (6 cells, 2 invalid on xcheck phase only) reuse; x amp2 s1 Tp 20 to fly. PID xy: p83c_pid/CAMPAIGN.md 6/6 reuse | 1 INDI, ~5 |
| G2.ACCEL z | amp1 s1-3, amp2 s1, INDI; PID z s1-3 | p6_g2_accel_z_s318/drive.py; g2_accel_cell.py | INDI none (z fix 46dc60edf1 postdates P6). PID z s1-3: ZRETUNE.md (Z 0.8/6, PM 51.8-53.0) reuse | 4 INDI, 4 |
| G2.STEP_RP, STEP_YAW | roll,pitch,yaw x s1-3 INDI (PID = reference only, no PID step driver) | p6_g2_step_rp_s343/step_drive.py, p6_g2_step_yaw_s343/step_drive.py (step_fly.sh); g2_step_metrics.py + g2_step_rp_accel_key2.py (RP), t127_step_metrics_key.py --sp-source trajectory_setpoint (yaw) | none | 9 INDI, 15 |
| G4.PROFILES, G4.CHATTER | hover,cruise x quiet,typical,harsh x s1-3, INDI only | p6_g4_pretest_s319/drive.py; checks.py, g4_metrics.py, g4_metrics_key2.py; chatter g4_chatter_skip_key1/2.py (--indi-window, --entry-skip-s 3.0) | none | 18 INDI, 48 |
| G5.2 | g52 s1-3 INDI; PID s1-3 | results/p6_k_resp_s336/drive_shaped.py (copy patched by sed, see RUNS.txt) with setpoints_g52_shaped.txt; g52_check.py (k1), g51_g52_key2.py (k2) | none (P8.4 vstep is another scenario) | 3 INDI + 3 PID, 10 |
| G5.3M / G5.3H | g53m s1-3, g53h s1-3 INDI; PID same | drive_shaped.py (M); p6_g5_3h_s299/drive.py (H); g53_mission_check.py/_key2, g53_hold_check.py --nav-state 23/g53_hold_key2.py, p6_g5_3h_s299/validity.py | none | 6 INDI + 6 PID, 25 |
| G5.5 | o1..o7 + offb_vel_step x s1-3; INDI 24, PID 24 | p6_g5_5_s311/drive.py (INDI), score_g55.py RUN --nav 23 (k1+k2 inside) | o1 and vel step s1-3 both stacks: raw build/p84b/{lem6,vstep}_{indi,pid}_s1-3 (frozen binary, same o1/offb_vel_step segments) rescored with score_g55.py (--nav 23 / 14), to confirm in P8.5.a (run.json layout, nav). o2-o7 not flown | 18 INDI + 18 PID, 90 |

Totals: 74 INDI + 31 PID = 105 new runs (9 PID runs BLOCKED until a driver port), about 200 container-min serial (+10 s start-up per run, scoring not counted). Reuse without flying: G2 xy INDI and PID, z PID, rate PID 800, G5.5 o1 + vel step (rescore).

## Flags
1. G4 drive.py hard-codes INDI (MODE="indi"): no PID G4 row exists; the PID guard of G4.CHATTER stays the P6 line (5.0-5.1e-4).
2. drive_shaped.py (G5.2/G5.3M) and p6_g5_3h_s299/drive.py do not apply PID_PARAMS (stock PID defaults would fly): PID lines are BLOCKED until P8.5.a ports pid_cfg.py (as p82e4_heldout/drive.py:64). p6_g5_5_s311/drive.py likewise: PID G5.5 uses p84b_campaign/drive.py.
3. Reused evidence caveats: f2 binary 43fbe784 vs freeze 7dd93a74 (freeze README: no change to indi_accel_control.cpp, stands); p83c on binary c7a23bd9 with MC_INDI_EN 0; PID xy bp flown at Z 1.2/5, before the z retune; G2 xy cells are Tp 20 (D-TUNE-E2), P6 xy was Tp 10.
4. Rule changes to decide before any re-score (QUESTIONS "Rules for changing a test"): G5.2 xy settle band (6 cm vs max(2 %, 0.10 m)), STEP_RP steady gap (reason iv). Record in GATES, keep the old result beside it.
5. G5.5 H limit 0.5 m (score_g55) against PID lem6 h_max 0.85 (p84b): expect a PID FAIL at the unchanged limit; report, no loosening.
6. chain.sh and chain_followup.sh refuse any binary but 0986b4b7; RUNS.txt carries its own 7dd93a74 guard. Defaults check (g7_defaults_diff.py --allow MC_INDI_EN) on the first log and all .ulg at the end.

## Proposed leaves of PLAN.tsv P8.5
- P8.5.a pre-test, 3 flights + 1 rescore: indi_g2rate_roll_800hz_s1 (sha, defaults gate, output naming); pid_g55_o2_circle_z_s1 (p84b driver + PID_PARAMS + ../p85 name); indi_g2step_roll_s1 (hard-coded step root); rescore build/p84b lem6/vstep with score_g55.py; port PID_PARAMS into the shaped and g53h driver copies (no flight).
- P8.5.b INDI G2: rate 15, accel z 4 + x amp2, step 9, score, both keys (~41 min).
- P8.5.c INDI G4 18 flights, profiles + chatter, both keys (~48 min).
- P8.5.d INDI G5.2, G5.3M, G5.3H (9) + G5.5 o2-o7 (18) + o1/vel-step rescore (~53 min).
- P8.5.e PID cells: rate 400 (4), G5.2/G5.3M/G5.3H (9), G5.5 o2-o7 (18), rescore reuse rows (~57 min).
- P8.5.f verdicts: GATES "re-flown on the new tuning" per row, PLAN rows, DECISIONS, journal; paused-robustness rows marked "not re-flown on the new tuning".

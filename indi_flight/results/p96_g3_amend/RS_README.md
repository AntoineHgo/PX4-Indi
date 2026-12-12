# P9.6.RS re-score of old B150 (150 draws) and PID60 (60 draws) under T1-T3 and --pre-q62

Script changes (indi_flight/bench/g3p6_final_score.sh), default behaviour unchanged except as noted:
- `--pre-q62` passed to both keys; `--src DIR` scores DIR instead of build/g3p6/STACK (one STACK label; run files there are
  run_NNN_lhs.{json,ulg|ulg.zst}, same glob as build/g3p6/p98_b150, so `--src build/g3p6/p98_b150 b150 WORK SUM` works).
- Stored key 2 from SRC/checks is now reused only with `--pre-q62` and no `--src` (it is old-rule output; new rules always re-score).
- Key-2 staging symlinks use realpath (an absolute WORK_DIR broke them before; relative WORK_DIR was fine).
- Needs PYTHONPATH with scipy+pyulog: /tmp/indi_pr_pydeps is gone, the wrapper uses /tmp/f1_pydeps:/tmp/p96_extra.
Single-draw check (B150 draw 10, scratch src dir, --force): new rules key1 P F P P P, key2 P F P P P, agree (item 2 FAIL both keys, as README_KEY1/KEY2);
--pre-q62 key1 P P P P P, key2 P F P P P (key1 PASS, key2 item-2 FAIL, as before the amendment). Timing 9 s (new), 10 s (pre) per draw.

Launch (already done 2026-12-13 00:56, detached, serial, nice 19):
  cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi && nohup nice -n 19 indi_flight/bench/rs_rescore_wrapper.sh >build/g3p6/rs_wrapper.log 2>&1 &
Order: b150 new, pid60 new (work build/g3p6/rs_new); b150 pre, pid60 pre (work build/g3p6/rs_pre), all --force.
Summaries: results/p96_g3_amend/RS_{B150,PID60}_{NEW,PRE}.md (written at the end of each step).
Status: build/g3p6/rs_status.txt (START/END rc= per step, "ALL DONE" at the end); log: build/g3p6/rs_wrapper.log;
per-draw output build/g3p6/rs_{new,pre}/STACK/checks/run_NNN_lhs.key{1,2}.{json,txt}.
Resume after an interruption (skips draws with valid key1+key2 json): `FORCE_FLAG= nohup nice -n 19 indi_flight/bench/rs_rescore_wrapper.sh ...` (same command).
Re-fly batch later: `nice -n 19 indi_flight/bench/g3p6_final_score.sh --force --src build/g3p6/p98_b150 b150 build/g3p6/rs_p98 SUMMARY.md`.
Expected duration: 420 draw-scorings x about 9-10 s = about 65-70 min (finish about 02:05 CET, longer if docker load slows it).
build/g3p6/rs_* is ignored (git check-ignore: .gitignore build/*).

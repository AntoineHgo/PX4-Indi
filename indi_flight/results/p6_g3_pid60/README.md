# P6.G3.PID60 launch (S390)

PID60 launch (S390): reference only (F-5), not a pass condition. Flown: draws 0-59 of the B150 sample set (`build/g3p6/b150_samples`, master seed 20261207)
with the stock PID stack: `g3p6_run.py --stack pid` sets MC_INDI_EN=0 and flies stock OFFBOARD (nav_state 14, STACK_MODE pid) on the same draw and setpoint stream.
Binary: same frozen `/tmp/indi_pr_control/build/px4_sitl_indi` (sha 0986b4b7, as B150).
Loop: `pid60_loop.sh` (copy of the B150 loop; container `g3pid60_I`, `--stack pid`, own out dir, own status file; never touches `g3b150_*`).
Per run: `timeout 900 run_wt_control.sh -n g3pid60_I -t 600 -e PX4_INDI_BUILD=... -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index I --out-dir build/g3p6/pid60 --speed 1 --stack pid`
Output (untracked): `build/g3p6/pid60/run_III_TAG.{json,ulg,driver.log}`; loop log `build/g3p6/pid60_loop*.log`.
Status: `indi_flight/results/p6_g3_pid60/status.txt` (lines `idx rc start end`, `DONE` at the end; appended).
Pre-test (run 0 only): `nohup bash indi_flight/results/p6_g3_pid60/pid60_loop.sh "0" > build/g3p6/pid60_loop_r0.log 2>&1 &`
Full batch (after pre-test check): `nohup bash indi_flight/results/p6_g3_pid60/pid60_loop.sh "$(seq -s ' ' 1 59)" > build/g3p6/pid60_loop_r1.log 2>&1 &`
Resume from N: same with `"N ... 59"` (check status.txt first). Do not run alongside B150 beyond what the host allows (B150 is running at launch time).

## Pre-test result (S390)

- Run 0 (PID, lhs): rc 0 from the flight status; scorer rc 1 (aggregate pass False). Items: 1 LOC pass, 2 oscillation pass, 3 steady pass, 4 tracking FAIL (reported only, PID is reference), 5 recovery pass, 6 rate hold pass. Command chatter flag reported as False in the summary. Output: `indi_flight/results/p6_g3_pid60/pretest_run_000_checks.json`, log `build/g3p6/pid60_pretest_r0.log`.
- Scorer cmd: `PYTHONPATH=<scratch>/pydeps:/tmp/indi_pr_pydeps python3 indi_flight/bench/g3_checks.py build/g3p6/pid60/run_000_lhs.ulg --run-json build/g3p6/pid60/run_000_lhs.json --wind --json <out>`
- Runs 1-59 launched at 01:09 UTC: `nohup bash indi_flight/results/p6_g3_pid60/pid60_loop.sh "$(seq -s ' ' 1 59)" > build/g3p6/pid60_loop_r1.log 2>&1 &`
- `status.txt` still carries the `DONE` line from the run 0 pass; check it before relying on completion.

## Post-flight step (owner 2026-12-07, after the 02:58 disk-full stop)

The loop now runs `indi_flight/bench/g3p6_post.sh build/g3p6/pid60 I` after each draw: removes `_work_*/rootfs` (duplicate ULG, only if
byte-identical to `run_III_TAG.ulg`), scores key 1 (`g3_checks.py`) and key 2 (`g3_checks_key2.py`, staged dir flight.ulg + run.json)
with `--wind`/`--sag` taken from the run json, writes `build/g3p6/pid60/checks/run_III_TAG.key{1,2}.{json,txt}`, then replaces the ULG
by `run_III_TAG.ulg.zst` (zstd -10, ~31 MB; read with `zstd -d -k`). Any scorer without JSON output leaves the plain .ulg. Not a gate
verdict: the orchestrator still decides scoring flags and the verdict. Deletion: `indi_flight/bench/g3p6_prune_ulg.sh build/g3p6/pid60`
(dry run; `--apply` deletes) removes only draws passing both keys, and only once the G3 verdict is final.
S394 relaunch 16:44Z: runs 20-59, log build/g3p6/pid60_loop_r20.log; reason: disk-full stop 2026-12-07 ~01:58Z.
S394 PID reference draw 070 (INDI LOC both keys): out build/g3p6/pidref, item 1 key1 PASS tilt max 38.53 deg, over 60 deg 0.0 s; key2 PASS tilt max 38.53 deg, over 60 deg 0.0 s; items 2-5 pass (item 4 tracking FAIL on both keys, reported only; item 5 pass; chatter False), aggregate pass False (item 4 only)

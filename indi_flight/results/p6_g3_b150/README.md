# P6.G3.B150 pre-test (3 runs, S386)

Wind check (option B, D-OWNER-Q40): OK. `bench/g3p6_sample.py` lines 29-30: `WIND_P6 = (0.0, 8.0)` steady, `GUST_PEAK_P6 = (3.0, 12.0)` peak total
(steady <= peak - 1; corner C4 pins steady 8, peak U[9,12]). The runner `g3p6_run.py` takes draws from this sampler (`--samples`).
`g3_sample.py` (pinned, v1) still has 0-5 / 3-9 and is NOT used. Saturation corner: NOT in the B150 set (C3 made mild: gust 12 + mass +30 %,
sat pin removed, per the g3p6_sample.py docstring; sat only in the pretest extreme x_saturation). Drawn winds of runs 0-2: steady/peak 3.08/10.23, 6.41/10.13, 4.94/9.09 m/s.
Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 0986b4b7ae3dd8db49a54b594f146fa0493c726188b8fb665f0affdd0966768c (= freeze, checked before launch).
Draws: `python3 indi_flight/bench/g3p6_sample.py campaign 20261207 --out build/g3p6/b150_samples` (master seed 20261207, chosen S386, no earlier B150 seed recorded;
GNSS nominal matched 110/110 per g3p6_sample decode). Output (outside git): build/g3p6/b150/run_III_TAG.{json,ulg,driver.log}, no folder per run.

Launch (PID 3063766, started 2026-12-07):
`nohup bash indi_flight/results/p6_g3_b150/pretest_loop.sh "0 1 2" > build/g3p6/b150_loop.log 2>&1 &`
(per run: `timeout 900 run_wt_control.sh -n g3b150_I -t 600 -e PX4_INDI_BUILD=... -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index I --out-dir build/g3p6/b150 --speed 1`)
Resume (e.g. from run 1): same command with `"1 2"`; status is overwritten at launch, so append: edit `: >` is in the shell, not the script; the script appends only.
Status: `tail -f indi_flight/results/p6_g3_b150/status.txt` (lines `idx rc start end`, then DONE); live log `tail -f build/g3p6/b150_loop.log`.

Must show before the 150 batch: (1) all 3 flights run to the end (rc 0, INDI entered, ulg written, no watchdog/LOC); (2) signals logged in the ulg
(rates, setpoints, actuator, wind/fault events in run.json g3_timeline); (3) scorer `g3_checks.py run_III_TAG.ulg --run-json run_III_TAG.json --wind --json ...`
runs on all 3 without raising. Then: 150-run chain with `--samples build/g3p6/b150_samples` (indices 0-149), and PID60 per plan.

## Pre-test result (S387)

Scorer: `PYTHONPATH=<scratch>/pydeps:/tmp/indi_pr_pydeps python3 indi_flight/bench/g3_checks.py build/g3p6/b150/run_III_lhs.ulg --run-json build/g3p6/b150/run_III_lhs.json --wind --json indi_flight/results/p6_g3_b150/pretest_run_III_checks.json` (scipy was missing from `/tmp/indi_pr_pydeps`; installed to scratchpad `pydeps`, scipy 1.18.1).

- run 000 (lhs): rc 0 (status.txt), ulg present (202 MB), scorer ran yes, pass=True. Items: 1 LOC pass (tilt max 43.5 deg, no ground contact, no NaN, excursion 0.48 m), 2 oscillation p/q/r/position not sustained, command_chatter sustained (13/106 windows, max ratio 1.7e3, see G4 note), 3 steady pass, 4 tracking pass, 5 recovery pass, 6 rate hold pass. LOC/watchdog: none in px4.log.
- run 001 (lhs): rc 0, ulg present (203 MB), scorer ran yes, pass=True. LOC pass (tilt max 44.6 deg, excursion 0.42 m), oscillation p/q/r/position not sustained, command_chatter sustained, items 3-6 pass. LOC/watchdog: none in px4.log.
- run 002 (lhs): rc 0, ulg present (201 MB), scorer ran yes, pass=True. LOC pass (tilt max 44.5 deg, excursion 0.40 m), oscillation p/q/r/position not sustained, command_chatter sustained, items 3-6 pass. Run json notes an rpm frozen event at +2.41 s for 1.0 s (sim time, errorcount not incremented). LOC/watchdog: none in px4.log.

Flags: command_chatter is sustained in all 3 runs. This is the G4 cruise chatter already accepted as a 33 Hz setpoint-stream harness artefact (directive 2026-12-06), so it is not counted as a failure here. The `px4.log` grep for LOC/watchdog matched only lockstep/localhost lines. Not verified: the scorer's `pass` aggregate was not re-derived against the G4 directive.

pre-test OK for B150: yes (all 3 runs rc 0, ulg written, scorer runs clean, LOC pass, items 1 and 3-6 pass; chatter is the accepted G4 artefact).

## B150 launch (S388)

Command (runs 3-149, same seed 20261207, same binary sha 0986b4b7; run 0 run.json checked against it):
`nohup bash indi_flight/results/p6_g3_b150/pretest_loop.sh "$(seq -s ' ' 3 149)" > build/g3p6/b150_loop_r3.log 2>&1 &`

PID 3104398 (loop script). Start 2026-12-06T23:23:37Z (UTC).
Progress: `tail -f indi_flight/results/p6_g3_b150/status.txt` (lines `idx rc start end`, `DONE` at the end; appended, not overwritten) and `tail -f build/g3p6/b150_loop_r3.log`. Run outputs: `build/g3p6/b150/run_III_TAG.{json,ulg,driver.log}`.
Resume from run N: `nohup bash indi_flight/results/p6_g3_b150/pretest_loop.sh "N ... 149" > build/g3p6/b150_loop_rN.log 2>&1 &` (check status.txt first to pick N).
Scipy: installed to `/tmp/indi_pr_pydeps` (scipy 1.18.1), with pip warnings about existing numpy files that were left in place.

## Post-flight step (owner 2026-12-07, after the 02:58 disk-full stop)

The loop now runs `indi_flight/bench/g3p6_post.sh build/g3p6/b150 I` after each draw: removes `_work_*/rootfs` (duplicate ULG, only if
byte-identical to `run_III_TAG.ulg`), scores key 1 (`g3_checks.py`) and key 2 (`g3_checks_key2.py`, staged dir flight.ulg + run.json)
with `--wind`/`--sag` taken from the run json, writes `build/g3p6/b150/checks/run_III_TAG.key{1,2}.{json,txt}`, then replaces the ULG
by `run_III_TAG.ulg.zst` (zstd -10, ~31 MB; read with `zstd -d -k`). Any scorer without JSON output leaves the plain .ulg. Not a gate
verdict: the orchestrator still decides scoring flags and the verdict. Deletion: `indi_flight/bench/g3p6_prune_ulg.sh build/g3p6/b150`
(dry run; `--apply` deletes) removes only draws passing both keys, and only once the G3 verdict is final.
S394 relaunch 16:44Z: runs 69-149, log build/g3p6/b150_loop_r69.log; reason: disk-full stop 2026-12-07 ~01:58Z.

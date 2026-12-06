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

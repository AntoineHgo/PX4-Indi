# S330 P6.G2.RATE margin batch (15 flights, no scoring)

Runs the G2.RATE cells after the S329 pre-test (p6_g2_rate_s329/README.md, GO for the batch). Flights only; scoring is not part of this batch.

## Cells
- 800 Hz, seeds 1 and 2: roll, pitch, yaw (6 flights)
- 400 Hz, seeds 1 and 2: roll, pitch, yaw (6 flights)
- 267 Hz, seed 1: roll, pitch, yaw (3 flights, reported only)

Cell name: `<axis>_<rate>_s<seed>`. Raw logs: `build/g2_rate_s330/<cell>/` at the repo root (gitignored; `z.ulg` is the raw ulg, `run.json`, `driver.log`, `batch_stdout.log`).

## Command
Per cell, from `batch.sh` (the S329 pre-test invocation with only AXIS, RATE and seed changed):

    indi_flight/bench/run_wt_control.sh -n s330_<cell> -t 132 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_rate_s329/drive.py 4 build/g2_rate_s330/<cell> <seed> <axis> 10 0.003 <rate>

Speed 4, Tp 10, amp 0.003, torque_multisine, nominal plant. `drive.py` is used in place from the S329 folder (not copied). Timeout per flight: 132 s = 3 x 44 s pre-test wall.

## Binary
px4 sha256 starts `57625a30ac` (full: 57625a30ac26d5b8afd7c777c31912c1948e337b46f10fd05ff7ff685fd0e5fa), same binary as the pre-test.

## Progress
- `tail indi_flight/results/p6_g2_rate_s330/batch.log`: start and done lines with exit code and wall time.
- `indi_flight/results/p6_g2_rate_s330/PROGRESS.txt`: one line per finished flight, `<cell> exit=<code> wall=<s>s`. Exit 124 means the timeout fired.
- `docker ps --filter name=px4-indi-` shows the running flight.

## Resume
Rerun `bash batch.sh` (from the cell folder or with its absolute path). Cells with a finished line in PROGRESS.txt are skipped; the rest run in the same order. Before each flight, stray `px4-indi-*` containers are stopped. A cell that timed out or failed gets a new line on rerun and its output dir is overwritten.

## Scoring
Use the same scorer as the S329 README (`indi_flight/bench/g2_rate_cell.py`, `--axis <axis> --rate-hz <rate>`, output into this folder). Not run by this batch.

## Known risks
- Timeout is 132 s; if the startup (gz, PX4, ready wait) plus the 44 s flight exceeds it, the flight is killed (exit 124). Check PROGRESS.txt after the first cells.
- 267 Hz logging rates and the scorer band at 267 Hz were not checked (S329 README).
- The 800 Hz roll seed 1 cell was flown first in S329 with PM 43.4 deg (FAIL on the gate); this batch does not change that.

# G3 draw 017 probe (S350): wind off / vibration off, INDI vs PID

Owner amendment 2026-12-06 point a. Variants set by scratch copies of the draw json (build/g3p6/probe017/s_nowind, s_novib: wind steady/gust = 0, resp. vibration draw acc/gyr = 0; the fixed G4 typical vibration profile stays on). g3_run.py has no CLI flag for either, so this is a data edit, no tooling written, firmware/scorer untouched.
Fly: `indi_flight/bench/run_wt_control.sh -n g3probe017 -t 3000 -- bash build/g3p6/probe017/fly.sh` (g3p6_run.py --samples s_{nowind,novib} --index 17 --stack {indi,pid}, timeout 600 each).
Score: `g3_checks_early_exit.py LOG --run-json RUN.json [--wind] --json checks_*.json` (--wind omitted for wind-off, as in the original). Logs: build/g3p6/probe017/ (untracked).
Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 4d2044ec. ORIGINAL 017 flew 356c9d3a. DIFFERENT.

| flight | item 2 p | item 2 q |
|---|---|---|
| original INDI (356c9d3a) | sustained, line RMS 6.45 deg/s (46/105 win) | sustained, 6.35 (41/105) |
| original PID | no (max 2.49, 0/105) | no (2.02, 0/105) |
| wind-off INDI | NOT FLOWN | NOT FLOWN |
| wind-off PID | no (2.15, 0/106) | no (1.47, 0/106) |
| vib-off INDI | NOT FLOWN | NOT FLOWN |
| vib-off PID | no (2.30, 0/105) | no (2.19, 0/105) |

INDI flights failed: `INDI DO_SET_MODE ack False` at sim 56.9 s, then wall timeout in indi_entry (exit_status failed, no INDI phase, scorer reports no hold event). The unmodified draw 017 re-flown with the same binary fails identically (ctrl_indi), so it is the binary (entry changes after 356c9d3a, px4.log of this binary shows `mc_indi_rate_control` registering, no mode-23 line found), not the variants. No INDI/PID ratio can be given.
Reading: PID stays below 2.5 deg/s in all three cases (no 1.5 Hz line flagged), so the PID-side input is not changed by removing wind or vibration; whether the INDI 1.5 Hz amplification vanishes is UNVERIFIED. Needs the original binary (or a fixed entry) to fly the INDI pair.

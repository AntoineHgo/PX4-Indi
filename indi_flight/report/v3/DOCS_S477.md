# DOCS S477: docs/en/flight_modes_mc/indi.md update (worktree /tmp/indi_pr_control, not committed)
- Rotor-speed loss: a stale/frozen/implausible motor leaves the measured path at once, others stay measured; 50 ms hold then 100 ms linear blend back.
- Entry: refused above 20 deg tilt or 1 rad/s (code 6); re-entry within 10 s keeps motor gains, rate offset and xy integral; 100 ms start timeout (code 8).
- Reason code table extended with 6 (tilt/rate), 7 (estimates), 8 (not running).
- New "Position Loop Behaviour" subsection: limited xy velocity integral (2 m/s^2 limit, held at limits, cleared when landed).
- Parameter table: MC_INDI_XY_VI_Z, default 0.2 rad/s (gain = MC_INDI_XY_VI_Z * MC_INDI_XY_VP).

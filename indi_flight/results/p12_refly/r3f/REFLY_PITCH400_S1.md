# REFLY pitch_400hz_s1 (G2.RATE, R3F, binary 688d81b6)

- Fly: `indi_flight/results/p12_refly/r3f/g2g4_run_wt.sh -n r3f_refly_indi_g2rate_pitch_400hz_s1 -t 150 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_rate_s329/drive.py 4 <abs run dir> 1 pitch 10 0.003 400` (args as g2g4_loop.sh line 50; output not written to the shared g2g4 status file).
- Raw: build/r3f_688d/g2g4_refly_p400s1/indi_g2rate_pitch_400hz_s1/ (untracked). Binary sha256 688d81b6dcb0e91a7c55ea56fb307fc564cdce4f242c9fc023d279ca405b8e74; run.json carries it.
- Score: key 1 `g2_rate_cell.py --axis pitch --rate-hz 400`, key 2 `g2_rate_key2_cli.py` (same args), output build/r3f_688d/score/r4_refly/.
- Key 1: PM 51.14 / GM 8.14 dB / DM 40.75 ms, PASS, valid True (cross-check on command: PM 52.85 / GM 6.92 / DM 10.9 ms).
- Key 2: PM 51.15 / GM 8.14 dB / DM 40.77 ms, PASS, valid True.
- Hole report: pass True. Max esc_status gap (key-1 c_max_gap_s): 7.5 ms.
- Verdict: VALID, PASS on both keys (GM >= 6, PM >= 45, DM >= 5 ms limit as scorer applies it).

# Q67 probe: G3 draw 3 on rebuilt pr/indi-control 7db450e039

- Old binary sha256 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647
- Rebuild: runner container (run_wt.sh -n q67build), `cmake .` then `ninja` in /tmp/indi_pr_control/build/px4_sitl_indi, rc 0. GZMixingInterfaceESC.cpp compiled (in ninja log, .o present), GZBridge symbols 117 (nm). No source change, no commit.
- New binary sha256 590e6a3e1c0118cbc61ad14efb8a6554879aadce975fa3c46348bda95586a092
- Flight: run_wt.sh -n p12b_q67 -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index 3 --out-dir build/q67_probe --speed 1 (rc 0, "OK", 154.7 s sim). Log build/q67_probe/run_003_lhs.ulg.
- Evidence (pyulog):
  - DO_SET_MODE (cmd 176) acks at 45.0 s, 57.02 s, 138.59 s all result 0 (ACCEPTED); no result 1 anywhere.
  - nav_state 2 -> 23 at 57.03 s, back to 2 at 138.6 s: INDI ran 81.6 s; indi_control_status 57.05-138.60 s (8156 msgs). Then posctl, nav 18 (land) at 144.6, disarmed.
  - esc_status instance 0 (driver-fed): counter advances on every sample (111987/111987, 0 duplicates, uint16 wrap once); esc_errorcount increments ~22.2k per motor over 112k samples (~19.8 %), matches SIM_GZ_ERPM_DRP 0.1978 (ESC_FB 2, LAT 3). Instance 1 (truth) errorcount 0, as designed.
  - No loss of control (landed, disarmed, harness OK).
- Verdict: ENTERS INDI (draw 3 no longer refused).

# FIX_APXA_S503
Checked A_parameters.tex against 84a820713c (airframe 4040_gz_quad5in, mc_indi_control_params.yaml).
Result: all 31 names, defaults and 11 frozen values match. No change made, 0 removed, 0 added.
Airframe MC_INDI_* set: ACT_TC 0.033, W_MAX 2700, G1_R 1757, G1_P 1640, G1_Y 205, G2_Y 27, K_R 8.5, K_P 8.5, ROLL_P 9, PITCH_P 9, XY_P 0.6.
Stock values MPC_THR_HOVER 0.137, MPC_THR_MIN 0.05, THR_MDL_FAC 1 match the airframe.
Unverified: MC_INDI_EN = 1 is not set in the airframe at the freeze (rc.mc_apps only reads it); the "set to 1 for the flights" claim cannot be checked from the freeze. No freeze id is stated in the appendix.
- Orchestrator S503: MC_INDI_EN = 1 for the flights is set by the runner env (bench/g3p6_run.py:83; PID runs set 0 at :346), not by the airframe: claim verified.

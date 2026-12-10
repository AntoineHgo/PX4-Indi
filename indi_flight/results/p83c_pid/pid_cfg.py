"""P8.3.c PID harness helper: pin the MPC limits to the values the INDI runs flew with, then apply the PID params file.
INDI values = initial parameters of INDI ulgs (stock defaults; 4040_gz_quad5in sets no MPC_* limit, mc_indi_pos_control
reads the same MPC_* params). Call apply(sim, note) before arming. PID_PARAMS=<file> (name value per line, # comments)
is required; PID_PARAMS=none pins the limits only (stock-default PID second reference)."""
import os
MATCHED = {"MPC_XY_VEL_MAX": 12.0, "MPC_TILTMAX_AIR": 45.0, "MPC_Z_VEL_MAX_UP": 3.0, "MPC_Z_VEL_MAX_DN": 1.5,
           "MPC_ACC_HOR": 3.0, "MPC_ACC_HOR_MAX": 5.0, "MPC_ACC_UP_MAX": 4.0, "MPC_ACC_DOWN_MAX": 3.0,
           "MPC_ACC_DECOUPLE": 1}  # DECOUPLE 1 = INDI's logged value (z accel ff left out of the tilt computation in both)
def apply(sim, note):
    f = os.environ.get("PID_PARAMS")
    if not f:
        raise SystemExit("PID_PARAMS=<params file> (or none) is required for the PID harness")
    applied = {}
    for k, v in MATCHED.items():
        sim.set_param(k, v); applied[k] = v
    for ln in (open(f) if f != "none" else []):
        ln = ln.split("#")[0].split()
        if len(ln) == 2:
            if ln[0] in MATCHED and float(ln[1]) != MATCHED[ln[0]]:
                raise SystemExit(f"{f} sets {ln[0]}={ln[1]} but the matched INDI value is {MATCHED[ln[0]]}")
            sim.set_param(ln[0], ln[1]); applied[ln[0]] = float(ln[1])
    for k, v in applied.items():   # read back what the controller will use
        note(f"PID param {k} set {v} readback {sim.get_param_float(k)}")
    return applied

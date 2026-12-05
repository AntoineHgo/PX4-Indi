#!/usr/bin/env bash
# usage: fly.sh N cell(axis_rate) "K=V,K=V"
set -u
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi; cd $R
N=$1; axis=${2%_*}; rate=${2#*_}; T=$3; O=$R/build/p6_actc_tune_s335/f$N/${2}_s1; mkdir -p $R/build/p6_actc_tune_s335/f$N
docker ps --format '{{.Names}}' | grep px4-indi && { echo busy; exit 1; }
indi_flight/bench/run_wt_control.sh -n s335_t$N -t 132 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e "TUNE=$T" -- python3 $R/indi_flight/results/p6_actc_tune_s335/drive.py 4 $O 1 $axis 10 0.003 $rate > $R/build/p6_actc_tune_s335/f$N/out.txt 2>&1; echo rc=$?
python3 indi_flight/bench/g2_rate_cell.py $O --axis $axis --rate-hz $rate --out-json $O/key1.json 2>&1 | tail -3
python3 indi_flight/bench/g2_rate_key2_cli.py $O --out-json $O/key2.json 2>&1 | tail -3
python3 - <<PY
import glob
from pyulog import ULog
f=sorted(glob.glob("$O/*.ulg"),key=lambda p:-__import__("os").path.getsize(p))[0]
u=ULog(f); p=u.initial_parameters
print({k:p.get(k) for k in ["MC_INDI_LEAD","MC_INDI_K_R","MC_INDI_K_P","MC_INDI_ROLL_P","MC_INDI_PITCH_P","MC_INDI_ACT_TC","IMU_GYRO_RATEMAX"]})
PY

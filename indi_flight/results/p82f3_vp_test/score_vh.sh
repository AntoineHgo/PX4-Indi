#!/bin/bash
# usage: score_vh.sh NAME  (scores build/p82f3_vp_test/NAME with e3 track_metrics.py)
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
indi_flight/bench/run_wt_control.sh -n p82f3_sc_$1 -t 300 -- python3 indi_flight/results/p82e3_training/track_metrics.py build/p82f3_vp_test/$1/flight.ulg build/p82f3_vp_test/$1/run.json indi_flight/results/p82f3_vp_test/m_$1_FVP.json

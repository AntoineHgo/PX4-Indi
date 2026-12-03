#!/usr/bin/env bash
# build and run the IndiRateLoop test in the container, print failures and the summary
/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/run_wt_control.sh -n k22 -t 900 -- "cd /tmp/indi_pr_control && ninja -C build/px4_sitl_test unit-IndiRateLoop 2>&1 | grep -E 'error|warning' -A4 | head -20; build/px4_sitl_test/unit-IndiRateLoop 2>&1 | grep -vE '^\[ +(RUN|OK) ' | head -60"

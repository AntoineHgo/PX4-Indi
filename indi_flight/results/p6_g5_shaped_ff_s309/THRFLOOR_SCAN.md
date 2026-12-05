# Thrust-floor scan of the S309 G5.2 / G5.3M INDI logs

Method as `results/p6_thrfloor_scan_s316.md`, scripted in `thrfloor_scan.py` (this folder).
Scope: the 6 INDI logs of s309 (INDI = log publishes `indi_control_status`). The 6 PID logs have no `indi_control_status` and are skipped. `flight.ulg` of each work dir is used; the `rootfs/` SD copies are not scanned.
Floor: `MC_INDI_THR_MIN` = 0.12 from each log's initial parameters. Window: no run.json in these work dirs and no `trajectory` key, so the whole INDI-active log. Only samples with thrust_measured > 0 count. Touched = min <= 0.121.
Log time: t = 0 at the first sample with thrust_measured > 0.

| results folder | run | floor read | min thrust | % time <= 0.121 | window | touched |
|---|---|---|---|---|---|---|
| p6_g5_shaped_ff_s309 | work_g52_indi_s1/flight.ulg | 0.1200 | 0.1200 | 2.7 | whole INDI log (25.8 s) | yes |
| p6_g5_shaped_ff_s309 | work_g52_indi_s2/flight.ulg | 0.1200 | 0.1199 | 2.6 | whole INDI log (25.1 s) | yes |
| p6_g5_shaped_ff_s309 | work_g52_indi_s3/flight.ulg | 0.1200 | 0.1200 | 2.7 | whole INDI log (25.1 s) | yes |
| p6_g5_shaped_ff_s309 | work_g53m_indi_s1/flight.ulg | 0.1200 | 0.1242 | 0.0 | whole INDI log (38.8 s) | no |
| p6_g5_shaped_ff_s309 | work_g53m_indi_s2/flight.ulg | 0.1200 | 0.1238 | 0.0 | whole INDI log (39.4 s) | no |
| p6_g5_shaped_ff_s309 | work_g53m_indi_s3/flight.ulg | 0.1200 | 0.1242 | 0.0 | whole INDI log (38.6 s) | no |

Detail for the touched G5.2 logs: one contiguous run of 65-70 samples (about 0.65 s) at t = 8.2-8.9 s in each seed. Mean thrust in 8.0-8.9 s is 0.1215-0.1233, so the thrust sits on the floor for the run, not on a single sample. The run is mid-flight: neither the mode entry (t = 0, min 0.126 to 0.133 in the first 7 s) nor the tail (last 14 s, min >= 0.125) touches the floor. This is a sustained floor hold of about 0.65 s, not an entry or exit transient. The G5.2 z step timing was not cross-checked against steps.json here.

touched: 3 of 6 logs (all G5.2 INDI s1-s3; the floor hold is a sustained mid-flight hold of about 0.65 s at t = 8.2-8.9 s, not an entry/exit transient; G5.3M INDI s1-s3 never touch the floor, min 0.1238-0.1242).

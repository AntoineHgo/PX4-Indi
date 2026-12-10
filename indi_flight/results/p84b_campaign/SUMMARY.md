# P8.4 comparison summary: INDI vs tuned PID

Entries: mean [min-max] n=seeds over seeds 1-3. `n=0` means no run available.

| cell | metric | INDI | PID |
|---|---|---|---|
| lem_slow | h_rms | 0.103 [0.103-0.103] n=1 | 0.326 [0.326-0.326] n=1 |
| lem_slow | h_max | 0.195 [0.195-0.195] n=1 | 0.498 [0.498-0.498] n=1 |
| lem_slow | z_rms | 0.0623 [0.0623-0.0623] n=1 | 0.0655 [0.0655-0.0655] n=1 |
| lem_slow | z_max | 0.0934 [0.0934-0.0934] n=1 | 0.102 [0.102-0.102] n=1 |
| lem_slow | tilt_max_deg | 17.1 [17.1-17.1] n=1 | 15.8 [15.8-15.8] n=1 |
| lem5 | h_rms | n=0 | n=0 |
| lem5 | h_max | n=0 | n=0 |
| lem5 | z_rms | n=0 | n=0 |
| lem5 | z_max | n=0 | n=0 |
| lem5 | tilt_max_deg | n=0 | n=0 |
| lem6 | h_rms | n=0 | n=0 |
| lem6 | h_max | n=0 | n=0 |
| lem6 | z_rms | n=0 | n=0 |
| lem6 | z_max | n=0 | n=0 |
| lem6 | tilt_max_deg | n=0 | n=0 |
| vstep | vx_err_rms | 0.557 [0.557-0.557] n=1 | n=0 |
| vstep | rise_10_90_s | 0.427 [0.427-0.427] n=1 | n=0 |
| vstep | overshoot_pct | 5.86 [5.86-5.86] n=1 | n=0 |
| vstep | settle_s | 0.992 [0.992-0.992] n=1 | n=0 |
| vstep | z_absmax_cm | 8.72 [8.72-8.72] n=1 | n=0 |
| vstep | tilt_max_deg | 27.6 [27.6-27.6] n=1 | n=0 |
| corner_sq | h_rms | 0.274 [0.274-0.274] n=1 | n=0 |
| corner_sq | h_max | 0.451 [0.451-0.451] n=1 | n=0 |
| corner_sq | corner_err_max_1p5s | 0.451 [0.451-0.451] n=1 | n=0 |
| corner_sq | z_rms | 0.0343 [0.0343-0.0343] n=1 | n=0 |
| corner_sq | tilt_max_deg | 36 [36-36] n=1 | n=0 |
| wind3_o1lem | h_rms | n=0 | n=0 |
| wind3_o1lem | h_max | n=0 | n=0 |
| wind3_o1lem | z_rms | n=0 | n=0 |
| wind3_o1lem | z_max | n=0 | n=0 |
| wind3_o1lem | tilt_max_deg | n=0 | n=0 |
| wind6_o1lem | h_rms | 0.239 [0.239-0.239] n=1 | n=0 |
| wind6_o1lem | h_max | 0.408 [0.408-0.408] n=1 | n=0 |
| wind6_o1lem | z_rms | 0.0402 [0.0402-0.0402] n=1 | n=0 |
| wind6_o1lem | z_max | 0.0828 [0.0828-0.0828] n=1 | n=0 |
| wind6_o1lem | tilt_max_deg | 42.7 [42.7-42.7] n=1 | n=0 |
| wind9_o1lem | h_rms | n=0 | n=0 |
| wind9_o1lem | h_max | n=0 | n=0 |
| wind9_o1lem | z_rms | n=0 | n=0 |
| wind9_o1lem | z_max | n=0 | n=0 |
| wind9_o1lem | tilt_max_deg | n=0 | n=0 |
| gust_hover18 | dh_max | 0.271 [0.271-0.271] n=1 | n=0 |
| gust_hover18 | dh_before_gust_max | 0.0802 [0.0802-0.0802] n=1 | n=0 |
| gust_hover18 | t_dh_max_after_gust_s | 0.8 [0.8-0.8] n=1 | n=0 |
| gust_hover18 | last_t_over_0p3m_after_gust_s | 0 [0-0] n=1 | n=0 |
| gust_hover18 | tilt_max_deg | 29.8 [29.8-29.8] n=1 | n=0 |
| payload12_lem | h_rms | 0.244 [0.244-0.244] n=1 | n=0 |
| payload12_lem | h_max | 0.434 [0.434-0.434] n=1 | n=0 |
| payload12_lem | z_rms | 0.0283 [0.0283-0.0283] n=1 | n=0 |
| payload12_lem | z_max | 0.0586 [0.0586-0.0586] n=1 | n=0 |
| payload12_lem | tilt_max_deg | 39.5 [39.5-39.5] n=1 | n=0 |

*Footnote: `m_gust_hover_indi_s1.json` (old 9 m/s peak gust cell) is not in CELLS.tsv and is excluded.*

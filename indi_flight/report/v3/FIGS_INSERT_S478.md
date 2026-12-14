# Figure insertion into report v3 (S478)
Pages: 82. Build: build.sh, 0 undefined references, all 8 figures included. Warnings: 2 small overfull hboxes (7.5 pt, 9.1 pt), not in new text. Not committed.
Macro: \indifigure (preamble.tex). g3_att_rate.pdf not inserted (INDI and PID references differ).

| Figure | Section | Take-away |
|---|---|---|
| g3_err_bands | 07 sec:val_g3_pid (new subsection after Results by item) | PID oscillates in x,y; INDI does not; z similar |
| g3_rms_axes | 07 sec:val_g3_pid | horizontal RMS 0.245 vs 0.782 m; no z gap |
| g3_err_ecdf | 07 sec:val_g3_pid | INDI far left of PID; vertical near identical |
| g3_rms_scatter | 07 sec:val_g3_pid | 119/119 below y=x |
| g3_effort | 07 sec:val_g3_pid | INDI +26% command std for 3.2x lower RMS |
| g3_fault | 07 sec:val_g3_pid | INDI 0.236 to 0.314 m with fault, PID unchanged; survivor statistic |
| g4_chatter | 07 sec:val_g4 Chatter | C20 and R20 far below limits, INDI only |
| step_rp_overlay | 08 sec:lim_step | overshoot 14.1-25.2% (j4), 41.6/55.4% (j8), all above 5% |

Captions state: 119 paired draws, 31 INDI draws unscored (28 rpm-telemetry exits, 3 timeouts), PID 150, spread across draws not seeds, setpoint 33 Hz interpolated, figure-only, PID is stock.

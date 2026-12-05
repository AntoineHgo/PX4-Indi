"""Thrust-floor scan for S309 INDI logs (method of results/p6_thrfloor_scan_s316.md).

Reads each INDI log (publishes indi_control_status), floor = MC_INDI_THR_MIN from
initial parameters, window = whole INDI-active log (no run.json trajectory here),
only thrust_measured > 0 samples, touched = min <= floor + 0.001.
Also prints contiguous runs of samples <= floor + 0.001 with their time span.
Usage: python3 thrfloor_scan.py <flight.ulg> [...]
"""
import sys
import numpy as np
from pyulog import ULog

for path in sys.argv[1:]:
    u = ULog(path, message_name_filter_list=['indi_control_status'])
    thr_min = float(u.initial_parameters['MC_INDI_THR_MIN'])
    lim = thr_min + 0.001
    st = [d for d in u.data_list if d.name == 'indi_control_status']
    if not st:
        print(f'{path}\tNO-INDI')
        continue
    d = st[0].data
    t = d['timestamp'].astype(float) * 1e-6
    th = d['thrust_measured']
    m = th > 0
    t, th = t[m], th[m]
    t0 = t[0]
    tt = t - t0
    below = th <= lim
    pct = 100.0 * below.mean()
    mn = th.min()
    # contiguous runs of below-floor samples
    runs = []
    if below.any():
        idx = np.flatnonzero(below)
        splits = np.flatnonzero(np.diff(idx) > 1)
        starts = np.r_[idx[0], idx[splits + 1]]
        ends = np.r_[idx[splits], idx[-1]]
        runs = [(tt[s], tt[e], int(e - s + 1)) for s, e in zip(starts, ends)]
    print(f'{path}\tfloor={thr_min:.4f}\tlim={lim:.4f}\tn={len(th)}\tdur={tt[-1]:.2f}s'
          f'\tmin={mn:.4f}\tpct={pct:.1f}\ttouched={"yes" if mn <= lim else "no"}'
          f'\tn_below={int(below.sum())}\tt_first={tt[below][0]:.2f}s' if below.any() else
          f'{path}\tfloor={thr_min:.4f}\tlim={lim:.4f}\tn={len(th)}\tdur={tt[-1]:.2f}s'
          f'\tmin={mn:.4f}\tpct={pct:.1f}\ttouched=no')
    for a, b, k in runs:
        print(f'\trun t={a:.2f}..{b:.2f}s n={k} (dur_end={tt[-1]-b:.2f}s before log end, start={a:.2f}s)')

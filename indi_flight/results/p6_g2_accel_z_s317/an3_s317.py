"""S318: 8-12 Hz a(z) rms, mean motor cmd min/max and floor share per 5 s block over the whole flight. Read-only."""
import sys, numpy as np
from an_s317 import *
for k in sys.argv[1:]:
    r = load(runs[k]); t0, t1 = r['w']; st = r['dd']['indi_control_status']
    ts = np.asarray(st['timestamp'])*1e-6; act = np.asarray(st['mode_active']).astype(bool)
    mot = np.column_stack([np.asarray(st['motor_command[%d]' % i]) for i in range(4)]).mean(1)
    thr = np.asarray(st['thrust_measured']); fl = 0.12 if k.startswith('s297') else 0.05
    print('==', k, 'mode active from %.1f s, window %.1f..%.1f' % (ts[act][0], t0, t1))
    ta, a = r['t_a'], r['a']; fs = 1/np.median(np.diff(ta))
    for b in np.arange(ts[act][0], t1+10, 5.):
        m = (ta >= b) & (ta < b+5)
        if m.sum() < 500: continue
        x = a[m]-a[m].mean(); F = np.fft.rfft(np.hanning(len(x))*x); f = np.fft.rfftfreq(len(x), 1/fs)
        sel = (f >= 8) & (f < 12); rms812 = np.sqrt(2*np.sum(np.abs(F[sel])**2)/np.sum(np.hanning(len(x))**2)/len(x)*0+np.sum(np.abs(F[sel])**2)*2/(len(x)*np.sum(np.hanning(len(x))**2)))
        ms = (ts >= b) & (ts < b+5)
        if not ms.any(): continue
        print(' t %5.0f  a8-12 %.3f  mot[min %.3f max %.3f]  share<=floor+.002 %.2f  injected %s' % (b, rms812, mot[ms].min(), mot[ms].max(), np.mean(mot[ms] <= fl+.002), 'Y' if t0 <= b < t1 else ''))

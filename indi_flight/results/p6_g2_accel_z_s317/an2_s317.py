"""S318: spectrum of a(z) and c(z) beyond the excited band, pre-window vs window, s297 vs s317. Read-only."""
import sys, numpy as np
def welch(x, fs, nperseg):
    w = np.hanning(nperseg); n = (len(x)-nperseg)//(nperseg//2)+1
    P = np.mean([np.abs(np.fft.rfft(w*x[i*(nperseg//2):i*(nperseg//2)+nperseg]))**2 for i in range(n)], 0)/(fs*np.sum(w**2))
    return np.fft.rfftfreq(nperseg, 1/fs), P
from an_s317 import *
for k in sys.argv[1:]:
    r = load(runs[k]); t0, t1 = r['w']
    out = [k]
    for name, lo, hi in (('pre', t0-30, t0-2), ('win', t0+10, t0+50)):
        m = (r['t_a'] >= lo) & (r['t_a'] < hi); ta = r['t_a'][m]; fs = 1/np.median(np.diff(ta))
        if name=='pre': pass
        f, P = welch(r['a'][m]-r['a'][m].mean(), fs=fs, nperseg=int(fs*5))
        band = lambda a, b: np.sqrt(np.sum(P[(f >= a) & (f < b)])*(f[1]-f[0]))
        mm = (f > 6) & (f < 30); fp = f[mm][np.argmax(P[mm])]
        out.append('%s a-rms: 0.1-8Hz %.3f 8-12 %.3f 12-30 %.3f ; peak(6-30Hz) %.1f Hz (psd %.2e)' % (name, band(.1, 8), band(8, 12), band(12, 30), fp, P[mm].max()))
    print('\n '.join(out))

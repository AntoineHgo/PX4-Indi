"""S318 THR_HOV probe analysis: params, thrust floor, pre-window 8-12 Hz a(z) rms, T(f). Reuses s317 helpers read-only."""
import sys, numpy as np
sys.path.insert(0, '/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p6_g2_accel_z_s317')
import an_s317 as A
G = A.G
R = '/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/'
A.runs['probe'] = R + 'p6_thrhov_probe_s318/seed1'
def welch(x, fs, n):
    w = np.hanning(n); k = (len(x)-n)//(n//2)+1
    P = np.mean([np.abs(np.fft.rfft(w*x[i*(n//2):i*(n//2)+n]))**2 for i in range(k)], 0)/(fs*np.sum(w**2))
    return np.fft.rfftfreq(n, 1/fs), P
for key in ('s297_1', 's317_1', 'probe'):
    r = A.load(A.runs[key]); t0, t1 = r['w']
    print('==', key, {k: r['params'].get(k) for k in ('MC_INDI_THR_HOV', 'MPC_THR_HOVER', 'MC_INDI_THR_MIN')})
    m = (r['t_a'] >= t0-30) & (r['t_a'] < t0-2); ta = r['t_a'][m]; fs = 1/np.median(np.diff(ta))
    f, P = welch(r['a'][m]-r['a'][m].mean(), fs, int(fs*5)); b = (f >= 8) & (f < 12)
    print(' pre-window a(z) rms 8-12 Hz %.3f' % np.sqrt(np.sum(P[b])*(f[1]-f[0])))
    st = r['dd']['indi_control_status']; ts = np.asarray(st['timestamp'])*1e-6
    for nm, lo, hi in (('pre', t0-30, t0-2), ('win', t0, t0+50)):
        mm = (ts >= lo) & (ts < hi); thr = np.asarray(st['thrust_measured'])[mm]
        mot = np.column_stack([np.asarray(st['motor_command[%d]' % i])[mm] for i in range(4)])
        print(' %s thrust_measured min %.3f mean %.3f max %.3f | motor mean-cmd min %.3f | min motor %.3f | share<=0.052 %.3f' % (nm, thr.min(), thr.mean(), thr.max(), mot.mean(1).min(), mot.min(), np.mean(thr <= 0.052)))
    tt = r['t_d']; w = (tt >= t0) & (tt <= t1)
    f, gcd, gad, cc, ca = G.frf_accel(tt[w], r['d'][w], np.interp(tt[w], r['t_c'], r['c']), np.interp(tt[w], r['t_a'], r['a']), 10., 5, .2, 8.)
    T = np.abs((gad-1)/(gcd-1))
    print(' |T| by f:', ' '.join('%.1f:%.2f' % (a, b) for a, b in zip(f, T)), '| max %.2f @ %.1f' % (T.max(), f[T.argmax()]))
    print(' |T(top bin %.1f Hz)| %.2f coh_a %.2f' % (f[-1], T[-1], ca[-1]))

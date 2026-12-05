"""S318 A-68 analysis helper: s297 vs s317 z runs, reuses g2_accel_cell.py functions unchanged. Read-only."""
import sys, os, numpy as np
sys.path.insert(0, '/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench')
import g2_accel_cell as G
R = '/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/'
runs = {'s297_1': R+'p6_g2_accel_s297/seed1', 's297_2': R+'p6_g2_accel_s297/seed2',
        's317_1': R+'p6_g2_accel_z_s317/seed1', 's317_2': R+'p6_g2_accel_z_s317/seed2', 's317_3': R+'p6_g2_accel_z_s317/seed3'}
Tp, NP = 10., 5
def load(d):
    t_d, dn = G.load_disturbance(d+'/disturbance.csv', 0.61)
    dd, params = G.read_ulog(d+'/z.ulg', 'status')
    t0, t1 = G.window_of(t_d, dn[:, 2])
    t_c, c, _ = G.commanded_accel(dd, params, 'status')
    t_a, a, _ = G.accel_ned_from_log(dd)
    return dict(t_d=t_d, d=dn[:, 2], t_c=t_c, c=c[:, 2], t_a=t_a, a=a[:, 2], dd=dd, w=(t0, t1), params=params)
if __name__ == '__main__':
    sel = sys.argv[1:] or list(runs)
    for k in sel:
        r = load(runs[k]); t0, t1 = r['w']
        dd = r['dd']; st = dd['indi_control_status']
        ts = np.asarray(st['timestamp'])*1e-6; m = (ts >= t0) & (ts < t0+NP*Tp)
        print('==', k, 'window', round(t0, 1), round(t1, 1), 'd rms %.3f pk %.3f' % (np.std(r['d']), np.abs(r['d']).max()))
        mc = (r['t_c'] >= t0) & (r['t_c'] < t0+NP*Tp); ma = (r['t_a'] >= t0) & (r['t_a'] < t0+NP*Tp)
        print(' c(z) rms %.3f pk %.3f mean %.3f | a(z) rms %.3f pk %.3f' % (np.std(r['c'][mc]), np.abs(r['c'][mc]-r['c'][mc].mean()).max(), r['c'][mc].mean(), np.std(r['a'][ma]), np.abs(r['a'][ma]-r['a'][ma].mean()).max()))
        thr = np.asarray(st['thrust_measured'])[m]; ti = np.asarray(st['thrust_increment'])[m]
        mot = np.column_stack([np.asarray(st['motor_command[%d]' % i])[m] for i in range(4)])
        print(' thrust_measured min/mean/max %.3f %.3f %.3f | mean motor_cmd min/mean/max %.3f %.3f %.3f | min single motor %.3f' % (thr.min(), thr.mean(), thr.max(), mot.mean(1).min(), mot.mean(1).mean(), mot.mean(1).max(), mot.min()))
        print(' sat share %.4f thr_unach %.4f thrust_scale min %.3f' % (np.mean(np.asarray(st['saturated'])[m].astype(bool)), np.mean(np.asarray(st['thrust_unachieved'])[m].astype(bool)), np.asarray(st['thrust_scale'])[m].min()))
        mot_m = mot.mean(1)
        print(' share of status samples with mean motor cmd <= floor+0.002 (0.12 or 0.05): <=0.122 %.3f  <=0.052 %.3f ; thrust_measured<=0.122 %.3f' % (np.mean(mot_m <= 0.122), np.mean(mot_m <= 0.052), np.mean(thr <= 0.122)))
        lp = dd['vehicle_local_position']; tl = np.asarray(lp['timestamp'])*1e-6; ml = (tl >= t0) & (tl < t0+NP*Tp)
        print(' z %.2f..%.2f vz %.2f..%.2f (rng) ; vz limits up 3 dn 1.5' % (np.asarray(lp['z'])[ml].min(), np.asarray(lp['z'])[ml].max(), np.asarray(lp['vz'])[ml].min(), np.asarray(lp['vz'])[ml].max()))
        # FRF on the scorer's own window
        tt = r['t_d']; w = (tt >= t0) & (tt <= t1)
        f, gcd, gad, cc, ca = G.frf_accel(tt[w], r['d'][w], np.interp(tt[w], r['t_c'], r['c']), np.interp(tt[w], r['t_a'], r['a']), Tp, NP, .2, 8.)
        T = (gad-1)/(gcd-1)
        print(' f    |Gcd| |Gad| |T| coh_c coh_a')
        for i in range(len(f)):
            print(' %.1f %.2f %.2f %.2f %.2f %.2f' % (f[i], abs(gcd[i]), abs(gad[i]), abs(T[i]), cc[i], ca[i]))

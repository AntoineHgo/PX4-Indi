"""Read-only cause search for the G3 item-2 failures on pre-test draws 016/017 (INDI) vs PID reference.
For each run: replays the g3_checks line detector windows on truth p,q,r (imports g3_checks, not modified), and per window
reports peak freq, RMS in 0-2 / 2-5 / 5-40 Hz bands, measured-vs-setpoint rate RMS, saturation/stale flags and motor limits.
Usage: python3 osc_cause_016_017.py RUN.ulg [axis 0|1|2] [--all]   (axis 0=p,1=q)"""
import sys, json, numpy as np
from pyulog import ULog

def periodogram(x, fs, window='hann', detrend='constant', scaling='density'):
    """numpy copy of scipy.signal.periodogram (hann, constant detrend, density); scipy is not on the host."""
    x = x - x.mean(); w = np.hanning(len(x) + 1)[:-1]
    P = np.abs(np.fft.rfft(x * w)) ** 2 / (fs * np.sum(w ** 2)); P[1:-1] *= 2
    return np.fft.rfftfreq(len(x), 1 / fs), P

def run(path, ax, show_all=False):
    u = ULog(path); ts = u.start_timestamp
    def ds(n, m=0):
        d = u.get_dataset(n, m).data
        return (d['timestamp'].astype(np.int64) - ts) * 1e-6, d
    tg, G = ds('sim_ground_truth'); o = np.argsort(tg, kind='stable'); tg = tg[o]
    w = np.degrees(np.stack([G[f'angular_velocity[{i}]'][o] for i in range(3)], 1))
    tv, V = ds('vehicle_angular_velocity'); wm = np.degrees(V['xyz[%d]' % ax])
    tr, R = ds('vehicle_rates_setpoint'); rs = np.degrees(R['roll' if ax == 0 else 'pitch' if ax == 1 else 'yaw']); g_ = (tr > 0) & (tr < 1e4); tr, rs = tr[g_], rs[g_]
    tm, M = ds('actuator_motors'); mc = np.stack([M[f'control[{i}]'] for i in range(4)], 1)
    names = [d.name for d in u.data_list]
    st = ds('indi_control_status') if 'indi_control_status' in names else (np.array([0.0]), None)
    ta = None
    return u, tg, w, tv, wm, tr, rs, tm, mc, st

if __name__ == '__main__' and sys.argv[1] not in ('spec', 'trace', 'loops'):
    path, ax = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1
    u, tg, w, tv, wm, tr, rs, tm, mc, (ti, I) = run(path, ax)
    ok = np.isfinite(w).all(1)
    ta = tg[ok][0]
    # uniform grid at 800 Hz from first airborne-ish sample: use whole truth log
    fs = 800.0; t0 = tg[0]; n = int((tg[-1] - t0) * fs)
    tu = t0 + np.arange(n) / fs
    x = np.interp(tu, tg[ok], w[ok, ax])
    N, S = int(4 * fs), int(1 * fs)
    print('ulog start', u.start_timestamp, 'truth t range', tg[0], tg[-1])
    print('  win_start  peak_Hz  rms(0-2) rms(2-5) rms(5-40) | meas_rms  sp_rms  | motor min/max  sat_frac stale  tilt_unach')
    sat = I['saturated']; stale = I['motor_rpm_stale_mask']
    for s in range(0, n - N + 1, S):
        seg = x[s:s + N]; a, b = tu[s], tu[s] + 4
        f, P = periodogram(seg, fs, window='hann', detrend='constant', scaling='density'); df = f[1] - f[0]
        bb = (f >= 2) & (f <= 40); k = np.argmax(P[bb]); kk = np.flatnonzero(bb)[k]
        r = lambda lo, hi: np.sqrt(P[(f >= lo) & (f < hi)].sum() * df)
        line = np.sqrt(P[kk - 2:kk + 3].sum() * df)
        m = (tm >= a) & (tm < b); i = (ti >= a) & (ti < b); j = (tv >= a) & (tv < b); q = (tr >= a) & (tr < b)
        flag = (P[bb][k] > 20 * np.median(P[bb])) and line >= 5
        if flag or '--all' in sys.argv:
            print(f'{"*" if flag else " "} {a:7.1f} {f[kk]:6.2f} line={line:5.1f} {r(0,2):7.1f} {r(2,5):7.1f} {r(5,40):7.1f} | {np.sqrt(np.mean(wm[j]**2)):6.1f} {np.sqrt(np.mean(rs[q]**2)) if q.any() else 0:6.1f} | '
                  f'{mc[m].min():.2f}/{mc[m].max():.2f}  {np.mean(sat[i]>0):.2f} {np.max(stale[i]) if i.any() else 0} {np.max(I["thrust_unachieved"][i]) if i.any() else 0:.2f}')

def spec(path, ax, a, b, fmax=6.0, df_bin=0.5):
    """Print amplitude (deg/s, sqrt of integrated PSD per bin) of truth, measured and setpoint rate in [a, b) for 0..fmax Hz."""
    u, tg, w, tv, wm, tr, rs, tm, mc, st = run(path, ax)
    out = {}
    for name, t, x in (('truth', tg, w[:, ax]), ('meas', tv, wm), ('sp', tr, rs)):
        k = (t >= a) & (t < b)
        if k.sum() < 2: print(name, 'no samples in window'); continue
        fs = 800.0; tu = np.arange(a, b, 1 / fs)
        f, P = periodogram(np.interp(tu, t[k], x[k]), fs)
        edges = np.arange(0, fmax + 1e-9, df_bin)
        out[name] = [np.sqrt(P[(f >= lo) & (f < lo + df_bin)].sum() * (f[1] - f[0])) for lo in edges[:-1]]
    print('bin_lo_Hz ' + ' '.join(f'{lo:5.1f}' for lo in np.arange(0, fmax, df_bin)))
    for k, v in out.items(): print(f'{k:8s}  ' + ' '.join(f'{x:5.1f}' for x in v))

if __name__ == '__main__' and sys.argv[1] == 'spec':
    spec(sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), *(float(v) for v in sys.argv[6:8]))

def rms_trace(path, ax, a, b, step=1.0):
    """Print 1-s RMS (deg/s) of truth rate and its 1-2 Hz band RMS from a to b: shows when a low-frequency oscillation starts."""
    u, tg, w, *_ = run(path, ax); fs = 800.0
    for t in np.arange(a, b, step):
        k = (tg >= t) & (tg < t + 2)
        if k.sum() < 10: continue
        tu = np.arange(t, t + 2, 1 / fs); f, P = periodogram(np.interp(tu, tg[k], w[k, ax]), fs)
        band = (f >= 1) & (f < 2)
        print(f'{t:6.1f} rms {np.sqrt(np.mean((w[k, ax])**2)):5.1f}  band1-2Hz {np.sqrt(P[band].sum() * (f[1] - f[0])):5.2f}  peak {f[band][np.argmax(P[band])]:.2f} Hz')

if __name__ == '__main__' and sys.argv[1] == 'trace':
    rms_trace(sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]))

def loops(path, a, b, lo=1.0, hi=2.0):
    """Amplitude (RMS in [lo,hi) Hz, native units) of INDI status signals in [a,b): accel setpoint (outer loop), torque and
    thrust measured/increment, motor command/measured (inner loop), vs truth rates. Tells outer-driven from inner-driven."""
    u = ULog(path); ts = u.start_timestamp
    d = u.get_dataset('indi_control_status').data; t = (d['timestamp'].astype(np.int64) - ts) * 1e-6
    k = (t >= a) & (t < b); fs = 1 / np.median(np.diff(t[k])); print('indi_control_status rate %.0f Hz' % fs)
    for key in ['acceleration_setpoint[0]', 'acceleration_setpoint[1]', 'acceleration_setpoint[2]', 'torque_measured[0]', 'torque_measured[1]',
                'torque_increment[0]', 'torque_increment[1]', 'thrust_measured', 'motor_command[0]', 'motor_measured[0]', 'motor_command[1]', 'motor_measured[1]']:
        x = d[key][k].astype(float); f, P = periodogram(x, fs); m = (f >= lo) & (f < hi)
        print(f'{key:26s} mean {x.mean():8.4f}  std {x.std():8.4f}  band {lo}-{hi} Hz rms {np.sqrt(P[m].sum() * (f[1] - f[0])):8.5f}  peak {f[m][np.argmax(P[m])]:.2f} Hz')

if __name__ == '__main__' and sys.argv[1] == 'loops':
    loops(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))

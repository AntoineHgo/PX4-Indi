"""Known-answer self-test for bench/g51_g52_key2.py core functions (synthetic data).
Run: python3 -m pytest bench/tests/test_g51_g52_key2.py   or   python3 bench/tests/test_g51_g52_key2.py"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import g51_g52_key2 as K

DT = 1.0 / 800


def acro_rms(tau):
    """first-order rate response to a 100 deg/s step at t=1; plateau [1.1, 1.5]."""
    t = np.arange(0, 3, DT)
    w = np.where(t >= 1, 100 * (1 - np.exp(-(t - 1) / tau)), 0.0)
    cmd = np.where(t >= 1, 100.0, 0.0)
    return K.plateau_rms(t, cmd - w, [(1.1, 1.5)])


def acro_expected(tau):
    # RMS of 100 exp(-s/tau) over s in [0.1, 0.5]
    return 100 * math.sqrt(tau / (2 * 0.4) * (math.exp(-0.2 / tau) - math.exp(-1.0 / tau)))


def test_acro_pass():
    tau = 0.05
    r = acro_rms(tau)
    assert abs(r - acro_expected(tau)) < 0.05 and r <= K.LIM['acro_rms']   # 3.38


def test_acro_fail():
    tau = 0.2
    r = acro_rms(tau)
    assert abs(r - acro_expected(tau)) < 0.2 and r > K.LIM['acro_rms']     # 30.0


def first_order_step(tau, d=2.0, t_rel=2.0):
    t = np.arange(0, 12, DT)
    s = np.where(t >= t_rel, d * (1 - np.exp(-(t - t_rel) / tau)), d * np.clip(t / t_rel, 0, 1))
    return t, s, d, t_rel


def test_settle_pass_and_fail():
    # release at 2.0 with the response still rising: s = d(1-exp(-(t-2)/tau)) is a
    # first-order approach to d from below. Last exit of 2 % band at tau ln(50) = 3.912 tau.
    t, s, d, tr = first_order_step(0.5)
    # here the approach starts at release; the series before release is irrelevant.
    os_, st = K.step_metrics(t, d * (1 - np.exp(-(t - tr) / 0.5)), tr, d)
    assert abs(st - 0.5 * math.log(50)) < 0.01 and os_ < 1e-9 and st <= K.LIM['settle']   # 1.956 PASS
    os_, st = K.step_metrics(t, d * (1 - np.exp(-(t - tr) / 1.2)), tr, d)
    assert abs(st - 1.2 * math.log(50)) < 0.01 and st > K.LIM['settle']                     # 4.694 FAIL


def test_overshoot_known():
    # after release: triangle up to d+ov at 0.5 s, then exponential decay tau 0.8
    d, ov, tau, tr = 2.0, 0.4, 0.8, 2.0
    t = np.arange(0, 12, DT)
    u = t - tr
    s = np.where(u < 0, d * t / tr, np.where(u < 0.5, d + ov * u / 0.5, d + ov * np.exp(-(u - 0.5) / tau)))
    os_, st = K.step_metrics(t, s, tr, d)
    assert abs(os_ - ov) < 1e-3 and os_ > K.LIM['z_os']                      # FAIL case (limit 0.3)
    assert abs(st - (0.5 + tau * math.log(ov / (0.02 * d)))) < 0.01          # 0.5+0.8 ln10 = 2.342


def test_loc():
    t = np.arange(0, 5, DT); h = np.full_like(t, 5.0); xy = np.zeros((len(t), 2)); ti = np.zeros_like(t)
    assert K.loc_check(t, ti, h, xy, 0, 5, tilt_hard=80) == []
    ti2 = ti.copy(); ti2[(t > 1) & (t < 1.1)] = 90.0
    assert any('tilt' in w for w in K.loc_check(t, ti2, h, xy, 0, 5, tilt_hard=80))
    assert any('ground' in w for w in K.loc_check(t, ti, np.where(t > 3, 0.1, 5.0), xy, 0, 5))


def test_segments():
    ts = np.arange(0, 6, 0.03)
    v = np.zeros_like(ts); v[(ts >= 1) & (ts < 1.5)] = 1000; v[(ts >= 1.5) & (ts < 2.0)] = -1000
    s = K.active_segments(ts, v, 0.0)
    assert len(s) == 2 and abs(s[0][0] - 1.02) < 0.04 and abs(s[1][1] - 2.01) < 0.04


def test_steps_json_row_g52():
    """D-G52-SP: row_g52 with steps.json on a synthetic flight (load_flight patched): z 2 m up (ramp 3-5 s, overshoot 0.2 m peak at 5.5 s, then exact),
    x 3 m (ramp 11-12 s, overshoot 0.4 m); nav_state 23. Expected: z os 0.2, x os 0.4, both PASS; settle after the bump known."""
    t = np.arange(0, 22, 1 / 400.)
    def seg(t_on, t_rel, d, ov):
        s = d * np.clip((t - t_on) / (t_rel - t_on), 0, 1)
        u = t - t_rel
        return s + np.where((u >= 0) & (u <= 1.0), ov * np.sin(np.pi * u), 0.0)
    pos = np.stack([seg(11, 12, 3.0, 0.4), np.zeros_like(t), -10 - seg(3, 5, 2.0, 0.2)], 1)
    F = dict(run={'stick': {'mode': 'indi'}}, t=t, tilt=np.zeros_like(t), rates=np.zeros((len(t), 3)), pos=pos, ts=None, ch=None,
             w0=0.0, w1=22.0, nav_t=t, nav_v=np.full(len(t), 23))
    steps = {'mode': 'indi', 'nav_state': 23, 'window': [0.0, 22.0],
             'z': {'t_on': 3.0, 't_release': 5.0, 'd_cmd': 2.0, 'dir': [0, 0, -1]}, 'x': {'t_on': 11.0, 't_release': 12.0, 'd_cmd': 3.0, 'dir': [1, 0, 0]}}
    old = K.load_flight; K.load_flight = lambda d, st=None: F
    try:
        _, res, info, invalid = K.row_g52('x', steps)
        r = {n.split(' [')[0]: v for n, v, lim, ok in res}
        assert abs(r['z overshoot'] - 0.2) < 2e-3 and abs(r['x overshoot'] - 0.4) < 2e-3, r
        assert abs(r['z step size d'] - 2.0) < 1e-3 and not invalid
        ok = {n.split(' [')[0]: o for n, v, lim, o in res}
        assert ok['z overshoot'] and ok['z settle'] and ok['x settle'] and ok['x overshoot'] and all(ok.values()), ok   # x os 0.4 <= 0.5, z os 0.2 <= 0.3: all PASS
    finally:
        K.load_flight = old


def test_z_settle_band_floor_q10b():
    """G5.2 z settle band = max(2 % d, 0.10 m) (Q10 B). d = 2 m: plain band 4 cm. A z step that ends 7 cm short counts as settled; 12 cm short does not.
    The x step uses the same band since D-AMEND-G52-XYBAND (7 cm off 3 m settles; 0.08 m passes, original 0.06 m band fails)."""
    t = np.arange(0, 22, 1 / 400.)
    def run(zerr, xerr):
        def seg(t_on, t_rel, d):
            return d * np.clip((t - t_on) / (t_rel - t_on), 0, 1)
        pos = np.stack([seg(11, 12, 3.0 - xerr), np.zeros_like(t), -10 - seg(3, 5, 2.0 - zerr)], 1)
        F = dict(run={'stick': {'mode': 'indi'}}, t=t, tilt=np.zeros_like(t), rates=np.zeros((len(t), 3)), pos=pos, ts=None, ch=None,
                 w0=0.0, w1=22.0, nav_t=t, nav_v=np.full(len(t), 23))
        steps = {'mode': 'indi', 'nav_state': 23, 'window': [0.0, 22.0],
                 'z': {'t_on': 3.0, 't_release': 5.0, 'd_cmd': 2.0, 'dir': [0, 0, -1]}, 'x': {'t_on': 11.0, 't_release': 12.0, 'd_cmd': 3.0, 'dir': [1, 0, 0]}}
        old = K.load_flight; K.load_flight = lambda d, st=None: F
        try:
            _, res, info, invalid = K.row_g52('x', steps)
        finally:
            K.load_flight = old
        return {n.split(' [')[0]: (v, o) for n, v, lim, o in res}
    r = run(0.07, 0.0)
    assert r['z settle'][1] and r['z settle'][0] == 0.0, r['z settle']
    r = run(0.12, 0.0)
    assert not r['z settle'][1], r['z settle']
    r = run(0.0, 0.07)
    assert r['x settle'][1], r['x settle']
    r = run(0.0, 0.08)    # 0.08 m short: inside max(2 %, 0.10 m), outside the original 0.06 m
    assert r['x settle'][1] and r['x settle'][0] == 0.0, r['x settle']
    t = np.arange(0, 22, 1 / 400.); s_ = 3.0 * np.clip((t - 11) / 1.0, 0, 1) - 0.08 * (t >= 12)
    assert K.step_metrics(t, s_, 12.0, 3.0, band_min=0.10)[1] == 0.0 and K.step_metrics(t, s_, 12.0, 3.0)[1] > K.LIM['settle']
    r = run(0.0, 0.12)
    assert not r['x settle'][1], r['x settle']


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'):
            f(); print('ok', n)

#!/usr/bin/python3
"""Second key, Q72: does the jerk feedforward held after the acceleration ramp cause the roll/pitch step overshoot?

Replays IndiAccelControl::updateJerkDifference() on the logged setpoints at the logged position loop times, checks the
replay against the logged rate setpoint, and runs a 1-axis closed loop model with different feedforward variants.

  key2_jerk_leftover.py --selftest
  key2_jerk_leftover.py            (run from anywhere, reads build/p16_refly/step and build/p12_step)
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
G = 9.80665
F32 = np.float32


class Lpf2:
    """PX4 math::LowPassFilter2p, direct form II, reset to zero."""

    def __init__(self, fs, fc):
        ohm = np.tan(np.pi * fc / fs)
        c = 1 + 2 * np.cos(np.pi / 4) * ohm + ohm * ohm
        self.b0 = ohm * ohm / c
        self.a1 = 2 * (ohm * ohm - 1) / c
        self.a2 = (1 - 2 * np.cos(np.pi / 4) * ohm + ohm * ohm) / c
        self.d1 = self.d2 = 0.0

    def apply(self, x):
        d0 = x - self.d1 * self.a1 - self.d2 * self.a2
        y = self.b0 * (d0 + 2 * self.d1 + self.d2)
        self.d2, self.d1 = self.d1, d0
        return y


def replay(a_ff, dt, fs, fc=10.0, hold=0.1):
    """a_ff: (n,) acceleration feedforward seen by each loop, one axis. Returns raw held jerk, filtered jerk, changes."""
    lpf = Lpf2(fs, fc)
    t = F32(0)
    prev, prev_t, raw = F32(a_ff[0]), F32(0), 0.0
    out_raw, out_f, changed = np.zeros(len(a_ff)), np.zeros(len(a_ff)), np.zeros(len(a_ff), bool)
    for k, a in enumerate(F32(a_ff)):
        t = F32(t + F32(dt[k]))
        if k == 0:
            prev_t = t
        elif abs(a - prev) > 0:
            dtc = max(float(t - prev_t), 1e-4)
            raw = float(np.clip(float(a - prev) / dtc, -50, 50))
            prev, prev_t, changed[k] = a, t, True
        elif float(t - prev_t) > hold:
            raw = 0.0
        out_raw[k] = raw
        out_f[k] = lpf.apply(raw)
    return out_raw, out_f, changed


def filt(x, fs, fc):
    f = Lpf2(fs, fc)
    return np.array([f.apply(v) for v in x])


def variants(a_ff, dt, fs, jerk, a_final):
    """Feedforward per loop. after: from the first loop that sees the final acceleration."""
    raw, f, ch = replay(a_ff, dt, fs)
    after = np.maximum.accumulate(np.abs(a_ff - a_final) < 1e-5)
    # 'cut': the same differences during the ramp, zero from the first loop that sees the final value
    cut = filt(np.where(after, 0.0, raw), fs, 10.0)
    # 'ideal': the true jerk while the setpoint ramps, zero from the ramp end
    ramping = (np.abs(a_ff) > 1e-6) & ~after
    ideal = filt(np.where(ramping, jerk * np.sign(a_final), 0.0), fs, 10.0)
    return {"hold": f, "cut": cut, "ideal": ideal, "none": np.zeros_like(f)}, raw, ch, after


def model(T, a_ff, j, kp, tau, delay, t0, t1, kd=0.0, h=0.0025):
    """1 axis: theta_d = atan((a_ff + drag estimate)/g), rate_sp = kp (theta_d - theta) + j/c,
    rate = 1st order (tau) + delay, linear drag kd*v. Returns time, tilt acceleration, linear acceleration."""
    tt = np.arange(t0, t1, h)
    k = np.clip(np.searchsorted(T, tt, side="right") - 1, 0, len(T) - 1)
    wff = j[k] / np.hypot(a_ff[k], G)
    nd = int(round(delay / h))
    buf = np.zeros(nd + 1)
    th = w = v = dhat = th_d = 0.0
    k_prev = -1
    acc, lin = np.zeros(len(tt)), np.zeros(len(tt))
    alpha = 1 - np.exp(-h / tau)
    ad = 1 - np.exp(-h / 0.022)  # group delay of the 10 Hz measurement filter
    for i in range(len(tt)):
        if k[i] != k_prev:
            k_prev = k[i]
            th_d = np.arctan((a_ff[k_prev] + dhat) / G)
        buf[i % (nd + 1)] = kp * (th_d - th) + wff[i]
        w += alpha * (buf[(i + 1) % (nd + 1)] - w)
        th += w * h
        acc[i] = G * np.tan(th)
        lin[i] = acc[i] - kd * v
        v += lin[i] * h
        dhat += ad * (kd * v - dhat)
    return tt, acc, lin


def overshoot(tt, acc, a_final, fc=10.0):
    y = acc * np.sign(a_final)
    fs = 1.0 / (tt[1] - tt[0])
    y = filt(filt(y, fs, fc)[::-1], fs, fc)[::-1]  # zero phase, as the scorer
    return max(0.0, (y.max() - abs(a_final)) / abs(a_final) * 100)


def latest(t_src, t):
    return np.clip(np.searchsorted(t_src, t, side="right") - 1, 0, len(t_src) - 1)


def analyse(run):
    from pyulog import ULog
    u = ULog(str(run / "flight.ulg"), ["trajectory_setpoint", "vehicle_local_position", "indi_control_status",
                                       "vehicle_attitude_groundtruth",
                                       "vehicle_local_position_groundtruth"])
    d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
    sched = json.loads((run / "steps.json").read_text())["t_ramp_start_sched_s"]
    sp = d["trajectory_setpoint"]
    tsp = sp["timestamp"] / 1e6
    A = np.nan_to_num(np.stack([sp["acceleration[0]"], sp["acceleration[1]"]], axis=1).astype(float))
    i0 = np.where((np.linalg.norm(A, axis=1) > 0.02) & (tsp > sched - 0.1))[0][0]
    t_on = tsp[i0]
    seg = (tsp >= t_on) & (tsp < t_on + 1.2)
    ax = int(np.argmax(np.abs(A[seg]).max(axis=0)))
    a_final = A[seg, ax][np.argmax(np.abs(A[seg, ax]))]
    ie = i0 + np.where(np.abs(A[i0:, ax] - a_final) < 1e-5)[0][0]
    t_end = tsp[ie]
    last_step = abs(A[ie, ax] - A[ie - 1, ax])
    jerk = round(float(abs(A[ie - 1, ax] - A[i0, ax]) / (tsp[ie - 1] - tsp[i0])))

    lp = d["vehicle_local_position"]
    m = (lp["timestamp"] / 1e6 > t_on - 3) & (lp["timestamp"] / 1e6 < t_on + 2.0)
    T = lp["timestamp"][m] / 1e6
    ts = lp["timestamp_sample"][m].astype(np.int64)
    dt = np.r_[ts[1] - ts[0], np.diff(ts)] / 1e6
    fs = 1.0 / np.median(dt)

    # which setpoint each loop saw: check against the logged commanded acceleration (= a_ff here, feedback ~ 0)
    st = d["indi_control_status"]
    tst = st["timestamp"] / 1e6
    mm = (tst > t_on) & (tst < t_end + 0.05)
    ac = st[f"acceleration_setpoint[{ax}]"][mm]
    miss = {}
    for off in (0.0002, -0.0002, 0.00125, -0.00125):
        aff = A[latest(tsp, T + off), ax]
        # status is written by the rate loop: it may show the position output of this or of the previous time stamp
        miss[off] = int(sum(min(abs(a - aff[latest(T, t + 2e-4)]), abs(a - aff[latest(T, t - 2e-4)])) > 0.02
                            for a, t in zip(ac, tst[mm])))
    off = min(miss, key=miss.get)
    aff = A[latest(tsp, T + off), ax]
    v, raw, ch, after = variants(aff, dt, fs, jerk, a_final)

    k_end = np.where(after & (T > t_on))[0][0]
    left = raw[k_end] * np.sign(a_final)
    n_left = 0
    while raw[k_end + n_left] != 0:
        n_left += 1
    dur = float(np.sum(dt[k_end + 1:k_end + 1 + n_left])) * 1e3
    w = T < t_end + 0.6
    area = lambda x: float(np.sum((x[:-1] * np.diff(T))[w[:-1]])) * np.sign(a_final)
    excess = {n: area(v[n]) - abs(a_final) for n in ("hold", "cut")}
    ramp = (T > t_on) & ~after
    iv = np.diff(np.where(ch & ramp)[0])

    # tilt acceleration from the truth attitude (no lever arm), step direction positive
    gt = d["vehicle_attitude_groundtruth"]
    tg = gt["timestamp"] / 1e6
    q0, q1, q2, q3 = (gt[f"q[{i}]"].astype(float) for i in range(4))
    zb = np.stack([2 * (q1 * q3 + q0 * q2), 2 * (q2 * q3 - q0 * q1), q0 ** 2 - q1 ** 2 - q2 ** 2 + q3 ** 2])
    tt = np.arange(t_on - 0.5, t_end + 1.2, 0.0025)
    acc_f = (-G * zb[ax] / zb[2])[latest(tg, tt)]
    acc_f = acc_f - acc_f[tt < t_on].mean()
    pg = d["vehicle_local_position_groundtruth"]
    ip = latest(pg["timestamp"] / 1e6, tt)
    lin_f = pg[["ax", "ay"][ax]][ip].astype(float)
    vel = pg[["vx", "vy"][ax]][ip].astype(float)
    hw = (tt > t_end + 0.4) & (tt < t_end + 1.2)
    kd = float(np.dot((acc_f - lin_f)[hw], vel[hw]) / np.dot(vel[hw], vel[hw]))
    early = tt < t_end + 0.45
    flight_os = overshoot(tt[early], acc_f[early], a_final)
    s = np.sign(a_final)
    cmp_w = (tt > t_on) & (tt < t_end + 0.8)

    fits, rms = {}, {}
    for n in ("hold", "cut", "none"):
        best = None
        for tau in np.arange(0.03, 0.171, 0.01):
            for delay in np.arange(0.0, 0.061, 0.01):
                _, y, _ = model(T, aff, v[n], 9.0, tau, delay, t_on - 0.5, t_end + 1.2, kd)
                e = float(np.sqrt(np.mean(((acc_f - y) * s)[cmp_w] ** 2)))
                g = 1.0
                if best is None or e < best[0]:
                    best = (e, float(tau), float(delay), g)
        rms[n], fits[n] = best[0], best[1:]
    return dict(run=run, jerk=jerk, ax=ax, left=left, dur=dur, n12=(int(np.sum(iv == 1)), int(np.sum(iv == 2))),
                last=last_step, off=off, miss=miss[off], n_st=int(mm.sum()), excess=excess, rms=rms, fits=fits,
                loop=1e3 / fs, sp_dt=float(np.median(np.diff(tsp[i0:ie]))) * 1e3, flight_os=flight_os, kd=kd, tilt=(tt - t_end, acc_f * np.sign(a_final)), obs=observed(T, tst, st[f"acceleration_setpoint[{ax}]"], t_end, a_final),
                m=(T, aff, v, t_on, t_end, a_final))


def observed(T, tst, ac, t_end, a_final):
    """Loop intervals between the last two a_ff changes, read from the logged commanded acceleration."""
    w = (tst > t_end - 0.06) & (tst < t_end + 0.08)
    t, a = tst[w], ac[w]
    i2 = np.where(np.abs(a - a_final) < 0.01)[0][0]
    i1 = np.where(np.abs(a - a[i2 - 1]) < 0.01)[0][0]
    return int(latest(T, t[i2]) - latest(T, t[i1]))


def model_os(r, tau, delay):
    T, aff, v, t_on, t_end, a_final = r["m"]
    out = {}
    for n in v:
        tt, _, lin = model(T, aff, v[n], 9.0, tau, delay, t_on - 0.5, t_end + 1.2, r["kd"])
        out[n] = overshoot(tt, lin, a_final)
    return out


def scores():
    """Key 1 filtered overshoot. p16: build/p16_refly/step (4d47c8d3). p12: build/p12_step (95a59131).
    r3f: build/r3f_688d/step, the flights behind the v4 columns of the p16 table."""
    out = {}
    res = REPO / "indi_flight/results"
    for name, col, freeze in (("p16_refly/SCORES_STEP_RP.md", 5, "p16"), ("p16_refly/SCORES_STEP_RP.md", 13, "r3f"),
                              ("p12_refly/step_rp/SCORES.md", 5, "p12")):
        for line in (res / name).read_text().splitlines():
            c = [x.strip() for x in line.split("|")]
            if len(c) > col and re.match(r"step_(roll|pitch)_j\d_s\d", c[1]):
                out[(freeze, c[1])] = float(c[col].split("/")[0])
    return out


def selftest():
    fs = 1 / 0.01125
    res = set()
    for ph in np.arange(0.0001, 0.18, 0.0013):
        T = np.arange(400) * 0.01125 + ph
        tm = np.arange(0, 4, 0.02)
        am = np.minimum(np.maximum((tm - 1.0) * 4, 0), 2.6277)
        aff = am[latest(tm, T)]
        dt = np.full(len(T), 0.01125)
        v, raw, ch, after = variants(aff, dt, fs, 4.0, aff.max())
        k = np.where(after)[0][0]
        res.add(round(float(raw[k]), 1))
        n = 0
        while raw[k + n] != 0:
            n += 1
        assert 8 <= n <= 9, n
        assert np.all(v["cut"][-20:] < 0.05)
    assert res == {3.0, 6.0}, res
    T = np.arange(400) * 0.01125
    aff = np.clip((T - 1.0) * 4, 0, 2.6277)
    base = np.where((T > 1.0) & (T < 1.657), 4.0, 0.0)
    held = np.where((T > 1.0) & (T < 1.757), 4.0, 0.0)
    o = [overshoot(*model(T, aff, x, 9.0, 0.04, 0.005, 0.5, 3.0)[:2], 2.6277) for x in (np.zeros_like(T), base, held)]
    assert o[2] > o[1] + 2 and o[2] > o[0], o
    assert abs(overshoot(*model(T, aff * 0, aff * 0, 9.0, 0.04, 0.0, 0, 1)[:2], 1.0)) < 1e-9
    y = filt(np.ones(500), fs, 10.0)
    assert abs(y[-1] - 1) < 1e-6
    print("selftest ok, leftover values", sorted(res), "model OS none/true/held", np.round(o, 1))


def group_difference(rows, tau, delay):
    """Jerk 4: mean tilt trace of the high group minus the low group, aligned on the ramp end. Flight and model."""
    grid = np.arange(-0.1, 0.46, 0.025)
    tr = {}
    for r in rows:
        if r["jerk"] != 4:
            continue
        T, aff, v, t_on, t_end, a_final = r["m"]
        tr.setdefault(("flight", r["grp"]), []).append(np.interp(grid, *r["tilt"]))
        mos = {}
        for n in ("hold", "cut"):
            tt, acc, _ = model(T, aff, v[n], 9.0, tau, delay, t_on - 0.5, t_end + 1.2, r["kd"])
            y = acc * np.sign(a_final)
            tr.setdefault((n, r["grp"]), []).append(np.interp(grid, tt - t_end, y))
            early = tt < t_end + 0.45
            mos[n] = overshoot(tt[early], acc[early], a_final)
        r["model_tilt_os"] = mos
    print("\ntilt OS % up to ramp end + 0.45 s (flight truth attitude / model hold / model cut), group means")
    for g in ("high", "low"):
        sel = [r for r in rows if r["grp"] == g]
        print(f"  {g:4s} n={len(sel)} {np.mean([r['flight_os'] for r in sel]):.1f} / "
              f"{np.mean([r['model_tilt_os']['hold'] for r in sel]):.1f} / "
              f"{np.mean([r['model_tilt_os']['cut'] for r in sel]):.1f}; flight range "
              f"{min(r['flight_os'] for r in sel):.1f}..{max(r['flight_os'] for r in sel):.1f}")
    print("tilt acceleration high minus low [m/s^2] at ramp end + t")
    print("  t_ms " + " ".join(f"{x*1e3:5.0f}" for x in grid[::2]))
    for n in ("flight", "hold", "cut"):
        d = np.mean(tr[(n, "high")], axis=0) - np.mean(tr[(n, "low")], axis=0)
        print(f"  {n:6s}" + " ".join(f"{x:5.2f}" for x in d[::2]) + f"   max {d.max():.3f}")


def main():
    sc = scores()
    rows = []
    for freeze, base in (("p16", "build/p16_refly/step"), ("p12", "build/p12_step"),
                         ("r3f", "build/r3f_688d/step")):
        for run in sorted(x for x in (REPO / base).glob("step_*") if x.is_dir()):
            r = analyse(run)
            r.update(freeze=freeze, os=sc[(freeze, run.name)])
            r["grp"] = ("high" if r["os"] > 19 else "low") if r["jerk"] == 4 else "j8"
            rows.append(r)
    print("freeze run              OS% grp  jerk last_da left dur_ms excess(hold/cut) chg1/2 flight_tilt_OS | "
          "tilt fit rms hold/cut/none, hold fit tau/delay/gain | off miss/n loop sp")
    for r in rows:
        e, f = r["rms"], r["fits"]["hold"]
        print(f"{r['freeze']} {r['run'].name:17s} {r['os']:5.2f} {r['grp']:4s} {r['jerk']} {r['last']:.4f} "
              f"{r['left']:5.2f} {r['dur']:4.0f} {r['excess']['hold']:+.3f}/{r['excess']['cut']:+.3f} "
              f"{r['n12'][0]:2d}/{r['n12'][1]:2d} {r['flight_os']:5.1f} | {e['hold']:.3f}/{e['cut']:.3f}/{e['none']:.3f} "
              f"{f[0]*1e3:.0f}/{f[1]*1e3:.0f} kd {r['kd']:.3f} obs_loops {r['obs']} | {r['off']*1e3:+.1f} {r['miss']}/{r['n_st']} "
              f"{r['loop']:.2f} {r['sp_dt']:.1f}")
    tau = float(np.median([r["fits"]["hold"][0] for r in rows]))
    delay = float(np.median([r["fits"]["hold"][1] for r in rows]))
    group_difference(rows, 1 / 8.5, 0.01)
    for name, (ta, de) in (("median hold fit", (tau, delay)), ("param K=8.5", (1 / 8.5, 0.01)),
                           ("fast rate loop", (0.06, 0.02))):
        print(f"\nmodel OS %, {name}: tau {ta*1e3:.0f} ms delay {de*1e3:.0f} ms (hold / cut / ideal / none)")
        res = {}
        for r in rows:
            o = model_os(r, ta, de)
            res.setdefault(r["grp"], []).append((o, r["os"]))
            print(f"  {r['freeze']} {r['run'].name:17s} {r['grp']:4s} {o['hold']:5.1f} {o['cut']:5.1f} "
                  f"{o['ideal']:5.1f} {o['none']:5.1f}")
        for g, l in sorted(res.items()):
            print(f"  mean {g:4s} n={len(l)} flight {np.mean([x[1] for x in l]):5.1f} | " +
                  " ".join(f"{n} {np.mean([x[0][n] for x in l]):5.1f}" for n in ("hold", "cut", "ideal", "none")))


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()

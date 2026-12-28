#!/usr/bin/env python3
"""KEY 2 check: is the G2.STEP_RP truth acceleration taken at the gz model origin instead of the CG, and what do the scores
become at the CG. Own implementation of the key 1 / key 2 shaped-step definitions; scorers are not imported or modified.

  PYTHONPATH=/tmp/f1_pydeps /usr/bin/python3 key2_step_cg_check.py RUN_DIR [RUN_DIR ...]
  PYTHONPATH=/tmp/f1_pydeps /usr/bin/python3 key2_step_cg_check.py --selftest

Kinematics: truth is published for the model origin O. CG C = O + R r (r in body FRD, source value (0, 0, -0.065) m).
  a_C = a_O + d2/dt2 (R r) = a_O + R (alpha x r + w x (w x r))
Independent test of r: the IMU is at the CG, so f_imu - R^T (a_O - g) = [alpha x + (w x)^2] r + bias  (linear in r).
"""
import argparse, os, sys
import numpy as np
from scipy.signal import butter, lfilter, lfilter_zi

FS = 1000.0
G = np.array([0.0, 0.0, 9.80665])
R_SRC = np.array([0.0, 0.0, -0.065])   # body FRD, m: model.sdf pose z=+0.065 (FLU) applied to every massive link


def lpf(x, fc=10.0, pad=500):
    """Zero-phase 2nd-order Butterworth, odd-extension padding, DC initial state (same definition as both scorers)."""
    b, a = butter(2, fc / (FS / 2))
    x = np.asarray(x, float)
    pad = min(pad, len(x) - 1)
    xp = np.concatenate([2 * x[0] - x[pad:0:-1], x, 2 * x[-1] - x[-2:-pad - 2:-1]])
    zi = lfilter_zi(b, a)
    y = lfilter(b, a, xp, zi=zi * xp[0])[0][::-1]
    y = lfilter(b, a, y, zi=zi * y[0])[0][::-1]
    return y[pad:len(y) - pad]


def rotmat(q):
    q = q / np.linalg.norm(q, axis=1)[:, None]
    w, x, y, z = q.T
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]).transpose(2, 0, 1)


def interp_cols(t_new, t, v):
    return np.stack([np.interp(t_new, t, v[:, i]) for i in range(v.shape[1])], axis=1)


def skew(v):
    z = np.zeros(len(v))
    return np.array([[z, -v[:, 2], v[:, 1]], [v[:, 2], z, -v[:, 0]], [-v[:, 1], v[:, 0], z]]).transpose(2, 0, 1)


def arm_corr_position(t_q, q, r, tg):
    """Method B: d2(R r)/dt2 (NED) on the uniform grid tg (s), no angular-rate signal used."""
    rr = rotmat(q) @ r
    p = interp_cols(tg, t_q, rr)
    d2 = np.zeros_like(p)
    d2[1:-1] = (p[2:] - 2 * p[1:-1] + p[:-2]) * FS ** 2
    d2[0], d2[-1] = d2[1], d2[-2]
    return d2


def arm_corr_rates(t_q, q, t_w, w, r, tg):
    """Method A: R (alpha x r + w x (w x r)) from the logged body rates."""
    wu = interp_cols(tg, t_w, w)
    al = np.gradient(wu, 1 / FS, axis=0)
    M = skew(al) + skew(wu) @ skew(wu)
    R = rotmat(interp_cols(tg, t_q, q))
    return np.einsum("nij,nj->ni", R, M @ r)


# ---------------------------------------------------------------- lever-arm fit
def fit_arm(t_a, a_o, t_q, q, t_w, w, t_f, f, t0, t1, fc=20.0, lags=np.arange(-0.010, 0.0101, 0.00125)):
    """LSQ of e = f_imu - R^T(a_O - g) = M r + bias over [t0, t1]; the truth-side lag is scanned."""
    tg = np.arange(t0 - 0.5, t1 + 0.5, 1 / FS)
    keep = (tg >= t0) & (tg <= t1)
    fu = np.stack([lpf(np.interp(tg, t_f, f[:, i]), fc) for i in range(3)], 1)
    best = None
    for lag in lags:
        ts = tg + lag                       # truth sample matched to IMU time tg
        R = rotmat(interp_cols(ts, t_q, q))
        wu = interp_cols(ts, t_w, w)
        al = np.gradient(wu, 1 / FS, axis=0)
        M = skew(al) + skew(wu) @ skew(wu)
        fp = np.einsum("nji,nj->ni", R, interp_cols(ts, t_a, a_o) - G)
        fp = np.stack([lpf(fp[:, i], fc) for i in range(3)], 1)
        Mf = np.stack([np.stack([lpf(M[:, i, j], fc) for j in range(3)], 1) for i in range(3)], 1)
        e = (fu - fp)[keep]; Mf = Mf[keep]; n = len(e)
        B = np.tile(np.eye(3), (n, 1))
        out = {"lag_ms": lag * 1e3}
        for name, cols in (("z", [2]), ("xyz", [0, 1, 2])):
            A = np.hstack([Mf[:, :, cols].reshape(3 * n, len(cols)), B])
            sol = np.linalg.lstsq(A, e.reshape(-1), rcond=None)[0]
            res = (e.reshape(-1) - A @ sol).reshape(n, 3)
            out["r_" + name] = sol[:len(cols)]
            out["rms_" + name] = float(np.sqrt(np.mean(res[:, :2] ** 2)))

        def rms_fixed(r):
            d = e - Mf @ r
            d = d - d.mean(0)
            return float(np.sqrt(np.mean(d[:, :2] ** 2)))
        out["rms_0"], out["rms_src"] = rms_fixed(np.zeros(3)), rms_fixed(R_SRC)
        if best is None or out["rms_z"] < best["rms_z"]:
            best = out
    return best


# ---------------------------------------------------------------- scorer definitions
def ramp_info(t_sp, sx, sy):
    sx, sy = np.nan_to_num(sx), np.nan_to_num(sy)
    mag = np.hypot(sx, sy)
    top = mag.max()
    i_hi = int(np.argmax(mag >= 0.999 * top))
    i_rel = i_hi + int(np.argmax(mag[i_hi:] < 0.5 * top))
    a_sp = float(np.median(mag[i_hi:i_rel]))
    d = np.array([np.median(sx[i_hi:i_rel]), np.median(sy[i_hi:i_rel])]) / a_sp
    along = sx * d[0] + sy * d[1]
    i_re = int(np.argmax(along >= 0.999 * a_sp))
    i_first = int(np.argmax(mag > 1e-9))
    i_zero = np.nonzero(along[:i_re] <= 1e-3 * a_sp)[0]
    return dict(d=d, a_sp=a_sp, t_re=float(t_sp[i_re]), t_rel=float(t_sp[i_rel]),
                t_rs1=float(t_sp[max(i_first - 1, 0)]), t_rs2=float(t_sp[i_zero[-1]]))


def settle(t, y, t_from, ref):
    m = t >= t_from
    tt, yy = t[m], y[m]
    bad = np.nonzero(np.abs(yy - ref) > 0.02 * abs(ref))[0]
    if len(bad) == 0:
        return 0.0
    if bad[-1] == len(yy) - 1:
        return None
    return float(tt[bad[-1] + 1] - t_from) * 1e3


def score(rp, t_gt, a_h, key, corr=None):
    """t_gt s; a_h (N,2) truth NED horizontal; corr = callable(tg) -> (n,3) NED added on the uniform grid."""
    a_sp, t_re = rp["a_sp"], rp["t_re"]
    if key == 1:
        t_end, t_rs = t_re + 1.5, rp["t_rs1"]
        tg = np.arange(t_rs - 1.0, t_end + 1.0, 1 / FS)
        pad = 500
    else:
        t_rs = rp["t_rs2"]
        t_end = min(t_re + 1.5, rp["t_rel"])
        tg = np.arange(max(t_gt[0], t_rs - 3.0), min(t_gt[-1], t_end) + 0.5 / FS, 1 / FS)
        pad = 300
    y = rp["d"][0] * np.interp(tg, t_gt, a_h[:, 0]) + rp["d"][1] * np.interp(tg, t_gt, a_h[:, 1])
    if corr is not None:
        c = corr(tg)
        y = y + rp["d"][0] * c[:, 0] + rp["d"][1] * c[:, 1]
    yf = lpf(y, 10.0, pad)
    hi = (tg < t_end) if key == 1 else (tg <= t_end)
    a_f = float(np.mean(yf[(tg >= t_re + 1.0) & hi]))
    os_pct = max(0.0, (float(yf[(tg >= t_rs) & hi].max()) - a_sp) / a_sp * 100.0)
    st = settle(tg[hi], yf[hi], t_re, a_f)
    return dict(os=os_pct, settle=st, gap=(a_f - a_sp) / a_sp * 100.0, ok=os_pct <= 5.0 and st is not None and st <= 450.0)


def imu_cg_accel(t_q, q, t_f, f):
    """Method C: CG acceleration (NED) from the specific force at the CG, a_C = R f + g. No lever arm, no truth position."""
    return np.einsum("nij,nj->ni", rotmat(interp_cols(t_f, t_q, q)), f) + G


# ---------------------------------------------------------------- logs
def load(run):
    from pyulog import ULog
    u = ULog(os.path.join(run, "flight.ulg"), ["trajectory_setpoint", "vehicle_local_position_groundtruth",
             "vehicle_attitude_groundtruth", "sim_ground_truth", "sensor_accel"])
    g = lambda n: u.get_dataset(n).data
    sec = lambda d, k="timestamp": d[k].astype(np.float64) * 1e-6
    sp, lp, q, sg, ac = (g("trajectory_setpoint"), g("vehicle_local_position_groundtruth"),
                         g("vehicle_attitude_groundtruth"), g("sim_ground_truth"), g("sensor_accel"))
    col = lambda d, names: np.stack([d[n].astype(float) for n in names], 1)
    return dict(sp=(sec(sp), sp["acceleration[0]"].astype(float), sp["acceleration[1]"].astype(float)),
                t_a=sec(lp), a=col(lp, ["ax", "ay", "az"]), v=col(lp, ["vx", "vy", "vz"]),
                t_q=sec(q), q=col(q, [f"q[{i}]" for i in range(4)]),
                t_w=sec(sg), w=col(sg, [f"angular_velocity[{i}]" for i in range(3)]),
                t_f=sec(ac, "timestamp_sample"), f=col(ac, ["x", "y", "z"]))


def timing(D, t0, t1):
    out = {}
    for k in ("t_a", "t_w", "t_f"):
        t = D[k][(D[k] >= t0) & (D[k] <= t1)]
        dt = np.diff(t) * 1e3
        out[k] = f"{1e3 / np.mean(dt):.0f} Hz, dt med {np.median(dt):.2f} max {dt.max():.2f} ms"
    return out


def analyse(run):
    D = load(run)
    rp = ramp_info(*D["sp"])
    t0, t1 = rp["t_rs1"] - 0.5, rp["t_rel"] + 0.7
    fit = fit_arm(D["t_a"], D["a"], D["t_q"], D["q"], D["t_w"], D["w"], D["t_f"], D["f"], t0, t1)
    cB = lambda tg: arm_corr_position(D["t_q"], D["q"], R_SRC, tg)
    cA = lambda tg: arm_corr_rates(D["t_q"], D["q"], D["t_w"], D["w"], R_SRC, tg)
    r = {"run": os.path.basename(os.path.normpath(run)), "fit": fit, "timing": timing(D, t0, t1)}
    imu = imu_cg_accel(D["t_q"], D["q"], D["t_f"], D["f"])
    for key in (1, 2):
        for name, c in (("O", None), ("CG", cB), ("CGrate", cA)):
            r[(key, name)] = score(rp, D["t_a"], D["a"][:, :2], key, c)
        r[(key, "IMU")] = score(rp, D["t_f"], imu[:, :2], key)
        # sensitivity: correction shifted by one truth sample each way (bridge uses a backward second difference)
        r[(key, "shift")] = [score(rp, D["t_a"], D["a"][:, :2], key, lambda tg, k=k: cB(tg + k * 1.25e-3))["os"] for k in (-1, 1)]
    return r


def _s(v):
    return "never" if v is None else f"{v:.0f}"


def report(rows):
    print("| run | k1 OS % origin | k1 OS % CG (pos / rate) | k1 settle ms origin -> CG | k2 OS % origin -> CG | k2 settle ms origin -> CG | gap % origin -> CG | gate CG k1/k2 |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        o, c, ca, o2, c2 = r[(1, "O")], r[(1, "CG")], r[(1, "CGrate")], r[(2, "O")], r[(2, "CG")]
        print(f"| {r['run']} | {o['os']:.2f} | {c['os']:.2f} / {ca['os']:.2f} | {_s(o['settle'])} -> {_s(c['settle'])} | "
              f"{o2['os']:.2f} -> {c2['os']:.2f} | {_s(o2['settle'])} -> {_s(c2['settle'])} | {o['gap']:.2f} -> {c['gap']:.2f} | "
              f"{'PASS' if c['ok'] else 'FAIL'}/{'PASS' if c2['ok'] else 'FAIL'} |")
    print("\n| run | fit r_z m | fit r_x r_y r_z m (3D) | horiz. residual rms m/s2: r=0 / source / fit_z | lag ms |")
    print("|---|---|---|---|---|")
    for r in rows:
        f = r["fit"]
        print(f"| {r['run']} | {f['r_z'][0]:+.4f} | {f['r_xyz'][0]:+.4f} {f['r_xyz'][1]:+.4f} {f['r_xyz'][2]:+.4f} | "
              f"{f['rms_0']:.3f} / {f['rms_src']:.3f} / {f['rms_z']:.3f} | {f['lag_ms']:+.2f} |")
    print("\n| run | k1 OS % from IMU (R f + g) | k1 settle IMU ms | k2 settle IMU ms | k1 OS % CG with correction shifted -1.25 / +1.25 ms |")
    print("|---|---|---|---|---|")
    for r in rows:
        c, sh = r[(1, "IMU")], r[(1, "shift")]
        print(f"| {r['run']} | {c['os']:.2f} | {_s(c['settle'])} | {_s(r[(2, 'IMU')]['settle'])} | {sh[0]:.2f} / {sh[1]:.2f} |")
    print("\ntiming", rows[0]["run"], rows[0]["timing"])


# ---------------------------------------------------------------- G3 items 3 / 5 sensitivity (g3_checks imported, unchanged)
def g3_compare(paths, workdir):
    """paths: run_*.ulg.zst with run_*.json beside them. Runs g3_checks twice: truth position as logged (origin) and moved to the
    CG, p + (R - I) r (level attitude keeps the same height datum, so z_rest is unchanged)."""
    import contextlib, io, json, subprocess
    import g3_checks as g3
    load0 = g3.load

    def load_cg(log, t0, t1):
        out = list(load0(log, t0, t1))
        out[1] = out[1] + rotmat(out[2]) @ R_SRC - R_SRC
        return tuple(out)
    os.makedirs(workdir, exist_ok=True)
    n, flips, skipped = 0, [], []
    for z in paths:
        name = os.path.basename(z)[:-len(".ulg.zst")]
        ulg = os.path.join(workdir, name + ".ulg")
        subprocess.run(["zstd", "-qdf", z, "-o", ulg], check=True)
        res = []
        try:
            for ld in (load0, load_cg):
                g3.load = ld
                sys.argv = ["g3", ulg, "--run-json", z[:-len(".ulg.zst")] + ".json"]
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    g3.main()
                res.append(json.loads(buf.getvalue()))
        except (Exception, SystemExit) as e:
            skipped.append(f"{name}:{type(e).__name__}")
            continue
        finally:
            os.remove(ulg)
        n += 1
        o, c = res
        for k in [k for k in o if k.startswith(("item3", "item5"))]:
            if isinstance(o[k], dict) and o[k].get("pass") != c[k].get("pass"):
                flips.append((name, k, o[k].get("pass"), c[k].get("pass")))
        k5 = [k for k in o if k.startswith("item5")]
        if k5 and (not o[k5[0]]["pass"] or not c[k5[0]]["pass"]):
            print(name, "item5 origin", json.dumps(o[k5[0]]["events"])[:400])
            print(name, "item5 CG    ", json.dumps(c[k5[0]]["events"])[:400])
    print(f"runs compared {n}; skipped {len(skipped)} {skipped[:6]}")
    print("verdict flips (run, item, origin pass, CG pass):", flips)


# ---------------------------------------------------------------- self-test
def selftest():
    ok = True

    def chk(name, cond, msg):
        nonlocal ok
        ok &= bool(cond)
        print(f"{'ok  ' if cond else 'FAIL'} {name}: {msg}")

    h = 1e-4
    t = np.arange(0, 8, h)
    zeta, wn = 0.6, 14.0
    wd = wn * np.sqrt(1 - zeta ** 2)

    def step(x):
        x = np.clip(x, 0, None)
        return 1 - np.exp(-zeta * wn * x) * (np.cos(wd * x) + zeta * wn / wd * np.sin(wd * x))
    A = 2.63
    # truth at the CG: a second-order response to an acceleration step, released at 6 s; roll/pitch consistent with it
    a_c = np.zeros((len(t), 3))
    a_c[:, 0] = A * (step(t - 3) - step(t - 6))
    pitch = -np.arctan(a_c[:, 0] / 9.80665)
    roll = 0.3 * pitch
    cr, sr, cp, sp = np.cos(roll / 2), np.sin(roll / 2), np.cos(pitch / 2), np.sin(pitch / 2)
    q = np.stack([cr * cp, sr * cp, cr * sp, -sr * sp], 1)
    Rm = rotmat(q)
    # origin acceleration by numerical differentiation of the origin position offset (does not use alpha x r)
    off = Rm @ R_SRC
    d2 = np.gradient(np.gradient(off, h, axis=0), h, axis=0)
    a_o = a_c - d2
    dR = np.gradient(Rm, h, axis=0)
    W = np.einsum("nji,njk->nik", Rm, dR)
    w = np.stack([W[:, 2, 1], W[:, 0, 2], W[:, 1, 0]], 1)
    f = np.einsum("nji,nj->ni", Rm, a_c - G)
    rng = np.random.default_rng(1)
    s = slice(None, None, 12)
    ts = t[s]
    fn = f[s] + rng.standard_normal((len(ts), 3)) * 0.2 + np.array([0.02, -0.03, 0.05])
    fit = fit_arm(ts, a_o[s], ts, q[s], ts, w[s], ts, fn, 2.5, 7.0)
    chk("fit_z", abs(fit["r_z"][0] + 0.065) < 0.002, f"r_z {fit['r_z'][0]:+.4f} (true -0.0650) lag {fit['lag_ms']:+.2f}")
    fit0 = fit_arm(ts, a_c[s], ts, q[s], ts, w[s], ts, fn, 2.5, 7.0)
    chk("fit_neg", abs(fit0["r_z"][0]) < 0.002, f"truth given at CG: r_z {fit0['r_z'][0]:+.4f} (true 0)")
    rp = dict(d=np.array([1.0, 0.0]), a_sp=A, t_re=3.0, t_rel=4.6, t_rs1=3.0, t_rs2=3.0)
    true_os = np.exp(-np.pi * zeta / np.sqrt(1 - zeta ** 2)) * 100
    ref = score(rp, t[s], a_c[s, :2], 1)
    for key in (1, 2):
        o = score(rp, t[s], a_o[s, :2], key)
        cB = score(rp, t[s], a_o[s, :2], key, lambda tg: arm_corr_position(t[s], q[s], R_SRC, tg))
        cA = score(rp, t[s], a_o[s, :2], key, lambda tg: arm_corr_rates(t[s], q[s], t[s], w[s], R_SRC, tg))
        r0 = score(rp, t[s], a_c[s, :2], key)
        chk(f"corr_k{key}", abs(cB["os"] - r0["os"]) < 0.2 and abs(cA["os"] - r0["os"]) < 0.2 and o["os"] - r0["os"] > 2.0,
            f"OS origin {o['os']:.2f} -> CG pos {cB['os']:.2f} rate {cA['os']:.2f} (CG truth {r0['os']:.2f}, unfiltered analytic {true_os:.2f})")
    ci = score(rp, ts, imu_cg_accel(ts, q[s], ts, f[s])[:, :2], 1)
    chk("imu_route", abs(ci["os"] - ref["os"]) < 0.05, f"OS from noise-free specific force {ci['os']:.2f} (CG truth {ref['os']:.2f})")
    y10 = lpf(np.interp(np.arange(2, 5.5, 1 / FS), t, a_c[:, 0]))
    chk("os_def", abs(ref["os"] - (y10.max() - A) / A * 100) < 0.1 and ref["settle"] is not None, f"OS_f {ref['os']:.2f} settle {_s(ref['settle'])}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--g3", metavar="WORKDIR", help="runs are G3 run_*.ulg.zst; scratch dir for decompression")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if a.g3:
        g3_compare(a.runs, a.g3)
        sys.exit(0)
    report([analyse(p) for p in a.runs])

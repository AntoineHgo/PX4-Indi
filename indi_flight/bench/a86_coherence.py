#!/usr/bin/env python3
"""A-86: per-bin coherence and 95 % error bar of the G2 accel cross-check ratio -c/a vs F (loader/estimator: g2_accel_cell).

Run from the repo root: a86_coherence.py <z.ulg> ...   |   a86_coherence.py --selftest
Bars are radii of the complex estimate over n scored periods, F(2, 2n-2) at 95 %, shown as dB / deg:
  res: from the residual c - R a of the ratio R = G_cd/G_ad itself (keeps the c/a noise correlation);
  coh: from the c and a coherences, r = sqrt(F/(n-1) (1-coh)/coh), combined as independent (quadrature).
"""
import contextlib, io, json, os, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g2_accel_cell as S  # noqa: E402

F95 = 5.143  # F(0.95; 2, 6): n = 4 scored periods


def ratio_bar(D, C, A):
    """D, C, A [periods, bins] -> R = G_cd/G_ad, relative 95 % radius (residual), relative radius (coherences)."""
    n = D.shape[0]
    assert n == 4, "F95 is for 4 scored periods"
    sdd = (np.abs(D) ** 2).sum(0)
    sc, sa = (C * D.conj()).sum(0), (A * D.conj()).sum(0)
    R = sc / sa
    res = np.sqrt(F95 / (n - 1) * (np.abs(C - R * A) ** 2).sum(0) * sdd) / np.abs(sc)
    coh = lambda Z, s: np.abs(s) ** 2 / ((np.abs(Z) ** 2).sum(0) * sdd)  # noqa: E731
    cc, ca = coh(C, sc), coh(A, sa)
    ind = np.sqrt(F95 / (n - 1) * np.maximum((1 - cc) / cc + (1 - ca) / ca, 0))
    return R, res, ind


def db_deg(rel):
    return 20 * np.log10(1 + rel), float(np.degrees(np.arcsin(rel))) if rel < 1 else 180.0


def cell(ulg):
    got = {}
    orig = S.frf_accel

    def spy(t, d, c, a, Tp, np_, fmin, fmax):
        got["in"] = (t, d, c, a, Tp, np_)
        got["out"] = orig(t, d, c, a, Tp, np_, fmin, fmax)
        return got["out"]
    S.frf_accel = spy
    with tempfile.NamedTemporaryFile(suffix=".json") as tf, contextlib.redirect_stdout(io.StringIO()):
        S.main([ulg, "--axis", "z", "--Tp", "10", "--mass", "0.61", "--out-json", tf.name])
        r = json.load(open(tf.name))["axes"]["z"]
    S.frf_accel = orig
    t, d, c, a, Tp, np_ = got["in"]
    f, gcd, gad, cc, ca = got["out"]
    P = []
    for p in range(1, np_):
        m = (t >= t[0] + p * Tp) & (t < t[0] + (p + 1) * Tp)
        w = np.gradient(t[m])
        P.append([S.K.dft(t[m], x[m], f, w)[0] for x in (d, c, a)])
    D, C, A = (np.array([p[i] for p in P]) for i in range(3))
    R, res, ind = ratio_bar(D, C, A)
    assert np.allclose(R, gcd / gad), "per-period DFTs differ from the scorer's"
    # measured (-c/a, filter divided out as the scorer does) over the model F
    params = S.read_ulog(ulg, "status")[1]
    filt = S.filter_response(f, (2, float(params["IMU_ACCEL_CUTOFF"])))
    q = (-gcd / (gad / filt)) / S.outer_law(f, *r["xcheck"]["gains"])
    for b in r["xcheck"]["per_bin_breach_bins"]:  # must reproduce the scorer's numbers
        i = int(np.argmin(np.abs(f - b["f_hz"])))
        assert abs(20 * np.log10(abs(q[i])) - b["mag_db"]) < 1e-6
    per = -(C / A) * filt / S.outer_law(f, *r["xcheck"]["gains"])
    return f, cc, ca, q, res, ind, per


def selftest():
    rng = np.random.default_rng(1)
    n = 20000
    cn = lambda s: s * (rng.standard_normal((4, n)) + 1j * rng.standard_normal((4, n)))  # noqa: E731
    D = np.ones((4, n), complex)
    A = 0.5j * D + cn(0.05)
    truth = -2.0 + 1.0j
    R, res, _ = ratio_bar(D, truth * A + cn(0.05), A)
    cover = np.mean(np.abs(R - truth) <= res * np.abs(R))
    assert 0.93 < cover < 0.97, cover
    A = 0.5j * D
    _, res, ind = ratio_bar(D, truth * A, A)
    assert res.max() < 1e-6 and ind.max() < 1e-6
    A = 0.5j * D
    C = truth * A + cn(0.05)  # noise on c only: coherence bar and residual bar agree
    _, res, ind = ratio_bar(D, C, A)
    assert abs(np.median(ind / res) - 1) < 0.05
    print(f"selftest OK (coverage {cover:.3f})")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        for u in sys.argv[1:]:
            f, cc, ca, q, res, ind, per = cell(u)
            print(u)
            for i in np.flatnonzero(f < 0.65):
                (rm, rp), (im, ip) = db_deg(res[i]), db_deg(ind[i])
                pm, pp = 20 * np.log10(np.abs(per[:, i])), np.degrees(np.angle(per[:, i]))
                print(f"{f[i]:.2f} coh {cc[i]:.3f}/{ca[i]:.3f} diff {20*np.log10(abs(q[i])):+.2f}/{np.degrees(np.angle(q[i])):+.1f} "
                      f"res {rm:.2f}/{rp:.1f} coh {im:.2f}/{ip:.1f} model_inside_res {abs(q[i]-1) <= res[i]*abs(q[i])} "
                      f"periods " + " ".join(f"{m:+.1f}/{p:+.0f}" for m, p in zip(pm, pp)))

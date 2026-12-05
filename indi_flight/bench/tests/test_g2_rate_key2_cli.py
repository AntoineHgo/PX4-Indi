#!/usr/bin/env python3
"""Self-test of g2_rate_key2_cli (key 2). Synthetic loop L = K e^{-s tau} / (s (T s + 1)) closed in feedback,
log-spaced multisine d (Schroeder phases), noise on u, first period carries a decaying transient (discarded).
Analytic GM / PM / DM from a dense solve; tolerance PM 1.0 deg, GM 0.7 dB, DM 5 %, fc 3 %.
Run: python3 indi_flight/bench/tests/test_g2_rate_key2_cli.py"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import g2_rate_key2_cli as K  # noqa: E402

FS, TP, NP = K.FS, 10.0, 3


def lines(fmin=1.0, fmax=50.0, per_dec=10):
    n = int(round(per_dec * np.log10(fmax / fmin)))
    f = 10 ** (np.log10(fmin) + np.arange(n + 1) / per_dec)
    return np.unique(np.round(f * TP) / TP)          # snap to the 1/Tp grid


def Lfun(f, Kg, tau, T):
    s = 2j * np.pi * f
    return Kg * np.exp(-s * tau) / (s * (T * s + 1))


def analytic(Kg, tau, T):
    f = np.logspace(-1, 2.5, 400000)
    mag = np.abs(Lfun(f, Kg, tau, T))
    ph = -90 - np.degrees(np.arctan(2 * np.pi * f * T)) - np.degrees(2 * np.pi * f * tau)
    i = np.where(np.diff(np.sign(mag - 1)))[0][0]
    fc = f[i]
    pm = 180 + ph[i]
    j = np.where(np.diff(np.sign(ph + 180)))[0][0]
    gm = -20 * np.log10(mag[j])
    return pm, gm, pm / (360 * fc) * 1e3, fc


def synth(Kg, tau, T, noise=0.0, seed=0):
    rng = np.random.default_rng(seed)
    fl = lines()
    n = int(TP * NP * FS)
    t = np.arange(n) / FS
    k = np.arange(len(fl))
    ph = -np.pi * k * (k + 1) / len(fl)                                           # Schroeder phases
    d = sum(np.cos(2 * np.pi * f * t + p) for f, p in zip(fl, ph)) * 0.01
    fr = np.fft.rfftfreq(n, 1 / FS)
    fr[0] = 1e-9
    L = Lfun(fr, Kg, tau, T)
    # periodic steady state of u = -L/(1+L) d (exact for a multisine on whole periods)
    u = np.fft.irfft(np.fft.rfft(d) * (-L / (1 + L)), n)
    u = u + 0.3 * np.exp(-t / 0.8) * np.sin(2 * np.pi * 3 * t) * (t < 5)          # transient in period 1
    u = u + noise * rng.standard_normal(n)
    return t, u, d, fl


class T(unittest.TestCase):
    def check(self, Kg, tau, T_, noise, seed=0):
        pm, gm, dm, fc = analytic(Kg, tau, T_)
        t, u, d, fl = synth(Kg, tau, T_, noise, seed)
        a = int(TP * FS)
        row = K.analyse(u[a:], d[a:], FS, fl, (NP - 1) * TP)
        self.assertTrue(row["valid_core"], row)
        self.assertLess(abs(row["pm"] - pm), 1.0, (row["pm"], pm))
        self.assertLess(abs(row["gm"] - gm), 0.7, (row["gm"], gm))
        self.assertLess(abs(row["dm_ms"] - dm) / dm, 0.05, (row["dm_ms"], dm))
        self.assertLess(abs(row["fc_hz"] - fc) / fc, 0.03)
        return row

    def test_closed_loop_clean(self):
        self.check(2 * np.pi * 6.0, 0.012, 0.004, 0.0)

    def test_closed_loop_noise(self):
        for seed in (1, 2, 3):
            self.check(2 * np.pi * 6.0, 0.012, 0.004, 0.003, seed)

    def test_low_phase_margin(self):
        row = self.check(2 * np.pi * 9.0, 0.014, 0.003, 0.002)
        self.assertLess(row["pm"], 40)

    def test_gain_reduction_branch(self):
        # phase near -180 at low f with |L| > 1: reported as gain-reduction margin, GM from the |L| < 1 side
        f = lines()
        n = int(2 * TP * FS)
        t = np.arange(n) / FS
        d = sum(np.cos(2 * np.pi * x * t + 0.7 * i * i) for i, x in enumerate(f)) * 0.01
        fr = np.fft.rfftfreq(n, 1 / FS)
        fr[0] = 1e-9
        s = 2j * np.pi * fr
        L = (2 * np.pi * 4.5) ** 2 / (s * s) * np.exp(-s * 0.002) * (s / (2 * np.pi * 6) + 1) / (s / (2 * np.pi * 40) + 1)
        u = np.fft.irfft(np.fft.rfft(d) * (-L / (1 + L)), n)
        row = K.analyse(u, d, FS, f, 2 * TP)
        self.assertIsNotNone(row["gm_reduction"])
        self.assertGreater(row["gm_reduction"], 6)
        self.assertIsNotNone(row["gm_classic"])

    def test_incoherent_lines_flagged(self):
        t, u, d, fl = synth(2 * np.pi * 6.0, 0.012, 0.004, 0.0)
        u = u + 0.5 * np.random.default_rng(5).standard_normal(len(u))           # swamp the lines
        a = int(TP * FS)
        row = K.analyse(u[a:], d[a:], FS, fl, (NP - 1) * TP)
        self.assertGreater(len(row["dropped_hz"]), 0)
        self.assertFalse(row["valid_strict"] and row["valid_core"])

    def test_rotation_and_geometry(self):
        q = np.array([[np.sqrt(0.5), 0, 0, np.sqrt(0.5)]])           # 90 deg yaw: body x -> NED east
        v = K._rot_T_apply(q, np.array([[0.0, 1.0, 0.0]]))           # east vector seen in body = +x
        self.assertTrue(np.allclose(v, [[1, 0, 0]], atol=1e-9), v)
        P = {}
        for i, (x, y, km) in enumerate([(1, 1, 1), (-1, -1, 1), (1, -1, -1), (-1, 1, -1)]):
            P.update({f"CA_ROTOR{i}_PX": x * 0.08, f"CA_ROTOR{i}_PY": y * 0.08, f"CA_ROTOR{i}_KM": km * 0.0127})
        B = K.geometry_B(P)
        self.assertAlmostEqual(abs(B[0, 0]), 0.35355, 4)
        self.assertAlmostEqual(B[0, 2], 0.25)


if __name__ == "__main__":
    unittest.main(verbosity=2)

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


class TCoherenceRule(unittest.TestCase):
    """GATES coherence rule, D-AUTO-B-G2ACCELZ: low-coherence lines in the crossover decade fc/sqrt10..fc*sqrt10 are
    dropped (run stays valid); invalid only with fewer than 2 kept lines on a side of a crossover."""
    KG, TAU_D, T_ = 2 * np.pi * 6.0, 0.012, 0.004

    def arrays(self):
        fl = lines()
        return fl, Lfun(fl, self.KG, self.TAU_D, self.T_)

    def test_low_coherence_line_in_decade_dropped_valid(self):
        fl, L = self.arrays()
        pm, gm, dm, fc = analytic(self.KG, self.TAU_D, self.T_)
        coh = np.ones(len(fl))
        i = int(np.argmin(np.abs(fl - 7.0)))                 # inside fc/sqrt10 .. fc*sqrt10 (1.9 .. 19 Hz)
        coh[i] = 0.85                                         # >= 0.8 but < 0.9: dropped, not invalidating
        keep, m, info, valid, why, _s = K.coherence_rule(fl, L, coh)
        self.assertTrue(valid, why)
        self.assertFalse(keep[i])
        self.assertEqual(int(keep.sum()), len(fl) - 1)
        self.assertLess(abs(m["pm"] - pm), 1.0)
        self.assertTrue(all(c["kept_below"] >= 2 and c["kept_above"] >= 2 for c in info), info)
        # the same line outside the decade (e.g. 40 Hz, 0.85) is kept: >= 0.8 is enough there
        coh = np.ones(len(fl))
        j = int(np.argmin(np.abs(fl - 40.0)))
        coh[j] = 0.85
        keep, m, info, valid, why, _s = K.coherence_rule(fl, L, coh)
        self.assertTrue(valid, why)

    def test_low_coherence_line_in_decade_through_analyse(self):
        # a tone in an unexcited bin next to the 7 Hz line lowers its noise-based coherence below 0.9
        t, u, d, fl = synth(self.KG, self.TAU_D, self.T_, 0.0)
        a = int(TP * FS)
        u, d = u[a:], d[a:]
        i = int(np.argmin(np.abs(fl - 7.0)))
        tt = np.arange(len(u)) / FS
        base = K.analyse(u, d, FS, fl, (NP - 1) * TP)
        pu = np.abs(np.fft.rfft(u)[int(round(fl[i] * (NP - 1) * TP))]) / len(u) * 2
        u2 = u + 2.0 * pu * np.cos(2 * np.pi * (fl[i] + 0.25) * tt)
        row = K.analyse(u2, d, FS, fl, (NP - 1) * TP)
        lo = [x for x in row["dropped_hz"] if 1.9 <= x <= 19.0]
        self.assertTrue(lo, row["dropped_hz"])
        self.assertTrue(row["valid_coh"], row["invalid_reasons"])
        self.assertLess(abs(row["pm"] - base["pm"]), 1.0)

    def test_too_few_lines_on_a_side_invalid(self):
        fl, L = self.arrays()
        coh = np.ones(len(fl))
        coh[(fl > 6.3) & (fl <= 19.0)] = 0.85                # only the fc side below stays; above fc: 0 kept lines
        coh[fl > 19.0] = 1.0
        keep, m, info, valid, why, _s = K.coherence_rule(fl, L, coh)
        self.assertFalse(valid)
        self.assertTrue(any("kept lines below/above" in w for w in why), why)

    def test_one_kept_line_on_a_side_invalid_two_valid(self):
        fl, L = self.arrays()
        fc = analytic(self.KG, self.TAU_D, self.T_)[3]
        above = [k for k, x in enumerate(fl) if fc < x <= fc * 10 ** 0.5]
        for nkeep, expect in ((1, False), (2, True)):
            coh = np.ones(len(fl))
            for k in above[nkeep:]:
                coh[k] = 0.85
            _, _, info, valid, why, _s = K.coherence_rule(fl, L, coh)
            self.assertEqual(valid, expect, (nkeep, why, info))

    def band_edge_loop(self):
        fl = lines()
        ph = -125.0 - 60.0 * np.exp(-(fl - 1.0) / 0.5) - 360.0 * fl * 0.004      # about -185 deg at 1.0 Hz, then rises
        mag = np.minimum(5.6 / fl, 5.6 / fl / (1 + (fl / 30.0) ** 2))
        return fl, mag * np.exp(1j * np.radians(ph))

    def test_band_edge_phase_crossing_needs_only_excited_lines(self):
        # -180 crossing at ~1.05 Hz with |L| > 1: the single 1.0 Hz line is the only excited line below it
        fl, L = self.band_edge_loop()
        keep, m, info, valid, why, flat = K.coherence_rule(fl, L, np.ones(len(fl)))
        edge = [c for c in info if c["kind"] == "phase" and c["f_hz"] < 1.3]
        self.assertTrue(edge, info)
        self.assertEqual((edge[0]["excited_below"], edge[0]["kept_below"]), (1, 1))
        self.assertTrue(valid, why)
        self.assertNotEqual(len(flat), 0, "the flat-2 reading fails here (reported, not gating)")

    def test_band_edge_still_invalid_when_gain_side_thin(self):
        fl, L = self.band_edge_loop()
        coh = np.ones(len(fl))
        fcg = 5.6
        above = [k for k, x in enumerate(fl) if fcg < x <= fcg * 10 ** 0.5]
        for k in above[1:]:
            coh[k] = 0.85
        keep, m, info, valid, why, flat = K.coherence_rule(fl, L, coh)
        self.assertFalse(valid, info)

    def test_too_few_coherent_lines_invalid(self):
        fl, L = self.arrays()
        keep, m, info, valid, why, _s = K.coherence_rule(fl, L, np.full(len(fl), 0.5))
        self.assertFalse(valid)


class TYaw(unittest.TestCase):
    """Yaw loop break at the plant input Ue = (1 + s tau) U (A-69). Known loop L = wc/s e^{-s Td} defined at Ue;
    the logged u is synthesised as Ue / (1 + j w tau), exactly what the ESC rpm path measures."""
    WC, TD, TAU = 2 * np.pi * 6.0, 0.012, 0.1317

    def make(self, noise=0.0, seed=0):
        fl = lines()
        n = int(TP * NP * FS)
        t = np.arange(n) / FS
        k = np.arange(len(fl))
        ph = -np.pi * k * (k + 1) / len(fl)
        d = sum(np.cos(2 * np.pi * f * t + p) for f, p in zip(fl, ph)) * 0.01
        fr = np.fft.rfftfreq(n, 1 / FS)
        fr[0] = 1e-9
        s = 2j * np.pi * fr
        L = self.WC / s * np.exp(-s * self.TD)
        ue = np.fft.irfft(np.fft.rfft(d) * (-L / (1 + L)), n)
        u = np.fft.irfft(np.fft.rfft(ue) / (1 + self.TAU * s), n)
        u = u + noise * np.random.default_rng(seed).standard_normal(n)
        a = int(TP * FS)
        return u[a:], d[a:], fl

    def analytic(self):
        pm = 90.0 - np.degrees(self.WC * self.TD)
        wpc = np.pi / (2 * self.TD)
        return pm, -20 * np.log10(self.WC / wpc), pm / (360 * self.WC / 2 / np.pi) * 1e3, self.WC / 2 / np.pi

    def test_recovers_analytic_with_tau(self):
        pm, gm, dm, fc = self.analytic()
        u, d, fl = self.make(noise=0.0005)
        ue = K.plant_input(u, FS, self.TAU)
        row = K.analyse(ue, d, FS, fl, (NP - 1) * TP)
        self.assertTrue(row["valid_core"], row)
        self.assertLess(abs(row["pm"] - pm), 1.0, (row["pm"], pm))
        self.assertLess(abs(row["gm"] - gm), 0.7, (row["gm"], gm))
        self.assertLess(abs(row["dm_ms"] - dm) / dm, 0.05, (row["dm_ms"], dm))
        self.assertLess(abs(row["fc_hz"] - fc) / fc, 0.03)

    def test_fails_with_tau_zero(self):
        pm, gm, dm, fc = self.analytic()
        u, d, fl = self.make()
        row = K.analyse(K.plant_input(u, FS, 0.0), d, FS, fl, (NP - 1) * TP)
        bad = row["pm"] is None or abs(row["pm"] - pm) > 5.0 or abs(row["dm_ms"] - dm) / dm > 0.5
        self.assertTrue(bad, (row["pm"], pm, row["dm_ms"], dm))

    def test_tau_zero_is_identity(self):
        u = np.random.default_rng(3).standard_normal(5000)
        self.assertIs(K.plant_input(u, FS, 0.0), u)

    def test_spinup_tau_roll_pitch_zero(self):
        P = {"MC_INDI_G1_R": 100.0, "MC_INDI_G2_Y": 27.0, "MC_INDI_G1_Y": 205.0}
        self.assertEqual(K.spinup_tau(P, "roll"), 0.0)
        self.assertEqual(K.spinup_tau(P, "pitch"), 0.0)
        self.assertAlmostEqual(K.spinup_tau(P, "yaw"), 27.0 / 205.0)

    def test_yaw_refuses_missing_or_nonpositive(self):
        for P in ({"MC_INDI_G1_Y": 205.0}, {"MC_INDI_G2_Y": 27.0}, {"MC_INDI_G1_Y": 205.0, "MC_INDI_G2_Y": 0.0},
                  {"MC_INDI_G1_Y": 205.0, "MC_INDI_G2_Y": -1.0}, {"MC_INDI_G1_Y": 0.0, "MC_INDI_G2_Y": 27.0}, {}):
            with self.assertRaises(ValueError):
                K.spinup_tau(P, "yaw")


if __name__ == "__main__":
    unittest.main(verbosity=2)

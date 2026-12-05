#!/usr/bin/env python3
"""Self-test of yaw_plant_fit. Synthetic yaw plant  a = G1 (u + d) + G2 du/dt  closed by a controller C(s),
phasors on the multisine lines. Checks: (1) the M1 fit recovers a = b = 1, c = G2/G1 and a < 10 % residual while
M0 (no spin-up term) leaves a large residual; (2) the corrected loop L_eff equals the true loop -C P_u, the scored
L = -U/(U+D) does not; (3) with G2 = 0 both coincide.
Run: python3 indi_flight/bench/tests/test_yaw_plant_fit.py"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import yaw_plant_fit as Y  # noqa: E402

F = np.array([1.0, 1.3, 1.6, 2.0, 2.5, 3.2, 4.0, 5.0, 6.3, 7.9, 10.0, 12.6, 15.8, 20.0, 25.1, 31.6])
G1, TAU = 205.0, 27.0 / 205.0


def synth(tau, rng=None, noise=0.0):
    s = 2j * np.pi * F
    C = 40.0 / (s * (1 + 0.005 * s))               # controller + actuator: u = C a (normalised), arbitrary
    Pu = G1 * (1 + tau * s)                        # a = Pu u + G1 d
    D = 0.003 * np.exp(2j * np.pi * (np.arange(len(F)) ** 2) / len(F))
    U = C * G1 * D / (1 - C * Pu)                  # u = C (Pu u + G1 d)
    A = Pu * U + G1 * D
    Yv = A / G1
    if noise:
        Yv = Yv + noise * np.abs(Yv).mean() * (rng.standard_normal(len(F)) + 1j * rng.standard_normal(len(F)))
    L_true = -C * Pu    # return ratio through the plant input u
    return D, U, Yv, L_true


class TestYawPlantFit(unittest.TestCase):
    def test_fit_recovers_spinup(self):
        D, U, Yv, _ = synth(TAU, np.random.default_rng(1), 0.01)
        m1 = Y.fit_plant(F, Yv, D, U, (3, 30), True)
        self.assertAlmostEqual(m1["a"], 1.0, delta=0.05)
        self.assertAlmostEqual(m1["b"], 1.0, delta=0.1)
        self.assertAlmostEqual(m1["c"], TAU, delta=0.1 * TAU)
        self.assertLess(m1["residual"], 0.1)
        m0 = Y.fit_plant(F, Yv, D, U, (3, 30), False)
        self.assertGreater(m0["residual"], 0.3)
        self.assertLess(Y.fixed_residual(F, Yv, D, U, (3, 30), TAU), 0.05)

    def test_effective_loop(self):
        D, U, Yv, L_true = synth(TAU)
        Ls, Le = Y.effective_loop(F, U, D, TAU)
        self.assertLess(np.max(np.abs(Le - L_true) / np.abs(L_true)), 1e-9)
        self.assertGreater(np.max(np.abs(Ls - L_true) / np.abs(L_true)), 0.3)

    def test_no_g2_coincide(self):
        D, U, Yv, L_true = synth(0.0)
        Ls, Le = Y.effective_loop(F, U, D, 0.0)
        self.assertLess(np.max(np.abs(Ls - L_true) / np.abs(L_true)), 1e-9)
        self.assertTrue(np.allclose(Ls, Le))
        self.assertLess(Y.fit_plant(F, Yv, D, U, (3, 30), False)["residual"], 1e-9)

    def test_fixed_b(self):
        D, U, Yv, _ = synth(TAU)
        m = Y.fit_plant(F, Yv, D, U, (3, 30), True, fix_b=1.0)
        self.assertAlmostEqual(m["c"], TAU, places=6)
        self.assertAlmostEqual(m["a"], 1.0, places=6)


if __name__ == "__main__":
    unittest.main(verbosity=2)

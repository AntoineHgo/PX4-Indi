#!/usr/bin/env python3
"""Self-test of x500_sdf_props.py on a synthetic two-link SDF with a hand-computed answer.
Run: /usr/bin/python3 indi_flight/bench/tests/test_x500_sdf_props.py"""
import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import x500_sdf_props as xp  # noqa: E402

SDF = """<?xml version='1.0'?>
<sdf version='1.9'><model name='t'>
 <pose>5 5 5 0 0 0</pose>
 <link name='a'><pose>1 0 0 0 0 0</pose><inertial><mass>1</mass>
  <inertia><ixx>0.1</ixx><iyy>0.2</iyy><izz>0.3</izz></inertia></inertial></link>
 <link name='b'><pose>-1 0 0 0 0 %(yaw)s</pose><inertial><mass>1</mass>
  <inertia><ixx>0.2</ixx><iyy>0.1</iyy><izz>0.3</izz></inertia></inertial></link>
 <plugin filename='gz-sim-multicopter-motor-model-system' name='m'>
  <linkName>a</linkName><motorConstant>1e-5</motorConstant><momentConstant>0.02</momentConstant>
  <maxRotVelocity>1000</maxRotVelocity><rotorVelocitySlowdownSim>10</rotorVelocitySlowdownSim></plugin>
</model></sdf>"""


class TestProps(unittest.TestCase):
    def run_sdf(self, yaw):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 't'))
            path = os.path.join(d, 't', 'model.sdf')
            with open(path, 'w') as fh:
                fh.write(SDF % {'yaw': yaw})
            return xp.props(path)

    def test_two_links(self):
        # link b yawed pi/2 swaps its ixx/iyy in the model frame: both links then have I = diag(0.1, 0.2, 0.3).
        # CoG = model origin, d = (+-1, 0, 0): Ixx = 0.2, Iyy = 0.4 + 2*1, Izz = 0.6 + 2*1
        o = self.run_sdf(math.pi / 2)
        self.assertAlmostEqual(o['mass'], 2.0, 12)
        for c, e in zip(o['cog_model_frame'], (5.0, 5.0, 5.0)):  # model pose 5 5 5 offsets the CoG
            self.assertAlmostEqual(c, e, 12)
        self.assertAlmostEqual(o['ixx'], 0.2, 9)
        self.assertAlmostEqual(o['iyy'], 2.4, 9)
        self.assertAlmostEqual(o['izz'], 2.6, 9)

    def test_unrotated_link(self):
        # yaw 0: link b keeps diag(0.2, 0.1, 0.3): Ixx = 0.3, Iyy = 0.3 + 2, Izz = 0.6 + 2
        o = self.run_sdf(0)
        self.assertAlmostEqual(o['ixx'], 0.3, 9)
        self.assertAlmostEqual(o['iyy'], 2.3, 9)
        self.assertAlmostEqual(o['izz'], 2.6, 9)

    def test_motor(self):
        o = self.run_sdf(0)
        kt, km = 1e-5, 1e-5 * 0.02
        self.assertAlmostEqual(o['k_m'], km, 15)
        self.assertAlmostEqual(o['w_hover'], math.sqrt(2.0 * 9.81 / (1 * kt)), 6)
        self.assertAlmostEqual(o['J_r_eff'], 0.3 / 10, 12)
        self.assertAlmostEqual(o['hover_thrust_linear'], 2.0 * 9.81 / (kt * 1000 ** 2), 9)


if __name__ == '__main__':
    unittest.main()

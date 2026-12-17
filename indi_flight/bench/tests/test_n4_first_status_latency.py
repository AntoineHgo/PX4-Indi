"""Synthetic self-test for bench/n4_first_status_latency.py (no ULog needed)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import n4_first_status_latency as m  # noqa: E402


class T(unittest.TestCase):
    def test_edges(self):
        t = [0, 1, 2, 3, 4, 5]
        nav = [4, 23, 23, 4, 23, 23]
        self.assertEqual(m.entry_edges(t, nav), [1, 4])

    def test_latency_and_gap(self):
        edge = 1_000_000
        status = [1_285_000 + 10_000 * k for k in range(100)]  # first at +285 ms, 10 ms period
        lat, gap, n = m.cell_metrics(edge, status)
        self.assertAlmostEqual(lat, 285.0)
        self.assertAlmostEqual(gap, 10.0)
        self.assertEqual(n, 72)  # samples in [edge, edge+1 s]

    def test_gap_inside_window(self):
        edge = 0
        status = [100_000, 200_000, 260_000, 300_000, 1_500_000]
        lat, gap, n = m.cell_metrics(edge, status)
        self.assertAlmostEqual(lat, 100.0)
        self.assertAlmostEqual(gap, 100.0)  # 100->200; 1.5 s sample is outside window

    def test_no_samples_after_edge(self):
        self.assertEqual(m.cell_metrics(10, [1, 2]), (None, None, 0))


if __name__ == "__main__":
    unittest.main()

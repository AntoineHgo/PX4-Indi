"""Self-test of p10_flight_figs core functions on constructed signals with known answers."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import p10_flight_figs as f  # noqa: E402


def test_selftest():
    f.selftest()

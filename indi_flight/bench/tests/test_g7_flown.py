#!/usr/bin/env python3
"""Synthetic self-test of g7_defaults_diff flown-vs-shipped check: fake yaml, fake airframe, dict of flown params."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g7_defaults_diff as g

YAML = """module_name: m
parameters:
- group: g
  definitions:
    MC_INDI_K_R:
      default: 6.5
    MC_INDI_K_P:
      default: 6.5
    MC_INDI_W_MAX:
      default: 0
    MC_INDI_ACT_TC:
      default: 0.05
"""
AF = "param set-default MC_INDI_K_R 8.5\\nparam set-default MC_INDI_W_MAX 2700\\n".replace("\\n", "\n")


def main():
    with tempfile.TemporaryDirectory() as d:
        y, a = os.path.join(d, "p.yaml"), os.path.join(d, "af")
        open(y, "w").write(YAML)
        open(a, "w").write(AF)
        sh = g.shipped_values([y], a)
        assert sh["MC_INDI_K_R"] == "8.5" and sh["MC_INDI_K_P"] in (6.5, "6.5"), sh
        flown = {"MC_INDI_K_R": 8.5, "MC_INDI_K_P": 6.5, "MC_INDI_W_MAX": 2700, "MC_INDI_ACT_TC": 0.033, "OTHER": 1}
        d1 = g.flown_check(sh, flown)
        assert [x[0] for x in d1] == ["MC_INDI_ACT_TC"], d1          # the one known mismatch
        assert g.flown_check(sh, flown, {"MC_INDI_ACT_TC"})[0][3] is True
        flown["MC_INDI_ACT_TC"] = 0.05
        assert g.flown_check(sh, flown) == []
        assert g.flown_check(sh, {"MC_INDI_NEW": 1})[0][1] is None   # flown but not shipped
    print("PASS")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Self-test for g3p6_tally.py on synthetic scorer json. Run: python3 test_g3p6_tally.py"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g3p6_tally as T  # noqa: E402


def k1(i1=True, i2=True, i3=True, i4=True, i5=True, chatter=False, **kw):
    osc = {s: {"sustained": False} for s in ("p", "q", "r", "position")}
    osc["command_chatter"] = {"sustained": chatter}
    osc["pass"] = i2
    d = {"item1_loc": {"pass": i1}, "item2_oscillation": osc, "item3_steady_state": {"pass": i3},
         "item4_tracking": {"applicable": True, "pass": i4}, "item5_recovery": {"applicable": True, "pass": i5},
         "item6_rate_hold": {"applicable": False, "pass": True}}
    d["pass"] = all([i1, i2, i3, i4, i5])
    d.update(kw)
    return d


def k2(i1=True, i2=True, i3=True, i4=True, i5=True, chatter=False):
    rates = {s: {"sustained": False} for s in ("p", "q", "r")}
    d = {"item1_loc": {"pass": i1},
         "item2_oscillation": {"rates": rates, "position_limit_cycle": {"sustained": False}, "pass": i2},
         "chatter": {"motors": {"m0": {"sustained": chatter}}, "pass": not chatter},
         "item3_steady_state": {"pass": i3}, "item4_tracking": {"applicable": True, "pass": i4},
         "item5_recovery": {"applicable": True, "pass": i5},
         "item6_rate_hold": {"applicable": False, "pass": True}}
    d["pass"] = all([i1, i2, i3, i4, i5])
    return d


class Tally(unittest.TestCase):
    def test_known_answer(self):
        with tempfile.TemporaryDirectory() as t:
            def w(i, key, d):
                json.dump(d, open(os.path.join(t, f"run_{i:03d}_lhs.{key}.json"), "w"))
            w(0, "key1", k1()); w(0, "key2", k2())                              # pass
            w(1, "key1", k1(chatter=True)); w(1, "key2", k2(chatter=True))      # chatter only
            w(2, "key1", k1(i1=False)); w(2, "key2", k2(i1=False))              # LOC
            w(3, "key1", k1()); w(3, "key2", k2(i4=False))                      # disagreement on item 4
            w(4, "key1", k1())                                                  # key2 missing
            tsv = os.path.join(t, "o.tsv")
            rows = T.build(T.collect(t))
            T.write_tsv(rows, tsv)
            s = T.summary(rows)
            self.assertEqual(s["draws"], 5)
            self.assertEqual(s["fail_counts"]["key1"]["i1"], 1)
            self.assertEqual(s["fail_counts"]["key2"]["i1"], 1)
            self.assertEqual(s["fail_counts"]["key2"]["i4"], 1)
            self.assertEqual(s["fail_counts"]["key1"]["i4"], 0)
            self.assertEqual(s["agg_fail"], {"key1": 1, "key2": 2})
            self.assertEqual(s["chatter_sustained"], {"key1": 1, "key2": 1})
            self.assertEqual(s["nonchatter_fail_draws"], {"key1": [2], "key2": [2, 3]})
            self.assertEqual(s["disagree"], [(3, ["i4"])])
            self.assertEqual(s["missing"], {"key1": [], "key2": [4]})
            self.assertEqual(rows[1]["k1"]["sub"]["chatter"], "S")
            self.assertEqual(rows[1]["k2"]["sub"]["chatter"], "S")
            self.assertEqual(rows[1]["k1"]["agg_nc"], "P")
            self.assertEqual(rows[1]["nc_fail"], {"key1": [], "key2": []})
            self.assertEqual(s["agg_items_mismatch"], [])
            self.assertEqual(len(open(tsv).read().splitlines()), 6)

    def test_not_reached(self):
        with tempfile.TemporaryDirectory() as t:
            d = k1()
            d["item4_tracking"] = "NOT REACHED (exit at 63.77 s)"
            d["item6_rate_hold"] = None
            del d["item6_rate_hold"]
            json.dump(d, open(os.path.join(t, "run_007_lhs.key1.json"), "w"))
            json.dump(k2(), open(os.path.join(t, "run_007_lhs.key2.json"), "w"))
            r = T.build(T.collect(t))[0]
            self.assertEqual(r["k1"]["items"]["i4"], "NR")
            self.assertEqual(r["k1"]["items"]["i6"], "-")
            self.assertEqual(r["agree"]["i4"], "nc")
            self.assertEqual(T.summary([r])["disagree"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)

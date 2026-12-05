"""Self-test of the Q18 A land-window skip, key 2 (bench/g4_chatter_skip_key2.py). Run: python3 this_file  (exit 0 = pass)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g4_chatter_skip_key2 as S

def test_skip_logic():
    S.BREAK = False
    assert S.self_test()

def test_break_is_caught():
    S.BREAK = True
    try: assert not S.self_test(), "broken skip went undetected"
    finally: S.BREAK = False

def test_entry_break_is_caught():
    S.BREAK_ENTRY = True
    try: assert not S.self_test(), "broken entry skip went undetected"
    finally: S.BREAK_ENTRY = False

def test_window_cases():
    S.BREAK_ENTRY = False
    t, u = S._synth(70, 25.0, 45.0)
    assert S.chatter(*S.restrict(t, u, (20.0, 50.0), 3.0))["m1"]["sustained"]
    assert not S.chatter(*S.restrict(*S._synth(70, 2.0, 18.0), (20.0, 50.0), 3.0))["m1"]["sustained"]
    assert not S.chatter(*S.restrict(*S._synth(70, 20.0, 23.0), (20.0, 50.0), 3.0))["m1"]["sustained"]
    assert S.restrict(t, u, None)[0] is t

if __name__ == "__main__":
    test_skip_logic(); test_break_is_caught(); test_window_cases(); test_entry_break_is_caught(); print("OK (skip passes, broken skip fails as required)")

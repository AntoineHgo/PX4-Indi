"""S290 self-test: g5_rows_check.mode_stack_valid and n2_refused_check.evaluate on synthetic data. pytest or python3 this file."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import g5_rows_check as g  # noqa: E402
import n2_refused_check as n  # noqa: E402


def test_stack():
    nt = np.array([0, 10, 20.0]); nv = np.array([2, 23, 2])
    st = np.arange(0, 30, 0.1)
    act = (st >= 10) & (st < 20)
    ok = lambda **k: g.mode_stack_valid(k.get("p", {"MC_INDI_EN": 1}), k.get("nt", nt), k.get("nv", nv), k.get("st", st), k.get("act", act))  # noqa: E731
    assert ok()[0] and ok()[2] > 50
    assert not ok(p={"MC_INDI_EN": 0})[0]                       # param off
    assert not ok(nv=np.array([2, 2, 2]))[0]                    # nav_state never INDI
    assert not ok(st=None)[0] and not ok(st=np.array([]))[0]    # no status topic
    assert not ok(act=np.zeros(len(st), bool))[0]               # never active
    assert not ok(act=(st < 5))[0]                              # active only outside the INDI window
    assert ok(nv=np.array([2, 7, 2]))[0] is False and g.mode_stack_valid({"MC_INDI_EN": 1}, nt, np.array([2, 7, 2]), st, act, 7)[0]


def _case(**kw):
    t = np.arange(0, 20, 0.01)
    c = np.full(len(t), 0.5)
    if kw.get("jump"):
        c[t >= 10.0] += kw["jump"]
    q = np.tile([1.0, 0, 0, 0], (len(t), 1))
    if kw.get("tilt"):
        a = np.radians(kw["tilt"]) / 2
        q[t >= 10.2] = [np.cos(a), np.sin(a), 0, 0]
    nav = ([0, 8, 10.5], [2, 2, 23 if kw.get("entered") else 2])
    s = np.arange(0, 20, 0.1)
    status = None if kw.get("nostatus") else (s, (s >= 10.5) & bool(kw.get("pubs")), (s >= 10.5) & bool(kw.get("pubs")))
    ev = [(10.01, n.eid("mc_indi_control_not_ready"))] if kw.get("event", True) else [(10.01, 123)]
    msgs = [(10.0, "[commander] Switching to External 1 is currently not available")] if kw.get("msg") else []
    return n.evaluate(10.0, nav, status, ev, msgs, (t, c), (t, q))


def test_n2():
    r = _case()
    assert r["passed"] and r["thrust_step_pct_hover"] < 1 and r["tilt_change_deg"] < 1
    assert _case(event=False, msg=True)["passed"]                 # commander message alone is enough
    assert not _case(event=False)["passed"]                       # nothing logged
    assert not _case(entered=True)["passed"]                      # nav_state became INDI
    assert not _case(pubs=True)["passed"]                         # module published
    assert not _case(nostatus=True)["passed"]                     # cannot show silence
    assert not _case(jump=0.2)["passed"]                          # prior mode thrust step 40 % of hover
    assert not _case(tilt=8)["passed"]                            # tilt jump 8 deg
    assert _case(jump=0.05, tilt=3)["passed"]                     # inside limits
    assert n.eid("mc_indi_control_not_ready") == 19087298


if __name__ == "__main__":
    test_stack(); test_n2(); print("OK")

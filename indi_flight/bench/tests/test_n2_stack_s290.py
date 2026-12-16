"""S290 self-test: g5_rows_check.mode_stack_valid and n2_refused_check.evaluate on synthetic data. pytest or python3 this file."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import g5_rows_check as g  # noqa: E402
import n2_refused_check as n  # noqa: E402


def test_stack():
    nt = np.array([0, 10, 20.0]); nv = np.array([2, 23, 2])
    st = np.arange(0, 30, 0.01)
    act = (st >= 10) & (st < 20)

    def ok(**k):
        return g.mode_stack_valid(k.get("p", {"MC_INDI_EN": 1}), k.get("nt", nt), k.get("nv", nv), k.get("st", st), k.get("act", act),
                                  k.get("ns", 23), k.get("t0", 11.0), k.get("t1", 19.0), k.get("pub", act), k.get("ch"))
    assert ok()[0] and ok()[2] > 500
    assert not ok(p={"MC_INDI_EN": 0})[0]                       # param off
    assert not ok(nv=np.array([2, 2, 2]))[0]                    # nav_state never INDI
    assert not ok(st=None)[0] and not ok(st=np.array([]))[0]    # no status topic
    assert not ok(act=np.zeros(len(st), bool))[0]               # never active
    assert not ok(act=(st < 5))[0]                              # active only outside the INDI window
    assert not ok(nv=np.array([2, 7, 2]))[0] and ok(nv=np.array([2, 7, 2]), ns=7)[0]
    # M1: window must be INDI throughout
    assert not ok(t0=5.0, t1=15.0)[0]                           # window starts under the stock mode
    assert not ok(t0=15.0, t1=25.0)[0]                          # window ends under the stock mode
    assert not ok(nt=np.array([0, 10, 11, 12.0]), nv=np.array([2, 23, 2, 2]))[0]   # INDI for 1 s then stock
    assert not ok(nt=np.array([0, 10, 14, 15.0]), nv=np.array([2, 23, 2, 23]))[0]  # exit and re-entry inside the window
    assert not ok(t0=25.0, t1=28.0)[0]                          # window outside any INDI interval
    keep = ~((st > 14) & (st < 14.5))
    assert not ok(st=st[keep], act=act[keep], pub=act[keep])[0]  # status gap 0.5 s
    assert not ok(act=act & (np.arange(len(st)) % 10 != 0) & (np.arange(len(st)) % 7 != 0) & (np.arange(len(st)) % 5 != 0))[0]  # active < 95 %
    # m1: outputs_published required
    assert not ok(pub=np.zeros(len(st), bool))[0] and not ok(pub=None)[0]
    # M2: MC_INDI_EN changed mid-flight (t_us, name, value)
    assert not ok(ch=[(15e6, "MC_INDI_EN", 0)])[0]
    assert ok(ch=[(25e6, "MC_INDI_EN", 0)])[0] and ok(ch=[(5e6, "MC_INDI_EN", 1)])[0]
    assert ok(p={"MC_INDI_EN": 0}, ch=[(5e6, "MC_INDI_EN", 1)])[0]                      # enabled before the window
    assert ok(ch=[(1e6, "OTHER", 0)])[0]


EVID = lambda i, mode=16: (10.01, n.ID_REJECT if i == "rej" else n.ID_NOT_READY, [0, 0, 0, 0, mode, 0, 0, 0])  # noqa: E731


def _case(**kw):
    t = np.arange(0, 20, 0.01)
    c = np.full(len(t), 0.5)
    if kw.get("hover") is not None:
        c[:] = kw["hover"]
    if kw.get("jump"):
        c[t >= 10.0] += kw["jump"]
    q = np.tile([1.0, 0, 0, 0], (len(t), 1))
    if kw.get("tilt"):
        a = np.radians(kw["tilt"]) / 2
        q[t >= 10.2] = [np.cos(a), np.sin(a), 0, 0]
    nav = ([0, 8, 10.5], [2, 2, 23 if kw.get("entered") else 2])
    if kw.get("nonav"):
        nav = ([0.0, 5.0], [2, 2])         # no vehicle_status sample at or after t_req
    s = np.arange(0, 20, 0.1)
    status = (s, (s >= 10.5) & bool(kw.get("pubs")), (s >= 10.5) & bool(kw.get("pubs"))) if kw.get("status") or kw.get("pubs") else None
    ev = kw.get("events", [EVID("rej")])
    msgs = [(10.0, "[commander] Switching to External 1 is currently not available")] if kw.get("msg") else []
    ta = np.arange(0, 20, 0.1)
    alloc = (ta, ~((ta >= 10.5) & bool(kw.get("noalloc"))))
    mts = np.arange(0, 20, 0.00125)
    if kw.get("dup"):
        mts = np.sort(np.concatenate([mts, mts[mts > 11][::2] + 0.0001]))
    tqs = np.arange(0, 20, 0.00125)
    if kw.get("updup") or kw.get("motdup_only"):   # repeated stamp at 12.0 in actuator_motors; torque_setpoint repeats it too only for updup
        mts = np.sort(np.append(mts, 12.0))
    if kw.get("updup"):
        tqs = np.sort(np.append(tqs, 12.0))
    return n.evaluate(10.0, nav, status, ev, msgs, None if kw.get("nothr") else (t, c), (t, q), alloc=None if kw.get("noalloc_topic") else alloc, motors_ts=mts, hover_param=kw.get("hp"), torque_ts=tqs)


def test_n2():
    r = _case()
    assert r["passed"] and r["thrust_step_pct_hover"] < 1 and r["tilt_change_deg"] < 1
    assert _case(events=[], msg=True)["passed"]                   # commander message alone is enough
    assert not _case(events=[])["passed"]                         # nothing logged
    assert not _case(entered=True)["passed"]                      # nav_state became INDI
    assert not _case(pubs=True)["passed"]                         # module published (status evidence)
    assert not _case(jump=0.2)["passed"]                          # prior mode thrust step 40 % of hover
    assert not _case(tilt=8)["passed"]                            # tilt jump 8 deg
    assert _case(jump=0.05, tilt=3)["passed"]                     # inside limits
    assert n.eid("mc_indi_control_not_ready") == 19087298
    # B1: the not_ready arming-check event is not a refusal marker
    assert not _case(events=[(10.01, n.ID_NOT_READY, [4, 0, 0, 0, 0, 0, 0, 0])])["passed"]
    assert not _case(events=[(8.0, n.ID_NOT_READY, [4, 0, 0, 0, 0, 0, 0, 0])])["passed"]       # state reported just before t_req
    assert not _case(events=[EVID("rej", mode=2)])["passed"]      # commander refusal of another mode
    assert not _case(events=[(15.0, n.ID_REJECT, [0, 0, 0, 0, 16, 0, 0, 0])])["passed"]         # 5 s after t_req
    assert _case(events=[(8.0, n.ID_NOT_READY, [4, 0, 0, 0, 0, 0, 0, 0]), EVID("rej")])["supporting_not_ready"] == [(8.0, 4)]
    # B2: module silence from the actuator path; no indi_control_status must not fail a genuine refusal
    assert _case(status=False)["passed"] and _case(status=False)["n_status_after"] is None
    assert not _case(noalloc=True)["passed"]                      # stock allocator disabled after t_req
    assert not _case(dup=True)["passed"]                          # second actuator_motors publisher
    r = _case(updup=True)                                         # rule B: upstream duplicated sample, not a second publisher
    assert r["passed"] and r["n_motor_dup"] == 0 and r["n_motor_dup_upstream"] == 1 and any("upstream" in x for x in r["notes"])
    r = _case(dup=True)                                           # real extra records, stamps differ: counted
    assert not r["passed"] and r["n_motor_dup"] > 0 and r["n_motor_dup_upstream"] == 0
    r = _case(motdup_only=True)                                   # duplicate stamp in actuator_motors only: counted
    assert not r["passed"] and r["n_motor_dup"] == 1 and r["n_motor_dup_upstream"] == 0
    assert not _case(noalloc_topic=True)["passed"]                # no vehicle_control_mode: not evidence
    # M3: landed / zero hover thrust
    r = _case(hover=0.0, nothr=False, hp=0.5)
    assert r["passed"] and any("hover thrust not measurable" in x for x in r["notes"])
    assert not _case(hover=0.0)["passed"]                         # no hover_param: FAIL, no crash
    assert not _case(hover=float("nan"), hp=0.5)["passed"]  # NaN thrust: no crash, no PASS
    # m2: vehicle_status must bracket t_req
    assert not _case(nonav=True)["passed"]


if __name__ == "__main__":
    test_stack(); test_n2(); print("OK")

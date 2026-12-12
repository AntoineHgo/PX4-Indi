#!/usr/bin/env python3
"""G3 early-exit scoring wrapper (scorer conformance, owner rule B (iii), 2026-12-05).

g3_checks.py is pinned by chain_freeze.sha256 files and is NOT edited. This wrapper has the same command line. A run whose run.json
g3_timeline has early_exit true (INDI left on rpm telemetry loss, the driver ended the flight) is scored here: item 1 over
[fault onset, exit + 5 s] with the unchanged g3_checks limits; items 2-5 are reported "NOT REACHED (exit at t s, reason)", never PASS;
the overall result is item 1 plus the list of items not reached. Any other run is handed to g3_checks.main() unchanged (same argv, so
its output is byte-identical).
  python3 indi_flight/bench/g3_checks_early_exit.py LOG --run-json run.json [--json out.json]
Q62 (T1-T3, 2026-12-12): an early-exit run reports items 2-5 NOT REACHED, so T1-T3 do not touch it; every other run goes to g3_checks.main() with the same
argv, so --pre-q62 (old item 2 / item 5 B behaviour) and the default (amended) pass straight through. No code change was needed here.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g3_checks as G  # noqa: E402

TAIL_S = 5.0   # item 1 runs to exit + 5 s (TELLOSS pass condition, GATES Q39)


def is_early_exit(rj):
    return bool((rj.get("g3_timeline") or {}).get("early_exit"))


def window(rj, start_s):
    """[fault onset, exit + TAIL_S] on the ulog base (s). Fault onset = erpm_loss.on_us, else the event hover start."""
    tl = rj["g3_timeline"]
    on_us = (rj.get("erpm_loss") or {}).get("on_us") or tl["event_t0_us"]
    return on_us * 1e-6 - start_s, tl["exit_t_us"] * 1e-6 - start_s + TAIL_S


def score(tt, pos, q, w, tm, cmd, rj, start_s, sp=None, wind=False, sag=False, mode="position", t_land=None):
    tl = rj["g3_timeline"]
    a, b = window(rj, start_s)
    exit_s = tl["exit_t_us"] * 1e-6 - start_s
    # Cut the arrays to [a, b] so item 1 (airborne span, drop, contact, NaN, excursion) sees only the window. evaluate() takes h
    # relative to the first sample, so a ground row and an onset row are put in front (see below).
    k = (tt >= a) & (tt <= b)
    km = (tm >= a) & (tm <= b)
    if not k.any():
        raise ValueError("early-exit window [%.2f, %.2f] s holds no truth samples" % (a, b))
    z_rest = float(np.nanmedian(pos[tt <= tt[0] + 1.0, 2]))
    # Rows put in front: a ground row (z = rest height) at a - 1 ms, then, when the first real sample is later than a, an onset row at
    # exactly a with the true height at onset (interpolated from the full truth, so sample alignment does not matter). evaluate() takes the
    # drop from i0 = searchsorted(tt, a), i.e. the onset row (or the first sample when it sits on a): from the true height at fault onset.
    z_rest = float(np.nanmedian(pos[tt <= tt[0] + 1.0, 2]))
    kf = np.isfinite(pos[:, 2])
    pre_t, pre_p, pre_q, pre_w = [a - 1e-3], [pos[k][0].copy()], [q[k][0]], [w[k][0]]
    pre_p[0][2] = z_rest
    if tt[k][0] > a:
        po = pos[k][0].copy()
        po[2] = float(np.interp(a, tt[kf], pos[kf, 2]))
        pre_t.append(a), pre_p.append(po), pre_q.append(q[k][0]), pre_w.append(w[k][0])
    t2 = np.concatenate([pre_t, tt[k]])
    p2 = np.concatenate([np.array(pre_p), pos[k]])
    q2 = np.concatenate([np.array(pre_q), q[k]])
    w2 = np.concatenate([np.array(pre_w), w[k]])
    r = G.evaluate(t2, p2, q2, w2, tm[km], cmd[km], None, a, b, wind, sag, mode, "none", t_land, None, sp=sp)
    nr = "NOT REACHED (exit at %.2f s, %s)" % (tl["exit_t_us"] * 1e-6, tl.get("exit_reason", "early exit"))   # PX4 clock
    out = {"early_exit": True, "window_s": [a, b], "window_rule": "item 1: [fault onset, exit + %.0f s], g3_checks limits unchanged" % TAIL_S,
           "exit_t_s": tl["exit_t_us"] * 1e-6, "exit_t_ulog_s": exit_s, "exit_reason": tl.get("exit_reason"), "mode": mode, "wind": wind, "sag": sag,
           "item1_loc": r["item1_loc"]}
    for i, nm in ((2, "item2_oscillation"), (3, "item3_steady_state"), (4, "item4_tracking"), (5, "item5_recovery")):
        out[nm] = nr
    out["items_not_reached"] = list(tl.get("items_not_reached") or ["item2_rate_hold", "item3_hold", "item4_tracking", "item5_recovery"])
    out["item1_pass"] = bool(r["item1_loc"]["pass"])
    out["pass"] = out["item1_pass"]   # items 2-5 are not reached: reported, not scored, never PASS
    out["result"] = "item 1 %s; items 2-5 %s" % ("PASS" if out["pass"] else "FAIL", nr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--run-json")
    ap.add_argument("--wind", action="store_true")
    ap.add_argument("--sag", action="store_true")
    ap.add_argument("--mode", choices=("position", "attitude"), default="position")
    ap.add_argument("--json")
    a, _ = ap.parse_known_args()
    rj = json.load(open(a.run_json)) if a.run_json else None
    if rj is None or not is_early_exit(rj):
        return G.main()   # default behaviour: g3_checks unchanged, same argv
    start_s = G.ulog_start_s(a.log)
    lo, hi = window(rj, start_s)
    tt, pos, q, w, tm, cmd, _ref, _src, t_land, _nc = G.load(a.log, lo, hi)
    r = score(tt, pos, q, w, tm, cmd, rj, start_s, sp=G.load_setpoint_xy(a.log), wind=a.wind, sag=a.sag, mode=a.mode, t_land=t_land)
    r["log"] = a.log
    s = json.dumps(r, indent=1)
    if a.json:
        open(a.json, "w").write(s + "\n")
    print(s)
    return 0 if r["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

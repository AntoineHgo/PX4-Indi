#!/usr/bin/env python3
"""Per-run hole reporter (GATES.md G1 evidence limit 1): sim holes vs controller holes vs logger dropouts.

  python3 hole_report.py <run_dir | flight.ulg> [--out report.json]      exit 0 = PASS, 1 = FAIL, 2 = no usable data

Classes (a gap = interval between consecutive samples > 1.5 x the topic's own median period, after the first second):
  logger      gap overlapping a ULog dropout interval [t - duration, t] (+- 1 period). Counted from the dropout records;
              such gaps are not counted again as sim or controller.
  sim         gap in a simulator topic (sim_ground_truth, *_groundtruth, sensor_gyro) = physics steps not delivered.
  controller  gap in a controller-rate topic (vehicle_angular_velocity, vehicle_torque_setpoint, actuator_motors) or in an
              outer-loop topic (vehicle_local_position_setpoint) that no sim hole overlaps.
Nominal rate = the topic's median period (no hardcoded 800 Hz). Missing samples per gap = round(dt / median) - 1 minus the duplicate stamps (publish jitter) next to it, one per period; fraction =
missing / (missing + logged samples) over the analysed span. Max single hole = largest gap dt in ms.
Limits (G1.1): missing fraction sim <= 0.05 %, controller and logger <= 0.1 %; single hole excess over the topic's nominal period <= 10 ms (S88, see below).
Logger fraction = sum(dropout durations) / analysed span. The sim fraction uses the primary sim topic (first present of
sim_ground_truth, sensor_gyro); the class verdict is the worst over its topics.
S88 max-hole rule (T186): the single-hole check runs on the RAW timestamp gaps of each topic, before any duplicate-stamp
cancelling or merging, so a gap whose missing count a duplicate absorbed (e.g. k = 2 next to a dup) is still seen. It is per
topic and an EXCESS over that topic's nominal period (median of raw dt): a gap is a hole if (dt - median) > 10 ms
(LIM_HOLE_MS, the former flat limit, now applied as the excess limit). Reported max hole = largest raw dt (max_hole_ms) and
largest excess (max_excess_ms); the verdict uses the excess. Raw gaps are still excluded when a logger dropout explains them.
The count check (missing fraction, count cross-check) is unchanged.
Duplicate stamps (dt == 0 within 8 samples of a one-sample gap) are publisher jitter and cancel that gap. *_groundtruth
topics logged below the step rate are reported as class sim-info and excluded from the verdict when sim_ground_truth exists.
"""
import argparse
import json
import os
import sys

import numpy as np

SIM_TOPICS = ["sim_ground_truth", "vehicle_attitude_groundtruth", "vehicle_angular_velocity_groundtruth",
              "vehicle_local_position_groundtruth", "sensor_gyro"]
CTRL_TOPICS = ["vehicle_angular_velocity", "vehicle_torque_setpoint", "actuator_motors",
               "vehicle_local_position_setpoint"]
INDI_NAV_STATE = 23            # vehicle_status.nav_state of the INDI external mode (CLI --indi-nav-state)
INDI_TOPIC = "indi_control_status"   # module status topic: must be gap-free inside the INDI windows
STOCK_SETPOINT_TOPICS = ("vehicle_torque_setpoint", "vehicle_local_position_setpoint")   # silent while the stock chain is off
INDI_MIN_WIN_PERIODS = 3       # a window shorter than this many status periods is skipped (and reported); longer ones need samples
# Start-up allowance at window start only: indi_control_status is first published on mode entry (no samples before it in the real logs),
# and the first logged sample came 41 ms (S287) and 171 ms (S289 probe) after entry, so 250 ms; the window end gets none.
INDI_START_US = 250_000
INDI_EDGE_US = 100_000         # a stock-topic gap is excluded if it lies inside a window widened by this much
LIM_FRAC = {"sim": 5e-4, "controller": 1e-3, "logger": 1e-3}
LIM_HOLE_MS = 10.0
GAP_FACTOR = 1.5
SKIP_US = 1_000_000
DUP_NOISE = LIM_FRAC["controller"]   # tolerated unpaired duplicate stamps per duplicate stamp (count cross-check)
DUP_WINDOW = 8   # samples: a duplicate stamp cancels a one-sample gap this close (logger/publisher jitter)


def find_gaps(ts, t_min):
    """-> (gaps [(t_start, dt, missing_samples)], median_period_us, n_samples) on samples >= t_min."""
    ts = np.sort(np.asarray(ts, dtype=np.int64))
    ts = ts[ts >= t_min]
    if ts.size < 3:
        return [], float("nan"), int(ts.size)
    dt = np.diff(ts)
    med = float(np.median(dt))
    gi = np.flatnonzero(dt > GAP_FACTOR * med)
    zl = np.flatnonzero(dt == 0).tolist()
    used = set()
    keep = []
    for i in gi.tolist():   # each duplicate stamp (dt == 0) near a gap is publish-time jitter and absorbs one missing period of it
        k = int(round(dt[i] / med))
        miss = max(k - 1, 0)
        while miss > 0:
            # earliest unused duplicate inside the window: with equal windows this maximises the number of gap/duplicate pairs
            j = next((q for q in zl if q not in used and q >= i - DUP_WINDOW), None)
            if j is not None and j > i + DUP_WINDOW:
                j = None
            if j is None:
                break
            used.add(j)
            miss -= 1
        if miss > 0 or dt[i] > 2.0 * med + 1:   # a gap longer than 2 periods stays listed (10 ms limit) even if its count is absorbed
            keep.append((int(ts[i]), int(dt[i]), miss))
    return keep, med, int(ts.size)


def raw_gaps(ts, t_min):
    """Raw gaps (t_start, dt) with dt > GAP_FACTOR x median, from the sorted timestamps with NO duplicate cancelling."""
    ts = np.sort(np.asarray(ts, dtype=np.int64))
    ts = ts[ts >= t_min]
    if ts.size < 3:
        return []
    dt = np.diff(ts)
    med = float(np.median(dt))
    # also list any gap whose excess over the nominal period reaches the limit, so slow topics (< 50 Hz) are covered (T188)
    sel = (dt > GAP_FACTOR * med) | (dt - med > LIM_HOLE_MS * 1000.0)
    return [(int(ts[i]), int(dt[i])) for i in np.flatnonzero(sel).tolist()]


def count_missing(ts, t_min):
    """Count-based missing samples: round(span / mean non-gap step) + 1 - n (all samples >= t_min, duplicate stamps counted as samples,
    because a publisher-jitter duplicate replaces a stamp without losing a sample). Independent of the gap/dup-cancel logic."""
    ts = np.sort(np.asarray(ts, dtype=np.int64))
    ts = ts[ts >= t_min]
    if ts.size < 3:
        return 0
    d = np.diff(ts)
    med = float(np.median(d))
    ok = d[(d > 0) & (d <= GAP_FACTOR * med)]   # mean of the non-gap steps: the median of a quantised-grid period is biased (A-63)
    per = float(ok.mean()) if ok.size else med
    return int(round((ts[-1] - ts[0]) / per) + 1 - ts.size)


def _overlaps(t, dt, intervals, pad):
    return any(t - pad <= hi and t + dt + pad >= lo for lo, hi in intervals)


def _stats(gaps, med, n, span_us, cls, raw):
    """raw: raw (t, dt) gaps held to the limit (not logger-explained; controller keeps those a sim hole explains too).
    A hole = (dt - median) > LIM_HOLE_MS, independent of the duplicate-cancelled `gaps` used for the count."""
    missing = sum(m for _, _, m in gaps)
    frac = missing / (missing + n) if n else float("nan")
    mx = max((dt for _, dt in raw), default=0.0) / 1000.0
    exc = max((dt - med for _, dt in raw), default=0.0) / 1000.0
    ok = cls == "sim-info" or (frac <= LIM_FRAC[cls] and exc <= LIM_HOLE_MS)
    return {"class": cls, "count": len(gaps), "missing": missing, "samples": n, "median_ms": med / 1000.0,
            "rate_hz": 1e6 / med, "missing_frac": frac, "max_hole_ms": mx, "max_excess_ms": max(exc, 0.0), "pass": bool(ok)}


ARMING_STATE_ARMED = 2   # vehicle_status.arming_state ARMING_STATE_ARMED


def indi_windows(status_ts, nav_state, target, t_end, arming_state=None):
    """[(lo, hi)] intervals where vehicle_status.nav_state == target AND the vehicle is armed (a state holds until the next
    status sample). A-64: after an RTL landing commander sets nav_state back to the external mode at disarm; the module is idle
    there, so disarmed time is no INDI window. arming_state None = no arming gate (old behaviour)."""
    ts = np.asarray(status_ts, dtype=np.int64)
    ns = np.asarray(nav_state).astype(np.int64)   # ULog nav_state / arming_state are uint8: numpy >= 2 refuses np.where(.., uint8, -1)
    if arming_state is not None:
        ns = np.where(np.asarray(arming_state) == ARMING_STATE_ARMED, ns, -1)
    o = np.argsort(ts, kind="stable")
    ts, ns = ts[o], ns[o]
    out, lo = [], None
    for i in range(ts.size):
        if ns[i] == target and lo is None:
            lo = int(ts[i])
        elif ns[i] != target and lo is not None:
            out.append((lo, int(ts[i])))
            lo = None
    if lo is not None:
        out.append((lo, max(int(t_end), lo)))
    return out


def _inside(t, dt, windows, pad):
    return any(t >= lo - pad and t + dt <= hi + pad for lo, hi in windows)


def analyse(topics, t_start, t_end, dropouts=(), indi_win=()):
    """topics {name: timestamps_us}; dropouts [(t_us, duration_ms)]; indi_win [(lo_us, hi_us)] windows in the INDI mode
    (default none = unchanged behaviour). Returns the report dict (no I/O)."""
    t_min = t_start + SKIP_US
    win = [(max(lo, t_min), hi) for lo, hi in indi_win if hi > t_min]
    span = max(t_end - t_min, 1)
    drop_iv = [(t - d * 1000.0, float(t)) for t, d in dropouts if t >= t_min]
    rows, classes = [], {"sim": [], "controller": [], "logger": []}
    sim_iv, sim_primary = [], None
    for name in SIM_TOPICS:
        # *_groundtruth topics are logged below the step rate in some runs (rate-limited logging, not sim holes):
        # with sim_ground_truth present they are shown as class "sim-info" and excluded from the verdict.
        info = name.endswith("_groundtruth") and "sim_ground_truth" in topics
        if name in topics:
            gaps, med, n = find_gaps(topics[name], t_min)
            if not np.isfinite(med):
                continue
            pad = med
            s = [g for g in gaps if not _overlaps(g[0], g[1], drop_iv, pad)]
            rw = [g for g in raw_gaps(topics[name], t_min) if not _overlaps(g[0], g[1], drop_iv, pad)]
            r = _stats(s, med, n, span, "sim", rw)
            if info:
                r["class"] = "sim-info"
            else:
                sim_iv += [(t, t + dt) for t, dt, _ in s]
            r["topic"] = name
            rows.append(r)
            if sim_primary is None and name in ("sim_ground_truth", "sensor_gyro"):
                sim_primary = med
    for name in CTRL_TOPICS:
        if name in topics:
            gaps, med, n = find_gaps(topics[name], t_min)
            if not np.isfinite(med):
                continue
            pad = max(med, 1250.0)
            nl = [g for g in gaps if not _overlaps(g[0], g[1], drop_iv, pad)]   # not logger-explained
            c = [g for g in nl if not _overlaps(g[0], g[1], sim_iv, pad)]
            rw = [g for g in raw_gaps(topics[name], t_min) if not _overlaps(g[0], g[1], drop_iv, pad)]
            if win and name in STOCK_SETPOINT_TOPICS:   # stock chain legitimately silent in the INDI mode: drop gaps inside windows
                ex = [g for g in nl if _inside(g[0], g[1], win, INDI_EDGE_US)]
                nl = [g for g in nl if g not in ex]
                c = [g for g in c if g not in ex]
                rw = [g for g in rw if not _inside(g[0], g[1], win, INDI_EDGE_US)]
            r = _stats(c, med, n, span, "controller", rw)   # excess limit holds even if a sim hole explains the gap
            # count cross-check: gap-based missing (all non-logger gaps) vs round(span/median)+1-n; > tolerance (1 + DUP_NOISE x duplicate stamps) apart = not PASS
            gm = sum(m for _, _, m in nl)
            lg = [g for g in gaps if g not in nl]   # logger-explained gaps are not in gm, so remove them from the count basis
            cm = count_missing(topics[name], t_min) - sum(m for _, _, m in lg)   # excluded INDI-window gaps are in lg too
            r["missing_count_based"] = cm
            # tolerance: 1 (rounding of span/median) + DUP_NOISE * (number of duplicate stamps). A duplicate stamp that no gap
            # within DUP_WINDOW can absorb moves gap-based missing above count-based missing by exactly 1 each (gm - cm = unpaired
            # duplicates); on healthy 800 Hz flights that is ~0.07 % of the dups. DUP_NOISE equals the controller missing limit.
            tsr = np.asarray(topics[name], dtype=np.int64)
            nd = int(np.count_nonzero(np.diff(np.sort(tsr[tsr >= t_min])) == 0))
            tol = 1 + int(DUP_NOISE * nd)
            r["count_tol"] = tol
            r["count_disagree"] = abs(cm - gm) > tol
            if r["count_disagree"]:
                r["pass"] = False
            r["topic"] = name
            if win and name in STOCK_SETPOINT_TOPICS:
                r["excluded_s"] = sum(hi - lo for lo, hi in win) / 1e6
            rows.append(r)
    if win:   # INDI mode: the module status topic must be gap-free inside the windows
        gaps, raw, skipped, n = [], [], [], 0
        ts_all = np.sort(np.asarray(topics.get(INDI_TOPIC, []), dtype=np.int64))
        segs = [ts_all[(ts_all >= lo) & (ts_all <= hi)] for lo, hi in win]
        meds = [m for m in (find_gaps(sg, lo)[1] for sg, (lo, _) in zip(segs, win)) if np.isfinite(m)]
        ref = float(np.median(meds)) if meds else float("nan")   # expected period: pooled over the windows that have >= 3 samples
        if np.isfinite(ref):
            for seg, (lo, hi) in zip(segs, win):
                if hi - lo < INDI_MIN_WIN_PERIODS * ref:   # too short to judge: skipped, but reported
                    skipped.append((lo, hi))
                    continue
                g, _, _ = find_gaps(seg, lo)
                rw = raw_gaps(seg, lo)
                n += int(seg.size)
                edges = [(lo, int(seg[0] - lo)), (int(seg[-1]), int(hi - seg[-1]))] if seg.size else [(lo, int(hi - lo))]
                for t, d in edges:   # silence at the window edges (module dead mid-mode / late) is a gap too
                    if d > GAP_FACTOR * ref + INDI_START_US * (t == lo):
                        g.append((t, d, max(int(round(d / ref)) - 1, 1)))
                        rw.append((t, d))
                gaps += [x for x in g if not _overlaps(x[0], x[1], drop_iv, ref)]
                raw += [x for x in rw if not _overlaps(x[0], x[1], drop_iv, ref)]
        if np.isfinite(ref) and n:
            r = _stats(gaps, ref, n, span, "controller", raw)
        elif np.isfinite(ref):   # every window too short to judge: nothing was checked, not PASS
            r = _stats([], ref, 0, span, "controller", [])
            r["pass"] = False
        else:   # absent or too few samples to know the period: not assessable inside the mode, so not PASS
            r = {"class": "controller", "count": 1, "missing": 0, "samples": 0, "median_ms": float("nan"), "rate_hz": float("nan"),
                 "missing_frac": float("nan"), "max_hole_ms": 0.0, "max_excess_ms": 0.0, "pass": False}
        if skipped:
            r["skipped_short_windows"] = len(skipped)
        r["topic"] = INDI_TOPIC
        r["window_only"] = True
        rows.append(r)
    out = {"span_s": span / 1e6, "topics": rows, "classes": {}}
    for cls in ("sim", "controller"):
        rs = [r for r in rows if r["class"] == cls]
        if cls == "sim" and sim_primary is not None:   # one count basis for sim: the primary topic's row
            prim = [r for r in rs if r["topic"] in ("sim_ground_truth", "sensor_gyro")][:1]
            rs_frac = prim
        else:
            rs_frac = rs
        out["classes"][cls] = {
            "count": max((r["count"] for r in rs), default=0),   # a hole seen in several topics counts once
            "missing_frac": max((r["missing_frac"] for r in rs_frac), default=float("nan")),
            "max_hole_ms": max((r["max_hole_ms"] for r in rs), default=0.0),
            "max_excess_ms": max((r["max_excess_ms"] for r in rs), default=0.0),
            "pass": all(r["pass"] for r in rs) if rs else None,
            "limit_frac": LIM_FRAC[cls], "present": bool(rs)}
    if sim_primary is None:   # decimated *_groundtruth topics cannot detect sim holes: refuse to pass silently
        out["classes"]["sim"].update({"pass": False, "present": True, "assessable": False,
                                      "verdict": "sim: not assessable (no sim_ground_truth or sensor_gyro in the log)"})
    dur = sum(d for t, d in dropouts if t >= t_min)
    mxd = max((d for t, d in dropouts if t >= t_min), default=0.0)
    lf = dur * 1000.0 / span
    out["classes"]["logger"] = {
        "count": sum(1 for t, _ in dropouts if t >= t_min), "missing_frac": lf, "max_hole_ms": mxd, "max_excess_ms": mxd,
        "pass": bool(lf <= LIM_FRAC["logger"] and mxd <= LIM_HOLE_MS), "limit_frac": LIM_FRAC["logger"], "present": True}
    if win:
        out["indi_windows"] = {"count": len(win), "duration_s": sum(hi - lo for lo, hi in win) / 1e6,
                               "excluded_topics": [t for t in STOCK_SETPOINT_TOPICS if t in topics], "checked_topic": INDI_TOPIC}
    out["pass"] = all(c["pass"] for c in out["classes"].values() if c["pass"] is not None)
    out["limits"] = {"frac": LIM_FRAC, "single_hole_ms": LIM_HOLE_MS}
    return out


def load_ulog(path):
    return load_ulog_ex(path)[:4]


def load_ulog_ex(path, nav_state=INDI_NAV_STATE):
    """-> topics, t_start, t_end, dropouts, indi_windows (nav_state None = no window detection)."""
    from pyulog import ULog
    u = ULog(path)
    topics, win = {}, []
    for d in u.data_list:
        if d.multi_id == 0 and d.name in SIM_TOPICS + CTRL_TOPICS + ([INDI_TOPIC] if nav_state is not None else []):
            topics[d.name] = np.asarray(d.data["timestamp"], dtype=np.int64)
        if d.multi_id == 0 and d.name == "vehicle_status" and nav_state is not None:
            win = indi_windows(d.data["timestamp"], d.data["nav_state"], nav_state, int(u.last_timestamp), d.data["arming_state"])
    t_end = max((int(v[-1]) for k, v in topics.items() if len(v) and k != INDI_TOPIC), default=int(u.last_timestamp))
    drops = [(int(d.timestamp), float(d.duration)) for d in getattr(u, "dropouts", [])]
    return topics, int(u.start_timestamp), t_end, drops, win


def fmt(rep, label):
    L = [f"hole report: {label}  (span {rep['span_s']:.1f} s after the first second)"]
    L.append(f"{"topic":38s}{'class':11s}{'rate Hz':>8s}{'holes':>6s}{'miss':>6s}{'miss %':>9s}{'max ms':>8s}{'exc ms':>8s}  verdict")
    for r in rep["topics"]:
        L.append(f"{r['topic']:38s}{r['class']:11s}{r['rate_hz']:8.1f}{r['count']:6d}{r['missing']:6d}"
                 f"{100 * r['missing_frac']:9.4f}{r['max_hole_ms']:8.2f}{r['max_excess_ms']:8.2f}  {'info' if r['class'] == 'sim-info' else ('PASS' if r['pass'] else 'FAIL')}"
                 + (f" (count-disagree: count-based missing {r['missing_count_based']})" if r.get("count_disagree") else ""))
    for k, c in rep["classes"].items():
        v = "n/a (topics absent)" if c["pass"] is None else ("PASS" if c["pass"] else "FAIL")
        if c.get("assessable") is False:
            v = "FAIL " + c["verdict"]
        L.append(f"CLASS {k:10s} holes {c['count']:4d}  missing {100 * c['missing_frac']:.4f} % (limit "
                 f"{100 * c['limit_frac']:.2f} %)  max {c['max_hole_ms']:.2f} ms, excess {c['max_excess_ms']:.2f} ms (limit 10 excess)  {v}")
    if "indi_windows" in rep:
        w = rep["indi_windows"]
        L.append(f"INDI mode: {w['count']} window(s), {w['duration_s']:.1f} s; excluded from the scan: {', '.join(w['excluded_topics'])}; "
                 f"checked inside the windows: {w['checked_topic']}")
    L.append("OVERALL " + ("PASS" if rep["pass"] else "FAIL"))
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", help="run directory (with flight.ulg) or a .ulg file")
    ap.add_argument("--out", help="JSON report path")
    ap.add_argument("--indi-nav-state", type=int, default=INDI_NAV_STATE,
                    help="vehicle_status.nav_state of the INDI mode (default %(default)s); -1 = no window detection")
    a = ap.parse_args()
    p = os.path.join(a.path, "flight.ulg") if os.path.isdir(a.path) else a.path
    topics, t0, t1, drops, win = load_ulog_ex(p, None if a.indi_nav_state < 0 else a.indi_nav_state)
    if not topics:
        print("no known topics in", p)
        return 2
    rep = analyse(topics, t0, t1, drops, win)
    rep["source"] = p
    if os.path.isdir(a.path) and os.path.exists(os.path.join(a.path, "run.json")):
        try:
            rj = json.load(open(os.path.join(a.path, "run.json")))
            rep["run_json_keys"] = sorted(rj)[:20]
        except Exception:
            pass
    print(fmt(rep, p))
    if a.out:
        json.dump(rep, open(a.out, "w"), indent=1)
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

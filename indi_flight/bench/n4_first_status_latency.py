#!/usr/bin/env python3
"""First indi_control_status latency after each nav_state 23 (INDI mode) entry edge.

Usage: n4_first_status_latency.py LABEL=PATH.ulg [LABEL=PATH.ulg ...]
Prints one markdown row per entry edge plus a summary line per set.
Read-only: uses pyulog only.
"""
import sys

NAV_INDI = 23
WINDOW_US = 1_000_000


def entry_edges(vs_t, vs_nav):
    """Timestamps (us) where nav_state becomes NAV_INDI from another state."""
    edges = []
    prev = None
    for t, n in zip(vs_t, vs_nav):
        if n == NAV_INDI and prev != NAV_INDI:
            edges.append(t)
        prev = n
    return edges


def cell_metrics(edge_t, status_t):
    """Latency to first status sample after edge, and max sample gap in [edge, edge+1 s]."""
    after = [t for t in status_t if t >= edge_t]
    if not after:
        return None, None, 0
    first = after[0]
    latency_ms = (first - edge_t) / 1000.0
    inwin = [t for t in after if t <= edge_t + WINDOW_US]
    max_gap = 0.0
    for a, b in zip(inwin, inwin[1:]):
        max_gap = max(max_gap, (b - a) / 1000.0)
    return latency_ms, max_gap, len(inwin)


def load(path):
    from pyulog import ULog
    u = ULog(path, message_name_filter_list=["vehicle_status", "indi_control_status"])
    vs = st = None
    for d in u.data_list:
        if d.name == "vehicle_status":
            vs = d.data
        elif d.name == "indi_control_status":
            st = d.data
    if vs is None or st is None:
        raise SystemExit(f"{path}: missing vehicle_status or indi_control_status")
    return [int(x) for x in vs["timestamp"]], [int(x) for x in vs["nav_state"]], [int(x) for x in st["timestamp"]]


def main(argv):
    rows = []
    for arg in argv:
        label, path = arg.split("=", 1)
        vs_t, vs_nav, st_t = load(path)
        edges = entry_edges(vs_t, vs_nav)
        for i, e in enumerate(edges):
            lat, gap, n = cell_metrics(e, st_t)
            rows.append((label, i, e / 1e6, lat, gap, n))
    for label, i, e, lat, gap, n in rows:
        print(f"| {label} | {i} | {e:.5f} | {lat:.1f} | {gap:.1f} | {n} |")
    lats = sorted(r[3] for r in rows if r[3] is not None)
    if lats:
        med = lats[len(lats) // 2] if len(lats) % 2 else (lats[len(lats)//2 - 1] + lats[len(lats)//2]) / 2
        print(f"# edges={len(rows)} max={lats[-1]:.1f} median={med:.1f} over250={sum(1 for x in lats if x > 250)}")


if __name__ == "__main__":
    main(sys.argv[1:])

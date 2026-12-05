"""S340: list raw timestamp gaps > 5 ms per topic and flag those inside a scorer analysis window.
usage: s340_holes.py ULG WIN_LO WIN_HI OUT_JSON   (window = scorer window_s, on the absolute ULog timestamp base).
Uses bench/hole_report.py (load_ulog_ex, raw_gaps) read-only; no leave-out re-score."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bench"))
import hole_report as H
ulg, lo, hi, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
topics, t_start, t_end, drops, win = H.load_ulog_ex(ulg)
rows, skipped = [], []
for name, ts in topics.items():
    for t, dt in H.raw_gaps(ts, t_start + H.SKIP_US):
        if dt > 5000:
            if name in ("vehicle_torque_setpoint", "vehicle_local_position_setpoint") and dt > 1e6:
                skipped.append({"topic": name, "t_s": t * 1e-6, "dt_ms": dt / 1000.0})  # stock-mode stretch (topic not published outside INDI mode)
                continue
            ts_s = t * 1e-6   # absolute ULog timestamp (the scorer window_s is on this time base)
            # gap spans [ts_s, ts_s + dt]; "inside" = overlaps the window
            rows.append({"topic": name, "t_s": round(ts_s, 4), "dt_ms": dt / 1000.0,
                         "inside_window": bool(ts_s + dt * 1e-6 >= lo and ts_s <= hi)})
rows.sort(key=lambda r: r["t_s"])
res = {"ulg": ulg, "window_s": [lo, hi], "gaps_gt_5ms": rows, "n_inside": sum(r["inside_window"] for r in rows),
       "skipped_mode_gaps_gt_1s": skipped, "logger_dropouts": [{"t_s": t * 1e-6, "ms": d} for t, d in drops]}
json.dump(res, open(out, "w"), indent=1)
print("holes >5ms: %d total, %d inside window [%.2f, %.2f]" % (len(rows), res["n_inside"], lo, hi))
for r in rows:
    if r["inside_window"]:
        print("  INSIDE %s t=%.3f s dt=%.2f ms" % (r["topic"], r["t_s"], r["dt_ms"]))

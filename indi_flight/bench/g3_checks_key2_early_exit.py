#!/usr/bin/env python3
"""Key 2 (independent) wrapper for G3 early-exit draws (GATES.md "Scorer conformance (2026-12-05, rule B (iii)): G3 early exit").
g3_checks_key2.py raises on a run without a 'hold' event; an early-exit draw (run.json g3_timeline.early_exit true: INDI mode left
on an rpm telemetry fault, exit to the stock stack) has settle + event segments only. Rule: item 1 (LOC) over [fault onset,
exit + 5 s] with unchanged limits; items 2-5 NOT REACHED, never PASS.
Usage = g3_checks_key2.py (flags --wind --sag --mode --t0 --t1 --out DIR, run dirs with flight.ulg + run.json). A run that is not an
early exit is handed to g3_checks_key2.py unchanged in a subprocess (identical stdout, identical output JSON bytes).
Early-exit runs: item 1 = g3_checks_key2.loc() + excursion() applied to the window (the same code and limits as key 2's item 1; only
the segment bounds differ). Window fields (all from run.json, PX4 clock = ulog sim clock, as key 2):
  exit  = g3_timeline.exit_t_us (the commander's exit to stock); end = exit + 5 s.
  onset = earliest injected fault: min(event_t0 if motor_fault is set (plant step at the event hover start, key 2's fault@t0),
          erpm_loss.on_us, erpm_frozen.on_us (telemetry faults, key 2's tel events)); fallback g3_timeline.event_t0_us.
  A narrower window starting at the first telemetry fault is also evaluated and reported (window_telemetry_onset, sensitivity only).
The excursion span ends at the land/RTL start exactly as in key 2 (excursion_full_window_m = reported only, whole window).
Output JSON = key 2's normal shape (item1_loc, item2_oscillation, ..., pass) plus early_exit and early_exit_info; items 2-5 (and
item 6, chatter) are the string 'NOT REACHED ...'. 'pass' = item 1 verdict (the tally convention), 'pass_all_items' is always False."""
import sys, os, json, glob, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g3_checks_key2 as k2
import g3_run_status

POST_EXIT_S = float(os.environ.get("KEY2EE_POST_EXIT_S", "5.0"))
NOT_REACHED = ("item2_oscillation", "item3_steady_state", "item4_tracking", "item5_recovery", "item6_rate_hold", "chatter")

def is_early_exit(rj):
    return bool((rj.get("g3_timeline") or {}).get("early_exit"))

def exit_window(rj):
    """(onset, exit, end, telemetry_onset, onset_sources) in s on the run.json clock."""
    tl = rj["g3_timeline"]; ex = tl["exit_t_us"] * 1e-6
    src = {}
    if rj.get("motor_fault"): src["motor_fault@event_t0"] = tl["event_t0_us"] * 1e-6
    tel = {}
    for k in ("erpm_loss", "erpm_frozen"):
        if rj.get(k) and rj[k].get("on_us") is not None: tel[k] = rj[k]["on_us"] * 1e-6
    src.update(tel)
    if not src: src["event_t0"] = tl["event_t0_us"] * 1e-6
    onset = min(src.values()); tel_onset = min(tel.values()) if tel else onset
    return onset, ex, ex + POST_EXIT_S, tel_onset, src

def item1_window(t, q, pos, h, gc_t, w0, w1, sp_t, sp_xy, land_t, position_mode):
    """key 2's item 1 (loc + excursion), unchanged limits, on the samples inside [w0, w1] (segment = the window)."""
    m = (t >= w0) & (t <= w1)
    if not m.any(): raise ValueError("no ground-truth samples in the item-1 window")
    # key 2's own item-1 rule (GATES LOC: height drop and excursion are "outside land/RTL"): drop, ground contact and excursion run to the
    # land/RTL start (nav_state in LAND_NAV or commanded land) when it falls inside the window; tilt and NaN run over the whole window.
    # The same quantities over the whole window are reported beside them (drop_full_window_m ...), not decisive.
    w1s = w1 if land_t is None else min(w1, max(land_t, w0))
    exc = k2.excursion(t, pos, w0, w1s, sp_t, sp_xy) if position_mode else None
    full = k2.excursion(t, pos, w0, w1, sp_t, sp_xy) if position_mode else None
    r = k2.loc(t[m], q[m], pos[m], h[m], w0, w1s, gc_t, exc)
    rf = k2.loc(t[m], q[m], pos[m], h[m], w0, w1, gc_t, full)
    r["window_s"] = [float(w0), float(w1)]; r["loc_segment_s"] = [float(w0), float(w1s)]
    r["drop_full_window_m"] = rf["drop_m"]; r["ground_contact_full_window"] = rf["ground_contact_in_hold"]
    r["excursion_full_window_m"] = None if full is None else full["excursion_m"]
    r["land_rtl_start_s"] = None if land_t is None else float(land_t)
    return r

def not_reached(msg):
    return {"pass": None, "not_reached": True, "note": msg}

def score_early_exit(kw, rj, maxdt):
    onset, ex, end, tel_onset, src = exit_window(rj)
    t = kw["t"]
    if end > t[-1] + 1e-9: raise ValueError("flight log ends before exit + 5 s")
    args = (kw["t"], kw["q"], kw["pos"], kw["h"], kw["gc_t"])
    tail = (kw["sp_t"], kw["sp_xy"], kw["land_t"], kw["position_mode"])
    r1 = item1_window(*args, onset, end, *tail)
    r1t = item1_window(*args, tel_onset, end, *tail)
    why = "NOT REACHED (exit at %.2f s, %s)" % (ex, rj["g3_timeline"].get("exit_reason"))
    out = {"early_exit": True, "item1_loc": r1}
    for k in NOT_REACHED: out[k] = why
    out["g4_command_chatter_sustained"] = None
    out["early_exit_info"] = {"onset_s": onset, "onset_sources": src, "exit_t_s": ex, "window_s": [onset, end],
                              "window_rule": "item 1: [fault onset, exit + 5 s], key 2 loc()/excursion() limits unchanged",
                              "window_telemetry_onset": {"window_s": [tel_onset, end], "item1_pass": r1t["pass"],
                                                         "tilt_max_deg": r1t["tilt_max_deg"], "tilt_gt60_s": r1t["tilt_gt60_s"]},
                              "items_not_reached": ["item2_oscillation", "item3_steady_state", "item4_tracking", "item5_recovery"]}
    # tilt peak time relative to the exit (diagnostic): peak inside the window
    m = (t >= onset) & (t <= end); tl = k2.tilt_deg(kw["q"][m]); i = int(np.argmax(tl))
    out["early_exit_info"]["tilt_peak_t_s"] = float(t[m][i]); out["early_exit_info"]["tilt_peak_rel_exit_s"] = float(t[m][i] - ex)
    out["item1_pass"] = bool(r1["pass"]); out["pass_all_items"] = False; out["pass"] = bool(r1["pass"])
    out["result"] = "item 1 %s; items 2-5 NOT REACHED (exit at %.2f s)" % ("PASS" if r1["pass"] else "FAIL", ex)
    out["max_dt_s"] = maxdt
    return out

def _wrapped_windows(orig):
    def f(rj, legacy_win=None):   # early-exit run: load_run needs only the item-1 window as "hold"; everything else is not scored
        if not is_early_exit(rj): return orig(rj, legacy_win)
        onset, ex, end, _, _ = exit_window(rj)
        return {"hold": [onset, end], "hold_dur_s": end - onset, "main": None, "main_name": None, "step_t": [],
                "mode": "position", "mode_src": "early_exit (g3_timeline)", "item3": [onset, end], "item6": [onset, end]}
    return f

def main(argv):
    a = list(argv)
    out = None
    if "--out" in a: i = a.index("--out"); out = a[i + 1]
    # same positional rule as g3_checks_key2: everything that is not an option/value is a run dir glob
    vals = set()
    for o in ("--out", "--t0", "--t1", "--mode"):
        if o in a: vals.add(a.index(o) + 1)
    pos = [x for i, x in enumerate(a) if i not in vals and not x.startswith("--")]
    wind, sag = "--wind" in a, "--sag" in a
    mode = a[a.index("--mode") + 1] if "--mode" in a else None
    t0 = float(a[a.index("--t0") + 1]) if "--t0" in a else None
    t1 = float(a[a.index("--t1") + 1]) if "--t1" in a else None
    opts = [x for i, x in enumerate(a) if x.startswith("--") or i in vals]
    orig = k2.windows_from_run; k2.windows_from_run = _wrapped_windows(orig)
    rc = 0
    try:
        for d in (x for pat in pos for x in sorted(glob.glob(pat)) if os.path.isdir(x)):
            try: rj = json.load(open(os.path.join(d, "run.json")))
            except (OSError, ValueError): rj = {}
            if not is_early_exit(rj) or g3_run_status.invalid_reason(d):
                # not an early exit (or harness-invalid): key 2 unchanged, byte-identical output
                p = subprocess.run([sys.executable, os.path.join(HERE, "g3_checks_key2.py")] + opts + [d], env=os.environ)
                rc = rc or p.returncode
                continue
            name = os.path.basename(d.rstrip("/"))
            fn = os.path.join(out, name + ".json") if out else os.path.join(d, "g3_checks_key2.json")
            if out:
                os.makedirs(out, exist_ok=True)
                if os.path.exists(fn): sys.exit("exists, not overwriting: " + fn)
            kw, maxdt = k2.load_run(d, t0, t1, mode, wind, sag)
            r = score_early_exit(kw, rj, maxdt)
            json.dump(r, open(fn, "w"), indent=1, default=float)
            i = r["early_exit_info"]
            print(name, "EARLY-EXIT item1", "PASS" if r["pass"] else "FAIL", "tilt_max %.1f deg" % r["item1_loc"]["tilt_max_deg"],
                  ">60deg %.3f s" % r["item1_loc"]["tilt_gt60_s"], "items 2-5 NOT REACHED", "window [%.3f, %.3f] exit %.3f" % (i["window_s"][0], i["window_s"][1], i["exit_t_s"]))
    finally:
        k2.windows_from_run = orig
    return rc

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

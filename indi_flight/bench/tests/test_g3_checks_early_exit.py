"""Self-test of bench/g3_checks_early_exit.py (rule B (iii)): early-exit timeline -> item 1 over [fault onset, exit + 5 s], items 2-5
NOT REACHED; a no-early-exit run.json is handed to g3_checks unchanged. Synthetic truth with a known answer.
Run: python3 indi_flight/bench/tests/test_g3_checks_early_exit.py   (or pytest where installed)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import g3_checks_early_exit as E

FS, START = 200.0, 5.0     # ulog start_timestamp [s]
ON, EXIT = 60.0, 61.0      # PX4 clock [s]


def rj(early=True):
    tl = {"early_exit": early, "exit_t_us": int(EXIT * 1e6), "exit_reason": "firmware left INDI mode on rpm telemetry fault",
          "event_t0_us": int(58e6), "items_not_reached": ["item2_rate_hold", "item3_hold", "item4_tracking", "item5_recovery"]}
    return {"g3_timeline": tl, "erpm_loss": {"on_us": int(ON * 1e6)}}


def make(tilt_before=0.0, tilt_after=0.0, t_end=75.0):
    t = np.arange(0, t_end - START, 1 / FS)               # ulog base; PX4 clock = t + START
    px = t + START
    h = np.clip(t - 1.0, 0.0, 5.0)
    pos = np.stack([np.zeros_like(t), np.zeros_like(t), -h], axis=1)
    th = np.zeros_like(t)
    th[(px > 52) & (px < 53)] = np.radians(tilt_before)   # before the fault onset
    th[(px > 63) & (px < 64)] = np.radians(tilt_after)    # inside the window (exit 61 + 5 s = 66)
    th[(px > 70) & (px < 71)] = np.radians(80.0)          # after the window: must not count
    q = np.stack([np.cos(th / 2), np.sin(th / 2), np.zeros_like(t), np.zeros_like(t)], axis=1)
    return t, pos, q, np.zeros((len(t), 3)), t, np.full((len(t), 4), 0.5)


def score(**kw):
    t, pos, q, w, tm, cmd = make(**kw)
    return E.score(t, pos, q, w, tm, cmd, rj(), START)


def test_window():
    a, b = E.window(rj(), START)
    assert (a, b) == (ON - START, EXIT + 5.0 - START)
    assert score(tilt_before=80.0)["item1_loc"]["pass"]          # LOC before the fault onset is outside the item 1 window
    assert score()["item1_loc"]["pass"] and score()["item1_loc"]["tilt_max_deg"] < 1.0   # 80 deg at 70 s is outside as well


def test_loc_inside_window_fails():
    r = score(tilt_after=80.0)
    assert not r["item1_loc"]["pass"] and not r["pass"]


def test_items_2_to_5_not_reached_never_pass():
    r = score()
    for k in ("item2_oscillation", "item3_steady_state", "item4_tracking", "item5_recovery"):
        assert isinstance(r[k], str) and r[k].startswith("NOT REACHED (exit at 61.00 s") and "PASS" not in r[k]
    assert r["pass"] and r["items_not_reached"] and "PASS" in r["result"] and "NOT REACHED" in r["result"]


def drop_case(offset_s, drop_m=3.0):
    """5 m hover, drop_m fall inside the window (onset 55 ulog s), truth grid shifted by offset_s against the onset."""
    t = np.arange(0.0, 70.0, 1 / FS) + offset_s
    h = np.clip(t - 1.0, 0.0, 5.0)
    h[t > 57.0] = 5.0 - drop_m
    pos = np.stack([np.zeros_like(t), np.zeros_like(t), -h], axis=1)
    q = np.tile([1.0, 0, 0, 0], (len(t), 1))
    return E.score(t, pos, q, np.zeros((len(t), 3)), t, np.full((len(t), 4), 0.5), rj(), START)


def test_drop_misaligned():
    for off in (0.0, 0.002, 0.004, 0.0037):
        r = drop_case(off)
        assert r["item1_loc"]["height_drop_m"] > 2.9 and not r["item1_loc"]["pass"] and not r["pass"], (off, r["item1_loc"])
    assert drop_case(0.002, 1.0)["item1_loc"]["pass"]     # 1 m drop is inside the limit


def test_normal_run_not_early():
    assert E.is_early_exit(rj(True)) and not E.is_early_exit(rj(False))
    assert not E.is_early_exit({"events": []}) and not E.is_early_exit({"g3_timeline": {}})


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)

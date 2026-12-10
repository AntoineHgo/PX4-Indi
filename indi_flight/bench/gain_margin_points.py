#!/usr/bin/env python3
"""Model margins at given gain sets (att P, Kp, Kv) -- same model as design/tuning/GAIN_DESIGN.md / gain_sweep_k85.csv.

L = F T, T = plant_T(inner=False, delay_s=8.7 ms), ACT_TC 0.033, rate K 8.5, margins K.margins on 0.02-30 Hz dense grid.
vel xover: |Kv/s T| = 1.  pos xover: |Kp/s Tv| = 1 with Tv = Lv/(1+Lv), Lv = Kv/s T.  att xover: |L_att| = 1, att PM from L_att.
z is not modelled.  Usage: gain_margin_points.py [--selftest] [ATT_P,KP,KV ...]
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g2accel_plant as P

K_RATE, ACT_TC, DELAY = 8.5, 0.033, 0.0087
DEFAULT = [(10, .6, 2.4), (8, .6, 2.4), (12, .6, 2.4), (10, .48, 2.4), (10, .72, 2.4), (10, .6, 1.92), (10, .6, 2.88)]


def _xover(f, mag):
    """first downward crossing of |.|=1, log-f interpolation"""
    lm = np.log(mag)
    for i in range(len(f) - 1):
        if lm[i] > 0 >= lm[i + 1]:
            s = lm[i] / (lm[i] - lm[i + 1])
            return float(np.exp(np.log(f[i]) + s * (np.log(f[i + 1]) - np.log(f[i]))))
    return float("nan")


def point(att_p, kp, kv):
    T = lambda w: P.plant_T(w, att_p, K_RATE, ACT_TC, inner=False, delay_s=DELAY)
    m = P.dense_margins(lambda w: P.outer_F(w, kp, kv) * T(w))
    f = np.geomspace(0.02, 30.0, 6000); w = 2 * np.pi * f
    Lv = kv / (1j * w) * T(w)
    vel = _xover(f, np.abs(Lv))
    pos = _xover(f, np.abs(kp / (1j * w) * Lv / (1 + Lv)))
    La = P.att_parts(w, att_p, K_RATE, ACT_TC)[0]
    ma = P.K.margins(f, La)
    att = _xover(f, np.abs(La))
    return dict(pm=m["pm"], gm=m["gm"], fc=m["fc"], vel=vel, pos=pos, att=att, vp=vel / pos, av=att / vel,
                att_pm=ma["pm"], att_gm=ma["gm"])


def selftest():
    import csv
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "tuning", "gain_sweep_k85.csv")
    rows = {(float(r["att_P"]), float(r["Kp"]), float(r["Kv"])): r for r in csv.DictReader(open(path))}
    ok = True
    for key in [(10, .6, 2.4), (8, .7, 2.2), (10, .9, 2.4)]:
        r = rows[key]; p = point(*key)
        d = abs(p["pm"] - float(r["PM_deg"]))
        print(f"selftest {key}: PM {p['pm']:.2f} vs csv {r['PM_deg']} (d {d:.2f}); GM {p['gm']:.2f} vs {r['GM_dB']}; fc {p['fc']:.3f} vs {r['fc_Hz']}; "
              f"vel {p['vel']:.3f} vs {r['vel_xover_Hz']}; pos {p['pos']:.3f} vs {r['pos_xover_Hz']}; att {p['att']:.3f} vs {r['att_xover_Hz']}")
        ok &= d <= 0.2
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("sets", nargs="*", help="ATT_P,KP,KV")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    sets = [tuple(float(x) for x in s.split(",")) for s in a.sets] or DEFAULT
    print("attP    Kp    Kv |  PM    GM dB  fc Hz | vel Hz pos Hz vel/pos att/vel | attPM attfc Hz attGM")
    for s in sets:
        p = point(*s)
        print(f"{s[0]:4g} {s[1]:5g} {s[2]:5g} | {p['pm']:5.1f} {p['gm']:6.1f} {p['fc']:6.3f} | {p['vel']:6.3f} {p['pos']:6.3f} {p['vp']:6.2f} {p['av']:6.2f} | "
              f"{p['att_pm']:5.1f} {p['att']:6.3f} {p['att_gm']:5.1f}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""S302 D-OWNER-Q43: jerk- and acceleration-limited velocity profile 0 -> V -> 0 (S-curve, constant-jerk segments) and the
G5.2 / G5.3M shaped setpoint rows built from it. Position is the exact integral of the shaped velocity.

If the displacement d is too short to reach V with the limits, the peak speed is reduced (no cruise phase) so that the
displacement stays exactly d (bisection on the peak speed; limits are never relaxed).

  python3 setpoint_shaping.py OUT_DIR     writes OUT_DIR/setpoints_g52_shaped.txt and setpoints_g53m_shaped.txt (+ prints sha256)
Row format (player schedule, times relative to the anchor): `<us> pva px py pz vx vy vz ax ay az`, position = offset from sp_hold.
"""
import hashlib
import math
import os
import sys

# stock values, D-OWNER-Q43
A_HOR, J_AUTO, A_UP, A_DOWN = 3.0, 4.0, 4.0, 3.0
FF = True  # S309: write the acceleration columns (ax ay az); set False to regenerate the S302 file


def _ramp_segments(vp, a_max, jerk):
    """Segments (duration, jerk) of one 0 -> vp ramp."""
    if vp >= a_max * a_max / jerk:
        tj = a_max / jerk
        ta = (vp - a_max * tj) / a_max
    else:
        tj, ta = math.sqrt(vp / jerk), 0.0
    return [(tj, jerk), (ta, 0.0), (tj, -jerk)]


def _segments(vp, tc, a_max, jerk):
    up = _ramp_segments(vp, a_max, jerk)
    down = [(t, -j) for t, j in up]
    return up + [(tc, 0.0)] + down


def _integrate(segs, t):
    a = v = p = 0.0
    for dur, j in segs:
        h = min(max(t, 0.0), dur)
        p += v * h + a * h * h / 2 + j * h ** 3 / 6
        v += a * h + j * h * h / 2
        a += j * h
        t -= h
        if t <= 0:
            break
    return a, v, p


class Profile:
    """S-curve 0 -> peak -> 0 with total displacement d (>0). peak <= V."""

    def __init__(self, d, V, a_max, jerk):
        self.d, self.V, self.a_max, self.jerk = d, V, a_max, jerk

        def dist(vp):
            return _integrate(_segments(vp, 0.0, a_max, jerk), 1e9)[2]

        if dist(V) <= d:
            self.vp, tc = V, (d - dist(V)) / V
        else:
            lo, hi = 0.0, V
            for _ in range(200):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if dist(mid) < d else (lo, mid)
            self.vp, tc = (lo + hi) / 2, 0.0
        self.segs = _segments(self.vp, tc, a_max, jerk)
        self.duration = sum(s[0] for s in self.segs)

    def at(self, t):
        """(accel, velocity, position) at time t; after the end: (0, 0, d)."""
        if t >= self.duration:
            return 0.0, 0.0, self.d
        return _integrate(self.segs, t)


def g52_rows(dt=0.1, t_stop=25.0):
    """G5.2: z up 1 m/s over 2 m starting 6 s, x 3 m/s over 3 m starting 16 s (entry-relative). NED: up = negative z."""
    pz = Profile(2.0, 1.0, A_UP, J_AUTO)
    px = Profile(3.0, 3.0, A_HOR, J_AUTO)
    tz0, tx0 = 6.0, 16.0
    rows, t = [], 1.0
    while t < t_stop - 0.9:
        az, vz, z = pz.at(t - tz0) if t >= tz0 else (0, 0, 0)
        ax, vx, x = px.at(t - tx0) if t >= tx0 else (0, 0, 0)
        # S309 D-OWNER-Q46: acceleration feed-forward = analytic derivative of the shaped velocity (FF=False: zeros, S302 file)
        ax, az = (ax, az) if FF else (0.0, 0.0)
        rows.append(f"{int(round(t * 1e6))} pva {x:.4f} 0 {-z:.4f} {vx:.4f} 0 {-vz:.4f} {ax:.4f} 0 {-az:.4f}")
        t = round(t + dt, 3)
    meta = {"z": {"t_on": tz0, "t_release": tz0 + pz.duration, "d_cmd": 2.0, "dir": [0, 0, -1], "peak": pz.vp},
            "x": {"t_on": tx0, "t_release": tx0 + px.duration, "d_cmd": 3.0, "dir": [1, 0, 0], "peak": px.vp}, "t_stop": t_stop}
    return rows, meta


def g53m_rows(dt=0.1, v=5.0, hold=3.0, t_first=1.0, wps=((20.0, 0.0), (20.0, 20.0), (0.0, 20.0), (0.0, 0.0))):
    """G5.3M: 20 m square legs, V 5 m/s, hold 3 s after each leg (as S300). Row position = offset from sp_hold (home = entry point)."""
    legs, tt, prev = [], t_first, (0.0, 0.0)
    for w in wps:
        dist = math.hypot(w[0] - prev[0], w[1] - prev[1])
        pr = Profile(dist, v, A_HOR, J_AUTO)
        legs.append(dict(wp=list(w), frm=list(prev), t0=tt, t1=tt + pr.duration, dist=dist, prof=pr,
                         dir=[(w[0] - prev[0]) / dist, (w[1] - prev[1]) / dist]))
        tt += pr.duration + hold
        prev = w
    t_stop = round(tt, 1)
    rows, t = [], t_first
    while t < t_stop - 0.1:
        p, vv, aa = [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]
        for L in legs:
            if t >= L["t0"]:
                a_l, s, x = L["prof"].at(t - L["t0"])
                aa = [L["dir"][i] * a_l if FF else 0.0 for i in range(2)]
                p = [L["frm"][i] + L["dir"][i] * x for i in range(2)]
                vv = [L["dir"][i] * s for i in range(2)]
        rows.append(f"{int(round(t * 1e6))} pva {p[0]:.4f} {p[1]:.4f} 0 {vv[0]:.4f} {vv[1]:.4f} 0 {aa[0]:.4f} {aa[1]:.4f} 0")
        t = round(t + dt, 3)
    meta = {"legs": [{k: L[k] for k in ("wp", "t0", "t1", "dist")} for L in legs], "t_stop": t_stop, "cruise_mps": v, "hold_s": hold}
    return rows, meta


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in (("g52", g52_rows), ("g53m", g53m_rows)):
        rows, meta = fn()
        txt = f"# S309 shaped setpoints with acceleration feed-forward {name} (D-OWNER-Q43/Q46), entry-relative times; {meta}\n" + "\n".join(rows) + "\n"
        path = os.path.join(out, f"setpoints_{name}_shaped.txt")
        open(path, "w").write(txt)
        print(path, hashlib.sha256(txt.encode()).hexdigest(), meta)

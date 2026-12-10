"""P8.4.b corner path (new: bench traj_pva has only lemniscate/circle/zmulti shapes; the G3 'corner' scenarios are parameter corners, not paths).
Square, side SIDE m, rest-to-rest trapezoid legs (vmax V, amax A) with 90 degree corners, LAPS laps, start at hold_pos, N then E then S then W,
constant altitude. ref(t) -> (pos_ned_offset, vel, acc), analytic, used by the driver (setpoint stream) and by track_metrics (reference)."""
import math
SIDE, V, A, LAPS = 10.0, 5.0, 4.0, 2
_ta = V / A
_da = 0.5 * A * _ta ** 2
if 2 * _da > SIDE:   # triangular profile
    _ta = math.sqrt(SIDE / A); V_PK = A * _ta; _tc = 0.0
else:
    V_PK = V; _tc = (SIDE - 2 * _da) / V
LEG_T = 2 * _ta + _tc
DUR = 4 * LAPS * LEG_T
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]   # N, E, S, W in (north, east)

def _leg(t):   # distance s, speed v, accel a along a leg at leg time t (0..LEG_T)
    if t < _ta: return 0.5 * A * t * t, A * t, A
    if t < _ta + _tc:
        return 0.5 * A * _ta ** 2 + V_PK * (t - _ta), V_PK, 0.0
    u = LEG_T - t
    return SIDE - 0.5 * A * u * u, A * u, -A

def ref(t):
    t = min(max(t, 0.0), DUR)
    k = min(int(t // LEG_T), 4 * LAPS - 1); tl = t - k * LEG_T
    s, v, a = _leg(tl)
    # corner position at start of leg k
    c = k % 4
    cx = cy = 0.0
    for i in range(c):
        cx += DIRS[i][0] * SIDE; cy += DIRS[i][1] * SIDE
    d = DIRS[c]
    return ([cx + d[0] * s, cy + d[1] * s, 0.0], [d[0] * v, d[1] * v, 0.0], [d[0] * a, d[1] * a, 0.0])

"""S293: run bench/disturbance.py (gust_x, air-relative drag wrench) with a different time shape, WITHOUT editing it:
ramp 0->steady over 2 s, steady 30 s, 1-cosine gust to peak over 1 s, ramp down to 0 over 2 s, calm. disturbance.py is imported and
its wind_speed is replaced in memory; everything else (drag law, CdA, wrench application) is the repo code."""
import math, sys
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import disturbance as d
def ws(t, steady=10.0, amp=5.0):
    if t < 0: return 0.0
    if t < 2: return steady * t / 2
    t -= 2
    if t < 30: return steady
    t -= 30
    if t < 1: return steady + amp * 0.5 * (1 - math.cos(2 * math.pi * t / 1))
    t -= 1
    if t < 2: return steady * (1 - t / 2)
    return 0.0
d.wind_speed = ws
sys.exit(d.main())

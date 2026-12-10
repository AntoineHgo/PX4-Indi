"""Q59 owner check: vel-step settle at 5/7/10 % bands and vx samples after the step.
usage: settle_bands.py LABEL=LOG.ulg ..."""
import sys; import numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import metrics
from pyulog import ULog
for lab, p in [(a.split('=')[0], a.split('=')[1]) for a in sys.argv[1:]]:
    gt, _ = metrics.truth_local_position(ULog(p)); t = gt["timestamp"]*1e-6; vx = gt["vx"]
    i0 = np.argmax(vx > 0.1); t00 = t[i0]; mm = (t >= t00-0.3) & (t <= t00+5); tt = t[mm]-t00; v = vx[mm]
    out = []
    for band in (0.05, 0.07, 0.10):
        bad = (np.abs(v-2) > band*2) & (tt > 0.3) & (tt < 4.8)
        out.append(f"{int(band*100)}%:{tt[np.where(bad)[0].max()]:.2f}s" if bad.any() else f"{int(band*100)}%:-")
    late = (tt > 1.5) & (tt < 4.8)
    print(lab, "OS %.1f%%" % ((v.max()-2)/2*100), *out, "mean|err| 1.5-4.8s %.3f m/s" % np.mean(np.abs(v[late]-2)))
    ip = np.argmax(v); print("   peak %.3f m/s at %.2fs;" % (v[ip], tt[ip]), " ".join("v(%.1f)=%.3f" % (x, v[np.argmin(abs(tt-x))]) for x in (0.4,0.5,0.6,0.7,0.8,0.9,1.0,1.2,1.5,2.0,3.0)))

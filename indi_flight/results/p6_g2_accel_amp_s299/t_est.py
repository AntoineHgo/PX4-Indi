"""Read-only wrapper: runs bench/g2_accel_cell.py main() unchanged and prints per-bin T_est, |a/c|, coherence (captured from loop_gain/frf_accel). Usage as the scorer."""
import sys, numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import g2_accel_cell as G
cap = {}
_fa = G.frf_accel
def fa(*a, **k):
    r = _fa(*a, **k); cap["f"], cap["gcd"], cap["gad"], cap["cc"], cap["ca"] = r; return r
G.frf_accel = fa
_lg = G.loop_gain
def lg(gcd, gad):  # gad here already has the logged-a filter divided out, as used for L and T_est
    cap["gcd"], cap["gad"] = gcd, gad; return _lg(gcd, gad)
G.loop_gain = lg
G.main(sys.argv[1:])
f, gcd, gad, cc, ca = (np.asarray(cap[k]) for k in ("f", "gcd", "gad", "cc", "ca"))
T = (gad - 1) / (gcd - 1); R = gad / gcd; coh = np.minimum(cc, ca)
print("f_hz |Test| |a/c| coh")
for i in range(len(f)):
    print(f"{f[i]:.2f} {abs(T[i]):.3f} {abs(R[i]):.3f} {coh[i]:.3f}")

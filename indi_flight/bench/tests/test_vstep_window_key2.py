"""Second-key self-test of the vel-step overshoot window (track_metrics.vstep_core / step_down_edge_s).
Independent known answer: 2nd-order step response, zeta 0.7 -> overshoot exp(-pi z/sqrt(1-z^2)) = 4.60 %.
Run: /usr/bin/python3 bench/tests/test_vstep_window_key2.py"""
import ast, os, numpy as np
src = open(os.path.join(os.path.dirname(__file__), "../../results/p82e3_training/track_metrics.py")).read()
tree = ast.parse(src)
keep = [n for n in tree.body if (isinstance(n, ast.Import) and n.names[0].name in ("sys", "json", "os", "numpy"))
        or (isinstance(n, ast.FunctionDef) and n.name in ("step_down_edge_s", "vstep_core"))]
ns = {}
exec(compile(ast.Module(body=keep, type_ignores=[]), "tm", "exec"), ns)
vstep_core, edge = ns["vstep_core"], ns["step_down_edge_s"]

ZETA, WN, STEP = 0.7, 9.0, 2.0
TRUE_OS = 100 * np.exp(-np.pi * ZETA / np.sqrt(1 - ZETA ** 2))  # 4.60 %
wd = WN * np.sqrt(1 - ZETA ** 2)
def up(e):
    e = np.maximum(e, 0)
    return STEP * (1 - np.exp(-ZETA * WN * e) * (np.cos(wd * e) + ZETA * WN / wd * np.sin(wd * e)))
t = np.arange(-1.0, 7.0, 0.004); T_UP, T_DN = 0.0, 4.75
v = np.where(t < T_DN, up(t - T_UP), 0.0)
e = t - T_DN; spike = (e >= 0) & (e < 0.4)
v = np.where(spike, STEP + 0.14 * np.sin(np.pi * e / 0.4) * 1.0, v)   # up to 2.14 m/s after the down edge
v = np.where(e >= 0.4, STEP * np.exp(-(e - 0.4) / 0.3), v)
t00 = t[np.argmax(v > 0.1)]
m = (t >= t00 - 0.3) & (t <= t00 + 5.0); tt = t[m] - t00; vv = v[m]
# setpoint stream, 30 ms: 0 -> 2 at T_UP, 2 -> 0 at T_DN
ts = np.arange(-1.0, 7.0, 0.03); vs = np.where((ts >= T_UP) & (ts < T_DN), STEP, 0.0)
t_end = edge(ts, vs, T_UP + 0.01, 99.0) - t00
old = vstep_core(tt, vv, 5.0, 4.8); new = vstep_core(tt, vv, t_end, t_end)
print("true %.2f %%  old %.2f %%  new %.2f %%  t_end %.3f s" % (TRUE_OS, old["overshoot_pct"], new["overshoot_pct"], t_end))
assert old["overshoot_pct"] > TRUE_OS + 1.5, old          # old window is inflated by the spike
assert abs(new["overshoot_pct"] - TRUE_OS) < 0.15, new     # new window returns the known overshoot
assert 4.7 < t_end < 4.8
print("settle new %.2f old %.2f" % (new["settle_s"], old["settle_s"])); assert new["settle_s"] < 1.5
assert edge(ts[ts < 4.0], vs[ts < 4.0], 0.01, 99.0) == 99.0   # no step-down in log -> fallback
# step-down before settle: window shrinks, peak still within window, no crash
tt2 = tt[tt < 0.8]; r = vstep_core(tt2, vv[tt < 0.8], 0.8, 0.8); assert np.isfinite(r["overshoot_pct"])
# negative step: documented limitation (edge uses nanmax): returns an edge right after the step
assert edge(ts, -vs, 0.01, 99.0) < 0.1   # wrong edge (immediately), see MD MINOR
print("PASS")

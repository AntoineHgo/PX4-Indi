#!/usr/bin/env python3
"""Linear model of the STOCK PX4 PID cascade (rate, attitude, velocity, position; xy and z) for gain design (P8.3.b).  Analysis only.

Structure read from src/modules/mc_pos_control/PositionControl/PositionControl.cpp, mc_att_control (AttitudeControl.cpp) and
src/lib/rate_control/rate_control.cpp.  Small-angle hover, one horizontal axis, all gains in their parameter units.

  xy  pos error --MPC_XY_P--> vel_sp --(Kv + Ki/s + Kd s Fd)(vel_sp - v)--> acc_sp --(theta_c = acc_sp/g)--> attitude P (MC_ROLL_P)
      --> rate_sp --> rate PID (K (P + I/s - D s)) --> torque --> motor lag + delay --> G1 --> rate --> angle --> a = g theta --> v --> p
      Kv = MPC_XY_VEL_P_ACC, Ki = MPC_XY_VEL_I_ACC, Kd = MPC_XY_VEL_D_ACC on the velocity derivative low-passed at MPC_VELD_LP (first
      order, as margins_models.outer_factor); the vehicle acceleration x = pitch axis, y = roll axis.
  z   pos error --MPC_Z_P--> vel_sp --(Kv + Ki/s + Kd s Fd)--> acc_sp --(thrust = acc hover/g - hover)--> motor lag + delay --> mass
      (a_z = g thrust/hover_true; plant gain MPC_THR_HOVER / true hover, 1 when the hover thrust is right) --> v --> p.  No tilt lag.

Loop breaks (L = -(returned/injected), same sign convention and margin routine as the scorer: g2_key2_outer_s164.margins):
  rate      torque setpoint                 margins_models.L_pid (sampled 800 Hz PID, gyro/D filters, motor lag, delay)
  attitude  rate setpoint                   margins_models.L_att_pid (att P x closed rate loop x angle integrator)
  xyvel     acceleration setpoint           (Kv + Ki/s + Kd s Fd) T_theta(s) e^(-s d_est) / s,  T_theta = L_att/(1 + L_att)
  xypos     velocity setpoint               (Kp/s) Lv/(1 + Lv)
  xyacc     acceleration setpoint, position loop closed (the loop the INDI G2.ACCEL scorer measures)   Lv (1 + Kp/s)
  zvel      acceleration setpoint           (Kv + Ki/s + Kd s Fd) e^(-s d_est)/((1 + s tau) s)
  zpos      velocity setpoint               (Kp/s) Lv/(1 + Lv)
  zacc      as xyacc for z
Plant values are the quad5in ones used by the INDI design (GAIN_DESIGN.md / G2ACCEL_PM.md / bench/params/quad5in_indi_g1.params):
G1_R 1757, G1_P 1640 rad/s2 per unit torque (inertia and arm are inside G1), motor lag 0.033 s (ACT_TC), estimator/sample lag 8.7 ms
(G2ACCEL_PM.md F lag), 800 Hz sampled rate loop, gyro 40 Hz / D 20 Hz filters (margins_models.PID_DEF).  Mass cancels in xy (a = g theta)
and in z (hover thrust scaling).  Not modelled: drag, EKF velocity lag beyond the 8.7 ms, saturation, integrator anti-windup.

Usage:
  pid_outer_model.py [--params FILE] [--axis roll|pitch|both]          margins and separations at the given gains (default: stock)
  pid_outer_model.py --validate                                         rate loop model vs measured PID break points
  pid_outer_model.py --sweep xy|z|all --out CSV [--grid NAME=a,b,c ...] [--params FILE]
  pid_outer_model.py --select CSV                                       best (highest position bandwidth) row meeting the targets
"""
import argparse
import csv
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g2_key2_outer_s164 as K  # noqa: E402  (scorer margin routine)
import margins_models as MM  # noqa: E402  (sampled PID rate loop and attitude path)

GRAV = 9.80665
FS = 800.0

# airframe 4040_gz_quad5in as flown by the PID reference (att P 8, hand-scaled rate gains) + stock MPC gains
DEFAULTS = dict(
    MC_ROLL_P=8.0, MC_PITCH_P=8.0,
    MC_ROLLRATE_K=1.0, MC_ROLLRATE_P=0.03, MC_ROLLRATE_I=0.06, MC_ROLLRATE_D=0.0006,
    MC_PITCHRATE_K=1.0, MC_PITCHRATE_P=0.03, MC_PITCHRATE_I=0.06, MC_PITCHRATE_D=0.0006,
    MPC_XY_P=0.95, MPC_XY_VEL_P_ACC=1.8, MPC_XY_VEL_I_ACC=0.4, MPC_XY_VEL_D_ACC=0.2,
    MPC_Z_P=1.0, MPC_Z_VEL_P_ACC=4.0, MPC_Z_VEL_I_ACC=2.0, MPC_Z_VEL_D_ACC=0.0,
    MPC_VELD_LP=5.0, MPC_THR_HOVER=0.137,
)
PLANT = dict(G1_ROLL=1757.0, G1_PITCH=1640.0, TAU_R=0.033, EST_DELAY=0.0087, RATE_LAT_S=0.0, HOVER_TRUE=None)
TARGETS = dict(pm=45.0, gm=6.0, sep=3.0)


# ------------------------------------------------------------------------------------------------- parameters
def read_params(path):
    """bench/params format: 'NAME value' per line ('#' comments, optional leading 'param set')."""
    d = {}
    for ln in open(path):
        ln = ln.split("#", 1)[0]
        m = re.match(r"\s*(?:param\s+set(?:-default)?\s+)?([A-Z][A-Z0-9_]+)[\s,=:]+([-+0-9.eE]+)\s*$", ln)
        if m:
            d[m.group(1)] = float(m.group(2))
    return d


def get_params(path=None, **over):
    p = dict(DEFAULTS)
    if path:
        p.update(read_params(path))
    p.update(over)
    return p


# ------------------------------------------------------------------------------------------------- loops
def _axis_gains(p, axis, plant):
    a = axis.upper()
    k = p["MC_%sRATE_K" % a]
    return dict(Kp=k * p["MC_%sRATE_P" % a], Ki=k * p["MC_%sRATE_I" % a], Kd=k * p["MC_%sRATE_D" % a],
                G1=plant["G1_" + a], tau_r=plant["TAU_R"], lat_s=plant["RATE_LAT_S"]), p["MC_%s_P" % a]


def L_rate(w, p, axis, plant=PLANT):
    g, _ = _axis_gains(p, axis, plant)
    return MM.L_pid(w, FS, **g)


def L_att(w, p, axis, plant=PLANT):
    g, att_p = _axis_gains(p, axis, plant)
    return MM.L_att_pid(w, FS, att_p=att_p, **g)


def vel_ctrl(w, kv, ki, kd, fd):
    """(Kv + Ki/s + Kd s Fd(s)), Fd first-order low pass at fd Hz."""
    s = 1j * np.asarray(w, float)
    return kv + ki / s + kd * s / (1.0 + s / (2 * np.pi * fd))


def L_xyvel(w, p, axis, plant=PLANT):
    w = np.asarray(w, float)
    La = L_att(w, p, axis, plant)
    Tth = La / (1.0 + La)
    C = vel_ctrl(w, p["MPC_XY_VEL_P_ACC"], p["MPC_XY_VEL_I_ACC"], p["MPC_XY_VEL_D_ACC"], p["MPC_VELD_LP"])
    return C * Tth * np.exp(-1j * w * plant["EST_DELAY"]) / (1j * w)


def L_zvel(w, p, plant=PLANT):
    w = np.asarray(w, float)
    hov = plant["HOVER_TRUE"] or p["MPC_THR_HOVER"]
    gain = p["MPC_THR_HOVER"] / hov
    C = vel_ctrl(w, p["MPC_Z_VEL_P_ACC"], p["MPC_Z_VEL_I_ACC"], p["MPC_Z_VEL_D_ACC"], p["MPC_VELD_LP"])
    return C * gain * np.exp(-1j * w * plant["EST_DELAY"]) / (1.0 + 1j * w * plant["TAU_R"]) / (1j * w)


def L_acc(w, Lv, kp):
    """Break at the acceleration setpoint with the position loop closed (the loop the INDI G2.ACCEL scorer measures): Lv (1 + Kp/s)."""
    return Lv * (1.0 + kp / (1j * np.asarray(w, float)))


def L_pos(w, Lv, kp):
    return kp / (1j * np.asarray(w, float)) * Lv / (1.0 + Lv)


# ------------------------------------------------------------------------------------------------- margins
def margins(Lfun, fmin=0.01, fmax=40.0, n=6000):
    """Scorer margin routine (K.margins) on a dense log grid; crossover = highest gain crossover.  fc Hz, pm deg, dm s.
    gm = gain-INCREASE margin in dB (min over the -180 deg phase crossings with |L| < 1, as the classic GM of a plain loop);
    gml = gain-REDUCTION margin in dB (crossings with |L| > 1, the lower margin of a PI loop; nan when there is none).
    K.margins itself returns the signed minimum, which for PI loops is the (negative) reduction crossing."""
    f = np.geomspace(fmin, fmax, n)
    m = K.margins(f, Lfun(2 * np.pi * f))
    g = -20.0 * np.log10(np.abs(Lfun(2 * np.pi * np.asarray(m["wpi"], float)))) if len(m["wpi"]) else np.array([])
    up, lo = g[g > 0], -g[g < 0]
    return dict(fc=(max(m["wc"]) if m["wc"] else float("nan")), pm=m["pm"], gm=(float(up.min()) if up.size else float("nan")),
                gml=(float(lo.min()) if lo.size else float("nan")), dm=m["dm"], ms=m["ms"])


def evaluate(p, axis="roll", plant=PLANT):
    """All break points of one axis chain -> {name: margins dict} plus separation ratios and the z chain."""
    out = {}
    out["rate"] = margins(lambda w: L_rate(w, p, axis, plant), 0.05, 0.45 * FS, 4000)
    out["att"] = margins(lambda w: L_att(w, p, axis, plant), 0.02, 100.0, 4000)
    Lv = lambda w: L_xyvel(w, p, axis, plant)  # noqa: E731
    out["xyvel"] = margins(Lv)
    out["xypos"] = margins(lambda w: L_pos(w, Lv(w), p["MPC_XY_P"]))
    out["xyacc"] = margins(lambda w: L_acc(w, Lv(w), p["MPC_XY_P"]))
    Lz = lambda w: L_zvel(w, p, plant)  # noqa: E731
    out["zvel"] = margins(Lz)
    out["zpos"] = margins(lambda w: L_pos(w, Lz(w), p["MPC_Z_P"]))
    out["zacc"] = margins(lambda w: L_acc(w, Lz(w), p["MPC_Z_P"]))
    r = lambda a, b: out[a]["fc"] / out[b]["fc"]  # noqa: E731
    out["sep"] = dict(rate_att=r("rate", "att"), att_xyvel=r("att", "xyvel"), xyvel_xypos=r("xyvel", "xypos"), zvel_zpos=r("zvel", "zpos"))
    return out


def meets(res, targets=TARGETS, bias_pm=0.0, which=("att", "xyvel", "xypos", "xyacc", "zvel", "zpos", "zacc")):
    ok = all(res[k]["pm"] - bias_pm >= targets["pm"] and res[k]["gm"] >= targets["gm"]
             and not res[k]["gml"] < targets["gm"] for k in which)
    seps = [res["sep"][k] for k in ("rate_att", "att_xyvel", "xyvel_xypos", "zvel_zpos") if k in res["sep"]]
    return bool(ok and all(s >= targets["sep"] for s in seps))


def closed_loop(Lfun, w):
    """T = L/(1 + L) of a loop (used by the self-test)."""
    L = Lfun(np.asarray(w, float))
    return L / (1.0 + L)


# ------------------------------------------------------------------------------------------------- reports
def report(p, axes, plant=PLANT):
    lines = []
    for ax in axes:
        res = evaluate(p, ax, plant)
        lines.append("axis %s (xy chain uses MC_%s_P %.3g, rate K*(P I D) = %.4g/%.4g/%.5g)" % (
            ax, ax.upper(), p["MC_%s_P" % ax.upper()], p["MC_%sRATE_K" % ax.upper()] * p["MC_%sRATE_P" % ax.upper()],
            p["MC_%sRATE_K" % ax.upper()] * p["MC_%sRATE_I" % ax.upper()], p["MC_%sRATE_K" % ax.upper()] * p["MC_%sRATE_D" % ax.upper()]))
        lines.append("  %-7s %8s %7s %7s %8s %9s" % ("break", "fc Hz", "PM deg", "GM dB", "GMlow dB", "DM ms"))
        for k in ("rate", "att", "xyvel", "xypos", "xyacc", "zvel", "zpos", "zacc"):
            m = res[k]
            lines.append("  %-7s %8.3f %7.1f %7.1f %8.1f %9.1f" % (k, m["fc"], m["pm"], m["gm"], m["gml"], 1e3 * m["dm"]))
        lines.append("  separations: rate/att %.2f  att/xyvel %.2f  xyvel/xypos %.2f  zvel/zpos %.2f   targets met: %s" % (
            res["sep"]["rate_att"], res["sep"]["att_xyvel"], res["sep"]["xyvel_xypos"], res["sep"]["zvel_zpos"], meets(res)))
    return "\n".join(lines)


MEASURED_RATE = {  # results/p6_g2_rate_pid_s333/key1/{roll,pitch}_800_s1.json (key-1 scorer, stock rate PID, sim, one seed, flags set)
    "roll": dict(pm=40.858, gm=8.874, dm_ms=17.552, fc=6.47),
    "pitch": dict(pm=42.06, gm=9.45, dm_ms=19.21, fc=6.08),
}


def validate(root=None):
    """Rate loop model vs measured stock PID break points; also the extra latency that closes the PM gap."""
    p = get_params()
    rows = []
    for ax in ("roll", "pitch"):
        mod = evaluate(p, ax)["rate"]
        meas = MEASURED_RATE[ax]
        lo, hi = 0.0, 0.01
        for _ in range(30):  # bisection on the extra latency (s) that gives the measured PM
            mid = 0.5 * (lo + hi)
            pl = dict(PLANT, RATE_LAT_S=mid)
            if margins(lambda w: L_rate(w, p, ax, pl), 0.05, 360.0, 4000)["pm"] > meas["pm"]:
                lo = mid
            else:
                hi = mid
        rows.append((ax, mod, meas, 0.5 * (lo + hi)))
    lines = ["| axis | quantity | model | measured | bias (model - measured) |", "|---|---|---|---|---|"]
    for ax, mod, meas, lat in rows:
        for name, mv, xv in (("PM deg", mod["pm"], meas["pm"]), ("GM dB", mod["gm"], meas["gm"]),
                             ("DM ms", 1e3 * mod["dm"], meas["dm_ms"]), ("crossover Hz", mod["fc"], meas["fc"])):
            lines.append("| %s | %s | %.2f | %.2f | %+.2f |" % (ax, name, mv, xv, mv - xv))
        lines.append("| %s | extra latency closing the PM gap | %.1f ms | | |" % (ax, lat * 1e3))
    return "\n".join(lines)


# ------------------------------------------------------------------------------------------------- sweep
GRIDS = dict(
    MC_ROLL_P=[6.0, 8.0, 10.0, 12.0],
    MPC_XY_VEL_P_ACC=[1.2, 1.8, 2.2, 2.4, 2.6, 3.0],
    MPC_XY_P=[0.4, 0.5, 0.6, 0.7, 0.8, 0.95],
    MPC_Z_P=[0.4, 0.6, 0.8, 1.0, 1.2],
    MPC_Z_VEL_P_ACC=[2.0, 3.0, 4.0, 5.0, 6.0, 8.0],
)
COLS = ["family", "axis", "MC_ROLL_P", "MPC_XY_VEL_P_ACC", "MPC_XY_P", "MPC_Z_VEL_P_ACC", "MPC_Z_P",
        "rate_fc", "rate_pm", "rate_gm", "att_fc", "att_pm", "att_gm", "vel_fc", "vel_pm", "vel_gm", "vel_dm_ms",
        "pos_fc", "pos_pm", "pos_gm", "acc_pm", "acc_gm", "acc_gml", "sep_rate_att", "sep_att_vel", "sep_vel_pos", "ok"]


def _grid(name, overrides):
    return overrides.get(name, GRIDS[name])


def sweep(base_path, family, overrides, axes=("roll", "pitch"), plant=PLANT, targets=TARGETS, bias_pm=0.0):
    rows = []
    if family in ("xy", "all"):
        for ax in axes:
            for att_p in _grid("MC_ROLL_P", overrides):
                for kv in _grid("MPC_XY_VEL_P_ACC", overrides):
                    for kp in _grid("MPC_XY_P", overrides):
                        p = get_params(base_path, MC_ROLL_P=att_p, MC_PITCH_P=att_p, MPC_XY_VEL_P_ACC=kv, MPC_XY_P=kp)
                        r = evaluate(p, ax, plant)
                        ok = meets(r, targets, bias_pm, ("att", "xyvel", "xypos", "xyacc")) and all(
                            r["sep"][k] >= targets["sep"] for k in ("rate_att", "att_xyvel", "xyvel_xypos"))
                        rows.append(dict(family="xy", axis=ax, MC_ROLL_P=att_p, MPC_XY_VEL_P_ACC=kv, MPC_XY_P=kp,
                                         rate_fc=r["rate"]["fc"], rate_pm=r["rate"]["pm"], rate_gm=r["rate"]["gm"],
                                         att_fc=r["att"]["fc"], att_pm=r["att"]["pm"], att_gm=r["att"]["gm"],
                                         vel_fc=r["xyvel"]["fc"], vel_pm=r["xyvel"]["pm"], vel_gm=r["xyvel"]["gm"], vel_dm_ms=1e3 * r["xyvel"]["dm"],
                                         pos_fc=r["xypos"]["fc"], pos_pm=r["xypos"]["pm"], pos_gm=r["xypos"]["gm"], acc_pm=r["xyacc"]["pm"], acc_gm=r["xyacc"]["gm"], acc_gml=r["xyacc"]["gml"],
                                         sep_rate_att=r["sep"]["rate_att"], sep_att_vel=r["sep"]["att_xyvel"], sep_vel_pos=r["sep"]["xyvel_xypos"], ok=int(ok)))
    if family in ("z", "all"):
        for kv in _grid("MPC_Z_VEL_P_ACC", overrides):
            for kp in _grid("MPC_Z_P", overrides):
                p = get_params(base_path, MPC_Z_VEL_P_ACC=kv, MPC_Z_P=kp)
                r = evaluate(p, "roll", plant)
                ok = all(r[k]["pm"] - bias_pm >= targets["pm"] and r[k]["gm"] >= targets["gm"]
                         and not r[k]["gml"] < targets["gm"] for k in ("zvel", "zpos", "zacc")) \
                    and r["sep"]["zvel_zpos"] >= targets["sep"]
                rows.append(dict(family="z", axis="z", MPC_Z_VEL_P_ACC=kv, MPC_Z_P=kp,
                                 vel_fc=r["zvel"]["fc"], vel_pm=r["zvel"]["pm"], vel_gm=r["zvel"]["gm"], vel_dm_ms=1e3 * r["zvel"]["dm"],
                                 pos_fc=r["zpos"]["fc"], pos_pm=r["zpos"]["pm"], pos_gm=r["zpos"]["gm"], acc_pm=r["zacc"]["pm"], acc_gm=r["zacc"]["gm"], acc_gml=r["zacc"]["gml"], sep_vel_pos=r["sep"]["zvel_zpos"], ok=int(ok)))
    return rows


def write_csv(rows, path, cols=None):
    with open(path, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols or COLS)
        wr.writeheader()
        for r in rows:
            wr.writerow({k: ("%.4g" % v if isinstance(v, float) else v) for k, v in r.items()})


def select(path, fix=None, min_sep=0.0):
    """Per family: the ok row (both axes ok for xy) with the highest position crossover.  fix: {column: value} filter (e.g. keep the
    stock attitude P), min_sep: extra margin on the vel/pos and att/vel separations."""
    rows = list(csv.DictReader(open(path)))
    for c, v in (fix or {}).items():  # rows without that column (the other family) are kept
        rows = [r for r in rows if not r.get(c) or abs(float(r[c]) - v) < 1e-9]
    rows = [r for r in rows if float(r["sep_vel_pos"]) >= min_sep and float(r.get("sep_att_vel") or 1e9) >= min_sep]
    out = []
    for fam in ("xy", "z"):
        keyed = {}
        for r in rows:
            if r["family"] != fam:
                continue
            k = tuple(r[c] for c in ("MC_ROLL_P", "MPC_XY_VEL_P_ACC", "MPC_XY_P", "MPC_Z_VEL_P_ACC", "MPC_Z_P"))
            keyed.setdefault(k, []).append(r)
        cands = [v for v in keyed.values() if all(int(x["ok"]) for x in v)]
        if cands:
            best = max(cands, key=lambda v: min(float(x["pos_fc"]) for x in v))
            out.append((fam, best))
    return out


def rate_sweep(base_path=None, ks=(0.8, 1.0, 1.2), ps=(0.02, 0.025, 0.03, 0.035, 0.04, 0.05),
               ds=(0.0003, 0.0006, 0.0009, 0.0012, 0.0016), atts=(8.0,), pm_min=52.0, gm_min=8.2, att_pm_min=52.0):
    """P8.3 rate/attitude sweep: MC_{ROLL,PITCH}RATE_{K,P,D} (+ MC_ROLL_P=MC_PITCH_P) with I at its file value.
    Returns rows sorted by min rate crossover (high first); ok = rate PM/GM and att PM/GM targets on both axes."""
    rows = []
    for k in ks:
        for pp in ps:
            for d in ds:
                for a in atts:
                    ov = {}
                    for ax in ("ROLL", "PITCH"):
                        ov.update({"MC_%sRATE_K" % ax: k, "MC_%sRATE_P" % ax: pp, "MC_%sRATE_D" % ax: d, "MC_%s_P" % ax: a})
                    p = get_params(base_path, **ov)
                    row = dict(K=k, P=pp, D=d, ATT_P=a)
                    for ax in ("roll", "pitch"):
                        r = margins(lambda w: L_rate(w, p, ax, PLANT), 0.05, 0.45 * FS, 4000)
                        t = margins(lambda w: L_att(w, p, ax, PLANT), 0.02, 100.0, 4000)
                        row.update({ax + "_pm": r["pm"], ax + "_gm": r["gm"], ax + "_fc": r["fc"], ax + "_att_pm": t["pm"], ax + "_att_gm": t["gm"], ax + "_att_fc": t["fc"]})
                    row["ok"] = all(row[x + "_pm"] >= pm_min and row[x + "_gm"] >= gm_min and row[x + "_att_pm"] >= att_pm_min and row[x + "_att_gm"] >= gm_min
                                    for x in ("roll", "pitch"))
                    row["fc_min"] = min(row["roll_fc"], row["pitch_fc"])
                    rows.append(row)
    rows.sort(key=lambda r: (not r["ok"], -r["fc_min"]))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--params", help="bench/params-format file overriding the defaults")
    ap.add_argument("--axis", default="both", choices=["roll", "pitch", "both"])
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--sweep", choices=["xy", "z", "all"])
    ap.add_argument("--grid", action="append", default=[], help="NAME=v1,v2,... replaces a default sweep grid")
    ap.add_argument("--out", help="sweep CSV path")
    ap.add_argument("--bias-pm", type=float, default=0.0, help="PM (deg) subtracted from the model before the >= 45 test")
    ap.add_argument("--rate-sweep", action="store_true", help="P8.3 rate/attitude gain sweep (K,P,D; --grid K=..,P=..,D=..,ATT_P=..); prints the best 10")
    ap.add_argument("--select", metavar="CSV")
    ap.add_argument("--fix", action="append", default=[], help="select only: NAME=value filter, e.g. MC_ROLL_P=8")
    ap.add_argument("--min-sep", type=float, default=0.0, help="select only: separation margin above the target")
    ap.add_argument("--pm", type=float, default=TARGETS["pm"])
    ap.add_argument("--gm", type=float, default=TARGETS["gm"])
    ap.add_argument("--sep", type=float, default=TARGETS["sep"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    axes = ("roll", "pitch") if a.axis == "both" else (a.axis,)
    if a.validate:
        print(validate())
    elif a.rate_sweep:
        kw = {}
        for g in a.grid:
            n, v = g.split("=")
            kw[{"K": "ks", "P": "ps", "D": "ds", "ATT_P": "atts"}[n]] = tuple(float(x) for x in v.split(","))
        rows = rate_sweep(a.params, pm_min=a.pm, gm_min=a.gm, att_pm_min=a.pm, **kw)
        write_csv(rows, a.out or "/dev/stdout", cols=list(rows[0]))
        print("%d rows, %d ok" % (len(rows), sum(r["ok"] for r in rows)), file=sys.stderr)
    elif a.sweep:
        ov = {}
        for g in a.grid:
            n, v = g.split("=")
            ov[n] = [float(x) for x in v.split(",")]
        rows = sweep(a.params, a.sweep, ov, axes, targets=dict(pm=a.pm, gm=a.gm, sep=a.sep), bias_pm=a.bias_pm)
        write_csv(rows, a.out or "/dev/stdout")
        print("%d rows, %d ok" % (len(rows), sum(r["ok"] for r in rows)), file=sys.stderr)
    elif a.select:
        for fam, best in select(a.select, {k: float(v) for k, v in (x.split('=') for x in a.fix)}, a.min_sep):
            print(fam, json.dumps({k: best[0][k] for k in ("MC_ROLL_P", "MPC_XY_VEL_P_ACC", "MPC_XY_P", "MPC_Z_VEL_P_ACC", "MPC_Z_P") if best[0][k]}),
                  "pos_fc %s Hz, worst pos PM %.1f, worst vel PM %.1f" % (best[0]["pos_fc"], min(float(x["pos_pm"]) for x in best),
                                                                        min(float(x["vel_pm"]) for x in best)))
    else:
        print(report(get_params(a.params), axes))


if __name__ == "__main__":
    main()

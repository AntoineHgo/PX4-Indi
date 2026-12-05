#!/usr/bin/env python3
"""Disturbance injector for the SITL benchmark (T6 gust_x, T7 payload_add, H2 gust_diag, H3 com_shift). Runs INSIDE the px4-indi-sim container,
next to the runner, in the same network namespace as gz.

The ApplyLinkWrench system is normally already loaded by the gz server config (src/modules/simulation/gz_bridge/server.config, named by
$GZ_SIM_SERVER_CONFIG_PATH / $PX4_GZ_SERVER_CONFIG); then the runtime add is SKIPPED (a second instance applied every wrench twice, A-31).
Otherwise it is added at runtime (world service /world/<w>/entity/system/add; --add-system auto|yes|no). No world/model file is edited. A one-step wrench (topic /world/<w>/wrench; the persistent topic ACCUMULATES per message) is published on the x500 base_link as a function of gz SIM time, at every clock
message, so the profile does not depend on the speed factor. The profile starts at an onset that the runner writes to
a trigger file (JSON {"onset_px4_s": float}); onset is expressed in PX4/ULog time and converted with CLOCK_OFFSET_S.

  disturbance.py --profile gust_x|payload_add|gust_diag|com_shift|torque_steps|force_multisine --out DIR [--world default]
                 [--model x500_0] [--airframe x500|quad5in] [--sdf PATH] [--stop-after S]
                 [force_multisine only: --axis x|y|z --Tp S --np N --accel-amp M_S2]

Sizing (N1 C2): every profile is sized from the FLOWN airframe (mass = sum of link masses of its base SDF, base_link
inertia, frame drag CdA), not from x500 constants. --airframe defaults from --model (x500_0 -> x500, quad5in_0 -> quad5in);
--sdf overrides the SDF file. x500 numbers are unchanged from before (default --model x500_0). See
indi_flight/design/t132_disturbance_c2_s65.md.

Writes DIR/disturbance.csv (sim_time_s, px4_time_s, fx, fy, fz, tx, ty, tz; world frame, applied at the CoM) and
DIR/disturbance.log. Ends on SIGTERM (clears the wrench) or when the profile ended + --stop-after.
"""
import argparse
import json
import math
import os
import signal
import sys
import time

# ---------------- constants (assumptions, see plan/disturbance_spec.md) ----------------
RHO = 1.225                 # kg/m^3
# Per-airframe drag/geometry. cda = drag coefficient * frontal area (m^2), cop_z = centre of pressure above the CoM (m).
# x500: assumption of the original spec (unchanged). quad5in: UNVERIFIED assumption, the x500 values scaled by the frame
# size ratio (5-inch ~0.22 m motor diagonal vs x500 ~0.51 m): CdA ~ L^2 -> 0.06*0.43^2 = 0.011 -> 0.012 m^2 (consistent
# with the 0.01-0.02 m^2 usually quoted for a 5-inch freestyle quad with battery), cop_z ~ L -> 0.02 m. No measured source.
AIRFRAMES = {
    "x500": {"sdf": ("..", "..", "Tools", "simulation", "gz", "models", "x500_base", "model.sdf"), "cda": 0.06, "cop_z": 0.05,
             # fallback if the SDF is not readable (container mount): values of the SDF at T132 time
             "fallback": (2.0 + 4 * 0.016076923076923075, (0.02166666666666667, 0.02166666666666667, 0.04000000000000001))},
    "quad5in": {"sdf": ("..", "sim", "models", "quad5in_base", "model.sdf"), "cda": 0.012, "cop_z": 0.02,
                "fallback": (0.566 + 4 * 0.011, (1.022e-3, 1.122e-3, 1.944e-3))},
}
WIND_RAMP_TO = 3.0          # m/s
WIND_RAMP_T = 2.0           # s
WIND_HOLD1_T = 10.0         # s
GUST_AMP = 6.0              # m/s, added on top of the base wind (peak total 9 m/s)
GUST_T = 1.0                # s, 1-cosine
WIND_HOLD2_T = 15.0         # s
GUST_DURATION = WIND_RAMP_T + WIND_HOLD1_T + GUST_T + WIND_HOLD2_T  # 28 s
X500_MASS_KG = 2.0 + 4 * 0.016076923076923075  # base_link + 4 rotor links (x500_base/model.sdf); reference only
GRAVITY = 9.8               # gz world gravity (default.sdf)
PAYLOAD_FRAC = 0.25
PAYLOAD_DURATION = 30.0     # s, held until the end of the scenario window
# H2 gust_diag: same shape as gust_x, base wind and gust in different xy directions. Directions are where the air
# moves to, angle from world +x towards +y (deg), the convention of gust_x (+x = 0 deg).
DIAG_BASE_SPEED, DIAG_BASE_DIR = 4.0, 45.0
DIAG_GUST_AMP, DIAG_GUST_DIR, DIAG_GUST_T = 8.0, 120.0, 0.6
DIAG_DURATION = WIND_RAMP_T + WIND_HOLD1_T + DIAG_GUST_T + WIND_HOLD2_T  # 27.6 s
# H3 com_shift: payload_add with a smaller mass whose weight acts 5 cm off the CoM along +y. The offset is kept fixed
# in the world frame (level-hover approximation: the vehicle holds its spawn yaw and stays near level).
SHIFT_FRAC = 0.15
SHIFT_Y = 0.05              # m


class Airframe:
    """Mass (sum of link masses), base_link inertia diagonal, CdA and CoP height of the flown vehicle."""

    def __init__(self, name, mass, inertia, cda, cop_z, source):
        self.name, self.mass, self.inertia, self.cda, self.cop_z, self.source = name, mass, inertia, cda, cop_z, source
        self.c_drag = 0.5 * RHO * cda   # F = c_drag * v * |v|


def parse_sdf(path):
    """(total mass of all links, base_link (ixx, iyy, izz)) from a model SDF."""
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    mass, inertia = 0.0, None
    for link in root.iter("link"):
        m = link.find("inertial/mass")
        if m is not None:
            mass += float(m.text)
        i = link.find("inertial/inertia")
        if link.get("name") == "base_link" and i is not None:
            inertia = tuple(float(i.find(k).text) for k in ("ixx", "iyy", "izz"))
    return mass, inertia


def parse_sdf_total_inertia(path):
    """Whole-body (all links, about the combined CoM) diagonal inertia (ixx, iyy, izz) of a model SDF: the rigid-body inertia the
    plant responds with to a torque applied to one link (S315: the torque drags the rotor links too). Link and inertial poses are
    read (xyz; a non-zero rotation is refused), parallel axis theorem about the mass centre. Products of inertia are ignored (the
    quad5in SDF has none and a symmetric layout)."""
    import xml.etree.ElementTree as ET

    def xyz_rpy(el):
        v = [float(x) for x in (el.text.split() if el is not None and el.text else [])] or [0.0] * 6
        if len(v) != 6 or any(abs(a) > 1e-9 for a in v[3:]):
            raise ValueError("link / inertial pose with a rotation is not supported")
        return v[:3]

    root = ET.parse(path).getroot()
    parts = []                       # (mass, centre xyz, diag inertia about its own centre)
    for link in root.iter("link"):
        i = link.find("inertial/inertia")
        m = link.find("inertial/mass")
        if i is None or m is None:
            continue
        lp = xyz_rpy(link.find("pose"))
        ip = xyz_rpy(link.find("inertial/pose"))
        parts.append((float(m.text), [a + b for a, b in zip(lp, ip)], [float(i.find(k).text) for k in ("ixx", "iyy", "izz")]))
    mass = sum(p[0] for p in parts)
    if not parts or mass <= 0:
        raise ValueError("no inertial links in SDF")
    com = [sum(p[0] * p[1][k] for p in parts) / mass for k in range(3)]
    out = [0.0, 0.0, 0.0]
    for m, c, ii in parts:
        r = [c[k] - com[k] for k in range(3)]
        out[0] += ii[0] + m * (r[1] ** 2 + r[2] ** 2)
        out[1] += ii[1] + m * (r[0] ** 2 + r[2] ** 2)
        out[2] += ii[2] + m * (r[0] ** 2 + r[1] ** 2)
    return tuple(out)


def inertia_total_line(af):
    """The disturbance.log line the G2 rate scorer reads for the whole-body inertia (bench/g2_rate_cell.find_inertia)."""
    return f"inertia_total ({', '.join(f'{x:.6g}' for x in af.inertia_total)}) kg m^2 whole body, source {af.inertia_total_src}"


# Whole-body inertia of the reference 5-inch airframe, design/ref_airframe_data.md row 2 (chosen 1.4e-3 / 1.5e-3 / 2.7e-3 kg m^2) =
# base_link + 4 rotor links of sim/models/quad5in_base/model.sdf (parse_sdf_total_inertia gives 1.4001 / 1.5001 / 2.7000 e-3).
QUAD5IN_TOTAL_INERTIA = (1.4e-3, 1.5e-3, 2.7e-3)


def load_airframe(name, sdf=None):
    spec = AIRFRAMES[name]
    path = sdf or os.path.join(os.path.dirname(os.path.abspath(__file__)), *spec["sdf"])
    try:
        mass, inertia = parse_sdf(path)
        src = path
        if inertia is None or mass <= 0:
            raise ValueError("no base_link inertial in SDF")
    except (OSError, ValueError, TypeError, AttributeError, SyntaxError):  # ParseError is a SyntaxError
        mass, inertia = spec["fallback"]
        src = "fallback constants (SDF not readable: %s)" % path
    af = Airframe(name, mass, inertia, spec["cda"], spec["cop_z"], src)
    try:                              # S315: whole-body inertia (new attribute, `inertia` is unchanged)
        af.inertia_total, af.inertia_total_src = parse_sdf_total_inertia(path), path
    except (OSError, ValueError, TypeError, AttributeError, SyntaxError):
        af.inertia_total, af.inertia_total_src = (QUAD5IN_TOTAL_INERTIA, "reference constants (SDF not readable)") if name == "quad5in" else (None, "unavailable")
    return af


def airframe_from_model(model):
    return "quad5in" if model.startswith("quad5in") else "x500"


# gz sim time minus PX4 (ULog / MAVLink time_boot_ms) time. Measured, see bench/RUNNER_NOTES.md.
CLOCK_OFFSET_S = 0.0


def wind_speed(t, steady=WIND_RAMP_TO, amp=GUST_AMP):
    """Wind speed (m/s, along the profile direction) at profile time t (s). Defaults = the original gust_x numbers."""
    if t < 0:
        return 0.0
    if t < WIND_RAMP_T:
        return steady * t / WIND_RAMP_T
    t -= WIND_RAMP_T
    if t < WIND_HOLD1_T:
        return steady
    t -= WIND_HOLD1_T
    if t < GUST_T:
        return steady + amp * 0.5 * (1.0 - math.cos(2.0 * math.pi * t / GUST_T))
    return steady  # hold (profile end handled by the caller)


def gust_x(t, af, steady=WIND_RAMP_TO, amp=GUST_AMP, dir_deg=0.0, vel=None):
    """Wrench (fx, fy, fz, tx, ty, tz) at the CoM, world frame, for profile time t. steady / amp (gust added on the steady
    wind) in m/s; dir_deg = where the air moves to, from world +x towards +y (gust_diag convention). Defaults: +x, 3 m/s,
    +6 m/s.
    vel = vehicle ground-truth world velocity (vx, vy, vz) m/s, same frame as the wind: the force is then the drag of the
    AIR-RELATIVE velocity, F = c_drag * (w - v) * |w - v| (vector form). The gz models (quad5in, x500) have no body drag
    (only the per-rotor rotorDragCoefficient), so the whole drag is injected here, not only the wind part. vel=None is the
    legacy pure force c_drag * w * |w| (v taken as 0; bit-identical to the old code)."""
    w = wind_speed(t, steady, amp)
    if vel is None:
        d = af.c_drag * w * abs(w)
        f = (d, 0.0, 0.0) if dir_deg == 0.0 else (d * math.cos(math.radians(dir_deg)), d * math.sin(math.radians(dir_deg)), 0.0)
    else:
        rel = (w * math.cos(math.radians(dir_deg)) - vel[0], w * math.sin(math.radians(dir_deg)) - vel[1], -vel[2])
        n = math.sqrt(rel[0] ** 2 + rel[1] ** 2 + rel[2] ** 2)
        f = (af.c_drag * rel[0] * n, af.c_drag * rel[1] * n, af.c_drag * rel[2] * n)
    r = (0.0, 0.0, af.cop_z)
    tq = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    return (*f, *tq)


def wind_profile_args(steady, peak, dir_deg):
    """CLI --wind-steady/--wind-peak/--wind-dir (any may be None) -> (steady, gust amp ABOVE steady, dir_deg).
    peak is the TOTAL wind in the gust, so amp = peak - steady. Raises ValueError unless 0 <= steady <= peak."""
    st = WIND_RAMP_TO if steady is None else steady
    pk = st + GUST_AMP if peak is None else peak
    if st < 0 or pk < st:
        raise ValueError("need 0 <= --wind-steady <= --wind-peak")
    return st, pk - st, (dir_deg or 0.0)


class PoseVelocity:
    """Finite-difference world velocity of a pose stream, deterministic in the sample times (sim time, s). update() returns
    None until two samples at least min_dt apart exist; the velocity is then held between differences."""

    def __init__(self, min_dt=0.004):
        self.min_dt, self.last, self.vel = min_dt, None, None

    def update(self, t, pos):
        if self.last is None:
            self.last = (t, tuple(pos))
        elif t - self.last[0] >= self.min_dt:
            dt = t - self.last[0]
            self.vel = tuple((pos[i] - self.last[1][i]) / dt for i in range(3))
            self.last = (t, tuple(pos))
        return self.vel


def payload_add(t, af):
    fz = -PAYLOAD_FRAC * af.mass * GRAVITY if t >= 0 else 0.0
    return (0.0, 0.0, fz, 0.0, 0.0, 0.0)


def wind_diag(t):
    """Wind vector (vx, vy) in m/s at profile time t for gust_diag."""
    if t < 0:
        return 0.0, 0.0
    base = DIAG_BASE_SPEED * min(t / WIND_RAMP_T, 1.0)
    t_g = t - WIND_RAMP_T - WIND_HOLD1_T
    gust = DIAG_GUST_AMP * 0.5 * (1.0 - math.cos(2.0 * math.pi * t_g / DIAG_GUST_T)) if 0 <= t_g < DIAG_GUST_T else 0.0
    b, g = math.radians(DIAG_BASE_DIR), math.radians(DIAG_GUST_DIR)
    return base * math.cos(b) + gust * math.cos(g), base * math.sin(b) + gust * math.sin(g)


def gust_diag(t, af):
    vx, vy = wind_diag(t)
    v = math.hypot(vx, vy)
    f = (af.c_drag * vx * v, af.c_drag * vy * v, 0.0)
    r = (0.0, 0.0, af.cop_z)
    tq = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    return (*f, *tq)


def com_shift(t, af):
    fz = -SHIFT_FRAC * af.mass * GRAVITY if t >= 0 else 0.0
    return (0.0, 0.0, fz, SHIFT_Y * fz, 0.0, 0.0)  # torque = (0, SHIFT_Y, 0) x (0, 0, fz)


# torque_steps: pure body-torque steps at near-level hover (world ~ body axes at spawn yaw). TQ_STEPS are the quad5in
# values (~4-5 % of the INDI G1 authority: roll 1757*1.4e-3 = 2.5 N m, yaw 205*2.7e-3 = 0.55 N m per unit command), i.e. the
# reference. For another airframe the torque scales with base_link inertia (same angular-acceleration step):
# tq = TQ_STEPS * I_axis / TQ_REF_INERTIA (quad5in -> factor 1, numbers unchanged).
TQ_REF_INERTIA = (1.022e-3, 1.122e-3, 1.944e-3)
TQ_STEPS = [(0.0, 2.0, (0.10, 0.0, 0.0)), (4.0, 6.0, (0.0, 0.10, 0.0)), (8.0, 10.0, (0.0, 0.0, 0.03))]
TQ_DURATION = 12.0


def torque_steps(t, af):
    for t0, t1, tq in TQ_STEPS:
        if t0 <= t < t1:
            return (0.0, 0.0, 0.0, *(q * i / r for q, i, r in zip(tq, af.inertia, TQ_REF_INERTIA)))
    return (0.0,) * 6


# force_multisine (S293, G2 acceleration-loop margin, bench/g2_accel_cell.py): a Schroeder-phase multisine FORCE along one NED
# axis, force = mass * a(t). Same convention as g2_key2_outer_s164.schroeder / the v1 outer-loop G2 (pure python copy so the
# injector needs no numpy; tests/test_disturbance_multisine.py checks it equals the v1 function): bins m/Tp, m = unique(round(
# geomspace(0.2 Tp, 8 Tp, 30))) i.e. 0.2..8 Hz, phases -pi k(k-1)/n (k = 1..n), per-sine amplitude amp/sqrt(n/2) so that
# `amp` is the RMS of the acceleration [m/s^2]. NP periods of Tp (the scorer discards the first as settling and scores
# periods 2..NP), duration NP*Tp. Tp defaults as in v1: 10 s on the vertical axis, 20 s on x and y.
MS_FMIN, MS_FMAX, MS_NBINS = 0.2, 8.0, 30
MS_AMP = 0.08           # RMS acceleration [m/s^2] (the v1 outer-loop default)
MS_NP = 5
MS_TP = {"x": 20.0, "y": 20.0, "z": 10.0}
# NED axis -> index of the gz world (ENU: x East, y North, z Up) force component and its sign: N = +y, E = +x, D = -z
MS_ENU = {"x": (1, 1.0), "y": (0, 1.0), "z": (2, -1.0)}


def multisine_bins(Tp, fmin=MS_FMIN, fmax=MS_FMAX, nbins=MS_NBINS):
    """(integer bins m, frequencies m/Tp, Schroeder phases, per-sine amplitude per unit rms) as g2_key2_outer_s164.schroeder."""
    lo, hi = math.log(fmin * Tp), math.log(fmax * Tp)
    m = sorted({int(round(math.exp(lo + (hi - lo) * i / (nbins - 1)))) for i in range(nbins)})
    n = len(m)
    ph = [-math.pi * (k + 1) * k / n for k in range(n)]
    return m, [mi / Tp for mi in m], ph, 1.0 / math.sqrt(n / 2.0)


def make_force_multisine(axis="z", Tp=None, np_=MS_NP, amp=MS_AMP):
    """-> (fn(t, af), duration [s], info dict). fn: wrench in the gz world frame; force = af.mass * amp * multisine(t) on `axis`."""
    if axis not in MS_ENU:
        raise ValueError(f"--axis must be x, y or z, got {axis!r}")
    Tp = MS_TP[axis] if Tp is None else float(Tp)
    if not (Tp > 0 and math.isfinite(Tp)):
        raise ValueError(f"--Tp must be > 0, got {Tp}")
    if np_ < 2:
        raise ValueError(f"--np must be >= 2 (the scorer discards the first period), got {np_}")
    if not (amp > 0 and math.isfinite(amp)):
        raise ValueError(f"--accel-amp must be > 0, got {amp}")
    m, fk, ph, a1 = multisine_bins(Tp)
    idx, sgn = MS_ENU[axis]
    w = [2 * math.pi * f for f in fk]

    def fn(t, af):
        a = amp * a1 * sum(math.cos(wi * t + pi) for wi, pi in zip(w, ph))   # NED acceleration along `axis` [m/s^2]
        f = [0.0, 0.0, 0.0]
        f[idx] = sgn * af.mass * a
        return (f[0], f[1], f[2], 0.0, 0.0, 0.0)

    return fn, np_ * Tp, {"axis": axis, "Tp": Tp, "np": np_, "amp_rms": amp, "bins": m, "duration": np_ * Tp}


# torque_multisine (S312, G2 rate cell, bench/g2_rate_cell.py): the v1 rate-loop multisine (MC_INDI_INJ_*: 1..FMAX Hz, 10 bins per decade
# on the 1/Tp grid = margins_est.log_bins, equal-power Schroeder phases, AMP = amplitude of EACH sine in normalised torque, Tp 10 s,
# NP 3, first period discarded) as a physical BODY-axis torque: tau = amp * I_axis * G1_axis * sum_k cos(2 pi f_k t + phi_k) [N m] about
# the FRD body axis roll / pitch / yaw (positive = right wing down / nose up / clockwise seen from above, the sign of the logged torque).
# FMAX 60 Hz (v1 band; S315): the scorer builds c at the 800 Hz esc_status rate (torque_measured = B u(rpm)), not from the 100 Hz status.
# Amplitude is sized with the WHOLE-BODY inertia (af.inertia_total, falls back to base_link), so amp is the true normalised amplitude.
# Frame: gz applies the wrench in the WORLD frame, so main() rotates the body torque (FRD -> FLU = (x, -y, -z), then the pose
# orientation of the model, body FLU -> world ENU) at every clock tick; disturbance.csv holds the applied WORLD torque and the scorer
# rotates it back with the logged vehicle_attitude. G1 [rad/s^2 per unit torque] only sizes the amplitude (default: quad5in, the
# MC_INDI_G1_* defaults); the scorer reads G1 and the inertia from the log and the SDF, not from here.
TQMS_AXES = {"roll": 0, "pitch": 1, "yaw": 2}
TQMS_G1 = {"roll": 1757.0, "pitch": 1640.0, "yaw": 205.0}
TQMS_AMP, TQMS_NP, TQMS_TP, TQMS_FMIN, TQMS_FMAX = 0.003, 3, 10.0, 1.0, 60.0
BODY_PROFILES = ("torque_multisine",)     # fn returns a BODY (FLU) wrench, main() rotates it to the world frame


def log_bins(fmin, fmax, Tp, per_decade=10):
    """Integer bins k (f = k/Tp), pure-python copy of margins_est.log_bins (single axis); tests check equality."""
    df = 1.0 / Tp
    n = int(math.ceil(math.log10(fmax / fmin) * per_decade)) + 1
    ks = sorted({int(round(fmin * 10.0 ** (i / per_decade) / df)) for i in range(n)})
    return [k for k in ks if k >= 1 and k * df <= fmax * (1 + 0.5 * df / fmax)]


def make_torque_multisine(axis="roll", Tp=None, np_=TQMS_NP, amp=TQMS_AMP, fmin=TQMS_FMIN, fmax=TQMS_FMAX, g1=None):
    """-> (fn(t, af), duration [s], info). fn: BODY-frame (FLU) wrench, torque about `axis` = amp * I * G1 * multisine(t) [N m]."""
    if axis not in TQMS_AXES:
        raise ValueError(f"--tq-axis must be roll, pitch or yaw, got {axis!r}")
    Tp = TQMS_TP if Tp is None else float(Tp)
    g1 = TQMS_G1[axis] if g1 is None else float(g1)
    if not (Tp > 0 and math.isfinite(Tp)):
        raise ValueError(f"--Tp must be > 0, got {Tp}")
    if np_ < 2:
        raise ValueError(f"--np must be >= 2 (the scorer discards the first period), got {np_}")
    for name, v in (("--tq-amp", amp), ("--tq-g1", g1), ("--fmin", fmin), ("--fmax", fmax)):
        if not (v > 0 and math.isfinite(v)):
            raise ValueError(f"{name} must be > 0, got {v}")
    if fmax <= fmin:
        raise ValueError("--fmax must exceed --fmin")
    ks = log_bins(fmin, fmax, Tp)
    n = len(ks)
    if n < 3:
        raise ValueError(f"only {n} bins in {fmin}..{fmax} Hz at Tp {Tp}")
    w = [2 * math.pi * k / Tp for k in ks]
    ph = [-math.pi * (i + 1) * i / n for i in range(n)]
    i_ax, sign = TQMS_AXES[axis], (1.0, -1.0, -1.0)[TQMS_AXES[axis]]   # FRD -> FLU: roll +, pitch -, yaw -

    def fn(t, af):
        tq = amp * (getattr(af, "inertia_total", None) or af.inertia)[i_ax] * g1 * sum(math.cos(wi * t + pi) for wi, pi in zip(w, ph))
        out = [0.0, 0.0, 0.0]
        out[i_ax] = sign * tq
        return (0.0, 0.0, 0.0, out[0], out[1], out[2])

    return fn, np_ * Tp, {"axis": axis, "Tp": Tp, "np": np_, "amp_norm": amp, "g1": g1, "fmin": fmin, "fmax": fmax,
                          "bins": ks, "freqs_hz": [k / Tp for k in ks], "duration": np_ * Tp}


def rotate_body_to_world(q, v):
    """v [3] in the body (FLU) frame -> world (ENU) with the gz pose quaternion q = (w, x, y, z), body -> world."""
    w, x, y, z = q
    n = math.sqrt(w * w + x * x + y * y + z * z)
    w, x, y, z = w / n, x / n, y / n, z / n
    return (
        (1 - 2 * (y * y + z * z)) * v[0] + 2 * (x * y - w * z) * v[1] + 2 * (x * z + w * y) * v[2],
        2 * (x * y + w * z) * v[0] + (1 - 2 * (x * x + z * z)) * v[1] + 2 * (y * z - w * x) * v[2],
        2 * (x * z - w * y) * v[0] + 2 * (y * z + w * x) * v[1] + (1 - 2 * (x * x + y * y)) * v[2],
    )


PROFILES = {"torque_steps": (torque_steps, TQ_DURATION), "gust_x": (gust_x, GUST_DURATION), "payload_add": (payload_add, PAYLOAD_DURATION),
            "gust_diag": (gust_diag, DIAG_DURATION), "com_shift": (com_shift, PAYLOAD_DURATION),
            "force_multisine": make_force_multisine()[:2],
            "torque_multisine": make_torque_multisine()[:2]}   # defaults; main() rebuilds the multisines from their own args


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True, choices=sorted(PROFILES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--world", default="default")
    ap.add_argument("--model", default="x500_0")
    ap.add_argument("--airframe", choices=sorted(AIRFRAMES), default=None, help="default: derived from --model")
    ap.add_argument("--sdf", default=None, help="base model SDF to size the profiles from (default: the airframe SDF)")
    ap.add_argument("--link", default="base_link")
    ap.add_argument("--stop-after", type=float, default=30.0, help="exit this many sim s after the profile ended")
    ap.add_argument("--add-system", choices=("auto", "yes", "no"), default="auto",
                    help="auto: add ApplyLinkWrench at runtime only if the gz server config lacks it (A-31)")
    ap.add_argument("--wall-timeout", type=float, default=900.0)
    ap.add_argument("--duration", type=float, default=None, help="profile length in s (default: the profile's own, 28 s for gust_x)")
    ap.add_argument("--wind-steady", type=float, default=None, help="gust_x only: steady wind m/s (default 3)")
    ap.add_argument("--wind-peak", type=float, default=None, help="gust_x only: peak TOTAL wind m/s in the gust (default 9)")
    ap.add_argument("--wind-dir", type=float, default=None,
                    help="gust_x only: deg from world +x towards +y, where the air moves to (default 0)")
    ap.add_argument("--axis", choices=sorted(MS_ENU), default=None,
                    help="force_multisine only: NED axis of the force (x North, y East, z Down), default z")
    ap.add_argument("--Tp", type=float, default=None, help="force_multisine only: period [s] (default 10 for z, 20 for x and y)")
    ap.add_argument("--np", type=int, default=None, help=f"force_multisine only: number of periods (default {MS_NP}; the first is settling)")
    ap.add_argument("--accel-amp", type=float, default=None,
                    help=f"force_multisine only: RMS acceleration [m/s^2], force = amp x vehicle mass (default {MS_AMP})")
    ap.add_argument("--tq-axis", choices=sorted(TQMS_AXES), default=None,
                    help="torque_multisine only: FRD body axis of the torque (required); --Tp (default 10) and --np (default 3) as above")
    ap.add_argument("--tq-amp", type=float, default=None,
                    help=f"torque_multisine only: amplitude of EACH sine in normalised torque (v1 MC_INDI_INJ_AMP, default {TQMS_AMP}); "
                         "N m = amp x whole-body inertia x G1")
    ap.add_argument("--tq-g1", type=float, default=None, help="torque_multisine only: G1 [rad/s^2 per unit torque] for sizing (default quad5in)")
    ap.add_argument("--fmin", type=float, default=None, help=f"torque_multisine only: lowest bin Hz (default {TQMS_FMIN})")
    ap.add_argument("--fmax", type=float, default=None, help=f"torque_multisine only: highest bin Hz (default {TQMS_FMAX})")
    a = ap.parse_args()
    tq_given = any(x is not None for x in (a.tq_axis, a.tq_amp, a.tq_g1, a.fmin, a.fmax))
    ms_given = any(x is not None for x in (a.axis, a.accel_amp)) or (
        a.profile != "torque_multisine" and (a.Tp is not None or a.np is not None))
    ms_info = None
    if ms_given and a.profile != "force_multisine":
        print("--axis/--Tp/--np/--accel-amp only for --profile force_multisine (--Tp/--np also for torque_multisine)", file=sys.stderr)
        return 2
    if tq_given and a.profile != "torque_multisine":
        print("--tq-axis/--tq-amp/--tq-g1/--fmin/--fmax only for --profile torque_multisine", file=sys.stderr)
        return 2
    if a.profile == "torque_multisine":
        if a.duration is not None or a.tq_axis is None:
            print("torque_multisine: --tq-axis is required, --duration is not allowed (duration = --np x --Tp)", file=sys.stderr)
            return 2
        try:
            ms_fn, ms_dur, ms_info = make_torque_multisine(
                a.tq_axis, a.Tp, TQMS_NP if a.np is None else a.np, TQMS_AMP if a.tq_amp is None else a.tq_amp,
                TQMS_FMIN if a.fmin is None else a.fmin, TQMS_FMAX if a.fmax is None else a.fmax, a.tq_g1)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
    if a.profile == "force_multisine":
        if a.duration is not None:
            print("--duration not for force_multisine: the duration is --np x --Tp", file=sys.stderr)
            return 2
        try:
            ms_fn, ms_dur, ms_info = make_force_multisine(a.axis or "z", a.Tp, MS_NP if a.np is None else a.np,
                                                          MS_AMP if a.accel_amp is None else a.accel_amp)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
    os.makedirs(a.out, exist_ok=True)
    trigger = os.path.join(a.out, "disturbance_trigger.json")

    from gz.msgs10.boolean_pb2 import Boolean
    from gz.msgs10.clock_pb2 import Clock
    from gz.msgs10.entity_pb2 import Entity
    from gz.msgs10.entity_factory_pb2 import EntityFactory  # noqa: F401  (ensures msgs are importable)
    from gz.msgs10.entity_wrench_pb2 import EntityWrench
    from gz.msgs10.stringmsg_pb2 import StringMsg  # noqa: F401
    # import (and so register) the pose messages up front, before any Node/subscribe: a late import of Pose_V left
    # 'gz.msgs.Pose' unregistered in the callback (TypeError on msg.pose, 100 % vel_none, S112 pre-test)
    from gz.msgs10.pose_pb2 import Pose  # noqa: F401
    from gz.msgs10.pose_v_pb2 import Pose_V
    from gz.transport13 import Node

    log = open(os.path.join(a.out, "disturbance.log"), "w", buffering=1)

    def say(*m):
        print(time.strftime("%H:%M:%S"), *m, file=log)

    def write_summary():
        # read by run_scenario.py into run.json["disturbance"]["injector"]: a gust_x run with vel-None ticks is marked
        if a.profile == "torque_multisine":
            json.dump({"profile": a.profile, "inertia": list(af.inertia),
                       "inertia_total": list(getattr(af, "inertia_total", None) or []), "att_none_ticks": state["att_none"], "updates": state["n"],
                       **{k: v for k, v in ms_info.items() if k != "bins"}}, open(os.path.join(a.out, "disturbance_summary.json"), "w"))
        if a.profile == "gust_x":
            json.dump({"profile": a.profile, "vel_none_ticks": state["vel_none"], "updates": state["n"],
                       "first_valid_vel_sim_s": state["vel_first_t"]}, open(os.path.join(a.out, "disturbance_summary.json"), "w"))

    node = Node()
    fn, dur = PROFILES[a.profile]
    if a.duration is not None:  # S214 G3 scenarios: steady wind held to the scenario end (no clear at the profile's own end)
        dur = a.duration
    if ms_info is not None:
        fn, dur = ms_fn, ms_dur
    wind_given = any(x is not None for x in (a.wind_steady, a.wind_peak, a.wind_dir))
    if wind_given and a.profile != "gust_x":
        print("--wind-* only for --profile gust_x", file=sys.stderr)
        return 2
    if wind_given:
        try:
            st, am, dd = wind_profile_args(a.wind_steady, a.wind_peak, a.wind_dir)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
        fn = lambda t, af_, vel=None, st=st, am=am, dd=dd: gust_x(t, af_, st, am, dd, vel)  # noqa: E731
    af = load_airframe(a.airframe or airframe_from_model(a.model), a.sdf)
    w = f"/world/{a.world}"

    # ---- load the system at runtime ----
    # The python binding cannot build gz.msgs.Plugin ("No message class registered"), so the one-off service call
    # goes through the gz CLI. The ApplyLinkWrench topics are then driven from python.
    import subprocess
    loaded_by = None
    for env in ("GZ_SIM_SERVER_CONFIG_PATH", "PX4_GZ_SERVER_CONFIG"):
        cfg = os.environ.get(env)
        if cfg and os.path.isfile(cfg):
            try:
                if "apply-link-wrench" in open(cfg).read():
                    loaded_by = cfg
                    break
            except OSError:
                pass
    do_add = a.add_system == "yes" or (a.add_system == "auto" and loaded_by is None)
    say(f"add-system={a.add_system}: config check -> {loaded_by!r}; runtime add {'YES' if do_add else 'NO'}")
    if not do_add and loaded_by:
        say(f"ApplyLinkWrench already loaded by {loaded_by}, not added")
    if do_add:
        req = ('entity {id: 1} plugins {filename: "gz-sim-apply-link-wrench-system" '
               'name: "gz::sim::systems::ApplyLinkWrench"}')
        ok = False
        for attempt in range(20):
            r = subprocess.run(["gz", "service", "-s", f"{w}/entity/system/add", "--reqtype", "gz.msgs.EntityPlugin_V",
                                "--reptype", "gz.msgs.Boolean", "--timeout", "3000", "--req", req],
                               capture_output=True, text=True)
            say(f"system add attempt {attempt}: rc={r.returncode} out={r.stdout.strip()!r}")
            if "true" in r.stdout:
                ok = True
                break
            time.sleep(1)
        if not ok:
            say("FAILED to add ApplyLinkWrench system")
            return 2
    time.sleep(1.0)

    pub = node.advertise(f"{w}/wrench", EntityWrench)  # one-step wrench, re-sent at every clock tick
    pub_clear = node.advertise(f"{w}/wrench/clear", Entity)
    time.sleep(1.0)

    def entity():
        e = Entity()
        e.name = f"{a.model}::{a.link}"
        e.type = Entity.LINK
        return e

    csv = open(os.path.join(a.out, "disturbance.csv"), "w", buffering=1)
    csv.write("sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz\n")
    state = {"onset": None, "t": None, "ended": False, "last_pub": None, "n": 0, "stop": False, "t_end_sim": None, "vel_none": 0, "vel_first_t": None, "att_none": 0, "q": None}
    wall0 = time.time()

    def apply(wr):
        m = EntityWrench()
        m.entity.CopyFrom(entity())
        m.wrench.force.x, m.wrench.force.y, m.wrench.force.z = wr[0:3]
        m.wrench.torque.x, m.wrench.torque.y, m.wrench.torque.z = wr[3:6]
        pub.publish(m)

    pv = PoseVelocity()

    def on_pose(msg):  # /world/<w>/pose/info: pose of every entity, stamped with sim time
        for p in msg.pose:
            if p.name == a.model:
                o = p.orientation
                state["q"] = (o.w, o.x, o.y, o.z)
                pv.update(msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9, (p.position.x, p.position.y, p.position.z))
                return

    def on_clock(msg):
        t = msg.sim.sec + msg.sim.nsec * 1e-9
        state["t"] = t
        if state["onset"] is None:
            if os.path.exists(trigger):
                try:
                    state["onset"] = json.load(open(trigger))["onset_px4_s"] + CLOCK_OFFSET_S
                    say(f"trigger: onset gz sim time {state['onset']:.3f} (now {t:.3f})")
                except (ValueError, KeyError):
                    pass
            return
        tp = t - state["onset"]
        if tp < 0 or state["ended"]:
            return
        if tp >= dur:
            wr = (0.0,) * 6
            state["ended"], state["t_end_sim"] = True, t
            pub_clear.publish(entity())
            say(f"profile ended at sim {t:.3f}, wrench cleared")
            write_summary()
        else:
            if a.profile == "gust_x":  # air-relative drag: feed the vehicle ground-truth velocity (None until 2 pose samples)
                wr = fn(tp, af, vel=pv.vel)
                state["vel_none"] += pv.vel is None
                if pv.vel is not None and state["vel_first_t"] is None:
                    state["vel_first_t"] = t
                    write_summary()
            else:
                wr = fn(tp, af)
                if a.profile in BODY_PROFILES:   # body (FLU) torque -> gz world frame with the latest model orientation
                    if state["q"] is None:
                        state["att_none"] += 1
                        wr = (0.0,) * 6
                    else:
                        wr = (*wr[0:3], *rotate_body_to_world(state["q"], wr[3:6]))
            apply(wr)
        state["n"] += 1
        csv.write(f"{t:.4f},{t - CLOCK_OFFSET_S:.4f}," + ",".join(f"{x:.5f}" for x in wr) + "\n")

    if not node.subscribe(Pose_V, f"{w}/pose/info", on_pose):
        say("subscribe to pose/info failed")
        return 3
    if not node.subscribe(Clock, f"{w}/clock", on_clock):
        say("subscribe to clock failed")
        return 3
    say(f"airframe {af.name}: mass {af.mass:.4f} kg, inertia {af.inertia}, CdA {af.cda}, cop_z {af.cop_z}, source {af.source}")
    if getattr(af, "inertia_total", None):
        say(inertia_total_line(af))
    if ms_info is not None and a.profile == "force_multisine":
        say(f"force_multisine: axis {ms_info['axis']} (NED) Tp {ms_info['Tp']} s np {ms_info['np']} rms {ms_info['amp_rms']} m/s^2 "
            f"= force rms {ms_info['amp_rms'] * af.mass:.5f} N; bins {ms_info['bins']}")
    if a.profile == "torque_multisine":
        i_ax = TQMS_AXES[ms_info["axis"]]
        say(f"torque_multisine: axis {ms_info['axis']} (FRD body) Tp {ms_info['Tp']} s np {ms_info['np']} amp {ms_info['amp_norm']} per sine "
            f"(normalised torque) G1 {ms_info['g1']} I {(getattr(af, 'inertia_total', None) or af.inertia)[i_ax]} -> {ms_info['amp_norm'] * ms_info['g1'] * (getattr(af, 'inertia_total', None) or af.inertia)[i_ax]:.5f} N m per sine; "
            f"{len(ms_info['bins'])} bins {ms_info['freqs_hz'][0]}..{ms_info['freqs_hz'][-1]} Hz")
    say(f"profile {a.profile}, duration {dur} s; waiting for trigger {trigger}")
    signal.signal(signal.SIGTERM, lambda *_: state.update(stop=True))
    signal.signal(signal.SIGINT, lambda *_: state.update(stop=True))
    while not state["stop"] and time.time() - wall0 < a.wall_timeout:
        if state["t_end_sim"] is not None and state["t"] - state["t_end_sim"] > a.stop_after:
            break
        time.sleep(0.2)
    pub_clear.publish(entity())
    say(f"exit, {state['n']} wrench updates, {state['vel_none']} gust_x updates without a velocity (legacy force), "
        f"first valid velocity at sim {state['vel_first_t']}")
    write_summary()
    csv.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

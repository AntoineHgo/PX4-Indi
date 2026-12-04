#!/usr/bin/env python3
"""
Feasibility test: guaranteed tracking tubes for discrete-time INDI, roll-rate axis only.

Usage
    python sim_indi_interval.py selftest   # model/truth consistency + identity checks
    python run_experiments.py              # every experiment, figures/, results/results.json

Everything (truth, controller, interval class, inclusions A, tubes B, experiments) lives in this
file on purpose: it is a throw-away feasibility test, not a library.

Naming
    w      roll rate omega [rad/s]            Delta  half-differential rotor speed (Om_L-Om_R)/2 [rad/s]
    ut     torque-space actuator (Om_L^2-Om_R^2)/(4 Om_h) [rad/s]; equals Delta at hover collective
    x_a    the controller's actuator variable: Delta (baseline) or ut (eRPM-scheduled)
    Uc     INDI command for x_a                   z_k    mean of x_a over control step k
    r      reference acceleration w_dot_ref       wr     reference rate (Euler integral of r)
    dbar   step-mean of tau_ext/J                 theta  (k_tau/J) / nominal, constant per flight
    g0     nominal effectiveness at hover collective [(rad/s^2)/(rad/s)]
"""
import os
import sys
import time

import numpy as np
from scipy import signal as sps
from scipy.optimize import linprog
from scipy.sparse import diags, vstack, csr_matrix

HERE = os.path.dirname(os.path.abspath(__file__))

# =============================================================================
# Configuration (SI units; replace with flight-log values later)
# =============================================================================
CFG = dict(
    # --- airframe / rotors (~1.5 kg X-quad, 9-inch props) ---
    m=1.5,            # mass [kg]
    J=0.015,          # roll inertia J_xx [kg m^2]
    arm=0.25,         # motor arm length [m]; lateral lever l_y = arm/sqrt(2)
    kT=4.5e-6,        # rotor thrust coefficient [N/(rad/s)^2] -> hover ~904 rad/s
    Om_min=100.0,     # min rotor speed [rad/s]
    Om_max=1450.0,    # max rotor speed [rad/s]
    tau_m=0.030,      # NOMINAL motor time constant (used by the controller feedforward and A*) [s]
    tau_unc=0.10,     # constant unknown motor time constant tau_b in tau_m*[1-u, 1+u] (identification)
    tau_asym0=0.0,    # identified nominal up/down asymmetry a0: tau_up = tau_b(1+a), tau_down = tau_b(1-a)
    tau_asym=0.0,     # constant unknown deviation of the asymmetry: a in a0 +- tau_asym
    asym_mode='structured',  # 'structured' (kappa_bar cells + kappa_a*min(|e_m|,|e_d|)) or 'unstructured'
    # --- collective (from the outer loops; varies the effectiveness) ---
    coll_amp=0.20,    # collective command Om_c = Om_h (1 + sigma), |sigma| <= coll_amp
    coll_rate=2.0,    # |d sigma/dt| <= coll_rate [1/s]
    # --- external torque: |tau_ext| <= tau_ext_max, |d tau_ext/dt| <= tau_ext_rate_max ---
    tau_ext_max=0.10,       # [N m]   -> 6.7 rad/s^2
    tau_ext_rate_max=2.0,   # [N m/s] -> 133 rad/s^3
    # --- sensors ---
    gyro_noise=0.01,        # |n_g| bound [rad/s], i.i.d. uniform
    vib_amp=0.10,           # gyro vibration amplitude [rad/s]
    vib_band=(125.0, 165.0),  # vibration frequency band [Hz]
    rpm_noise=3.0,          # |n_rpm| bound per motor [rad/s]
    d_gyro=(1, 2),          # admissible gyro delays [control samples]
    d_rpm=(1, 2),           # admissible eRPM delays [control samples]
    # --- controller ---
    T=1e-3,           # control sample time [s]
    f_lpf=50.0,       # 2nd-order Butterworth cutoff (gyro derivative and u0, same filter) [Hz]
    K=20.0,           # rate P gain [1/s]
    eps_g=0.10,       # theta = (k_tau/J)/(k_tau/J)_nominal in [1-eps, 1+eps] (constant per flight)
    tau_ff=0.0,       # motor-lag feedforward: nu = w_dot_ref + tau_ff*w_ddot_ref + K(...) [s]
    sched=False,      # eRPM-scheduled effectiveness = INDI in torque space (u ~ Om^2 from eRPM)
    # --- reference class ---
    ref_acc_max=20.0,    # |w_dot_ref| [rad/s^2]
    ref_jerk_max=200.0,  # |w_ddot_ref| [rad/s^3] (on the discrete difference)
    ref_rate_max=3.0,    # |w_ref| [rad/s] (MC realism only)
    # --- simulation / tube numerics ---
    dt_fine=1e-4,     # truth integration step [s] (10 kHz)
    t_end=3.0,        # run length [s]
    t_ss=0.5,         # start of the "steady-state" metric window [s]
    n_cells=10,       # sub-intervals of [theta] (constant parameter -> hull over cells is sound)
    n_tau_cells=4,    # sub-intervals of [tau_b] (constant parameter -> hull over cells is sound)
)

# Configurations compared in the report. 'v1' reproduces the first report (constant collective,
# exactly known symmetric tau, eps 0.3 lumping all effectiveness uncertainty).
VARIANTS = {
    'v1':       dict(eps_g=0.3, tau_unc=0.0, coll_amp=0.0, tau_ff=0.0, sched=False),
    'v1_ff':    dict(eps_g=0.3, tau_unc=0.0, coll_amp=0.0, tau_ff=0.030, sched=False),
    'base':     dict(tau_ff=0.0, sched=False),
    'ff':       dict(tau_ff=0.030, sched=False),
    'sched':    dict(tau_ff=0.0, sched=True),
    'ff_sched': dict(tau_ff=0.030, sched=True),
    # third iteration: realistic asymmetric motors (tau_down/tau_up = 1.5, identified +-3 %), then the
    # tightened but realistic input bounds (see TIGHT), both with feedforward + eRPM scheduling
    'ff_sched_asym': dict(tau_ff=0.030, sched=True, tau_asym0=-0.2, tau_asym=0.03),
    'tight_sym': dict(tau_ff=0.030, sched=True, tau_unc=0.05, coll_rate=1.0, tau_ext_rate_max=0.5),
    'tight': dict(tau_ff=0.030, sched=True, tau_asym0=-0.2, tau_asym=0.03,
                  tau_unc=0.05, coll_rate=1.0, tau_ext_rate_max=0.5),
}
# Third-iteration bound changes ('tight'), each with its source (see REPORT.md):
#   tau_unc 0.10 -> 0.05       per-direction eRPM identification (indi_flight actc_grid_s209: +-3.7 %)
#   coll_rate 2.0 -> 1.0 1/s   PX4 MPC_JERK_MAX = 8 m/s^3 gives |sigma_dot| ~ 0.4 1/s; x2.4 for feedback
#   tau_ext_rate 2.0 -> 0.5    full 0.1 N m bound reached in >= 0.2 s (gust torque bandwidth ~1 Hz)


def phi1(tau, T):
    return tau / T * (1 - np.exp(-T / tau))


def phi2(tau, T):
    return tau / (2 * T) * (1 - np.exp(-2 * T / tau))


def tau_cell(lo, hi):
    """Nominal tau_c (harmonic centre) and beta = max |1/tau - 1/tau_c| over [lo, hi]."""
    tc = 2 * lo * hi / (lo + hi)
    return dict(tau_c=tc, beta=0.5 * (1 / lo - 1 / hi), lo=lo, hi=hi)


def derive(cfg):
    """Derived constants. g0 = effectiveness at hover collective; true accel from the rotors is
    theta*g0*ut exactly (ut = (Om_L^2-Om_R^2)/(4 Om_h)), i.e. theta*g0*s*Delta with s = mean
    rotor speed / Om_h."""
    p = dict(cfg)
    T = cfg['T']
    p['Om_h'] = np.sqrt(cfg['m'] * 9.81 / (4 * cfg['kT']))
    p['l_y'] = cfg['arm'] / np.sqrt(2)
    p['k_tau'] = 2 * p['l_y'] * cfg['kT']
    p['g_hat'] = 4 * p['k_tau'] * p['Om_h'] / cfg['J']               # g0 (controller value)
    p['th_lo'], p['th_hi'] = 1 - cfg['eps_g'], 1 + cfg['eps_g']
    p['g_lo'], p['g_hi'] = p['g_hat'] * p['th_lo'], p['g_hat'] * p['th_hi']
    u, al = cfg['tau_unc'], cfg['tau_asym']
    p['tb_lo'], p['tb_hi'] = cfg['tau_m'] * (1 - u), cfg['tau_m'] * (1 + u)       # constant part
    a_lo, a_hi = cfg['tau_asym0'] - al, cfg['tau_asym0'] + al
    assert -1 < a_lo and a_hi < 1
    p['a_lo'], p['a_hi'], p['a_max'] = a_lo, a_hi, max(abs(a_lo), abs(a_hi))
    p['structured'] = cfg['asym_mode'] == 'structured'
    p['tup_lo'], p['tup_hi'] = p['tb_lo'] * (1 + a_lo), p['tb_hi'] * (1 + a_hi)   # spinning up
    p['tdn_lo'], p['tdn_hi'] = p['tb_lo'] * (1 - a_hi), p['tb_hi'] * (1 - a_lo)   # spinning down
    p['tau_lo'], p['tau_hi'] = min(p['tup_lo'], p['tdn_lo']), max(p['tup_hi'], p['tdn_hi'])  # any tau
    # mean rate kappa_bar = (1/tau_up + 1/tau_down)/2 = 1/(tau_b (1-a^2)) =: 1/tau_bar (constant)
    a2_lo = 0.0 if a_lo <= 0 <= a_hi else min(a_lo ** 2, a_hi ** 2)
    p['tbar_lo'], p['tbar_hi'] = p['tb_lo'] * (1 - p['a_max'] ** 2), p['tb_hi'] * (1 - a2_lo)
    c0 = tau_cell(p['tau_lo'], p['tau_hi'])
    p['tau_c'], p['beta'] = c0['tau_c'], c0['beta']
    p['a'] = np.exp(-T / cfg['tau_m'])
    p['c'] = cfg['tau_m'] / T * (1 - p['a'])
    p['b_lpf'], p['a_lpf'] = sps.butter(2, cfg['f_lpf'], fs=1 / T)
    p['K_steps'] = int(round(cfg['t_end'] / T))
    p['M'] = int(round(T / cfg['dt_fine']))
    assert abs(p['M'] * cfg['dt_fine'] - T) < 1e-12, "T must be a multiple of dt_fine"
    p['k_ss'] = int(round(cfg['t_ss'] / T))
    p['rho_c'] = cfg['coll_rate'] * p['Om_h'] if cfg['coll_amp'] > 0 else 0.0   # collective rate bound [rad/s^2]
    # differential headroom at the extreme collective (no-saturation precondition)
    p['Dmax'] = min(cfg['Om_max'] - p['Om_h'] * (1 + cfg['coll_amp']),
                    p['Om_h'] * (1 - cfg['coll_amp']) - cfg['Om_min'])
    # a-priori collective tracking lag (with |Delta_c - Delta| <= 2 Dmax) and speed-ratio range
    a_c = np.exp(-T / p['tau_c'])
    W_ap = 2 * p['Dmax']
    if p['a_max'] == 0:   # symmetric motors: mean speed is a first-order lag of the collective command
        p['L_ap'] = p['rho_c'] * T / (1 - np.exp(-T / p['tau_hi']))
    elif p['structured']:  # mean-speed lag forced by kappa_a * max(|e_m|, |e_d|), |kappa_a| <= a kappa_bar
        L0, r = p['rho_c'] * T / (1 - np.exp(-T / p['tbar_hi'])), p['a_max']
        p['L_ap'] = L0 + r * max(W_ap, L0 / (1 - r))
    else:
        assert p['tau_c'] * p['beta'] < 1, "tau range too wide for the small-gain bound"
        p['L_ap'] = (p['rho_c'] * T / (1 - a_c) + p['tau_c'] * p['beta'] * W_ap) / (1 - p['tau_c'] * p['beta'])
    p['s_hi_ap'] = 1 + cfg['coll_amp'] + p['L_ap'] / p['Om_h']
    p['W_ap'] = W_ap
    # bound on the controller's eRPM actuator measurement noise
    n = cfg['rpm_noise']
    p['n_act'] = n * p['s_hi_ap'] + n ** 2 / (4 * p['Om_h']) if cfg['sched'] else n
    p['n_ut'] = n * p['s_hi_ap'] + n ** 2 / (4 * p['Om_h'])  # torque-space measurement noise (A*)
    p['s_const'] = cfg['coll_amp'] == 0 and p['a_max'] == 0  # mean rotor speed stays at hover
    p['user_formula_ok'] = p['s_const'] and u == 0 and not cfg['sched']
    return p


# =============================================================================
# Interval arithmetic
# =============================================================================
class Interval:
    """Closed interval [lo, hi]; lo/hi may be numpy arrays (element-wise intervals).

    NOTE: no outward rounding. Endpoints are computed in round-to-nearest IEEE arithmetic, so an
    enclosure is only guaranteed up to ~1e-15 relative error. Acceptable for a feasibility test;
    a certified implementation must round lo toward -inf and hi toward +inf.
    """
    __array_ufunc__ = None

    def __init__(self, lo, hi=None):
        self.lo = np.asarray(lo, dtype=float)
        self.hi = np.asarray(lo if hi is None else hi, dtype=float)

    @staticmethod
    def sym(r):
        r = np.asarray(r, dtype=float)
        return Interval(-r, r)

    @staticmethod
    def _c(o):
        return o if isinstance(o, Interval) else Interval(o, o)

    def __add__(self, o):
        o = Interval._c(o)
        return Interval(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, o):
        o = Interval._c(o)
        return Interval(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return Interval._c(o) - self

    def __mul__(self, o):
        o = Interval._c(o)
        prods = [self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi]
        return Interval(np.minimum.reduce(prods), np.maximum.reduce(prods))

    __rmul__ = __mul__

    def __truediv__(self, s):
        assert not isinstance(s, Interval)
        return self * (1.0 / np.asarray(s, dtype=float))

    def sqr(self):
        lo2, hi2 = self.lo ** 2, self.hi ** 2
        lo = np.where(self.lo > 0, lo2, np.where(self.hi < 0, hi2, 0.0))
        return Interval(lo, np.maximum(lo2, hi2))

    def hull(self, o):
        o = Interval._c(o)
        return Interval(np.minimum(self.lo, o.lo), np.maximum(self.hi, o.hi))

    def width(self):
        return self.hi - self.lo

    def mid(self):
        return 0.5 * (self.lo + self.hi)

    def mag(self):
        return np.maximum(np.abs(self.lo), np.abs(self.hi))

    def contains(self, x):
        return (self.lo <= x) & (x <= self.hi)

    def __repr__(self):
        return f"Interval({self.lo}, {self.hi})"


# =============================================================================
# Controller (shared verbatim by the truth simulation and the linear model)
# =============================================================================
def biquad(state, x, b, a):
    """Direct-form-II-transposed biquad; state (...,2)."""
    y = b[0] * x + state[..., 0]
    s0 = b[1] * x - a[1] * y + state[..., 1]
    s1 = b[2] * x - a[2] * y
    return y, np.stack([s0, s1], axis=-1)


def indi_law(cs, w_meas, A_meas, wr, r, p):
    """PX4-style INDI rate law for one axis, in the controller's actuator variable x_a.
    w_dot estimate = finite difference of LPF2(gyro); u0 = LPF2(eRPM actuator) (same filter).
    Optional motor-lag feedforward tau_ff * w_ddot_ref (discrete difference of w_dot_ref)."""
    wf, fg = biquad(cs['fg'], w_meas, p['b_lpf'], p['a_lpf'])
    wdm = (wf - cs['wfp']) / p['T']
    u0, fr = biquad(cs['fr'], A_meas, p['b_lpf'], p['a_lpf'])
    nu = r + p['tau_ff'] * (r - cs['rp']) / p['T'] + p['K'] * (wr - w_meas)
    Uc = u0 + (nu - wdm) / p['g_hat']
    return Uc, dict(fg=fg, wfp=wf, fr=fr, rp=r), dict(wdm=wdm, u0=u0, nu=nu)


# =============================================================================
# Scenario generation (all realisations respect the stated bounds)
# =============================================================================
def bump(t, t0, dur):
    """sin^2 bump of unit area (derivative of a smooth step)."""
    x = (t - t0) / dur
    return np.where((x >= 0) & (x <= 1), 2.0 / dur * np.sin(np.pi * x) ** 2, 0.0)


def edge(t, t0, dur):
    """C1 smooth step 0 -> 1 over [t0, t0+dur]."""
    x = np.clip((t - t0) / dur, 0, 1)
    return x - np.sin(2 * np.pi * x) / (2 * np.pi)


def gen_reference(p, n, rng):
    """w_dot_ref sequences: smoothed steps + a ramp segment + a sinusoid, scaled so one of the
    class bounds (|r|, |r_k-r_{k-1}|/T, |w_ref|) is active. r_{-1}=r_0=0."""
    K, T = p['K_steps'], p['T']
    t = np.arange(K) * T
    R = np.zeros((n, K))
    for i in range(n):
        r = np.zeros(K)
        for _ in range(rng.integers(2, 5)):
            r += rng.uniform(-2, 2) * bump(t, rng.uniform(0.1, p['t_end'] - 0.4), rng.uniform(0.05, 0.25))
        t1 = rng.uniform(0.1, p['t_end'] - 0.7)
        r += rng.uniform(-10, 10) * (edge(t, t1, 0.05) - edge(t, t1 + rng.uniform(0.1, 0.5), 0.05))
        f = rng.uniform(0.5, 4.0)
        r += rng.uniform(0, 1.5) * 2 * np.pi * f * np.cos(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi)) * edge(t, 0.1, 0.3)
        r[t < 0.05] = 0.0
        wr = T * np.cumsum(r)
        s = min(p['ref_acc_max'] / np.abs(r).max(),
                T * p['ref_jerk_max'] / np.abs(np.diff(r, prepend=0.0)).max(),
                p['ref_rate_max'] / np.abs(wr).max())
        R[i] = s * r
    return R


def gen_disturbance(p, n, rng):
    """tau_ext/J on the fine grid: filtered steps + sinusoids + band-limited noise, zero at start,
    scaled so |d|<=d_bar and |d_dot|<=dd_bar (one of them active)."""
    h = p['dt_fine']
    Nf = p['K_steps'] * p['M']
    tf = np.arange(Nf + 1) * h
    bl, al = sps.butter(2, 8.0, fs=1 / h)
    noise = sps.lfilter(bl, al, rng.standard_normal((n, Nf + 1)), axis=1)
    D = np.zeros((n, Nf + 1))
    win = edge(tf, 0.02, 0.25)
    d_bar, dd_bar = p['tau_ext_max'] / p['J'], p['tau_ext_rate_max'] / p['J']
    for i in range(n):
        d = np.zeros(Nf + 1)
        for _ in range(3):
            ti = rng.uniform(0.1, p['t_end'])
            d += rng.uniform(-1, 1) * (1 - np.exp(-np.maximum(tf - ti, 0) / rng.uniform(0.02, 0.1)))
        for _ in range(2):
            d += rng.uniform(0, 1) * np.sin(2 * np.pi * rng.uniform(0.3, 5.0) * tf + rng.uniform(0, 2 * np.pi))
        d += rng.uniform(0.2, 1.0) * noise[i] / noise[i].std()
        d *= win
        D[i] = min(d_bar / np.abs(d).max(), dd_bar / (np.abs(np.diff(d)).max() / h)) * d
    return D


def gen_collective(p, n, rng):
    """sigma_k (collective command Om_c = Om_h(1+sigma)), ZOH at the control rate, zero at start,
    scaled so |sigma|<=coll_amp and |sigma_k - sigma_{k-1}| <= coll_rate*T (one active)."""
    K, T = p['K_steps'], p['T']
    if p['coll_amp'] == 0:
        return np.zeros((n, K))
    t = np.arange(K) * T
    S = np.zeros((n, K))
    for i in range(n):
        s = np.zeros(K)
        for _ in range(3):
            s += rng.uniform(0, 1) * np.sin(2 * np.pi * rng.uniform(0.2, 3.0) * t + rng.uniform(0, 2 * np.pi))
        s += rng.uniform(-1, 1) * edge(t, rng.uniform(0.3, p['t_end'] - 0.3), rng.uniform(0.05, 0.3))
        s *= edge(t, 0.02, 0.3)
        S[i] = min(p['coll_amp'] / np.abs(s).max(),
                   p['coll_rate'] * T / np.abs(np.diff(s, prepend=0.0)).max()) * s
    return S


def _draw_tau(p, n, rng):
    tb = rng.uniform(p['tb_lo'], p['tb_hi'], n)
    a = p['tau_asym0'] + p['tau_asym'] * rng.uniform(-1, 1, n)
    return dict(tau_up=tb * (1 + a), tau_down=tb * (1 - a))


def draw_scenario(p, n, rng):
    K, T = p['K_steps'], p['T']
    t = np.arange(K) * T
    fv = rng.uniform(*p['vib_band'], n)
    return dict(
        theta=1 + p['eps_g'] * rng.uniform(-1, 1, n),
        **_draw_tau(p, n, rng),
        dg=rng.choice(np.atleast_1d(p['d_gyro']), n),
        dr=rng.choice(np.atleast_1d(p['d_rpm']), n),
        r=gen_reference(p, n, rng),
        d=gen_disturbance(p, n, rng),
        coll=gen_collective(p, n, rng),
        ng=p['gyro_noise'] * rng.uniform(-1, 1, (n, K)),
        nL=p['rpm_noise'] * rng.uniform(-1, 1, (n, K)),
        nR=p['rpm_noise'] * rng.uniform(-1, 1, (n, K)),
        v=p['vib_amp'] * np.sin(2 * np.pi * fv[:, None] * t[None, :] + rng.uniform(0, 2 * np.pi, n)[:, None]),
    )


# =============================================================================
# Truth simulation (10 kHz), vectorised over runs
# =============================================================================
def simulate(p, sc):
    """J w_dot = k_tau (Om_L^2 - Om_R^2) + tau_ext; per-motor first-order lag with ASYMMETRIC time
    constants (tau_up when spinning up, tau_down when spinning down) and command saturation;
    collective command from the outer loop; ZOH commands; sensors sampled at control instants with
    integer delays. Rotor speed integrated exactly, Om^2 analytically, tau_ext by trapezoid."""
    n = len(sc['theta'])
    K, M, T, h = p['K_steps'], p['M'], p['T'], p['dt_fine']
    Omh = p['Om_h']
    thg = p['g_hat'] * sc['theta']           # theta*g0
    ktJ = thg / (4 * Omh)                     # k_tau_true / J
    tu, td = sc['tau_up'], sc['tau_down']
    Eu, Ed = np.exp(-h / tu), np.exp(-h / td)
    idx = np.arange(n)
    dg, dr = sc['dg'].astype(int), sc['dr'].astype(int)

    W = np.zeros((n, K + 1))
    WR = np.zeros((n, K + 1))
    OL = np.full((n, K + 1), Omh)
    OR = np.full((n, K + 1), Omh)
    names = ['Uc', 'Dc', 'cL', 'cR', 'u0', 'wdm', 'nu', 'wmeas', 'Ameas', 'OLm', 'ORm', 'Utm', 'dbar', 'accu']
    rec = {k: np.zeros((n, K)) for k in names}
    sat = np.zeros((n, K), dtype=bool)
    cs = dict(fg=np.zeros((n, 2)), wfp=np.zeros(n), fr=np.zeros((n, 2)), rp=np.zeros(n))
    w, oL, oR, wr = np.zeros(n), np.full(n, Omh), np.full(n, Omh), np.zeros(n)
    d = sc['d']
    for k in range(K):
        jg = k - dg
        w_meas = np.where(jg >= 0, W[idx, np.maximum(jg, 0)], 0.0) + sc['ng'][:, k] + sc['v'][:, k]
        jr = np.maximum(k - dr, 0)
        OLm, ORm = OL[idx, jr] + sc['nL'][:, k], OR[idx, jr] + sc['nR'][:, k]
        Utm = (OLm ** 2 - ORm ** 2) / (4 * Omh)
        A_meas = Utm if p['sched'] else (OLm - ORm) / 2
        Uc, cs, aux = indi_law(cs, w_meas, A_meas, wr, sc['r'][:, k], p)
        Dc = Omh * Uc / ((OLm + ORm) / 2) if p['sched'] else Uc      # eRPM-scheduled split
        Omc = Omh * (1 + sc['coll'][:, k])
        cL = np.clip(Omc + Dc, p['Om_min'], p['Om_max'])
        cR = np.clip(Omc - Dc, p['Om_min'], p['Om_max'])
        EL, tL = np.where(cL > oL, Eu, Ed), np.where(cL > oL, tu, td)
        ER, tR = np.where(cR > oR, Eu, Ed), np.where(cR > oR, tu, td)
        acc_sum = np.zeros(n)
        d_sum = np.zeros(n)
        for j in range(M):
            jj = k * M + j
            xL, xR = oL - cL, oR - cR
            iL = cL ** 2 * h + 2 * cL * xL * tL * (1 - EL) + xL ** 2 * tL / 2 * (1 - EL ** 2)
            iR = cR ** 2 * h + 2 * cR * xR * tR * (1 - ER) + xR ** 2 * tR / 2 * (1 - ER ** 2)
            au = ktJ * (iL - iR)
            dd = 0.5 * h * (d[:, jj] + d[:, jj + 1])
            w = w + au + dd
            oL, oR = cL + xL * EL, cR + xR * ER
            acc_sum += au
            d_sum += dd
        W[:, k + 1], OL[:, k + 1], OR[:, k + 1] = w, oL, oR
        wr = wr + T * sc['r'][:, k]
        WR[:, k + 1] = wr
        for key, val in (('Uc', Uc), ('Dc', Dc), ('cL', cL), ('cR', cR), ('u0', aux['u0']),
                         ('wdm', aux['wdm']), ('nu', aux['nu']), ('wmeas', w_meas), ('Ameas', A_meas),
                         ('OLm', OLm), ('ORm', ORm), ('Utm', Utm), ('dbar', d_sum / T), ('accu', acc_sum / T)):
            rec[key][:, k] = val
        sat[:, k] = (cL != Omc + Dc) | (cR != Omc - Dc)
    rec.update(W=W, WR=WR, OL=OL, OR=OR, Dk=(OL - OR) / 2, Utk=(OL ** 2 - OR ** 2) / (4 * Omh),
               sat=sat, g=thg)
    return rec


# =============================================================================
# Closed-loop model for tube B2: exact sampled LTI nominal (theta_c, tau_c, collective at hover)
# plus bounded perturbation channels q1, q2 (actuator) and the 'acc' channel (= dist input)
# =============================================================================
INPUTS = ['ref', 'dist', 'gyro_noise', 'vib', 'rpm_noise', 'q1', 'q2']
OUTPUTS = ['e_w', 'z', 'Uc', 'Uc-x', 'x']


def model_step(x, u, gval, tau, p, dg, dr):
    """One control step. x:(B,nx), u:(B,7). x_a(k+1) = a x_a + (1-a) Uc + q1;
    z = Uc + c (x_a - Uc) + q2 (exact step mean when q1=q2=0)."""
    T = p['T']
    a = np.exp(-T / tau)
    c = tau / T * (1 - a)
    w, X = x[:, 0], x[:, 1]
    gh, rh = x[:, 2:2 + dg], x[:, 2 + dg:2 + dg + dr]
    o = 2 + dg + dr
    cs = dict(fg=x[:, o:o + 2], wfp=x[:, o + 2], fr=x[:, o + 3:o + 5], rp=x[:, o + 6])
    wr = x[:, o + 5]
    r, dd, ng, v, nr, q1, q2 = (u[:, i] for i in range(7))
    w_meas = (gh[:, dg - 1] if dg else w) + ng + v
    A_meas = (rh[:, dr - 1] if dr else X) + nr
    Uc, cs2, _ = indi_law(cs, w_meas, A_meas, wr, r, p)
    z = Uc + c * (X - Uc) + q2
    gh2 = np.column_stack([w, gh[:, :-1]]) if dg else gh
    rh2 = np.column_stack([X, rh[:, :-1]]) if dr else rh
    x2 = np.column_stack([w + T * (gval * z + dd), a * X + (1 - a) * Uc + q1, gh2, rh2,
                          cs2['fg'], cs2['wfp'], cs2['fr'], wr + T * r, cs2['rp']])
    y = np.column_stack([w - wr, z, Uc, Uc - X, X])
    return x2, y


def lti(p, gval, tau, dg, dr):
    nx = 9 + dg + dr
    x2, y = model_step(np.eye(nx), np.zeros((nx, 7)), gval, tau, p, dg, dr)
    A, C = x2.T, y.T
    x2, y = model_step(np.zeros((7, nx)), np.eye(7), gval, tau, p, dg, dr)
    return A, x2.T, C, y.T


def impulse(A, B, C, D, N):
    H = np.empty((N, C.shape[0], B.shape[1]))
    H[0] = D
    X = B.copy()
    for m in range(1, N):
        H[m] = C @ X
        X = A @ X
    return H


def input_bound(h, amp, rate=None, sine_gain=None):
    """Sound bound on |sum_i h_i w_{k-i}| for every k (zero initial state, w_{<0}=0).
    (a) |w|<=amp:                    amp * sum_{i<=k} |h_i|
    (b) + |w_k-w_{k-1}|<=rate:        |H(1)| amp + rate * sum_{j<=k} |s_inf - s_j|
    (c) from rest with rate bound:    rate * sum_{m<=k} |s_m|          (s = step response)
    (d) pure sinusoid amplitude amp:  amp * max_band|H(e^jt)| + amp * sum_{i>k}|h_i|
    The minimum of sound bounds is sound."""
    ah = np.abs(h)
    out = amp * np.cumsum(ah)
    if rate is not None:
        s = np.cumsum(h)
        out = np.minimum(out, rate * np.cumsum(np.abs(s)))
        out = np.minimum(out, abs(s[-1]) * amp + rate * np.cumsum(np.abs(s[-1] - s)))
    if sine_gain is not None:
        out = np.minimum(out, amp * sine_gain + amp * (ah.sum() - np.cumsum(ah)))
    return out


def input_specs(p):
    T = p['T']
    return [dict(amp=p['ref_acc_max'], rate=T * p['ref_jerk_max']),
            dict(amp=p['tau_ext_max'] / p['J'], rate=T * p['tau_ext_rate_max'] / p['J']),
            dict(amp=p['gyro_noise']),
            dict(amp=p['vib_amp']),
            dict(amp=p['n_act'])]


def band_matrix(p, N):
    f = np.linspace(*p['vib_band'], 241)
    return np.exp(-1j * np.outer(2 * np.pi * f * p['T'], np.arange(N)))


def perturbation_fixed_point(p, B0, Lacc, Lq, th_c, r_th, tc):
    """Small-gain closure. Unknown sup-bounds b = [Z, U, V, X] of the outputs z, Uc, Uc-x, x_a,
    the actuator perturbation q (q1 = int e^{..} q, q2 = mean of the same) and the accel
    perturbation p_acc = (true accel - g_c z) which enters exactly like tau_ext/J.
      baseline  (x_a = Delta): q = q_Delta from asymmetric/uncertain tau,
                               p_acc = g0 (theta s - theta_c) Delta  (collective varies s)
      scheduled (x_a = ut):    q = Uc(s/s_m - 1)/tau_c + s_dot Delta + s q_Delta,
                               p_acc = g0 (theta - theta_c) z_true
    Structured asymmetry (asym_mode='structured'): per motor Om_dot = kb e + ka |e| (e = c - Om,
    kb = (1/tau_up + 1/tau_down)/2 constant and gridded, ka = (1/tau_up - 1/tau_down)/2 = -a kb), so
      Delta_dot   = kb e_d + ka (|e_L|-|e_R|)/2,  |(|e_L|-|e_R|)/2| <= min(|e_m|, |e_d|)
      Om_bar_dot  = kb e_m + ka (|e_L|+|e_R|)/2,   (|e_L|+|e_R|)/2  =  max(|e_m|, |e_d|)
    with e_m = Om_c - Om_bar (collective lag) and e_d = Delta_c - Delta (differential lag).
    Returns the bounds and the derived quantities, or None if the iteration diverges."""
    T, Omh, n = p['T'], p['Om_h'], p['rpm_noise']
    tau_c, beta, sig = tc['tau_c'], tc['beta'], p['coll_amp']
    asym = p['a_max'] > 0
    structured = p['structured']
    ka, r_a = tc.get('ka', 0.0), p['a_max']
    a_c = np.exp(-T / tau_c)
    c_c = tau_c / T * (1 - a_c)
    kq1, kq2 = tau_c * (1 - a_c), tau_c * (1 - c_c)
    drmax = max(np.atleast_1d(p['d_rpm']))
    g0 = p['g_hat']

    def F(v):
        Z, U, V, X, q = v
        mbar = max(X, U) + q * T
        xi = 0.0
        for _ in range(3):          # xi <-> W <-> L <-> Omdot inner consistency
            W = (V + q * T + U * xi) / (1 - sig) if p['sched'] else V + q * T
            if p['s_const']:
                L = 0.0
            elif structured:
                L0 = p['rho_c'] * T / (1 - np.exp(-T / tc['hi']))
                L = L0 + r_a * max(W, L0 / (1 - r_a)) if asym else L0
            elif asym:      # asymmetric motors couple the differential into the mean speed
                L = (p['rho_c'] * T / (1 - a_c) + tau_c * beta * W) / (1 - tau_c * beta)
            else:           # symmetric: mean speed = first-order lag (tau <= tc['hi']) of collective
                L = p['rho_c'] * T / (1 - np.exp(-T / tc['hi']))
            # rotor speeds never leave [Om_min, Om_max] (clipped commands): keeps F monotone everywhere
            s_lo = max(1 - sig - L / Omh, p['Om_min'] / Omh)
            s_hi = min(1 + sig + L / Omh, p['Om_max'] / Omh)
            if p['sched']:
                W = (V + q * T + U * xi) / s_lo
            if structured:
                Omdot = L / tc['lo'] + ka * max(L, W)
            else:
                Omdot = L / tau_c + beta * (L + W) if asym else L / tc['lo']
            xi = (n + Omdot * (drmax + 1) * T) / (Omh * s_lo - n) if p['sched'] else 0.0
        qD = beta * W + ka * min(L, W) if structured else beta * ((L if asym else 0) + W)
        if p['sched']:
            q_new = U * xi / tau_c + (Omdot / Omh) * mbar / s_lo + s_hi * qD
            p_acc = g0 * r_th * Z
            udot = (V + q * T) / tau_c + q
            dc_max = U * (1 + xi) / s_lo
        else:
            q_new = qD
            if p['s_const']:
                p_acc = g0 * r_th * Z
            else:
                rho_acc = max((th_c + r_th) * s_hi - th_c, th_c - (th_c - r_th) * s_lo)
                p_acc = g0 * rho_acc * mbar
            udot = (Omdot / Omh) * mbar + s_hi * (W / tau_c + q)
            dc_max = U
        bnew = B0 + Lacc * p_acc + Lq[0] * kq1 * q_new + Lq[1] * kq2 * q_new
        out = np.array([bnew[1], bnew[2], bnew[3], bnew[4], q_new])
        info = dict(p_acc=p_acc, q=q_new, L=L, xi=xi, s_lo=s_lo, s_hi=s_hi, udot=udot, dc_max=dc_max,
                    W=W, kq1=kq1, kq2=kq2)
        return out, info

    # Soundness: F is monotone and every perturbation channel is causal (q(k), p_acc(k) only use
    # outputs U, V, X at steps <= k, which depend on perturbations at steps < k). By induction over
    # the horizon, the sup-bounds b(N) up to step N satisfy b(N) <= F(b(N-1)); so ANY post-fixed point
    # v (F(v) <= v, v >= F(0)) bounds the truth. We iterate the slightly inflated map
    # (1+eps) F(v) + eps from the zero-perturbation point and accept the first iterate that is a
    # post-fixed point of F itself (exact test, no convergence tolerance involved). F is mildly
    # superlinear (rotor-speed ratio s depends on the collective lag), so it may have no fixed point.
    eps = 1e-6
    v = np.array([B0[1], B0[2], B0[3], B0[4], 0.0])
    for _ in range(20000):
        Fv, info = F(v)
        if not np.all(np.isfinite(Fv)) or Fv.max() > 1e8:
            return None
        if np.all(Fv <= v):
            return v, info
        v = (1 + eps) * Fv + eps
    return None


def tau_cells(p):
    """Cells of the constant motor time constant. Structured: cells of tau_bar = 1/kappa_bar, each with
    ka = a_max/tau_bar_lo (bound on |kappa_a|). Unstructured: cells of tau_b widened by the asymmetry
    (any tau in the cell, arbitrarily time-varying)."""
    n = p['n_tau_cells']
    if p['structured']:
        lo, hi = p['tbar_lo'], p['tbar_hi']
        if hi - lo < 1e-12 * hi:
            return [dict(tau_c=lo, beta=0.0, lo=lo, hi=lo, ka=p['a_max'] / lo)]
        e = np.linspace(lo, hi, n + 1)
        return [{**tau_cell(a, b), 'ka': p['a_max'] / a} for a, b in zip(e[:-1], e[1:])]
    if p['tau_unc'] == 0 and p['a_max'] == 0:
        return [dict(tau_c=p['tau_m'], beta=0.0, lo=p['tau_m'], hi=p['tau_m'], ka=0.0)]
    e = np.linspace(p['tb_lo'], p['tb_hi'], (n if p['tau_unc'] > 0 else 1) + 1)
    f_lo, f_hi = min(1 + p['a_lo'], 1 - p['a_hi']), max(1 + p['a_hi'], 1 - p['a_lo'])
    return [{**tau_cell(a * f_lo, b * f_hi), 'ka': 0.0} for a, b in zip(e[:-1], e[1:])]


def tube_B2(p, vib_models=('box', 'sine'), store=False):
    """A-priori tube on the sampled closed loop (actuator, filters, delays, ff state as states).
    theta and tau_b: constant, unknown -> split in cells, hull over cells (sound for constant
    parameters). Inside a cell, the residual tau range (cell width + up/down asymmetry), the
    collective (time-varying) and the eRPM scheduling error are bounded perturbations closed by
    small gain (sound for time variation). Hull over the delay sets."""
    N = p['K_steps']
    nc = p['n_cells'] if p['eps_g'] > 0 else 1
    edges = np.linspace(p['th_lo'], p['th_hi'], nc + 1)
    centers, r_th = 0.5 * (edges[1:] + edges[:-1]), 0.5 * (edges[1] - edges[0])
    tcells = tau_cells(p)
    specs = input_specs(p)
    Bm = band_matrix(p, N)
    res = {vm: dict(hw=np.zeros((5, N)), contrib=None, worst=None, best_final=-1.0, aux={}, cells=[])
           for vm in vib_models}
    ok = True
    for dg in np.atleast_1d(p['d_gyro']):
        for dr in np.atleast_1d(p['d_rpm']):
            for th_c, tc in [(a, b) for a in centers for b in tcells]:
                H = impulse(*lti(p, th_c * p['g_hat'], tc['tau_c'], int(dg), int(dr)), N)   # (N,5,7)
                tail = np.abs(H[int(0.9 * N):]).sum(0) / (np.abs(H).sum(0) + 1e-300)
                if np.any(tail > 1e-6):
                    ok = False
                Lacc = np.cumsum(np.abs(H[:, :, 1]), axis=0).T      # p_acc enters like dist
                Lq1 = np.cumsum(np.abs(H[:, :, 5]), axis=0).T
                Lq2 = np.cumsum(np.abs(H[:, :, 6]), axis=0).T
                for vm in vib_models:
                    Bnd = np.zeros((5, 5, N))
                    for o in range(5):
                        for i, sp in enumerate(specs):
                            sg = np.abs(Bm @ H[:, o, i]).max() if (vm == 'sine' and INPUTS[i] == 'vib') else None
                            Bnd[o, i] = input_bound(H[:, o, i], sine_gain=sg, **sp)
                    B0 = Bnd.sum(1)
                    fp = perturbation_fixed_point(p, B0.max(1), Lacc[:, -1], (Lq1[:, -1], Lq2[:, -1]),
                                                  th_c, r_th, tc)
                    R = res[vm]
                    if store and vm == 'sine':   # per-cell data for the online tube
                        a_c = np.exp(-p['T'] / tc['tau_c'])
                        R['cells'].append(dict(th_c=float(th_c), r_th=float(r_th), tc=tc, dg=int(dg), dr=int(dr),
                                               H=H.copy(), Bnd_e=Bnd[0].copy(), Bnd_sup=Bnd.max(-1),
                                               ABCD=lti(p, th_c * p['g_hat'], tc['tau_c'], int(dg), int(dr)),
                                               q_ap=float(fp[1]['q']) if fp else np.inf,
                                               p_ap=float(fp[1]['p_acc']) if fp else np.inf,
                                               kq1=tc['tau_c'] * (1 - a_c),
                                               kq2=tc['tau_c'] * (1 - tc['tau_c'] / p['T'] * (1 - a_c))))
                    if fp is None:
                        ok = False
                        continue
                    v, info = fp
                    pt = Lacc * info['p_acc']
                    qt = (Lq1 * info['kq1'] + Lq2 * info['kq2']) * info['q']
                    hw = B0 + pt + qt
                    R['hw'] = np.maximum(R['hw'], hw)
                    for key in ('udot', 'dc_max', 'L', 'xi', 'q', 'p_acc'):
                        R['aux'][key] = max(R['aux'].get(key, 0.0), float(info[key]))
                    if hw[0, -1] > R['best_final']:
                        R['best_final'] = hw[0, -1]
                        R['contrib'] = {**{INPUTS[i]: float(Bnd[0, i, -1]) for i in range(5)},
                                        'g_coll': float(pt[0, -1]), 'motor_model': float(qt[0, -1])}
                        R['worst'] = dict(theta=float(th_c), tau=float(tc['tau_c']), tau_hi=float(tc['hi']),
                                          dg=int(dg), dr=int(dr))
    for vm in vib_models:
        R = res[vm]
        R['stable'] = ok
        if not ok:
            R['hw'][:] = np.inf
        # no-saturation precondition: per-motor commands stay in range at extreme collective
        R['aux']['sat_margin'] = float(p['Dmax'] - R['aux'].get('dc_max', np.inf))
    return res


# =============================================================================
# Analytic bounds for the torque-space INDI identity (any controller)
#   mean w_dot_k = w_dot0_m - e + theta g0 (zt_k - ut0),   ut0 = H(eRPM ut), zt = mean ut over step
#   e := w_dot0_m - theta g0 ut0 - dbar_k = e1 + ... + e5
# =============================================================================
def lpf_impulse(p, L=None):
    L = L or int(round(1.0 / p['T']))
    imp = np.zeros(L)
    imp[0] = 1
    return sps.lfilter(p['b_lpf'], p['a_lpf'], imp)


def mean_dist(dg, dr):
    """mean |t - P| for t uniform on [-(dg+1), -dg], P = -dr (units of T)."""
    L, R, P = -(dg + 1.0), -float(dg), -float(dr)
    if P >= R:
        return P - (L + R) / 2
    if P <= L:
        return (L + R) / 2 - P
    return ((P - L) ** 2 + (R - P) ** 2) / (2 * (R - L))


def e_bounds(p, udot_cl=None):
    T, h = p['T'], lpf_impulse(p)
    dgs, drs = np.atleast_1d(p['d_gyro']), np.atleast_1d(p['d_rpm'])
    h1 = np.abs(h).sum()
    Dh = np.diff(h, prepend=0.0) / T
    Dh1 = np.abs(Dh).sum()
    mu = max(mean_dist(a, b) for a in dgs for b in drs) * T
    # a-priori |ut_dot| (no-saturation precondition): |Om_i_dot| <= (L_ap + 2 Dmax)/tau_lo
    udot_ap = p['s_hi_ap'] * (p['L_ap'] + p['W_ap']) / p['tau_lo']
    f = np.linspace(*p['vib_band'], 241)
    th = 2 * np.pi * f * T
    Hz = np.exp(-1j * np.outer(th, np.arange(len(h)))) @ h
    sine4 = p['vib_amp'] * np.max(np.abs(Hz * (1 - np.exp(-1j * th)) / T))
    eb = dict(
        e1_sync=p['g_hi'] * h1 * udot_ap * mu,
        e2_dist=p['tau_ext_rate_max'] / p['J'] * T * np.sum(np.abs(h) * (np.arange(len(h)) + dgs.max() + 1)),
        e3_gyro_noise=Dh1 * p['gyro_noise'],
        e4_vib=Dh1 * p['vib_amp'],
        e5_rpm_noise=p['g_hi'] * h1 * p['n_ut'],
    )
    eb['e_total'] = sum(eb.values())
    eb['e4_vib_sine_steady'] = sine4
    wdot_max = p['g_hi'] * p['s_hi_ap'] * p['Dmax'] + p['tau_ext_max'] / p['J']
    eb['eta'] = p['gyro_noise'] + p['vib_amp'] + dgs.max() * T * wdot_max
    eb['delta_naive'] = p['tau_ext_rate_max'] / p['J'] * T
    eb['delta_honest'] = p['g_hi'] * p['c'] * 2 * p['Dmax']
    eb['u0_max'] = h1 * (p['Dmax'] + p['rpm_noise'])
    eb['h1'], eb['Dh1'] = h1, Dh1
    if udot_cl is not None:
        eb['e1_sync_cl'] = p['g_hi'] * h1 * udot_cl * mu
        K = p['K_steps']
        tail = np.concatenate([Dh1 - np.cumsum(np.abs(Dh)), np.zeros(max(0, K - len(h)))])[:K]
        e4_k = np.minimum(eb['e4_vib'], sine4 + p['vib_amp'] * tail)
        eb['e_cl_k'] = eb['e1_sync_cl'] + eb['e2_dist'] + eb['e3_gyro_noise'] + e4_k + eb['e5_rpm_noise']
        eb['e_cl_ss'] = float(eb['e_cl_k'][-1])
    return eb


def delayed(X, s):
    idx = np.arange(X.shape[1])[None, :] - s[:, None]
    return np.where(idx >= 0, np.take_along_axis(X, np.maximum(idx, 0), 1), 0.0)


def empirical_e_components(p, sc, rec):
    """Recompute e1..e5 from truth signals; their sum must equal e_emp exactly."""
    b, a, T = p['b_lpf'], p['a_lpf'], p['T']
    thg = rec['g'][:, None]
    zt = rec['accu'] / thg                   # exact step-mean of ut (no saturation)
    lf = lambda X: sps.lfilter(b, a, X, axis=1)
    dg, dr = sc['dg'].astype(int), sc['dr'].astype(int)
    ut = rec['Utk'][:, :-1]
    n_ut = rec['Utm'] - delayed(ut, dr)
    comp = dict(
        e1_sync=thg * (lf(delayed(zt, dg + 1)) - lf(delayed(ut, dr))),
        e2_dist=lf(delayed(rec['dbar'], dg + 1)) - rec['dbar'],
        e3_gyro_noise=lf(np.diff(sc['ng'], axis=1, prepend=0.0) / T),
        e4_vib=lf(np.diff(sc['v'], axis=1, prepend=0.0) / T),
        e5_rpm_noise=-thg * lf(n_ut),
    )
    e_emp = rec['wdm'] - thg * lf(rec['Utm']) - rec['dbar']
    return comp, e_emp


# =============================================================================
# Online motor enclosures from delayed per-motor eRPM (direction-aware tau)
# =============================================================================
def _coef(p, O, c, f):
    """Interval of f(tau) (increasing in tau) for a motor at speed O (Interval) with command c: tau_up
    range if it surely spins up, tau_down range if it surely spins down, hull otherwise."""
    up, dn = (f(p['tup_lo']), f(p['tup_hi'])), (f(p['tdn_lo']), f(p['tdn_hi']))
    isup, isdn = c >= O.hi, c <= O.lo
    lo = np.where(isup, up[0], np.where(isdn, dn[0], min(up[0], dn[0])))
    hi = np.where(isup, up[1], np.where(isdn, dn[1], max(up[1], dn[1])))
    return Interval(lo, hi)


def motor_enclosures(p, rec):
    """Per motor: rotor speed at the start and the end of every control step, from the delayed eRPM
    (+-noise) propagated through the motor model with the applied (clipped) commands; and the exact
    step mean of ut = (Om_L^2 - Om_R^2)/(4 Om_h)."""
    T, n = p['T'], p['rpm_noise']
    ea = lambda tau: np.exp(-T / tau)
    out = {}
    for side, cm in (('L', rec['cL']), ('R', rec['cR'])):
        Om = None
        for d in np.atleast_1d(p['d_rpm']):
            O = Interval(rec[f'O{side}m'] - n, rec[f'O{side}m'] + n)
            for j in range(d, 0, -1):            # propagate from k-d to k with commands c(k-j)
                cpast = np.full_like(cm, p['Om_h'])
                cpast[:, j:] = cm[:, :-j]
                O = cpast + _coef(p, O, cpast, ea) * (O - cpast)
            Om = O if Om is None else Om.hull(O)
        x = Om - cm
        sq = cm ** 2 + 2 * cm * x * _coef(p, Om, cm, lambda t: phi1(t, T)) + x.sqr() * _coef(p, Om, cm, lambda t: phi2(t, T))
        out[side] = dict(start=Om, end=cm + _coef(p, Om, cm, ea) * x, sq=sq)
    out['zt'] = (out['L']['sq'] - out['R']['sq']) / (4 * p['Om_h'])
    return out


# =============================================================================
# A: online one-step-ahead inclusions of the TRUE w(k+1) = w(k) + T * mean w_dot
# =============================================================================
def a_inclusions(p, sc, rec, eb):
    """A_star (any controller): mean w_dot = wdm - [e] + [theta g0] ([zt] - ut0), where zt (mean of
    Om_L^2 - Om_R^2 over the step) is computed online from delayed per-motor eRPM propagated through
    the motor model with tau in [tau_lo, tau_hi] and the applied per-motor commands.
    A_user_* (only where the user's Delta-space formula applies: constant collective, known tau):
    w_dot = nu + (1-g/g^)(wdm - nu) - e + delta with fixed intervals."""
    T, Omh, n = p['T'], p['Om_h'], p['rpm_noise']
    out = {}
    E = Interval.sym(eb['e_total'])
    if p['user_formula_ok']:
        Gr = Interval(p['th_lo'], p['th_hi'])
        base = rec['nu'] + (1 - Gr) * (rec['wdm'] - rec['nu']) - E
        out['A_user_naive'] = base + Interval.sym(eb['delta_naive'])
        out['A_user_honest'] = base + Interval.sym(eb['delta_honest'])
    zt = motor_enclosures(p, rec)['zt']
    ut0 = sps.lfilter(p['b_lpf'], p['a_lpf'], rec['Utm'], axis=1)
    Gabs = Interval(p['g_lo'], p['g_hi'])
    out['A_star'] = rec['wdm'] - E + Gabs * (zt - ut0)
    if 'e_cl_k' in eb:
        Ecl = Interval.sym(eb['e_cl_k'][None, :rec['wdm'].shape[1]])
        out['A_star_cl'] = rec['wdm'] - Ecl + Gabs * (zt - ut0)
        if p['user_formula_ok']:
            Gr = Interval(p['th_lo'], p['th_hi'])
            out['A_user_naive_cl'] = (rec['nu'] + (1 - Gr) * (rec['wdm'] - rec['nu']) - Ecl
                                      + Interval.sym(eb['delta_naive']))
    return out


def a_metrics(p, rec, eb, A):
    W, T = rec['W'], p['T']
    inc = (W[:, 1:] - W[:, :-1]) / T
    res = {}
    for name, I in A.items():
        ok_true = I.contains(inc)
        lo_m = rec['wmeas'] - eb['eta'] + T * I.lo
        hi_m = rec['wmeas'] + eb['eta'] + T * I.hi
        ok_meas = (lo_m <= W[:, 1:]) & (W[:, 1:] <= hi_m)
        resid = inc - I.mid()
        env = resid.max() - resid.min()
        wid = I.width()
        res[name] = dict(
            sound_true_pct=100 * ok_true.mean(), sound_meas_pct=100 * ok_meas.mean(),
            width_wdot_mean=float(wid.mean()), width_w_next_degs=float(np.degrees(T * wid.mean())),
            width_w_next_meas_degs=float(np.degrees(T * wid.mean() + 2 * eb['eta'])),
            envelope_wdot=float(env), tightness=float(wid.mean() / env),
            worst_violation_wdot=float(np.maximum(I.lo - inc, inc - I.hi).max()))
    return res


# =============================================================================
# Online short-horizon tube: e_w(k0+j) from the information available at step k0
# =============================================================================
ONLINE_MS = (10.0, 20.0, 50.0)  # horizons [ms] besides the one-step-ahead tube


def online_J(p):
    return tuple(sorted({1, *(max(1, int(round(ms * 1e-3 / p['T']))) for ms in ONLINE_MS)}))


def _conv_from(K, X, j):
    """sum_{i>=0} K[j+i] X[:, k0-i] for every k0 (the part of a convolution due to inputs <= k0)."""
    N = X.shape[1]
    return sps.fftconvolve(X, K[j:][None, :], axes=1)[:, :N]


def _env(K, jh):
    """E[l] = max_{1 <= i < jh} K[l+i]: envelope kernel for sup over a horizon of past-input sums."""
    E = np.zeros_like(K)
    for i in range(1, jh):
        E[:len(K) - i] = np.maximum(E[:len(K) - i], K[i:])
    return E


def _horizon_fp(p, g, B0, jh, e0, Oc0, iters=400):
    """Least fixed point (from below) of the B2 small-gain map restricted to the future window
    (k0, k0+jh): unknown sup-bounds Z, U, V, X of z, Uc, Uc-x, x_a over the window and the actuator
    perturbation bound q. B0[o] bounds output o over the window without future perturbations
    (known past and held reference, measured past perturbations, a-priori noise/disturbance); the
    future perturbations enter through the partial impulse sums g['Gq'][o], g['Ga'][o]. Collective
    lag starts from its measured value e0 and grows by at most rho*T per step. Same causal-induction
    soundness argument as the a-priori fixed point, with the converged point inflated and accepted only
    if it is a post-fixed point; arrays over (run, k0); inf where it diverges, does not converge or the
    per-motor commands could leave [Om_min, Om_max] (no-saturation precondition on the window)."""
    T, Omh, n, sig, rho = p['T'], p['Om_h'], p['rpm_noise'], p['coll_amp'], p['rho_c']
    tc, th_c, r_th, g0 = g['tc'], g['th_c'], g['r_th'], p['g_hat']
    tau_c, beta, ka, r_a = tc['tau_c'], tc['beta'], tc['ka'], p['a_max']
    asym, structured = p['a_max'] > 0, p['structured']
    drmax = max(np.atleast_1d(p['d_rpm']))
    L0 = rho * T / (1 - np.exp(-T / tc['hi'])) if rho > 0 else 0.0
    shape = e0.shape
    Lb_all = (e0 + min(L0, rho * (jh + 1) * T)).ravel()
    lo_all = np.maximum((Oc0 - rho * jh * T) / Omh, 1 - sig).ravel()   # collective command range on window
    hi_all = np.minimum((Oc0 + rho * jh * T) / Omh, 1 + sig).ravel()
    Dl_all = np.minimum(p['Om_max'] - Omh * hi_all, Omh * lo_all - p['Om_min'])
    B0_all = [b.ravel() for b in B0]
    Gq, Ga = g['Gq'], g['Ga']

    def F(v, a):
        Z, U, V, X, q = v
        Lb, sc_lo, sc_hi, B = Lb_all[a], lo_all[a], hi_all[a], [b[a] for b in B0_all]
        mbar = np.maximum(X, U) + q * T
        xi = 0.0
        for _ in range(3):
            W = (V + q * T + U * xi) / sc_lo if p['sched'] else V + q * T
            if structured:
                L = Lb + r_a * np.maximum(W, Lb / (1 - r_a)) if asym else Lb
            else:
                L = (Lb + tau_c * beta * W) / (1 - tau_c * beta) if asym else Lb
            s_lo = np.maximum(sc_lo - L / Omh, p['Om_min'] / Omh)
            s_hi = np.minimum(sc_hi + L / Omh, p['Om_max'] / Omh)
            if p['sched']:
                W = (V + q * T + U * xi) / s_lo
            if structured:
                Omdot = L / tc['lo'] + ka * np.maximum(L, W)
            else:
                Omdot = L / tau_c + beta * (L + W) if asym else L / tc['lo']
            xi = (n + Omdot * (drmax + 1) * T) / (Omh * s_lo - n) if p['sched'] else 0.0
        qD = beta * W + ka * np.minimum(L, W) if structured else beta * ((L if asym else 0) + W)
        if p['sched']:
            qn = U * xi / tau_c + (Omdot / Omh) * mbar / s_lo + s_hi * qD
            pa = g0 * r_th * Z
            dc = U * (1 + xi) / s_lo
        else:
            qn = qD
            pa = g0 * np.maximum((th_c + r_th) * s_hi - th_c, th_c - (th_c - r_th) * s_lo) * mbar
            dc = U
        return np.array([B[o] + Ga[o] * pa + Gq[o] * qn for o in range(4)] + [qn]), pa, dc

    M = Lb_all.size
    q_out, p_out = np.full(M, np.inf), np.full(M, np.inf)
    a = np.arange(M)
    v = np.array([b.copy() for b in B0_all] + [np.zeros(M)])
    eps = 1e-5
    for _ in range(iters):           # iterate (1+eps)F + eps; accept the first post-fixed point of F
        Fv, pa, dc = F(v, a)
        post = np.all(Fv <= v, axis=0)
        ok = post & (dc <= Dl_all[a])
        q_out[a[ok]], p_out[a[ok]] = v[4, ok], pa[ok]
        keep = ~post & np.all(np.isfinite(Fv), axis=0) & (Fv[4] < 1e8)
        v, a = (1 + eps) * Fv[:, keep] + eps, a[keep]
        if a.size == 0:
            break
    return q_out.reshape(shape), p_out.reshape(shape)


def _ref_outputs(p, c, r, ks, J):
    """Exact reference part of z, Uc, Uc-x, x at k0+i (past samples + r(k0) held), sup over 1 <= i < j,
    plus the radius of the future reference increments; per horizon j > 1."""
    T, N = p['T'], p['K_steps']
    A, B, C, _ = c['ABCD']
    jmax = max(J)
    x = np.zeros((r.shape[0], A.shape[0]))
    Xr = np.zeros((r.shape[0], len(ks), A.shape[0]))
    pos = {k: i for i, k in enumerate(ks)}
    for k in range(N):
        x = x @ A.T + r[:, k:k + 1] * B[:, 0][None, :]
        if k in pos:
            Xr[:, pos[k]] = x                              # state after inputs <= k0
    Hc = np.cumsum(c['H'][:jmax - 1, 1:5, 0], axis=0)      # held r(k0): sum_{l<i} H_l
    Mi, run, out = C[1:5], np.zeros((r.shape[0], len(ks), 4)), {}
    rk = r[:, ks][:, :, None]
    for i in range(1, jmax):                               # y_o(k0+i) = C A^(i-1) x(k0+1) + held part
        run = np.maximum(run, np.abs(Xr @ Mi.T + rk * Hc[i - 1][None, None]))
        Mi = Mi @ A
        if i + 1 in J:
            out[i + 1] = run.copy()                       # (run, k0, 4)
    # future r(m) - r(k0) = sum of increments |.| <= T*jerk: radius T*jerk*sum_{m<i} |s_m| (s = step resp.)
    cs = np.cumsum(np.abs(Hc), axis=0)
    return {j: out[j] + cs[j - 2][None, None, :] * T * p['ref_jerk_max'] for j in J if j > 1}


def tube_online(p, sc, rec, cells, J=None, stride=5):
    """Same superposition as B2 (per cell: e_w(k) = sum_l H_l u(k-l), zero initial state), but every
    input or perturbation sample already in the past at k0 is bounded by what the controller knows at
    k0 instead of by its a-priori class bound:
      reference       past samples known exactly; future: r(k0) held + increments |.| <= jerk*T
      q (actuator)    past: per-step bound from the eRPM motor enclosures, the commands and the measured
                      scheduling ratio (no collective-rate, |Uc-x| or |Delta| sup-bounds);
                      future: horizon fixed point (_horizon_fp), or the a-priori B2 bound if smaller
      p_acc           past: g0 r_theta |zt| (+ collective term for the unscheduled controller) from the
                      eRPM enclosure of the torque-space actuator; future: as q
      eRPM noise      amplitude per step from the measured rotor speeds (sound under saturation)
      dist, gyro      a-priori sup-bounds (not measurable; same as B2)
    Inputs at step k0 belong to the past (commands and eRPM at k0 are known). e_w has no direct
    feedthrough, so j=1 needs no future perturbation bound. Hull over the cells (theta, tau_bar and
    delays constant). Evaluated for k0 on a grid of `stride` steps."""
    T, N, Omh, g0, n_run = p['T'], p['K_steps'], p['Om_h'], p['g_hat'], rec['Uc'].shape[0]
    J = online_J(p) if J is None else J
    ks = np.arange(0, N, stride)
    enc = motor_enclosures(p, rec)
    OL = enc['L']['start'].hull(enc['L']['end'])          # speed range over the step
    OR = enc['R']['start'].hull(enc['R']['end'])
    eL, eR = rec['cL'] - OL, rec['cR'] - OR
    m_em, m_ed = ((eL + eR) * 0.5).mag(), ((eL - eR) * 0.5).mag()
    m_eL, m_eR = eL.mag(), eR.mag()
    Dl = (OL - OR) * 0.5
    sI = (OL + OR) * (0.5 / Omh)
    s_m = (rec['OLm'] + rec['ORm']) / (2 * Omh)
    xi = (sI / s_m - 1.0).mag()
    clip = np.abs(0.5 * (rec['cL'] - rec['cR']) - rec['Dc'])
    m_zt = enc['zt'].mag()
    coll_acc = (Dl * (sI - 1.0)).mag()                   # |zt - z_Delta| (unscheduled controller)
    # eRPM noise in the controller's actuator variable, per step from the measured speeds (sound under
    # saturation, unlike the a-priori n_act); future samples: physical maximum speed
    n = p['rpm_noise']
    if p['sched']:
        nu = n * s_m + 1.25 * n ** 2 / Omh
        nu_f = n * p['Om_max'] / Omh + 1.25 * n ** 2 / Omh
    else:
        nu, nu_f = np.full_like(s_m, n), n
    r = sc['r']
    e0, Oc0 = m_em[:, ks], Omh * (1 + sc['coll'][:, ks])
    groups = {}
    for c in cells:
        groups.setdefault((c['th_c'], c['tc']['tau_c']), []).append(c)
    LO = {j: np.full((n_run, len(ks)), np.inf) for j in J}
    HI = {j: np.full((n_run, len(ks)), -np.inf) for j in J}
    parts = {j: {} for j in J}
    absmax = lambda f: np.max([f(c) for c in cl], 0)
    for (th_c, _), cl in groups.items():
        tc, r_th = cl[0]['tc'], cl[0]['r_th']
        kc, kb_hi, beta, ka = 1 / tc['tau_c'], 1 / tc['lo'], tc['beta'], tc['ka']
        if p['structured']:
            qD = beta * m_ed + ka * np.minimum(m_em, m_ed)
            Omdot = kb_hi * m_em + ka * np.maximum(m_em, m_ed)
        else:
            qD = 0.5 * beta * (m_eL + m_eR)
            Omdot = kc * m_em + 0.5 * beta * (m_eL + m_eR)
        qD = qD + kc * clip
        if p['sched']:
            qbar = kc * np.abs(rec['Uc']) * xi + Omdot / Omh * Dl.mag() + sI.hi * qD
            pbar = g0 * r_th * m_zt
        else:
            qbar = qD
            pbar = g0 * (r_th * m_zt + th_c * coll_acc)
        # |kernels| per output (0 e_w, 1 z, 2 Uc, 3 Uc-x, 4 x), max over the delay cells of the group
        Kq = [absmax(lambda c: np.abs(c['H'][:, o, 5]) * c['kq1'] + np.abs(c['H'][:, o, 6]) * c['kq2']) for o in range(5)]
        Kn = [absmax(lambda c: np.abs(c['H'][:, o, 4])) for o in range(5)]
        Ka = [absmax(lambda c: np.abs(c['H'][:, o, 1])) for o in range(5)]
        refo = {}
        for c in cl:                                       # max over the delay cells of the group
            ro = _ref_outputs(p, c, r, ks, J)
            for j in ro:
                kn = ro[j] + c['Bnd_sup'][1:5, 1:4].sum(1)[None, None, :]
                refo[j] = kn if j not in refo else np.maximum(refo[j], kn)
        for j in J:
            Rq, Ra = _conv_from(Kq[0], qbar, j)[:, ks], _conv_from(Ka[0], pbar, j)[:, ks]
            Rn = _conv_from(Kn[0], nu, j)[:, ks] + nu_f * Kn[0][1:j].sum()
            fut_hz = 0.0
            if j > 1:
                B0, Gq, Ga = [], [], []
                for o in range(1, 5):
                    B0.append(refo[j][:, :, o - 1] + _conv_from(_env(Kn[o], j), nu, 0)[:, ks] + nu_f * Kn[o][:j - 1].sum()
                              + _conv_from(_env(Kq[o], j), qbar, 0)[:, ks] + _conv_from(_env(Ka[o], j), pbar, 0)[:, ks])
                    Gq.append(Kq[o][:j - 1].sum())
                    Ga.append(Ka[o][:j - 1].sum())
                qf, pf = _horizon_fp(p, dict(tc=tc, th_c=th_c, r_th=r_th, Gq=Gq, Ga=Ga), B0, j, e0, Oc0)
                fut_hz = qf * Kq[0][1:j].sum() + pf * Ka[0][1:j].sum()
            for c in cl:
                H = c['H'][:, 0, :]
                ctr = _conv_from(H[:, 0], r, j)[:, ks] + r[:, ks] * H[1:j, 0].sum()
                ref_f = np.sum(np.abs(np.cumsum(H[:j - 1, 0]))) * T * p['ref_jerk_max']
                fut_ap = (c['q_ap'] * np.sum(np.abs(H[1:j, 5]) * c['kq1'] + np.abs(H[1:j, 6]) * c['kq2'])
                          + c['p_ap'] * np.sum(np.abs(H[1:j, 1]))) if j > 1 else 0.0
                fut = np.minimum(fut_ap, fut_hz)
                kk = np.minimum(ks + j, N - 1)
                nd = c['Bnd_e'][1:4, kk].sum(0)                 # disturbance, gyro noise, vibration
                rad = ref_f + fut + nd[None, :] + Rn + Rq + Ra
                LO[j] = np.minimum(LO[j], ctr - rad)
                HI[j] = np.maximum(HI[j], ctr + rad)
                pr = dict(ref_future=ref_f, dist=c['Bnd_e'][1, -1], noise=c['Bnd_e'][2:4, -1].sum() + Rn,
                          q_past=Rq, p_acc_past=Ra, future_q_pacc=fut)
                for k, v in pr.items():
                    parts[j][k] = np.maximum(parts[j].get(k, 0.0), v)
    return dict(ks=ks, LO=LO, HI=HI, parts=parts)


def _finite_mean(x):
    x = np.asarray(x, dtype=float)
    f = x[np.isfinite(x)]
    return float(np.degrees(f.mean())) if f.size else float('inf')


def online_metrics(p, ew, ON, spec_degs=(5.0, 10.0, 20.0)):
    """Soundness on every (run, k0) of the grid; widths over k0 >= k_ss. 'certified' = the tube proves
    |e_w(k0+j)| <= spec (inf tubes count as not certified)."""
    N, kss, D = p['K_steps'], p['k_ss'], np.degrees
    ks = ON['ks']
    res = {}
    for j in ON['LO']:
        key = f"{j * p['T'] * 1e3:g}ms"
        v = ks + j <= N
        lo, hi = ON['LO'][j][:, v], ON['HI'][j][:, v]
        tr = ew[:, ks[v] + j]
        ss = ks[v] >= kss
        hw = 0.5 * (hi - lo)[:, ss]
        mag = np.maximum(np.abs(lo), np.abs(hi))[:, ss]
        fin = np.isfinite(hw)
        hwf = hw[fin] if fin.any() else np.array([np.inf])
        res[key] = dict(
            j=int(j), sound_pct=float(100 * ((lo <= tr) & (tr <= hi)).mean()),
            finite_pct=float(100 * fin.mean()),
            hw_mean_degs=float(D(hwf.mean())), hw_p95_degs=float(D(np.percentile(hwf, 95))),
            hw_max_degs=float(D(hwf.max())),
            truth_maxabs_degs=float(D(np.abs(tr[:, ss]).max())),
            certified_pct={f'{s:g}': float(100 * (D(mag) <= s).mean()) for s in spec_degs},
            parts_mean_degs={k: _finite_mean(v_[:, v][:, ss] if np.ndim(v_) else v_)
                             for k, v_ in ON['parts'][j].items()})
    return res


# =============================================================================
# B_user: scalar interval recursion of the user's error dynamics (v1 setting only)
# =============================================================================
def tube_B_user(p, eb, delta_bar):
    """e_w(k+1) = (1-KT) e_w - KT eta + T (1-g/g^)(wdm - nu) - T e + T delta,
    with wdm - nu = wdm - r + K e_w + K eta and all terms bounded a priori."""
    K, T, eps, N = p['K'], p['T'], p['eps_g'], p['K_steps']
    Ew = Interval(0.0, 0.0)
    eta, E, Dl = Interval.sym(eb['eta']), Interval.sym(eb['e_total']), Interval.sym(delta_bar)
    Wdm = Interval.sym(p['g_hi'] * eb['u0_max'] + p['tau_ext_max'] / p['J'] + eb['e_total'])
    Rr = Interval.sym(p['ref_acc_max'])
    hw = np.zeros(N)
    for k in range(N):
        hw[k] = Ew.mag()
        X = Wdm - Rr + K * Ew + K * eta
        Ew = (1 - K * T) * Ew + T * (Interval.sym(eps) * X) - K * T * eta - T * E + T * Dl
    den = K * (1 - eps)
    budget = dict(g=eps * (Wdm.hi + Rr.hi + K * eta.hi) / den, meas_eta=K * eta.hi / den,
                  e=E.hi / den, delta=delta_bar / den)
    return hw, budget


# =============================================================================
# Experiment runner
# =============================================================================
def evaluate(cfg, n_mc=200, seed=1, keep=False, online=False):
    p = derive(cfg)
    rng = np.random.default_rng(seed)
    t0 = time.time()
    sc = draw_scenario(p, n_mc, rng)
    rec = simulate(p, sc)
    B2 = tube_B2(p, store=online)
    eb = e_bounds(p, udot_cl=B2['sine']['aux'].get('udot'))
    A = a_inclusions(p, sc, rec, eb)
    comp, e_emp = empirical_e_components(p, sc, rec)

    ew = rec['W'][:, :-1] - rec['WR'][:, :-1]
    kss = p['k_ss']
    env = ew[:, kss:].max() - ew[:, kss:].min()
    rms = np.sqrt(np.mean(ew[:, kss:] ** 2))
    D = np.degrees
    tubes = {f'B2_{vm}': B2[vm]['hw'][0] for vm in B2}
    Bu = {}
    if p['user_formula_ok']:
        Bu = {k: tube_B_user(p, eb, eb[f'delta_{k}']) for k in ('naive', 'honest')}
        tubes.update({f'Buser_{k}': Bu[k][0] for k in Bu})
    Bm = {}
    for name, hw in tubes.items():
        hss = hw[kss:].max()
        Bm[name] = dict(sound_pct=float(100 * (np.abs(ew) <= hw[None, :]).mean()),
                        hw_ss_degs=float(D(hss)), width_over_envelope=float(2 * hss / env),
                        hw_over_rms=float(hss / rms), flag_5x=bool(2 * hss > 5 * env))
    met = dict(
        params=dict(g_hat=p['g_hat'], Om_h=p['Om_h'], Dmax=p['Dmax'], tau_c=p['tau_c'], beta=p['beta'],
                    n_act=p['n_act'], L_ap=p['L_ap']),
        runtime_s=time.time() - t0, n_mc=n_mc, saturated_steps=int(rec['sat'].sum()),
        emp=dict(env_degs=float(D(env)), rms_degs=float(D(rms)), maxabs_degs=float(D(np.abs(ew[:, kss:]).max()))),
        A=a_metrics(p, rec, eb, A), B=Bm,
        B2_contrib={vm: B2[vm]['contrib'] for vm in B2}, B2_worst={vm: B2[vm]['worst'] for vm in B2},
        B2_aux={vm: B2[vm]['aux'] for vm in B2}, B2_stable=bool(B2['sine']['stable']),
        e_bounds={k: float(v) for k, v in eb.items() if np.ndim(v) == 0},
        e_emp_max={k: float(np.abs(v).max()) for k, v in comp.items()},
        e_emp_total=float(np.abs(e_emp).max()),
        e_identity_err=float(np.abs(sum(comp.values()) - e_emp).max()),
    )
    ON = None
    if online:
        t1 = time.time()
        if not (bool(B2['sine']['stable']) and B2['sine']['aux']['sat_margin'] >= 0):
            for c in B2['sine']['cells']:          # a-priori future bound void without its certificate
                c['q_ap'] = c['p_ap'] = np.inf
        ON = tube_online(p, sc, rec, B2['sine']['cells'])
        met['online'] = online_metrics(p, rec['W'] - rec['WR'], ON)
        met['online_runtime_s'] = time.time() - t1
    if p['user_formula_ok']:
        delta_emp = rec['accu'] - rec['g'][:, None] * rec['Uc']
        e_user = rec['wdm'] - rec['g'][:, None] * rec['u0'] - rec['dbar']
        inc = (rec['W'][:, 1:] - rec['W'][:, :-1]) / p['T']
        rhs = rec['nu'] + (1 - rec['g'][:, None] / p['g_hat']) * (rec['wdm'] - rec['nu']) - e_user + delta_emp
        met.update(delta_emp_max=float(np.abs(delta_emp).max()), e_user_emp_max=float(np.abs(e_user).max()),
                   closed_loop_identity_err=float(np.abs(inc - rhs).max()),
                   delta_closed_loop=float(p['g_hi'] * p['c'] * B2['sine']['hw'][3].max()),
                   Buser_budget={k: Bu[k][1] for k in Bu})
    if keep:
        return met, dict(p=p, sc=sc, rec=rec, eb=eb, B2=B2, Bu=Bu, A=A, comp=comp, e_emp=e_emp, ew=ew, ON=ON)
    return met


# ----------------------------------------------------------------------------- adversary
def adversarial(p, theta, tau, dg, dr, k_star=None, lp_window=1500):
    """Admissible realisation maximising e_w(k*) for a fixed theta, symmetric constant tau, hover
    collective and fixed delays (exact supremum of that LTI case: sign patterns for box inputs, LP
    for rate-bounded ones, worst in-band sinusoid), flown in the truth sim. It is a LOWER bound on
    the true worst case of the full assumption set (collective and tau variation not exercised)."""
    N = p['K_steps']
    k_star = N - 1 if k_star is None else k_star
    H = impulse(*lti(p, theta * p['g_hat'], tau, dg, dr), N)[:, 0, :]
    T = p['T']
    sc = dict(theta=np.array([theta]), tau_up=np.array([tau]), tau_down=np.array([tau]),
              dg=np.array([dg]), dr=np.array([dr]), coll=np.zeros((1, N)))
    pred = {}
    ng = np.zeros(N)
    ng[:k_star + 1] = p['gyro_noise'] * np.sign(H[:k_star + 1, 2][::-1])
    nr = np.zeros(N)
    nr[:k_star + 1] = p['rpm_noise'] * np.sign(H[:k_star + 1, 4][::-1])
    pred['gyro_noise'] = p['gyro_noise'] * np.abs(H[:k_star + 1, 2]).sum()
    pred['rpm_noise'] = p['rpm_noise'] * np.abs(H[:k_star + 1, 4]).sum()
    f = np.linspace(*p['vib_band'], 2001)
    th = 2 * np.pi * f * T
    Hv = np.exp(-1j * np.outer(th, np.arange(k_star + 1))) @ H[:k_star + 1, 3]
    i = np.argmax(np.abs(Hv))
    v = p['vib_amp'] * np.cos(th[i] * (np.arange(N) - k_star) - np.angle(Hv[i]))
    v[k_star + 1:] = 0
    pred['vib'] = float(p['vib_amp'] * np.abs(Hv[i]))
    L = min(lp_window, k_star + 1)

    def lp(hseg, amp, rate, nodes):
        nv = L + nodes
        Dm = diags([np.ones(nv - 1), -np.ones(nv - 1)], [1, 0], shape=(nv - 1, nv))
        A_ub = vstack([Dm, -Dm, csr_matrix((np.ones(1), ([0], [0])), shape=(1, nv)),
                       csr_matrix((-np.ones(1), ([0], [0])), shape=(1, nv))])
        b_ub = np.concatenate([np.full(2 * (nv - 1), rate), [rate if nodes == 0 else 0.0] * 2])
        cvec = np.zeros(nv)
        wts = hseg[:L][::-1]
        if nodes == 0:
            cvec[:L] = wts
        else:
            cvec[:L] += 0.5 * wts
            cvec[1:L + 1] += 0.5 * wts
        sol = linprog(-cvec, A_ub=A_ub, b_ub=b_ub, bounds=[(-amp, amp)] * nv, method='highs')
        return sol.x, -sol.fun

    xr, pred['ref'] = lp(H[:, 0], p['ref_acc_max'], T * p['ref_jerk_max'], 0)
    r = np.zeros(N)
    r[k_star - L + 1:k_star + 1] = xr
    xd, pred['dist'] = lp(H[:, 1], p['tau_ext_max'] / p['J'], T * p['tau_ext_rate_max'] / p['J'], 1)
    nodes = np.zeros(N + 1)
    nodes[k_star - L + 1:k_star + 2] = xd
    tf = np.arange(N * p['M'] + 1) * p['dt_fine']
    d = np.interp(tf, np.arange(N + 1) * T, nodes)
    # nL = +nr, nR = -nr: Delta noise = nr (baseline); ut noise = nr*(Om_L+Om_R)/(2 Om_h) = nr at hover
    # collective, and the scheduling ratio sees no noise ((nL+nR)/2 = 0) -> the LTI model is exact
    sc.update(r=r[None], d=d[None], ng=ng[None], nL=nr[None], nR=(-nr)[None], v=v[None])
    rec = simulate(p, sc)
    ew = rec['W'][0, :-1] - rec['WR'][0, :-1]
    return dict(pred=pred, pred_total=float(sum(pred.values())), truth=float(ew[k_star]), theta=theta, tau=tau,
                k_star=k_star, ew=ew, saturated=bool(rec['sat'].any()))


def wrapping_demo(p, horizon_s=0.5):
    """Naive interval (box) propagation of the augmented 1-axis state, disturbance/noise inputs only,
    vs the exact l1 bound for the same inputs."""
    dg, dr = int(np.atleast_1d(p['d_gyro'])[0]), int(np.atleast_1d(p['d_rpm'])[0])
    A, B, C, Dd = lti(p, p['g_hat'], p['tau_m'], dg, dr)
    keep = [i for i in range(A.shape[0]) if i != A.shape[0] - 2]      # drop the w_ref integrator
    A, B, C = A[np.ix_(keep, keep)], B[keep], C[:, keep]
    wbar = np.array([0.0, p['tau_ext_max'] / p['J'], p['gyro_noise'], p['vib_amp'], p['n_act'], 0, 0])
    N = int(round(horizon_s / p['T']))
    xr = np.zeros(A.shape[0])
    for _ in range(N):
        xr = np.abs(A) @ xr + np.abs(B) @ wbar
    box = float(np.abs(C[0]) @ xr)
    H = impulse(A, B, C, Dd, N + 1)[:, 0, :]
    exact = float((np.abs(H[:N]) * wbar).sum())
    return dict(rho_absA=float(np.max(np.abs(np.linalg.eigvals(np.abs(A))))),
                rho_A=float(np.max(np.abs(np.linalg.eigvals(A)))),
                box_hw=box, exact_hw=exact, ratio=box / exact, horizon_s=horizon_s)


def saturation_case(cfg):
    """One run whose reference demands more roll acceleration than the motors can give
    (hover collective, symmetric nominal tau, theta = 1)."""
    cfgs = {**cfg, 'ref_acc_max': 340.0, 'ref_jerk_max': 7000.0}
    p = derive(cfgs)
    rng = np.random.default_rng(7)
    sc = draw_scenario(p, 1, rng)
    t = np.arange(p['K_steps']) * p['T']
    r = 25.0 * bump(t, 1.0, 0.15) - 25.0 * bump(t, 1.8, 0.15)
    sc.update(r=r[None], theta=np.ones(1), tau_up=np.full(1, p['tau_m']), tau_down=np.full(1, p['tau_m']),
              coll=np.zeros((1, p['K_steps'])))
    rec = simulate(p, sc)
    B2 = tube_B2(p, vib_models=('sine',), store=True)
    if not (bool(B2['sine']['stable']) and B2['sine']['aux']['sat_margin'] >= 0):
        for c in B2['sine']['cells']:
            c['q_ap'] = c['p_ap'] = np.inf
    ON = tube_online(p, sc, rec, B2['sine']['cells'], stride=1)
    ew = rec['W'][0, :-1] - rec['WR'][0, :-1]
    dg, dr = int(sc['dg'][0]), int(sc['dr'][0])
    A_, B_, C_, D_ = lti(p, rec['g'][0], p['tau_m'], dg, dr)
    if p['sched']:
        n_act = rec['Utm'][0] - delayed(rec['Utk'][:, :-1], sc['dr'].astype(int))[0]
    else:
        n_act = (sc['nL'][0] - sc['nR'][0]) / 2
    U = np.column_stack([sc['r'][0], rec['dbar'][0], sc['ng'][0], sc['v'][0], n_act,
                         np.zeros(len(t)), np.zeros(len(t))])
    x = np.zeros(A_.shape[0])
    ew_lin = np.zeros(len(U))
    for k in range(len(U)):
        ew_lin[k] = (C_ @ x + D_ @ U[k])[0]
        x = A_ @ x + B_ @ U[k]
    eb = e_bounds(p)
    A = a_inclusions(p, sc, rec, eb)
    hw = B2['sine']['hw'][0]
    return dict(p=p, rec=rec, ew=ew, ew_lin=ew_lin, hw=hw, t=t, ON=ON, metrics=dict(
        online=online_metrics(p, rec['W'] - rec['WR'], ON),
        saturated_steps=int(rec['sat'].sum()), r_max=float(np.abs(r).max()),
        g_Dmax=float(p['g_hat'] * p['Dmax']), sat_margin=B2['sine']['aux']['sat_margin'],
        tube_sound_pct=float(100 * (np.abs(ew) <= hw).mean()),
        max_dev_from_linear_degs=float(np.degrees(np.abs(ew - ew_lin).max())),
        A=a_metrics(p, rec, eb, A)))


SWEEPS = dict(
    eps_g=[0.05, 0.1, 0.2, 0.3],
    tau_unc=[0.0, 0.05, 0.1, 0.2, 0.3],
    tau_asym0=[0.0, -0.1, -0.2, -0.33, -0.5],          # tau_down/tau_up = 1, 1.22, 1.5, 2, 3
    tau_ext_rate_max=[0.25, 0.5, 1.0, 2.0],
    rpm_noise=[1.0, 1.5, 3.0, 5.0],
    coll_amp=[0.0, 0.1, 0.2, 0.3],
    coll_rate=[0.5, 1.0, 2.0, 4.0],
    tau_ff=[0.0, 0.015, 0.03, 0.045, 0.06],
    T=[1 / 500, 1 / 1000, 1 / 2000],
    f_lpf=[20.0, 30.0, 50.0, 80.0, 120.0],
    d_gyro=[(0,), (1,), (2,), (3,), (4,)],
    d_rpm=[(0,), (1,), (2,), (3,), (4,)],
    vib_amp=[0.0, 0.05, 0.1, 0.2, 0.4],
    K=[5.0, 10.0, 20.0, 40.0, 80.0],
)


# =============================================================================
# Self-test
# =============================================================================
def selftest():
    for name in ('v1', 'ff_sched'):
        cfg = {**CFG, **VARIANTS[name], 'coll_amp': 0.0, 'tau_unc': 0.0}
        p = derive(cfg)
        rng = np.random.default_rng(3)
        sc = draw_scenario(p, 4, rng)
        if p['sched']:          # symmetric eRPM noise: the scheduling ratio sees none -> model exact
            sc['nR'] = -sc['nL']
        rec = simulate(p, sc)
        errs = []
        for i in range(4):
            dg, dr = int(sc['dg'][i]), int(sc['dr'][i])
            A, B, C, D = lti(p, rec['g'][i], p['tau_m'], dg, dr)
            if p['sched']:
                nact = rec['Utm'][i] - delayed(rec['Utk'][:, :-1], sc['dr'].astype(int))[i]
            else:
                nact = (sc['nL'][i] - sc['nR'][i]) / 2
            U = np.column_stack([sc['r'][i], rec['dbar'][i], sc['ng'][i], sc['v'][i], nact,
                                 np.zeros(p['K_steps']), np.zeros(p['K_steps'])])
            x = np.zeros(A.shape[0])
            ew = np.zeros(len(U))
            for k in range(len(U)):
                ew[k] = (C @ x + D @ U[k])[0]
                x = A @ x + B @ U[k]
            errs.append(np.abs(ew - (rec['W'][i, :-1] - rec['WR'][i, :-1])).max())
        comp, e_emp = empirical_e_components(p, sc, rec)
        print(f"[{name}] truth vs discrete model max |e_w diff| = {max(errs):.2e} rad/s; "
              f"e = e1+..+e5 identity error = {np.abs(sum(comp.values()) - e_emp).max():.2e}; "
              f"saturated steps {int(rec['sat'].sum())}")
    I = Interval(-1, 2) * Interval(3, 4) - 1
    assert np.allclose([I.lo, I.hi], [-5, 7]), I
    J = Interval(-2, 1).sqr()
    assert np.allclose([J.lo, J.hi], [0, 4]), J
    print("interval class ok")


if __name__ == '__main__':
    selftest()

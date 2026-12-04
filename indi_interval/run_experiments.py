#!/usr/bin/env python3
"""Runs every experiment of the feasibility test and writes figures/ + results/results.json.
    .venv/bin/python run_experiments.py            (~15 min on 8 cores)"""
import json
import os

os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')

from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np

import sim_indi_interval as S

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, 'figures')
RES = os.path.join(HERE, 'results')
DEG = np.degrees
MAIN = 'tight'              # third iteration: realistic asymmetric motors + tightened bounds; sweeps around it
APRI = 'tight_sym'          # same bounds, symmetric motors: the case where the a-priori tube B2 exists

C = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948']
INK, INK2, GRID, ENV = '#0b0b0b', '#52514e', '#e4e3df', '#c9c8c2'
plt.rcParams.update({
    'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
    'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'lines.linewidth': 1.6,
    'legend.frameon': False, 'figure.dpi': 130, 'savefig.bbox': 'tight', 'axes.titleweight': 'bold',
    'axes.titlesize': 10, 'axes.titlelocation': 'left'})

VLABEL = {'v1': 'v1 (first report)', 'v1_ff': 'v1 + feedforward', 'base': 'realistic, baseline',
          'ff': 'realistic + feedforward', 'sched': 'realistic + eRPM sched.',
          'ff_sched': 'realistic + ff + sched.', 'ff_sched_asym': '… + asymmetric motors (1.5)',
          'tight_sym': 'tight bounds, symmetric motors', 'tight': 'tight bounds + asymmetric motors'}
HZ = ['1ms', '10ms', '20ms', '50ms']


def cfg_of(variant, **kw):
    return {**S.CFG, **S.VARIANTS[variant], **kw}


def _variant_job(name):
    met, X = S.evaluate(cfg_of(name), n_mc=200, seed=1, keep=True, online=True)
    p = X['p']
    w = met['B2_worst']['sine']
    adv = None
    if w is not None and np.isfinite(met['B']['B2_sine']['hw_ss_degs']):
        adv = S.adversarial(p, p['th_lo'], p['tb_hi'], w['dg'], w['dr'])
    keep = dict(ew=X['ew'], hw_sine=X['B2']['sine']['hw'][0], hw_box=X['B2']['box']['hw'][0])
    if name in ('v1', MAIN, APRI):
        keep.update(rec={k: X['rec'][k] for k in ('W', 'WR')}, A=X['A'], Bu=X['Bu'], p=p)
    if name == MAIN:
        keep.update(ON={k: X['ON'][k] for k in ('ks', 'LO', 'HI')})
    return name, met, adv, keep


def _sweep_job(args):
    name, val = args
    return name, val, S.evaluate(cfg_of(MAIN, **{name: val}), n_mc=100, seed=11, online=True)


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


def main():
    os.makedirs(FIG, exist_ok=True)
    os.makedirs(RES, exist_ok=True)
    out = dict(variants={}, adversary={})
    V = {}
    with ProcessPoolExecutor(max_workers=8) as ex:
        for name, met, adv, keep in ex.map(_variant_job, list(S.VARIANTS)):
            out['variants'][name] = met
            if adv is not None:
                out['adversary'][name] = {k: v for k, v in adv.items() if k != 'ew'}
                out['adversary'][name]['tube_degs'] = met['B']['B2_sine']['hw_ss_degs']
            V[name] = dict(met=met, adv=adv, **keep)
    print('variants done')
    out['wrapping'] = S.wrapping_demo(S.derive(cfg_of('v1')))

    jobs = [(k, v) for k, vals in S.SWEEPS.items() for v in vals]
    sw = {k: [] for k in S.SWEEPS}
    with ProcessPoolExecutor(max_workers=8) as ex:
        for name, val, m in ex.map(_sweep_job, jobs):
            sw[name].append((val, m))
    for k in sw:
        sw[k].sort(key=lambda t: t[0] if not isinstance(t[0], tuple) else t[0][0])
    out['sweeps'] = {k: [{'value': v, **m} for v, m in lst] for k, lst in sw.items()}
    print('sweeps done')

    sat = S.saturation_case(cfg_of(MAIN))
    out['saturation'] = sat['metrics']
    print('saturation done')

    with open(os.path.join(RES, 'results.json'), 'w') as f:
        json.dump(jsonable(out), f, indent=1)
    plots(V, sw, sat)
    summary(out)


# ============================================================================ plots
def plots(V, sw, sat):
    # --- Fig 1: v1 one-step inclusions ---------------------------------------------------------
    v1 = V['v1']
    p, A, rec = v1['p'], v1['A'], v1['rec']
    T, K = p['T'], p['K_steps']
    t = np.arange(K) * T
    fig, ax = plt.subplots(2, 1, figsize=(8, 6), gridspec_kw=dict(height_ratios=[1, 1.3]))
    i = 0
    ax[0].plot(np.arange(K + 1) * T, DEG(rec['WR'][i]), color=C[1], label='ω_ref')
    ax[0].plot(np.arange(K + 1) * T, DEG(rec['W'][i]), color=C[0], lw=1.2, label='ω (truth)')
    ax[0].set(ylabel='roll rate [deg/s]', title='Run 0 (v1 setting): roll rate and reference')
    ax[0].legend(loc='upper right', ncols=2)
    z0, z1 = int(1.00 / T), int(1.06 / T)
    tz = t[z0:z1] + T
    truth = rec['W'][i, z0 + 1:z1 + 1]
    show = [('A_user_honest', 'A user formula, a-priori δ̄ (sound)', C[3]),
            ('A_star', 'A★ online δ from eRPM, a-priori ē', C[0]),
            ('A_star_cl', 'A★ online δ, closed-loop ē', C[2]),
            ('A_user_naive_cl', 'A user formula, δ̄ = τ̇̄T/J, closed-loop ē', C[7])]
    for name, lab, col in show:
        I = A[name]
        lo = DEG(rec['W'][i, z0:z1] + T * I.lo[i, z0:z1] - truth)
        hi = DEG(rec['W'][i, z0:z1] + T * I.hi[i, z0:z1] - truth)
        ax[1].fill_between(tz, lo, hi, step='mid', color=col, alpha=0.18, lw=0)
        ax[1].step(tz, lo, where='mid', color=col, lw=1.2, label=lab)
        ax[1].step(tz, hi, where='mid', color=col, lw=1.2)
    ax[1].axhline(0, color=INK, lw=1.2)
    ax[1].text(tz[0], 0.4, 'truth ω(k+1)', color=INK, fontsize=8, va='bottom')
    ax[1].set_yscale('symlog', linthresh=1)
    ax[1].set(xlabel='t [s]', ylabel='bound − true ω(k+1) [deg/s]',
              title='One-step inclusions of the true ω(k+1), relative to the truth (must straddle 0)')
    ax[1].legend(loc='lower left', fontsize=7.5, ncols=2)
    fig.savefig(os.path.join(FIG, 'fig1_A_inclusion.png'))
    plt.close(fig)

    # --- Fig 2: B2 tube (tight bounds, symmetric motors) + variants -------------------------------
    M = V[APRI]
    ew = M['ew']
    fig, ax = plt.subplots(2, 1, figsize=(8, 6.5), gridspec_kw=dict(height_ratios=[1.3, 1]))
    ax[0].fill_between(t, DEG(ew.min(0)), DEG(ew.max(0)), color=ENV, lw=0, label='MC envelope (200 runs)')
    for j in range(3):
        ax[0].plot(t, DEG(ew[j]), color=INK2, lw=0.6, alpha=0.8)
    hs, hb = DEG(M['hw_sine']), DEG(M['hw_box'])
    for sgn in (1, -1):
        ax[0].plot(t, sgn * hs, color=C[0], label='B2 tube (vib = sinusoid)' if sgn > 0 else None)
        ax[0].plot(t, sgn * hb, color=C[1], ls='--', lw=1.2, label='B2 tube (vib = any bounded)' if sgn > 0 else None)
    a = M['adv']
    ax[0].plot(t, DEG(a['ew']), color=C[2], lw=1.2, label='adversarial admissible run (θ_lo, τ_hi)')
    ax[0].plot(t[-1], DEG(a['truth']), 'o', ms=6, color=C[2], mec='white', mew=1.5)
    ax[0].set(ylabel='e_ω = ω − ω_ref [deg/s]',
              title='A-priori tube B2 vs MC: ff + eRPM scheduling, tight bounds, symmetric motors')
    ax[0].legend(loc='lower left', fontsize=7.5, ncols=2)
    for ci, name in enumerate(S.VARIANTS):
        hw = DEG(V[name]['hw_sine'])
        if np.all(np.isfinite(hw)):
            ax[1].plot(t, hw, color=C[ci % len(C)], lw=1.4, label=VLABEL[name])
    ax[1].set_yscale('log')
    ax[1].set(xlabel='t [s]', ylabel='B2 half-width [deg/s]', title='B2 half-width per variant (vib = sinusoid)')
    ax[1].legend(loc='lower right', fontsize=7.5, ncols=2)
    fig.savefig(os.path.join(FIG, 'fig2_B_tube.png'))
    plt.close(fig)

    # --- Fig 3: v1 analytic vs empirical bounds (user decomposition) -----------------------------
    met = v1['met']
    eb, ee = met['e_bounds'], met['e_emp_max']
    rows = [('e1 sync (u0 vs ω̇ timing)', eb['e1_sync'], eb['e1_sync_cl'], ee['e1_sync']),
            ('e2 disturbance lag', eb['e2_dist'], None, ee['e2_dist']),
            ('e3 gyro noise', eb['e3_gyro_noise'], None, ee['e3_gyro_noise']),
            ('e4 vibration', eb['e4_vib'], eb['e4_vib_sine_steady'], ee['e4_vib']),
            ('e5 eRPM noise', eb['e5_rpm_noise'], None, ee['e5_rpm_noise']),
            ('e total', eb['e_total'], eb['e_cl_ss'], met['e_emp_total']),
            ('δ actuator lag', eb['delta_honest'], met['delta_closed_loop'], met['delta_emp_max'])]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    y = np.arange(len(rows))[::-1]
    hgt = 0.36
    ax.barh(y + hgt / 2, [r[1] for r in rows], height=hgt, color=C[0], edgecolor='white', lw=1,
            label='a-priori bound (physical limits)')
    ax.barh(y - hgt / 2, [r[2] if r[2] else np.nan for r in rows], height=hgt, color=C[2], edgecolor='white',
            lw=1, label='closed-loop / sinusoid-aware bound')
    ax.plot([r[3] for r in rows], y, 'D', color=INK, ms=6, mec='white', mew=1.2, label='empirical max |·| (MC)')
    ax.plot([eb['delta_naive']], [y[-1]], 'X', color=C[7], ms=9, mec='white', mew=1.2,
            label='user-suggested δ̄ = τ̇̄T/J  (VIOLATED)')
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xscale('log')
    ax.set(xlabel='[rad/s²]', title='v1: analytic bounds vs empirical ranges of e and δ')
    ax.legend(loc='upper center', bbox_to_anchor=(0.45, -0.14), ncols=2, fontsize=7.5)
    ax.grid(axis='y', visible=False)
    fig.savefig(os.path.join(FIG, 'fig3_bounds_e_delta.png'))
    plt.close(fig)

    # --- Fig 4: sweeps around the main case ------------------------------------------------------
    labels = dict(eps_g='ε_θ (k_τ/J)', tau_unc='τ_b unc. (const)', tau_asym0='τ_down/τ_up',
                  tau_ext_rate_max='|τ̇_ext| max [N m/s]', rpm_noise='eRPM noise [rad/s]',
                  coll_amp='collective amp.', coll_rate='collective rate [1/s]', tau_ff='τ_ff [ms]',
                  T='T [ms]', f_lpf='LPF cutoff [Hz]', d_gyro='d_gyro [samples]', d_rpm='d_rpm [samples]',
                  vib_amp='vibration [rad/s]', K='K [1/s]')

    def xl(name, v):
        if name in ('T', 'tau_ff'):
            return f"{v * 1e3:g}"
        if name == 'tau_asym0':
            return f"{(1 - v) / (1 + v):.2g}"
        if isinstance(v, (tuple, list)):
            return str(v[0])
        return f"{v:g}"

    def fin(x):
        return x if np.isfinite(x) else np.nan

    ser = [('online tube, 1 step ahead', lambda m: m['online']['1ms']['hw_mean_degs'] if '1ms' in m['online']
            else min(o['hw_mean_degs'] for o in m['online'].values()), C[2], '-'),
           ('online tube, 20 ms ahead', lambda m: m['online']['20ms']['hw_mean_degs'], C[0], '-'),
           ('a-priori B2 (if it exists)', lambda m: m['B']['B2_sine']['hw_ss_degs'], C[1], '--'),
           ('MC max |e_ω|', lambda m: m['emp']['maxabs_degs'], INK2, ':')]
    fig, axs = plt.subplots(3, 5, figsize=(13, 7.4))
    for axx, name in zip(axs.flat, S.SWEEPS):
        lst = sw[name]
        xs = np.arange(len(lst))
        for lab, fn, col, ls in ser:
            ys = np.array([fin(fn(m)) for _, m in lst], dtype=float)
            axx.plot(xs, ys, ls, color=col, marker='o', ms=4, label=lab)
        axx.set_yscale('log')
        axx.yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%g'))
        axx.yaxis.set_minor_formatter(matplotlib.ticker.FormatStrFormatter('%g'))
        axx.tick_params(axis='y', which='minor', labelsize=6.5)
        for j, (_, m) in enumerate(lst):
            bad = [k for k, o in m['online'].items() if o['sound_pct'] < 100] + \
                  [k for k in ('A_star',) if m['A'][k]['sound_true_pct'] < 100] + \
                  ([] if m['B']['B2_sine']['sound_pct'] >= 100 else ['B2'])
            if bad:
                axx.annotate('UNSOUND', (j, 0.97), xycoords=('data', 'axes fraction'), color=C[7], fontsize=7,
                             ha='center', va='top')
        axx.set_xticks(xs, [xl(name, v) for v, _ in lst])
        axx.set_xlabel(labels[name])
    for axx in list(axs.flat)[len(S.SWEEPS):]:
        axx.axis('off')
    axs[0, 0].set_ylabel('deg/s')
    h_, l_ = axs.flat[0].get_legend_handles_labels()
    axs.flat[-1].legend(h_, l_, loc='center', fontsize=8.5, title='mean half-width / max error')
    fig.suptitle('One-at-a-time sweeps around the main case (tight bounds + asymmetric motors, 100 MC runs each)',
                 x=0.01, ha='left', fontweight='bold', fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, 'fig4_sweeps.png'))
    plt.close(fig)

    # --- Fig 5: online tube ------------------------------------------------------------------------
    Mn = V[MAIN]
    ON, pM = Mn['ON'], Mn['p']
    ewf = Mn['rec']['W'] - Mn['rec']['WR']
    fig = plt.figure(figsize=(12, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
    a0 = fig.add_subplot(gs[0, :])
    i, ks = 0, ON['ks']
    tt = np.arange(pM['K_steps'] + 1) * pM['T']
    for jj, col, lab in ((20, C[0], 'online tube, 20 ms ahead'), (1, C[2], 'online tube, 1 step ahead')):
        v = ks + jj <= pM['K_steps']
        tj = (ks[v] + jj) * pM['T']
        a0.fill_between(tj, DEG(ON['LO'][jj][i, v]), DEG(ON['HI'][jj][i, v]), color=col, alpha=0.22, lw=0, label=lab)
    a0.plot(tt, DEG(ewf[i]), color=INK, lw=1.0, label='truth e_ω')
    a0.set(xlabel='t [s]', ylabel='e_ω [deg/s]', xlim=(0.4, 3.0),
           title='Online tube, main case (tight bounds + asymmetric motors, no a-priori tube exists): run 0')
    a0.legend(loc='lower left', ncols=3, fontsize=7.5)
    a1 = fig.add_subplot(gs[1, 0])
    hz_ms = [1, 10, 20, 50]
    for ci, name in enumerate(S.VARIANTS):
        on = V[name]['met']['online']
        ys = [fin(on[h]['hw_mean_degs']) for h in HZ]
        a1.plot(hz_ms, ys, marker='o', ms=4, color=C[ci % len(C)], label=VLABEL[name])
        b2 = V[name]['met']['B']['B2_sine']['hw_ss_degs']
        if np.isfinite(b2):
            a1.plot([55], [b2], marker='<', ms=6, color=C[ci % len(C)])
    a1.set_xscale('log')
    a1.set_yscale('log')
    a1.set_xticks(hz_ms, [str(h) for h in hz_ms])
    a1.set(xlabel='horizon [ms]', ylabel='mean half-width [deg/s]',
           title='Online half-width vs horizon (◀ = a-priori B2)')
    a1.legend(fontsize=6.5, ncols=2, loc='upper left')
    a2 = fig.add_subplot(gs[1, 1])
    cats = [('dist', 'disturbance (a priori)', C[1]), ('noise', 'gyro + eRPM noise (a priori)', C[4]),
            ('q_past', 'motor model, measured', C[0]), ('p_acc_past', 'effectiveness θ, measured', C[3]),
            ('ref_future', 'future reference', C[2]), ('future_q_pacc', 'future motor/θ (horizon FP)', C[6])]
    names = [n for n in S.VARIANTS if n not in ('v1', 'v1_ff')]
    yy = np.arange(len(names))[::-1]
    for hz, off, hgt in (('1ms', 0.2, 0.36), ('20ms', -0.2, 0.36)):
        left = np.zeros(len(names))
        for key, lab, col in cats:
            vals = np.array([fin(V[n]['met']['online'][hz]['parts_mean_degs'].get(key, 0.0)) for n in names])
            vals = np.nan_to_num(vals)
            a2.barh(yy + off, vals, left=left, height=hgt, color=col, edgecolor='white', lw=1,
                    label=lab if hz == '1ms' else None)
            left += vals
        for j, n in enumerate(names):
            a2.text(left[j] + 0.5, yy[j] + off, f"{hz}: {V[n]['met']['online'][hz]['hw_mean_degs']:.0f}",
                    va='center', fontsize=7, color=INK)
    a2.set_yticks(yy, [VLABEL[n] for n in names], fontsize=7.5)
    a2.set_xlim(0, None)
    a2.set(xlabel='mean half-width contribution [deg/s] (worst cell per term)',
           title='Online budget, 1 step (upper bar) and 20 ms (lower bar)')
    a2.legend(fontsize=6.5, loc='upper center', bbox_to_anchor=(0.45, -0.16), ncols=3)
    a2.grid(axis='y', visible=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, 'fig5_online_tube.png'))
    plt.close(fig)

    # --- Fig 6: budget per variant -----------------------------------------------------------------
    cats = [('ref', 'reference (ω̇_ref, ω̈_ref)'), ('dist', 'disturbance τ_ext'),
            ('gyro_noise', 'gyro noise'), ('vib', 'vibration'), ('rpm_noise', 'eRPM noise'),
            ('g_coll', 'effectiveness θ + collective'), ('motor_model', 'motor model (τ, collective rate, sched. lag)')]
    names = [n for n in S.VARIANTS if V[n]['met']['B2_contrib']['sine'] is not None]
    fig, ax = plt.subplots(1, 2, figsize=(12, 3.8), gridspec_kw=dict(width_ratios=[1.4, 1]))
    yy = np.arange(len(names))[::-1]
    left = np.zeros(len(names))
    for ci, (key, lab) in enumerate(cats):
        vals = np.array([DEG(V[n]['met']['B2_contrib']['sine'][key]) for n in names])
        ax[0].barh(yy, vals, left=left, color=C[ci % len(C)], edgecolor='white', lw=1.5, height=0.62, label=lab)
        left += vals
    for j, n in enumerate(names):
        mg = V[n]['met']['B2_aux']['sine']['sat_margin']
        ax[0].text(left[j] + 2, yy[j], f"{left[j]:.0f}" + ('' if mg >= 0 else '  (saturation not excluded)'),
                   va='center', color=INK, fontsize=8)
    ax[0].set_yticks(yy, [VLABEL[n] for n in names])
    ax[0].set_xlim(0, left.max() * 1.45)
    ax[0].set(xlabel='B2 steady half-width contribution [deg/s] (worst cell)', title='B2 budget per variant')
    ax[0].legend(fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncols=3)
    ax[0].grid(axis='y', visible=False)
    bc = [('g', '(1 − g/ĝ)(ω̇₀ᵐ − ν) term', C[0]), ('meas_eta', 'gyro error η in ν', C[1]),
          ('e', 'e (estimation)', C[2]), ('delta', 'δ (residual)', C[3])]
    bb = V['v1']['met']['Buser_budget']
    yy2 = np.arange(2)[::-1]
    left = np.zeros(2)
    for key, lab, col in bc:
        vals = np.array([DEG(bb['naive'][key]), DEG(bb['honest'][key])])
        ax[1].barh(yy2, vals, left=left, color=col, edgecolor='white', lw=1.5, height=0.6, label=lab)
        left += vals
    for j, tot in enumerate(left):
        ax[1].text(tot + 20, yy2[j], f'{tot:.0f}', va='center', color=INK, fontsize=8)
    ax[1].set_yticks(yy2, ['δ̄ = τ̇̄T/J', 'δ̄ a-priori'])
    ax[1].set_xlim(0, left.max() * 1.12)
    ax[1].set(xlabel='B_user steady half-width [deg/s]', title='v1: B_user budget (scalar recursion)')
    ax[1].legend(fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncols=2)
    ax[1].grid(axis='y', visible=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, 'fig6_budget.png'))
    plt.close(fig)

    # --- Fig 7: saturation -------------------------------------------------------------------------
    r, ts, ps = sat['rec'], sat['t'], sat['p']
    fig, ax = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True)
    ax[0].plot(ts, DEG(sat['ew_lin']), color=C[0], label='linear model, same inputs')
    ax[0].plot(ts, DEG(sat['ew']), color=C[7], label='truth (saturating)')
    ax[0].plot(ts, DEG(sat['ew'] - sat['ew_lin']), color=INK2, lw=1, ls='--', label='truth − linear model')
    ONs = sat['ON']
    ax[0].fill_between(ts[ONs['ks'][:-1]] + ps['T'], DEG(ONs['LO'][1][0, :-1]), DEG(ONs['HI'][1][0, :-1]),
                       color=C[2], alpha=0.25, lw=0, label='online tube, 1 step ahead (sound)')
    ax[0].set(ylabel='e_ω [deg/s]',
              title=f"Saturation case (main case): 25 rad/s step in 150 ms (needs "
                    f"{sat['metrics']['r_max']:.0f} rad/s², motors give ~{sat['metrics']['g_Dmax']:.0f})")
    ax[0].legend(fontsize=7.5, loc='lower right')
    tt = np.arange(ps['K_steps'] + 1) * ps['T']
    ax[1].plot(tt, r['OL'][0], color=C[0], label='Ω_L')
    ax[1].plot(tt, r['OR'][0], color=C[1], label='Ω_R')
    ax[1].plot(ts, r['cL'][0], color=C[0], lw=0.8, ls=':', label='Ω_L command (clipped)')
    ax[1].plot(ts, r['cR'][0], color=C[1], lw=0.8, ls=':', label='Ω_R command (clipped)')
    for v in (ps['Om_min'], ps['Om_max']):
        ax[1].axhline(v, color=C[7], lw=0.8, ls=':')
    ax[1].set(xlabel='t [s]', ylabel='rotor speed [rad/s]')
    ax[1].legend(fontsize=7.5, loc='right')
    ax[1].set_xlim(0.8, 2.2)
    fig.savefig(os.path.join(FIG, 'fig7_saturation.png'))
    plt.close(fig)


def summary(out):
    print('\n=== variants ===')
    for n, m in out['variants'].items():
        b, a = m['B'], m['A']
        ad = out['adversary'].get(n, {})
        print(f"{n:9s} sat={m['saturated_steps']} B2s sound={b['B2_sine']['sound_pct']:.3f} hw={b['B2_sine']['hw_ss_degs']:.1f} "
              f"box={b['B2_box']['hw_ss_degs']:.1f} w/env={b['B2_sine']['width_over_envelope']:.2f} hw/rms={b['B2_sine']['hw_over_rms']:.1f} "
              f"rms={m['emp']['rms_degs']:.2f} max={m['emp']['maxabs_degs']:.1f} margin={m['B2_aux']['sine'].get('sat_margin', float('nan')):.0f} "
              f"adv={np.degrees(ad.get('truth', np.nan)):.1f}/{np.degrees(ad.get('pred_total', np.nan)):.1f}")
        for k, v in a.items():
            print(f"     A {k:16s} sound={v['sound_true_pct']:.3f}/{v['sound_meas_pct']:.3f} width={v['width_w_next_degs']:.2f} "
                  f"tight={v['tightness']:.2f} margin={-v['worst_violation_wdot']:.1f}")
        for h, o in m.get('online', {}).items():
            print(f"     online {h:5s} sound={o['sound_pct']:.3f} fin={o['finite_pct']:.1f} hw mean/p95/max="
                  f"{o['hw_mean_degs']:.1f}/{o['hw_p95_degs']:.1f}/{o['hw_max_degs']:.1f} cert={o['certified_pct']} "
                  f"parts={ {k: round(v, 1) for k, v in o['parts_mean_degs'].items()} }")
        if m['B2_contrib']['sine']:
            print('     contrib', {k: round(np.degrees(x), 1) for k, x in m['B2_contrib']['sine'].items()})
        print('     aux', {k: round(x, 3) for k, x in m['B2_aux']['sine'].items()},
              'e_cl_ss', round(m['e_bounds'].get('e_cl_ss', np.nan), 2), 'e_emp', round(m['e_emp_total'], 2),
              'e_id', f"{m['e_identity_err']:.1e}")
    print('wrapping', out['wrapping'])
    s = out['saturation']
    print('saturation', {k: v for k, v in s.items() if k not in ('A', 'online')},
          {k: (round(v['sound_true_pct'], 2), round(v['sound_meas_pct'], 2)) for k, v in s['A'].items()},
          {h: (o['sound_pct'], o['finite_pct'], round(o['hw_mean_degs'], 1)) for h, o in s['online'].items()})
    print('\n=== sweeps ===')
    for name, lst in out['sweeps'].items():
        for m in lst:
            b = m['B']['B2_sine']
            ac = m['A'].get('A_star_cl', {})
            on = {h: (round(o['hw_mean_degs'], 1), round(o['sound_pct'], 2), round(o['finite_pct'], 1)) for h, o in m['online'].items()}
            print(f"{name:9s} {str(m['value']):8s} online={on}")
            print(f"{'':9s} {'':8s} B2s sound={b['sound_pct']:.2f} hw={b['hw_ss_degs']:.1f} "
                  f"w/env={b['width_over_envelope']:.2f} box w/env={m['B']['B2_box']['width_over_envelope']:.2f} "
                  f"rms={m['emp']['rms_degs']:.2f} max={m['emp']['maxabs_degs']:.1f} "
                  f"A* sound={m['A']['A_star']['sound_true_pct']:.2f} A*cl sound={ac.get('sound_true_pct', np.nan):.2f} "
                  f"tight={ac.get('tightness', np.nan):.2f} margin={m['B2_aux']['sine'].get('sat_margin', np.nan):.0f} "
                  f"sat={m['saturated_steps']}")


if __name__ == '__main__':
    main()

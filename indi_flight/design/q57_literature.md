# Q57 literature: INDI with a motor that delivers less than commanded (2026-12-06)

Question: what published method removes the standing command/output gap of IndiAllocator::command()
(`u = u_meas + B^-1 dtau`, IndiAllocator.cpp:217, state `u_meas = (omega/W_MAX)^2` from rpm), without masking the
rpm-loss -> stock exit, and without touching nominal motors. Public sources only; abstracts and the full text of
Smeur 2016, Sun 2020, Tal 2018 and Blaha 2024 were read, the others from abstracts and snippets (marked "abstract").

## What the x_weak injector changes
It changes command -> rpm, not rpm -> thrust. bench/g3_run.py:236-239 turns the weak motor into a `motor_fault` entry;
bench/run_scenario.py:535-541 (`fault_apply`, applied at :1250-1260) sets that motor's `SIM_GZ_EC_MIN/MAX` to
nominal * sqrt(thrust_scale) (here sqrt(0.7)). Rotor speed drops, thrust still follows omega^2, so `u_meas` is the true
(lower) thrust and the rpm -> torque map (B, G1) is unchanged (LOC007_CAUSE.md: meas/cmd 0.66-0.69, motors 1-3 at 1.0).
Consequence for G1 adaptation: adapting the output per unit of `u_meas` (Smeur-style) sees no error and cannot remove the
gap. The error sits in the command -> `u_meas` gain g, which is unobserved by the allocator. Only a per-motor command
gain (or per-motor rpm loop) removes it.

## Methods
| Source | Mechanism | Removes the gap with `u_meas` from rpm? | Nominal motors | rpm-loss / frozen exit | Cost in IndiAllocator | Verdict |
|---|---|---|---|---|---|---|
| Smeur, Chu, de Croon, JGCD 2016, doi 10.2514/1.G001490 (https://research.tudelft.nl/en/publications/adaptive-incremental-nonlinear-dynamic-inversion-for-attitude-con-2/) | LMS estimate of G1/G2 (output per actuator unit); actuator state from feedback if available, else from a model of the actuator fed by the command (Fig. 2/4) | No with measured state: B is correct, gap is in command -> rpm. With the model state (referenced to the command) the weak motor becomes a G1 error and the command integrates, but that is the v1 blend that lost draw 264 | Estimate converges to the true G1; slow (LMS) | Not addressed | Medium (regressors, gain, persistent excitation) | Does not fit |
| Tal, Karaman, IEEE TCST 2021, arXiv 1809.04048 (https://arxiv.org/abs/1809.04048) | INDI torque -> omega_c by inverting the effectiveness map; per-motor ESC command `zeta = p(omega_c) + K_I * int(omega_c - omega) dt`, "integral action to account for changes (battery voltage)" | Yes, by construction: per-motor integrator on the rpm error, in the command -> rpm map | Integrator stays near 0 when omega tracks | Independent of the detector; must be held when rpm invalid | Low-medium: needs an rpm setpoint (our command is throttle-like `u`), one state per motor | Fits. The same idea as option B, additive instead of multiplicative |
| Sun, Wang, Chu, de Visser, T-RO 2020, arXiv 2002.07837 (https://arxiv.org/abs/2002.07837) | INDI with `u_f` = filtered measured rotor rpm (512 Hz), fixed kappa; BLDC controller closes the rpm loop in hardware | Yes, but only because the motor controller tracks rpm (the integral is in the ESC). Our stack has no rpm loop | n/a | Not addressed | None (is our current structure) | Confirms the cause: measured-state INDI needs a closed rpm loop underneath |
| Blaha, Smeur, Remes, arXiv 2406.11723 (https://arxiv.org/abs/2406.11723) | RLS (lambda = exp(Ts/0.2), P capped) on command -> rpm (a, b, idle, tau) and on rpm -> thrust/torque; one-time 450 ms identification before flight | Would, if run online on command -> rpm; as published it is a pre-flight identification of a healthy craft, no partial loss | Re-fit only at start | Not addressed | High (excitation, regressors); needs persistent excitation in flight | Not as published. A 1-parameter-per-motor version is option B |
| Yeom, Balu, Li, Loianno, ICUAS 2024, arXiv 2404.06340 (https://arxiv.org/abs/2404.06340) | L1 adaptive augmentation; per-rotor damage % from standard vs augmented rpm; QP; switch to fault-tolerant mode above 50 % (geometric controller, not INDI; no Kalman filter, unlike the Q57 note) | Partly: L1 estimates the loss and compensates, but at 80 % loss the thrust is short (0.6 m drop) | Not stated | Its own fault switch, not ours | High (L1 + QP) | Does not fit; only supports the "estimate the gain, bound it, switch above a threshold" pattern |
| Lu, van Kampen, de Visser, Chu (TU Delft, https://repository.tudelft.nl/record/uuid:051aee7e-458b-43c6-9a65-9818b67ec279) and Sun 2020 (abstract) | Incremental trajectory control with no excitation or detection threshold; Sun: generalises to single-rotor failure | Total or large loss only; the gap is absorbed because the command is the integrated state (abstract only, not read) | Unchanged | Not addressed | n/a | Not applicable to partial loss with measured-state reference |
| Atmaca, van Kampen, Flying-V (https://repository.tudelft.nl/record/uuid:8a47dc3b-6de0-4684-9c35-244817f8c277) | RLS with variable forgetting factor (VFF) for online control effectiveness plus EKF (abstract) | Estimates effectiveness (rpm -> output side), not the command -> rpm gain; faster than LMS | Estimates ~truth | Not addressed | High for 4 motors with no excitation | Not needed: our unknown is one scalar per motor, a scalar LPF ratio is enough (VFF only for later) |
| Hybrid INDI (Kumtepe MSc, TU Delft, https://repository.tudelft.nl/record/uuid:755193c5-9a83-47bc-a904-bfb0f2a4579a), ANDI (De Ponti, Smeur, Remes) (abstracts) | Complementary blend of model and measurement for the angular acceleration; actuator dynamics in the allocation | No: about delay and actuator dynamics, not a static gain mismatch | n/a | n/a | Medium | Does not fit (equals option C) |
| Option B corrected (below) | Per-motor gain `g_i` = LPF(u_meas)/LPF(u_sent), command divided by it | Yes: the command is referenced to the estimated map | `g_i` = 1 +- 0.02 | Held on stale/frozen/invalid and saturation; never an exit input | Low: 4 states in the allocator, `command()` and one log struct | Recommended |

No paper found treats exactly this case (measured-state INDI, static command -> rpm gain drop on one motor). The nearest
published practice is a per-motor integral on the rpm error (Tal) or an rpm loop in the ESC (Sun), and both are
gap removers of the same type as B.

## Recommendation: option B, with one correction
The Q57 wording "scales each motor's increment" does not remove the gap. The standing deficit is
`du0 = (1-g)/g * u_meas` (LOC007_CAUSE.md: 0.43 u), which scaling a zero increment leaves at zero. The estimate has to
scale the whole command:
1. Per motor, same first-order LPF on both signals: `m_i += a (u_meas_i - m_i)`, `c_i += a (u_sent_i - c_i)`,
   `a = dt/(tau_g+dt)`, `u_sent` = the clipped command actually sent; `g_i = clamp(m_i/c_i, 0.5, 1.2)`.
   Init at INDI entry `m_i = c_i = u_meas_i`, so `g_i = 1`. Ratio of filtered values (not filter of the ratio) is safe at low `u`.
2. In `command()`: `u_cmd_i = (u_meas_i + (B^-1 request)_i) / g_i`. `inLimits` and the feasible-scale bisection then use the
   same function, so [0,1] on `u_cmd` limits motor i to `u_meas <= g_i`.
3. Update only when: armed and INDI active, rpm fresh and not frozen/stale for motor i, no clipping/saturated flag in the
   last 0.2 s, `c_i > 0.15`. Otherwise `m_i, c_i, g_i` hold. On a stale/frozen flag onset, restore `g_i` from 0.6 s earlier
   (a frozen rpm inside the 0.5 s window would otherwise drive `g_i` to 0.5).
4. The exit to stock stays keyed on the existing stale/frozen/implausible flags only; `g_i` never feeds them. `g_i` at the
   0.5 floor sets a logged flag, not an exit.
5. Log in `indi_control_status`: `g_i[4]`, `update_active`, `g_floor/ceil` flag. Test targets: nominal flights `|g_i-1| < 0.03`;
   closed-loop unit test with g = 0.7 on one motor (break-checked by forcing `g_i = 1`: the gap must return).
6. Time constant: a plain LPF ratio is `g(t) ~ 1 - (1-g0)(1-exp(-t/tau_g))`. With tau_g = 0.5 s the weak motor still delivers
   ~81 % at +0.3 s and ~86 % at +0.5 s, while draw 007 reaches 22 deg at +0.2 s and 133 deg at +0.9 s. Probe tau_g in
   {0.2, 0.3, 0.5, 1.0} on draw 007 (and nominal draws for chatter) before freezing; also probe a fast-down / slow-up
   variant. The attitude loop at K 8.5 is about 0.12 s, so tau_g below ~0.25 s starts to interact with it.

## Unverified
- Smeur 2016 text was read only for the actuator-state statement (Fig. 2/4) and the LMS use; adaptation details not checked.
- Lu & van Kampen, Atmaca, Hybrid INDI, ANDI: abstracts and snippets only; venue and year of the Lu record not confirmed.
- The u_meas/command relation under the weak motor was checked on the logged ratio 0.66-0.69, not re-derived from the gz plugin.
- Whether tau_g 0.5-1 s is fast enough for draw 007 is an estimate (item 6), to be settled by the probe, not a result.

# Interval tubes for discrete-time INDI (roll rate, 1 axis): feasibility

**Question.** Are interval tubes for INDI sound (they always contain the true trajectory) and tight enough to be useful?

## Open points and next ideas (not implemented)
1. **Online receding-horizon tube.** Start the propagation from the state measured at step k (A★-style intervals) and propagate over a short horizon. The current tube starts from rest and covers the whole history. Measured signals (collective rate, current |Δ_c − Δ|) would replace their worst-case bounds; that is exactly what dominates now (point 6). This is also what PX4 could actually monitor.
2. **Known-reference tube or reference model.** Centre the tube on the nominal response to the actual reference, so only its parameter-dependent part stays uncertain. That certifies a manoeuvre rather than a reference class. With feedforward the reference term is already down to 8 deg/s, so this matters less than before.
3. **Disturbance bound from logs.** τ_ext is now the largest LTI term (21 deg/s). It scales linearly with the bound on dτ/dt and is nearly exact, so only a measured, smaller rate bound or a band-limited disturbance model reduces it.
4. **Exact LP worst case instead of my min-of-forms bounds.** This recovers the 11–21 % slack on the reference and disturbance terms (a few deg/s).
5. **Placing ĝ below the middle of the effectiveness interval.** In the v1 setting, a tube-only computation (no Monte Carlo) gave −27 % at ĝ = 0.8·g₀. It needs a check of stability margins: g/ĝ moves toward INDI's limit of 2.
6. **New: the motor-model term now dominates** (40 of 77 deg/s). It is mostly collective rate × differential speed, plus the eRPM scheduling lag. It falls to 57 / 49 deg/s for a collective rate of 1 / 0.5 s⁻¹ instead of 2 s⁻¹. Remedies:
   - measure the real collective-rate bound from logs;
   - feed the measured rate online (point 1);
   - schedule on a predicted mean rotor speed (command passed through the motor model, corrected by eRPM) rather than the delayed eRPM alone.
7. **New: up/down motor asymmetry needs a structured method.** Handled as an unstructured perturbation with small gain, ±1 % asymmetry costs +32 %, and ±3 % already breaks the no-saturation precondition. The project's SITL study tested asymmetry ratios up to 3. Candidates:
   - treat the motor as a monotone (positive) system;
   - piecewise-linear analysis with fixed (τ_up, τ_down) cells.
8. **Real data.** The `indi_flight` logs are SITL only (see §6). Every bound above should be re-derived from real eRPM and gyro logs of the target vehicle.

## Verdict
- **Sound: yes.** All enclosures built on sound bounds held at 100 % of steps over 6 variants plus 54 sweep configurations (200 MC runs each). The truth matches the exact discrete model to 2e-14 rad/s. In the adversarial runs, truth equals prediction exactly.
- **Your scalar formulation (first iteration) does not work as a certificate.** δ contains the motor lag:
  - The bound δ̄ = τ̇̄T/J is violated by **170×**.
  - A sound a-priori δ̄ gives ±3010 deg/s.
  - The working tube **B2** propagates the exact sampled closed loop (motor, filters, delays as states). It gives ±78 deg/s, within 20 % of an adversarial admissible run (65 deg/s).
- **Second iteration: feedforward, eRPM scheduling and a τ_m interval.**
  - **Feedforward τ_ff·ω̈_ref** halves the actual error (RMS 4.2 → 2.0 deg/s, max 21 → 10 deg/s). It cuts the tube from 78 to 53 deg/s.
  - **Collective variation (±20 %, 2 s⁻¹) without scheduling** makes the tube 216 deg/s, and the no-saturation precondition fails, so there is no certificate. **eRPM scheduling** restores it: the effectiveness/collective term drops from 147 to 2 deg/s.
  - **A τ_m interval** (constant, ±10 %, gridded) costs +32 % (58 → 77 deg/s).
  - **Net, realistic case:** feedforward + scheduling gives **±77 deg/s** with RMS 1.8 deg/s. That is the same tube as v1, but the true performance is 2.3× better. The new realism absorbed the gains, and the remaining gap to the adversarial run (77 vs 30 deg/s) lies in the small-gain channels.
- **Useful?** As a worst-case certificate, still borderline. The tube is now dominated by a few physically identifiable terms: collective rate, τ uncertainty and the disturbance rate. All of them can be narrowed with real logs and with the online variant (open points 1, 6, 8).

## 1. Model and assumptions (`CFG` in `sim_indi_interval.py`)
- **Airframe:** 1.5 kg X-quad, J = 0.015 kg m², arm 0.25 m (lever 0.177 m), k_T = 4.5e-6 N/(rad/s)², giving Ω_h = 904 rad/s. Ω ∈ [100, 1450] rad/s.
- **Torque:** τ_u = k_τ(Ω_L² − Ω_R²) = J·θ·g₀·ũ exactly, with ũ = (Ω_L² − Ω_R²)/(4Ω_h) and g₀ = 0.384 (rad/s²)/(rad/s).
- **Effectiveness θ = (k_τ/J)/nominal:** constant per flight, θ ∈ 1 ± ε_θ, with ε_θ = 0.1 (identified from logs; v1 lumped everything into 0.3).
- **Collective command:** Ω_h(1 + σ), with |σ| ≤ 0.2 and |σ̇| ≤ 2 s⁻¹, from the outer loops (exogenous). In Δ-space the effectiveness is θg₀·Ω̄/Ω_h, i.e. ±20 % over time.
- **Motors:** per motor, Ω̇ = (c − Ω)/τ with τ = τ_b(1 ± a): τ_up when spinning up, τ_down when spinning down.
  - τ_b ∈ 30 ms ± 10 % is a constant unknown.
  - Asymmetry |a| ≤ τ_asym, with τ_asym = 0 nominal and swept.
- **Disturbance:** |τ_ext| ≤ 0.1 N m, |τ̇_ext| ≤ 2 N m/s.
- **Gyro:** noise ≤ 0.01 rad/s, vibration 0.1 rad/s in 125–165 Hz.
- **eRPM:** noise ≤ 3 rad/s per motor.
- **Delays:** d_gyro, d_rpm ∈ {1, 2} samples.
- **Controller:** T = 1 ms, Butterworth 50 Hz on both gyro and eRPM, K = 20 s⁻¹. ν = ω̇_ref + τ_ff·ω̈_ref + K(ω_ref − ω_meas), using the raw gyro.
  - **Baseline:** INDI in Δ-space with constant ĝ.
  - **eRPM-scheduled:** INDI in torque space. u₀ = LPF(ũ_eRPM), and the split is Δ_c = Ω_h·ũ_cmd / Ω̄_eRPM, which amounts to ĝ_k = ĝ·Ω̄_eRPM/Ω_h.
- **Reference class:** |ω̇_ref| ≤ 20 rad/s², |ω̈_ref| ≤ 200 rad/s³.
- **Truth simulation:** 10 kHz. Rotor speeds integrated exactly, ∫Ω² analytically.
- **Interval class:** no outward rounding (stated in the code).

## 2. Your decomposition (first iteration, v1 setting)
With **ω̇₀ := g·u₀ + d̄_k** the closed-loop identity is exact: mean ω̇_k = ν + (1 − g/ĝ)(ω̇₀ᵐ − ν) − e + δ, with **e = ω̇₀ᵐ − ω̇₀** and **δ = g(z_k − Δ_cmd)** (motor lag). It is checked to 2e-12, and Σe_i = e as well.

| Effect | Term | A-priori bound [rad/s²] | Empirical |
|---|---|---|---|
| Control-induced filter lag | cancels (same filter on u₀ and ω̇); timing mismatch remains → e1 | 29.8 (closed-loop: 3.4) | 0.50 |
| τ_ext lag and change | e2 | 1.27 | 0.92 |
| Gyro noise / vibration | e3 / e4 | 2.97 / 29.7 (sinusoid: 11.1) | 2.03 / 13.7 |
| eRPM noise | e5 | 1.64 | 0.78 |
| Motor lag | δ | user hint τ̇̄T/J = **0.13 (violated)** · physical 535 · closed-loop 61 | **22.6** |

The e bounds are 1.4–60× loose, because a-priori bounds need physical limits on internal signals. With τ_m = 30 ms ≫ T, almost none of the commanded increment has happened by the next sample, so δ cannot be small. The real loop is ω̇ ≈ A(z)ν + (1 − AH)d, not ω̇ ≈ ν.

## 3. Computations
- **A★ (online, one step, any controller):** in torque space, mean ω̇ = ω̇₀ᵐ − e + θg₀·(z̃_k − ũ₀), exact.
  - z̃_k, the mean of Ω_L² − Ω_R² over the step, is computed online. It uses delayed per-motor eRPM, propagated through the motor model with τ ∈ [τ_lo, τ_hi], and the applied (clipped) commands.
  - "cl" means e is bounded using the closed-loop |ũ̇| bound from B2.
  - A_user is your formula with fixed [g], [e], [δ]. It is only defined in the v1 setting.
- **B_user:** your scalar recursion, propagated with intervals. It needs a-priori bounds on |ω̇₀ᵐ − ν|.
- **B2:** the sampled closed loop as an LTI system per (θ, τ_b) cell, whose tube is the sum of ℓ1 impulse-response bounds per input (no wrapping).
  - Rate-bounded inputs use step-response forms.
  - θ and τ_b are **constant**, so a hull over cells is sound.
  - Everything **time-varying** is a perturbation with a causal bound, closed by a monotone **small-gain fixed point** (least fixed point from below, sound by induction over the horizon):
    - in-cell τ range and asymmetry;
    - collective (s = Ω̄/Ω_h);
    - eRPM scheduling error ξ = |s/s_m − 1| ≤ (n̄ + Ω̄̇_max(d_rpm + 1)T)/Ω̄, about 1.3 %. Scheduling on the commanded collective would give about 8 % (motor lag), so eRPM is the better source.
  - B2 also bounds the per-motor command, which certifies **no saturation** (its own precondition).

## 4. Results, first iteration (v1: constant collective, known τ, ε = 0.3; Figs 1–3)
| Enclosure | Sound | Width | Width / MC envelope |
|---|---|---|---|
| A_user, δ̄ = τ̇̄T/J | 100 % | ±3.9 deg/s | 5.0 (sound only because ē is loose) |
| A_user, δ̄ = τ̇̄T/J, closed-loop ē | 100 % | ±1.3 deg/s | 1.7 (survives by 0.6 rad/s² out of 36 when vibration is 0; an earlier code version with marginally different ē **failed** on 0.005 % of steps) |
| A_user, a-priori δ̄ | 100 % | ±34.5 deg/s | 45 |
| A★, closed-loop ē | 100 % | **±1.26 deg/s** | **1.49** |
| B_user, δ̄ = τ̇̄T/J / a-priori δ̄ | 100 % | ±819 / ±3010 deg/s | 40 / 145 |
| **B2** (vibration as sinusoid / any bounded) | 100 % | **±78 / ±89 deg/s** | 3.8 / 4.3 |

- B2 half-width / RMS = 18.5.
- Adversarial run: 65 deg/s.
- Box propagation of the same augmented 1-axis state diverges: ρ(|A|) = 1.90, 3.5e136 rad/s after 0.5 s, against an exact 0.58 rad/s. **One axis does have a wrapping effect.**

## 5. Results, second iteration (Figs 2, 4–7)
"Realistic" means ε_θ = 0.1, collective ±20 % at 2 s⁻¹, and τ_b ± 10 %.

| Variant | B2 sine / box [deg/s] | Adversarial | MC RMS / max | Saturation margin [rad/s] |
|---|---|---|---|---|
| v1 | 78 / 89 | 65 | 4.2 / 21 | +328 |
| v1 + feedforward (τ_ff = 30 ms) | **53** / 64 | 41 | 2.0 / 10 | +338 |
| realistic, baseline | 216 / 283 | 52 | 4.0 / 20 | **−80 → no certificate** |
| realistic + feedforward | 190 / 257 | 30 | 1.8 / 8 | **−68 → no certificate** |
| realistic + eRPM scheduling | 100 / 126 | 52 | 3.9 / 20 | +68 |
| **realistic + feedforward + scheduling** | **77** / 103 | 30 | **1.8 / 9** | +77 |

**Budget, feedforward + scheduling, deg/s:**

| reference | τ_ext | eRPM noise | gyro noise | θ + collective | motor model (τ interval, collective rate, scheduling lag) |
|---|---|---|---|---|---|
| 7.9 | 20.9 | 5.3 | 1.0 | 2.0 | **39.5** |

A★-cl on this design: ±1.29 deg/s, sound, tightness 1.58.

**Sweeps** (around feedforward + scheduling; B2 sine half-width in deg/s; *precondition fails = saturation not excluded*):

| Parameter | Values → half-width |
|---|---|
| τ_ff | 0 / 15 / **30** / 45 / 60 ms → 100 / 88 / **77** / 79 / 95. The optimum is τ_ff = τ̂_m, which is also the RMS optimum. |
| τ_b uncertainty | 0 / 5 / 10 / 20 / 30 % → 58 / 67 / 77 / 99 / 128 |
| Asymmetry | 0 / 1 / 2 / 3 % → 77 / 101 / 119 / 144 (precondition fails at 3 %) |
| Collective amplitude | 0 / 0.1 / 0.2 / 0.3 → 39 / 69 / 77 / 87 (precondition fails at 0.3) |
| Collective rate | 0.5 / 1 / 2 / 4 s⁻¹ → 49 / 57 / 77 / 141 (precondition fails at 4) |
| ε_θ | 0.05 / 0.1 / 0.2 / 0.3 → 70 / 77 / 95 / 122 |
| K | 5 / 10 / 20 / 40 / 80 s⁻¹ → 161 / 101 / 77 / 63 / 69 (margin 13 at K = 40; precondition fails at 80) |

- **Smaller effect:** T and the delays change it by at most 17 %; vibration up to 0.2 by at most 13 %.
- **LPF cutoff ≥ 80 Hz:** the precondition fails, because more noise and vibration reach the command.

**Saturation** (feedforward + scheduling, 25 rad/s step in 150 ms):
- The precondition margin is −2713 rad/s, so the certificate is void.
- Truth departs from the linear model by up to 390 deg/s.
- A★ stays sound: it uses the applied commands and the measured rotor speeds.

## 6. Data taken from the `indi_flight` project
- All logs found are **SITL** (Gazebo `quad5in`, ~0.6 kg, J_xx ≈ 1e-3). The airframe values therefore do not transfer to the 1.5 kg target, and none were used.
- **Used: the uncertainty structure.**
  - The actuator-time-constant identification from eRPM (`results/actc_grid_s209`, 30 SITL cells) recovers τ_up and τ_down within **±3.7 %**, plus a constant ~1.75 ms delay offset. It also shows the firmware's single symmetric τ lands near the harmonic mean of τ_up and τ_down.
  - This supports a constant τ_b interval of ±10 % (identification error plus speed dependence) and d_rpm of 1–2 samples (1.25 ms telemetry frames).
  - It also shows asymmetry is a design case there (ratios up to 3), which motivated open point 7.

## 7. Where I challenge the setup (unchanged conclusions)
1. **"δ bounded by construction" requires τ_m ≲ T.** For quad motors, the motor lag must be a state (B2) or be measured online (A★ with eRPM).
2. **Your "filter lag × ω̈" term double-counts.** The synchronisation filter cancels the control-induced lag. Separately, e and δ are strongly correlated (vibration), so Monte-Carlo soundness of a composite inclusion does not validate its component bounds.
3. **One axis does have wrapping** once the actuator, filters and delays are states (§4). Superposition avoids it.
4. **Width / MC envelope mixes two things:** bound conservatism, measured against an adversarial admissible run, and worst case versus typical behaviour (random MC reaches only about 30 % of the attainable worst case). Judge usefulness against a tracking specification, not the 5× rule.
   - In the second iteration the adversary does not exercise the time-varying channels (collective, asymmetry). So tube/adversary = 2.6 is an upper bound on the conservatism, not a measurement of it.

## 8. Limitations
- **Truth inside the model class.** Except for saturation, the truth uses first-order motors, an exogenous collective, no aerodynamics and fixed-frequency vibration. Soundness validates the derivation and the code, not the model.
- **One axis:** no ω×Jω coupling, so the result is necessary but not sufficient for 3 axes.
- **B2 is a forced response from rest.**
- **Numerics:** impulse responses truncated at 3 s (decayed below 1e-6); no outward rounding.
- **Vibration as a sinusoid** assumes constant frequency within a run (+14–34 % for any bounded vibration).

**Files:** `sim_indi_interval.py` (model, controllers, intervals, A/B; `python sim_indi_interval.py` runs the self-test), `run_experiments.py` (all experiments → `figures/`, `results/results.json`; about 1 min on 8 cores, with `.venv/bin/python`).

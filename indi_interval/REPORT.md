# Interval tubes for discrete-time INDI (roll rate, 1 axis): feasibility

**Question.** Are interval tubes for INDI sound (they always contain the true trajectory) and tight enough to be useful?

## Verdict (third iteration: online tube, motor asymmetry, tighter bounds)
- **Sound: yes.** Every enclosure held at 100 % of the checked points. That covers 9 variants (200 Monte Carlo runs each) and 66 sweep configurations (100 runs each), including saturation. The truth matches the exact discrete model to 2e-14 rad/s.
- **A short-horizon online tube is tight enough to be useful at a 20 deg/s level.**
  - **Main case:** feedforward + eRPM-scheduled INDI, motors with τ_down/τ_up = 1.5, and the tightened bounds of §1.
    - Mean half-width: **±14.8 deg/s** 1 step ahead, ±15.6 at 10 ms, ±19.1 at 20 ms.
    - The true error stays below 4.5 deg/s (max), with RMS 0.65 deg/s, so the tube is about 3.3× the largest observed error.
    - It proves |e_ω| ≤ 20 deg/s at 99.99 % / 99.7 % / 67 % of the evaluated time points, for horizons of 1 step / 10 ms / 20 ms.
  - **Not tight enough for ≤10 deg/s:** it proves that at 0 % of the evaluated time points.
  - **Beyond ~20 ms** the tube grows quickly (±57 deg/s at 50 ms, not available at 2.6 % of the evaluated time points).
- **The a-priori tube (B2) cannot handle realistic motors.**
  - **Structured asymmetry** handles small asymmetry: the a-priori tube exists for ±3 % and costs +18 % (40 vs 34 deg/s). The old unstructured method failed at ±3 %.
  - **From τ_down/τ_up ≈ 1.2 with a moving collective,** no a-priori bound exists at all. The reason is physical: while the collective moves, the differential runs at τ_up or τ_down, a ±20 % time-varying lag, and no small-gain argument closes that over unlimited time.
  - **The online tube does not need it,** because it measures both lags at every step.
- **Tighter but realistic bounds** (§1) cut the a-priori tube of the symmetric design from 77 to **34 deg/s** (adversarial admissible run: 15 deg/s). The online tube of the same case is **±11.1 / 11.4 / 12.4 deg/s** at 1 step / 10 ms / 20 ms.
- **What remains, main case, 1 step:** three nearly equal terms.
  - disturbance 4.8 deg/s (a priori, from the τ̇_ext bound);
  - gyro and eRPM noise 5.2 deg/s (worst-case sign pattern);
  - asymmetric-motor perturbation 4.6 deg/s (measured).

  At 20 ms the future motor term adds 5.5 deg/s. The disturbance and noise terms cannot be measured online, so better data, not better arithmetic, is what can reduce them further.

## Open points
1. **Disturbance estimate with a guaranteed error.** The INDI estimate ω̇ − g·u₀ is too noisy to help, because the vibration error e₄ alone is about 11 rad/s². A separately filtered estimator with an a-priori lag/noise bound would turn the 4.8 deg/s a-priori term into a measured one.
2. **Measure the input bounds on the target vehicle.** The tube scales with them almost linearly (§4). The three that matter are τ̇_ext, the eRPM noise and the collective rate.
3. **Nominal asymmetry in the model.** Asymmetry is still handled as a perturbation around the mean rate κ̄. The structured quantity is min(|collective lag|, |differential lag|). Modelling the identified τ_up and τ_down as two LTI modes switched by the measured direction would remove most of the 4.6 deg/s.
4. **On-board cost.** The online tube needs, per cell (θ, τ̄, delays: 160 here), ℓ1 sums over the past (about 300 to 500 taps), for about 10⁶ operations per control step. That is too much for a flight controller at 1 kHz. Before any PX4 work, fewer cells (one hull kernel per channel), a running maximum or a positive-system majorant are needed.
5. **Real data.** The `indi_flight` logs are SITL only (§6).
6. **Still open from before:**
   - exact LP worst case instead of min-of-forms bounds (11–21 % on the reference and disturbance terms);
   - ĝ placed below the middle of the effectiveness interval.

## 1. Model and bounds (`CFG`, `VARIANTS` in `sim_indi_interval.py`)
- **Airframe and actuators:**
  - 1.5 kg X-quad: J = 0.015 kg m², Ω_h = 904 rad/s, Ω ∈ [100, 1450] rad/s.
  - Torque τ_u = J·θ·g₀·ũ exactly, with ũ = (Ω_L² − Ω_R²)/(4Ω_h). θ is constant per flight, ±10 %.
  - Collective Ω_h(1 + σ), |σ| ≤ 0.2.
- **Motors:** per motor, Ω̇ = (c − Ω)/τ, with τ = τ_up when spinning up and τ_down when spinning down.
  - τ_up = τ_b(1 + a) and τ_down = τ_b(1 − a). τ_b and a are constant unknowns.
  - Main case: τ_m = 30 ms and a ∈ −0.2 ± 0.03, which gives 24 / 36 ms and a ratio of 1.5. This is close to the `indi_flight` sensitivity case of 25 / 40 ms; the papers it cites give no measured asymmetry.
- **Gyro:** noise ≤ 0.01 rad/s, plus 0.1 rad/s vibration in 125–165 Hz.
- **eRPM:** noise ≤ 3 rad/s per motor.
- **Delays:** 1–2 samples for both gyro and eRPM.
- **Reference class:** |ω̇_ref| ≤ 20 rad/s², |ω̈_ref| ≤ 200 rad/s³.
- **Controller:** T = 1 ms, Butterworth 50 Hz, K = 20 s⁻¹.
  - ν = ω̇_ref + τ_ff·ω̈_ref + K(ω_ref − ω_meas), with τ_ff = 30 ms.
  - eRPM scheduling: INDI in torque space, split Δ_c = Ω_h·ũ_cmd/Ω̄_eRPM.

**Tightened bounds ("tight") and their sources:**

| Bound | Before | Tight | Source / argument |
|---|---|---|---|
| τ_b uncertainty | ±10 % | ±5 % | The per-direction eRPM identification in `indi_flight` (`actc_grid_s209`) recovers τ_up and τ_down within ±3.7 % in SITL. |
| Collective rate \|σ̇\| | 2 s⁻¹ | 1 s⁻¹ | PX4 `MPC_JERK_MAX` = 8 m/s³ gives \|σ̇\| ≈ 0.4 s⁻¹ from the setpoint; ×2.4 margin for velocity feedback. Valid in Position, Altitude and Auto modes. Stabilized mode would need a throttle slew limit. |
| \|τ̇_ext\| | 2 N m/s | 0.5 N m/s | The full 0.1 N m bound is reached in ≥ 0.2 s (gust torque bandwidth about 1 Hz). This is an engineering judgement and the first value to measure. |
| eRPM noise, θ, vibration, delays, reference | — | unchanged | BDShot period quantisation is about ±1 rad/s at hover, so 3 rad/s is not obviously loose; the sweep shows the effect. |

## 2. Computations
- **A★, online one step, any controller (unchanged):** the mean of ω̇ over the next step, from the delayed per-motor eRPM propagated through the motor model. Its τ range now depends on the spin direction: only the τ_up range is used when a motor surely spins up.
- **B2, a priori:** the exact sampled closed loop as an LTI system per constant cell, using ℓ1 impulse-response superposition (no wrapping).
  - Everything time-varying is a perturbation closed by a monotone small-gain map.
  - **Structured asymmetry:** with κ = 1/τ and e = c − Ω per motor, Ω̇ = κ̄e + κ_a|e| exactly, where κ̄ = (κ_up + κ_down)/2 is constant and gridded, and |κ_a| ≤ |a|·κ̄. The asymmetry therefore enters the differential only as κ_a·(|e_L| − |e_R|)/2, whose magnitude is at most min(|e_m|, |e_d|):
    - e_m = collective lag;
    - e_d = differential lag.
  - It enters the mean speed as κ_a·max(|e_m|, |e_d|) (rectification).
  - **Soundness of the fixed point:** any post-fixed point F(v) ≤ v bounds the truth, by causal induction. The code accepts the first iterate of (1 + ε)F + ε that passes the exact test F(v) ≤ v, so no convergence tolerance is involved.
  - Rotor speeds are clamped to [Ω_min, Ω_max], so the map stays monotone. Without that clamp the iteration had accepted a meaningless fixed point, which is now caught.
- **Online tube, new (`tube_online`):** the same per-cell superposition. The difference is that, at step k₀, every input already in the past is bounded by what the controller knows instead of by its a-priori class:

| Channel | Past (≤ k₀) | Future (k₀ + 1 … k₀ + j − 1) |
|---|---|---|
| reference | exact (known samples) | r(k₀) held + increments ≤ T·ω̈̄; step-response form, which cancels the feedforward differentiator |
| motor model q (τ cell, asymmetry, scheduling ratio, collective rate, clipping) | per step, from the eRPM speed enclosures, the applied commands and the measured scheduling ratio | small-gain fixed point restricted to the window, starting from the measured collective lag; must also prove the commands stay unclipped on the window |
| θ mismatch | g₀·r_θ·\|z̃\| from the eRPM enclosure | same fixed point |
| eRPM noise | amplitude n·s_m + 1.25n²/Ω_h, from the measured speeds (sound under saturation) | physical maximum speed |
| disturbance, gyro noise, vibration | a-priori bounds (not measurable) | a-priori bounds |

  - e_ω has no direct feedthrough, so the 1-step tube needs no future bound.
  - The tube is the hull over 160 cells. It is evaluated every 5 ms of k₀, for horizons of 1 step, 10, 20 and 50 ms.

## 3. Results (Figs 2, 5, 6)
| Variant | B2 a priori [deg/s] | Online, 1 step / 10 / 20 / 50 ms [deg/s] | MC RMS / max [deg/s] |
|---|---|---|---|
| v1 (first report) | 78 | 33 / 34 / 36 / 45 | 4.2 / 21 |
| realistic, ff + sched. | 77 | 27 / 28 / 30 / 42 | 1.8 / 8.8 |
| realistic, baseline (no a-priori certificate) | 216, saturation not excluded | 28 / 32 / 43 / 80 | 4.0 / 20 |
| … + asymmetric motors (1.5) | **none** | 32 / 33 / 39 / 107 (17 % available) | 1.8 / 8.3 |
| tight bounds, symmetric motors | **34** (box 50; adversarial 15) | **11.1 / 11.4 / 12.4 / 18** | 0.60 / 3.2 |
| **tight bounds + asymmetric motors (main)** | **none** | **14.8 / 15.6 / 19.1 / 57** (97 % available) | 0.65 / 4.5 |

- **Online budget, main case, 1 step** (deg/s): disturbance 4.8 · gyro + eRPM noise 5.2 · motor model, measured 4.6 · θ 0.1. At 20 ms, the future motor term adds 5.5 and the future reference 0.3.
- **The measured motor-model term** replaces the a-priori collective-rate × |Δ| and |u_c − x| sup-bounds. Old bounds, symmetric motors: it drops from 39.5 to 1.2 deg/s.
- **The online tube also works where no a-priori certificate exists:**
  - the unscheduled controller (28 deg/s);
  - asymmetric motors;
  - **saturation** (Fig 7): the 1-step tube stays sound while the truth reaches 373 deg/s. Longer horizons are refused, because the window cannot be proved free of clipping.

## 4. Sweeps around the main case (Fig 4; online mean half-width, 1 step / 20 ms, deg/s)
| Parameter | Values → half-width |
|---|---|
| τ_down/τ_up | 1 / 1.22 / 1.5 / 2 / 3 → 11.6 / 13.3 / **14.8** / 16.5 / 18.4 · 20 ms: 13 / 16 / 19 / 26 / (none) · a-priori bound only at 1 (40) |
| \|τ̇_ext\| [N m/s] | 0.25 / 0.5 / 1 / 2 → 12.4 / **14.8** / 19.6 / 29.3 |
| eRPM noise [rad/s] | 1 / 1.5 / 3 / 5 → 11.2 / 12.1 / **14.8** / 18.5 |
| Collective rate [s⁻¹] | 0.5 / 1 / 2 / 4 → 13.7 / **14.8** / 15.9 / 16.1 · 20 ms: 17 / 19 / 22 / 27. Collective amplitude 0 also restores B2 (52 deg/s). |
| K [s⁻¹] | 5 / 10 / 20 / 40 / 80 → 44 / 23 / **14.8** / 11.1 / 9.8. The 20 ms tube is best at K = 40. |
| Vibration [rad/s] | 0 / 0.1 / 0.4 → 12.4 / **14.8** / 19.3 · 20 ms: 15 / 19 / 43 |
| LPF cutoff [Hz] | 20–50 → 14–15; 120 → 20.8 |
| ε_θ, τ_b uncertainty | 0.05 → 0.3: 14.2 → 17.9 and 14.1 → 18.2 |

- **Small effects:** T and the delays change the tube by ≤ 5 %.
- **τ_ff:** the tube is insensitive, because the past reference is known exactly. The true error has a sharp optimum at τ_ff = τ̂_m (max 3.8 vs 14–16 deg/s at 0 or 60 ms).

## 5. Earlier iterations (summary)
- **Your scalar decomposition (v1):** mean ω̇ = ν + (1 − g/ĝ)(ω̇₀ᵐ − ν) − e + δ is exact (checked to 2e-12), but δ contains the motor lag.
  - The hint δ̄ = τ̇̄T/J is violated by 170×.
  - A sound a-priori δ̄ gives ±3010 deg/s.
  - The e bounds are 1.4–60× loose.
  - The motor lag has to be a state (B2) or be measured (A★, online tube).
- **Second iteration:**
  - feedforward halves the real error;
  - eRPM scheduling is needed once the collective varies, otherwise saturation cannot be excluded;
  - a τ_m interval costs +32 %.
- **A★ one-step inclusion:** ±1.3 deg/s with tightness 1.5 for symmetric motors (closed-loop ē). It is sound in every case, including saturation.
- **Box propagation of the same 1-axis state diverges** (ρ(|A|) = 1.90). Superposition avoids it.

## 6. Data taken from `indi_flight`
- **SITL only** (Gazebo `quad5in`, ~0.6 kg), so its airframe values were not used.
- **Used:**
  - the identification accuracy for τ_up and τ_down (±3.7 %), used for the ±5 % τ_b uncertainty;
  - its 25 / 40 ms asymmetry sensitivity case;
  - the observation that its single firmware τ lands near the harmonic mean, which the κ̄ grid reflects.

## 7. Where I challenge the setup
1. **"δ bounded by construction" needs τ_m ≲ T.** With quad motors the motor lag must be modelled or measured.
2. **The "filter lag × ω̈" term double-counts.** The synchronisation filter cancels the control-induced lag. Separately, e and δ are correlated, so Monte-Carlo soundness of a sum of bounds does not validate each bound.
3. **Width / MC envelope is the wrong usefulness test.** Random Monte Carlo reaches only about 20–30 % of the admissible worst case (3.2 vs 15 deg/s for tight, symmetric). Judge a tube against a tracking specification; here it can certify 20 deg/s for 10–20 ms horizons, not 10 deg/s.
4. **A-priori certificates of the whole history are the wrong object once motors are asymmetric.** The online tube is the useful form: a ~15–20 deg/s guarantee for the next 10–20 ms, recomputed every step.

## 8. Limitations
- **Truth inside the model class.** First-order motors with constant τ_up and τ_down, an exogenous collective, no aerodynamics, fixed-frequency vibration. Soundness validates the derivation and the code, not the model.
- **One axis:** no ω×Jω coupling.
- **Numerics:** the online tube is checked on a 5 ms grid of k₀; no outward rounding.
- **"Tight" bounds are argued, not measured,** especially τ̇_ext.
- **The future part needs the window free of clipping.** During saturation only the 1-step tube is available.

**Files:**
- `sim_indi_interval.py`: model, controllers, intervals, A★, B2, online tube; `python sim_indi_interval.py` runs the self-test.
- `run_experiments.py`: all experiments → `figures/`, `results/results.json`. About 15 min on 8 cores with `.venv/bin/python`.

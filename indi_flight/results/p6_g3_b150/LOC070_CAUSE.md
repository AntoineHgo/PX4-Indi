# G3 B150 draw 070: why INDI lost control before its rpm-fault exit (read-only log analysis)

Times are PX4/ulog seconds; "+x" is relative to the fault onset 63.668 s. Source: run_070_lhs.json/.ulg, firmware /tmp/indi_pr_control.

## 1. Fault
- erpm_loss, motor 0 only, start = event t0 60.95 s + 2.718 s = 63.668 s, duration 2.0 s (ends 65.668 s). tel_frozen off, no motor_fault, no weak motor.
- Same draw: tel_latency 2 frames, tel_dropout p=0.082, wind 5.85 m/s steady / 9.44 m/s gust peak, tau x1.27 (tau_up x0.58, tau_down x1.27), act delay 4 ms.

## 2. What INDI saw
- esc_status: motor 0 rpm stops updating (last value 10557 rpm, constant from 63.631 s); motors 1-3 still report fresh samples.
- indi_control_status: motor_rpm_stale_mask = 0b0001 from 63.721 s (+0.053 s; kSampleMaxAge 20 ms plus telemetry latency and dropout). frozen mask never set (frozen needs a window of MC_INDI_FRZ_T = 0.5 s, and loss is stale not frozen). allocator_valid = 0 from 63.721 s too.
- Commander: nav_state 23 -> 5 (failsafe, RTL) at 64.11 s (+0.443 s), mode_req_other flag changes at 64.10 s. INDI mode re-entered at 65.92 s (nav 5 -> 23). The module itself stayed mode_active = 1 and published until 65.92 s.
- CAUTION: run.json g3_timeline.exit_t_us = 64.97 s is 0.86 s later than the logged nav_state change (64.11 s). Same offset on 058 (+0.77 s) and 062 (+0.99 s). Cause of the offset unverified (harness polling?). The scorer window "peak 0.8 s before exit" is therefore a clock artefact: the tilt peak 136.2 deg at 64.172 s is 0.06 s after the real exit.

## 3. Between onset and exit (motors, rates, tilt)
- 63.668-63.72 s: all four motors normal, command ~0.16-0.17, tilt < 1 deg.
- 63.721 s: status measured u of motor 0 = 0.00 (stale), all four commands still 0.15-0.18.
- 63.75-63.78 s (+0.08..+0.11): command pairs split (m0 0.14 -> 0.31, m1 0.18 -> 0.00, m3 0.16 -> 0.21); first saturated flag 63.781 s. The ESC rpm of motors 1 and 3 swing 10.4k -> 7k and 11.5k rpm within 60 ms.
- Roll axis leads: roll rate |>100| deg/s at +0.131 s (63.80 s: -131 deg/s roll, +51 pitch), pitch +0.143 s, yaw +0.248 s. Roll rate 213 (63.82), 667 deg/s (63.90 s, +0.23 s); torque_increment roll 0.046 -> 0.216 (63.88) with yaw channel 0.09 as the loop saturates.
- Commands bang between 0.00 and 0.64 (saturated every status sample from 63.80 s). Tilt: 5 deg at 63.82, 17.5 at 63.90, 54 at 64.00, 82 at 64.10 (failsafe), 136.2 at 64.172 s (+0.50 s), 35 deg at 64.5 s once the stock stack has control. Onset-to-nav tilt max 89.3 deg, 0.26 s above 60 deg.
- gt angular rate peak 286688 deg/s in the window is a ground-truth tumble/quaternion-wrap artefact, not trusted.

## 4. Source (mc_indi_control)
- MeasuredRotor: a motor is stale when offline or sample age >= kSampleMaxAge_us = 20 ms; frozen = bit-identical rpm for MC_INDI_FRZ_T (0.5 s, min 0.1 s) with command variation > 0.02. Result.valid is false if ANY of the four motors is stale/frozen/implausible.
- McIndiControl: u_meas_valid = _rotor.valid, so one lost motor invalidates the measured state of all four. IndiControlCycle::updateRate then uses u_state = _u_state_prev (the state the previous command delivers) instead of u_meas, and torque_meas_valid = false. Per-motor gain estimate of the lost motor is restored 0.6 s back (restoreOnUnusable), others are frozen.
- Readiness: loss is bridged in mode for kRotorSpeedLoss_us = 100 ms (last valid sample ~63.70 s -> limit ~63.80 s), then NotReady::RotorSpeedMissing. The logged failsafe came at 64.11 s, ~0.3 s later than the 100 ms bridge limit (commander path latency; not traced).

## 5. Conclusion
Designed behaviour with a gap: the module declared motor 0 stale at +0.053 s and, as designed, kept flying on the command-model state of all four motors (no measured rotor feedback at all) for a bridge of 100 ms plus commander latency (~0.44 s total from onset). With the drawn actuator (tau x1.27, asymmetric up/down 0.58/1.27, 4 ms delay) and 5.8 m/s gusting wind, that open-loop-on-model INDI loop went unstable within 0.1 s: roll-first split of motors 1/3, saturation at +0.11 s, 667 deg/s roll rate at +0.23 s, 136 deg tilt at +0.50 s, i.e. before the stock stack took over at +0.44 s and recovered it. The loss is rapid because u_meas_valid collapses for all four motors, not just the lost one (a design choice, not a detection delay: stale was seen at +53 ms; the frozen path at 500 ms is not involved).
- 062 (motor 1 loss): same signature: stale +46 ms, first saturation +146 ms, rate >100 deg/s at +0.20 s, tilt 55.5 deg before the failsafe (+0.434 s) and peak 83.8 deg 0.11 s after it (item 1 fails, 0.189 s above 60). 
- 058 (motor 2 loss, frozen mask also 4 in window): stale +58 ms, saturation +108 ms, rate >100 deg/s at +0.108 s, but tilt only 23.9 deg before and 26.7 deg after the failsafe (+0.347 s); its 85.7 deg peak (65.651 s) is after INDI re-entry at 65.124 s, a different event (not examined).
- Unverified: why failsafe lags the 100 ms bridge by ~0.3 s; why exit_t_us runs 0.8-1.0 s late; whether the divergence is driven by the model-state path or by the allocator_valid = 0 flag (allocator code path with u_meas_valid false not traced); tilt computed from vehicle_attitude_groundtruth quaternions by this analysis, not from the scorer.

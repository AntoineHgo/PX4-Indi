# G3 B150 item 1 (LOC): classification of draws 58, 70, 103, 140 (read-only, from existing logs)

Source: build/g3p6/b150/run_III_*.json + .ulg (decompressed to /tmp/g3c, scratch scripts /tmp/g3c_*.py, not committed), firmware
/tmp/indi_pr_control (8bd32ce9b5 tree). Times: s after the first rpm fault onset ("on"); fs = nav_state 23 -> 5 (INDI left, stock RTL);
re = nav_state 5 -> 23 (INDI re-entered). Tilt from vehicle_attitude_groundtruth. [V] verified on log, [I] inferred.

## Table

| draw | fault (all: erpm_loss 2.0 s, one motor) | drawn factors (besides wind/gust, vibration) | stale / fs / re | where tilt > 60 deg | stack at LOC | PID60 same draw | class |
|---|---|---|---|---|---|---|---|
| 058 | motor 2, on 62.987 | weak motor 2 (0.865, the lost motor), mass 0.71, tau up/down 1.52/1.72, delay 6.25 ms, gust peak 6.3 | +0.05 / +0.34 / +2.14 | 0.378 s, at re+0.3..0.7 (peak 85.7) | INDI after re-entry | flown, item 1 PASS (no exit, rpm not used) [V] | F (re-entry reset) |
| 140 | motor 0, on 60.901 (+ frozen motor 2 on 62.371) | weak motor 1 (0.714), tau 0.5/0.5, delay 8.75 ms, tel latency 3 frames, gust peak 7.9 | +0.06 / +0.34 / +2.22 | 0.249 s, at re+0.5..0.7 (peak 68.6) | INDI after re-entry | not flown (draws 60-149 have no PID run) | F (re-entry reset) |
| 070 | motor 0, on 63.680 | no weak motor, mass 1.21, tau up/down 0.58/1.27, delay 7.5 ms, gust peak 9.4 | +0.04 / +0.43 / +2.24 | 0.052 s before fs (tilt 89 at fs), peak 136 at fs+0.06 | INDI on stale rpm | not flown | F (stale-rpm bridge) |
| 103 | motor 3, on 62.217 (+ frozen motor 2 on 61.437, never detected, see below) | no weak motor, mass 0.74, tau up/down 0.5/0.97, delay 10 ms, sag 0.93, gust peak 5.5 | +0.82 / +1.19 / +2.99 | 0.044 s before fs (tilt 91 at fs), peak 99 | INDI on stale rpm | not flown | F (stale-rpm bridge) |

## Shared factors
- Only the 29 draws with a telemetry loss (erpm_loss) exit early; all 29 do, every loss lasts 2.0 s, and rpm is back by +2.0 s [V]. 4 of 29 LOC.
- No single drawn factor separates the four: delay 6-10 ms, tau_asym 1.1-2.2, wind 5.5-9.4 m/s peak, mass 0.71-1.21, sag only 103. [V]
- Weak motor is the only factor with signal: 2 of 4 LOC draws, and among the 6 early-exit draws with a weak motor (015, 056, 058, 062, 140, 148)
  058 and 140 are LOC, 062 is 0.011 s from the limit (84 deg), 148 reaches 61 deg after re-entry, 015 59 deg. [V tilt table, I as cause]
- Population is marginal, not four outliers: tilt max before fs is >= 40 deg in 12 of 29 draws, 56 deg or more in 4, and the stock-window or
  post-re-entry tilt reaches >= 55 deg in 13 of 29 (script /tmp/g3c_all.py). [V]
- Common timing: INDI marks the lost motor stale 0.04-0.06 s after onset (103: 0.82 s, loss starts +0.78; 039, 043, 091 later) [V], the commander
  leaves INDI 0.22-0.47 s after onset (median ~0.34) [V], INDI is re-entered 2.1-2.3 s after onset when the failsafe clears [V]. The run.json
  exit_t_us is later than the logged nav change by 0.77 s (058), 0.86 s (070), 0.37 s (103), 0.02 s (140) (offset varies, cause unexplained) [V, cause unverified].

## Evidence by mechanism
**M1 (070, 103): INDI keeps flying on the model-state path until the commander exit.** [V] stale +0.04 s, allocator_valid = 0 from stale to fs,
outputs_published = 1 and mode_active = 1 throughout, first saturation +0.06 s (070 saturation +0.10, 103 saturation +0.08 after the stale flag at +0.82),
roll rate > 100 deg/s at +0.12 s (070), tilt 89 / 91 deg at fs, i.e. the vehicle is already past 60 deg when the stock stack takes over; at fs the
stock stack then holds it (070 peak 136 deg 0.06 s after fs). [I] code path: McIndiControl.cpp:208-212 (rotor_ok bridge, kRotorSpeedLoss_us = 100 ms) only
produces NotReady::RotorSpeedMissing, which reaches the commander through the arming-check reply (McIndiControl.cpp:240-256); the module itself keeps
cycling (no self-exit, no output hold) for the 0.2-0.3 s between the 100 ms bridge limit and the commander exit. In that time
IndiControlCycle.cpp:164-195 sets u_meas_valid = false for all four motors, u_state = _u_state_prev (command model), torque_meas_valid = false
(IndiRateLoop.cpp:108-115 then uses torque_allocated_prev), IndiAllocator.cpp:384 output.valid = false. Whether the divergence comes from the model-state
feedback or from the invalid allocation is not separated (untraced; LOC070_CAUSE.md says the same). 103 frozen motor 2 (erpm_frozen 61.437-62.427): not a cause,
the true rpm of motor 2 moves only +-15 rpm around 8220 in hover (esc_status instance 1), below any freeze detector [V].

**M2 (058, 140): the re-entry starts INDI with reset estimates.** [V] 140: learned weak-motor gain motor 1 = 0.714 before the fault (equals the drawn 0.714), motor 1
command 0.203 vs 0.145 on the others; at re+0.1 all gains are 1.000 and the commands are 0.10-0.15 equal-ish; the gain is re-learned only at ~+3 s.
058: pre-fault command of motor 2 0.113 vs 0.098 (trim compensating the 0.865 weak motor), at re all four 0.087-0.09. Tilt then rises 3 -> 50 -> 81 deg in 0.6 s
(058: roll rate -277 deg/s, no saturation, torque increment <= 0.01) and 22 -> 66 deg in 0.6 s (140). 070 and 103 show the same re-entry transient
(51 and 57 deg peak after re-entry, below the limit). [I] code path: re-entry runs IndiControlCycle.cpp:~97 `_allocator.resetGain(state.u_meas)`
(IndiAllocator.cpp:220, `_gain.setAll(1.f)`) and starts the rate loop fresh, so learned per-motor gain and trim of an unbalanced airframe are lost; the vehicle
is also re-entered at tilt 25 deg and non-zero rates in 140 (entry gate: McIndiControl.cpp:314 entryEstimatesUsable, tilt not limited). The re-entry itself comes
from the commander (failsafe cleared, mode returns), not from the test; the harness only observes it.

## Class reasoning
- T not met for any: limits are not noise level (136, 99, 86, 69 deg for 0.04-0.38 s above 60), PID passes the one comparable draw (058) and PID has no
  rpm path so the same fault cannot make it exit; every draw runs validly (rc 0, fault injected as drawn); item 1 measures what it should (tilt/LOC of the vehicle). [V/I]
- L is partly present but does not explain the draws: the 0.2-0.5 s commander latency to leave INDI is stock; a one-motor rpm loss with no rpm-independent fallback
  inside INDI is a design limit, but the module chose to keep publishing, and 058/140 LOC after the fault is over. Not classed L.
- F for all four; two mechanisms (M1: 070, 103; M2: 058, 140), both inferred from code + log, not yet reproduced in unit test or replay.

## Proposed (no change made; owner answer first, set F gains untouched)
1. M2: on re-entry within N s of a stock exit keep the allocator gains and rate-loop trim (do not resetGain; restore last values), and/or gate re-entry on tilt and
   rate (entry only below e.g. 15 deg, 30 deg/s) or latch the mode off after an rpm-loss exit until the pilot reselects. Needs unit test on the re-entry path, second key, new freeze.
2. M1: when any rpm is stale beyond the 100 ms bridge, the module stops publishing itself (or holds the last allocated command / falls to rate-hold) instead of waiting
   for the commander; plus check what the commander latency (0.2-0.3 s over the bridge) consists of.
3. Re-fly: affects only draws with erpm_loss (29 of 150) plus whatever re-entry reaches; G3 is re-flown anyway on the final freeze.

## Unverified
- Root cause inside M1 (model-state vs invalid allocator); the 0.2-0.3 s gap between the 100 ms bridge limit and the commander exit; the exit_t_us clock offset.
- M2 cause is the gain/trim reset by log signature (gains 1.0 at entry, commands equalised), not by an A/B run; 058's roll acceleration with torque_increment <= 0.01
  is not explained quantitatively (high authority, hover command 0.09).
- PID on 070, 103, 140 (not flown, draws >= 60); draw 120 shows 167 deg in the stock window (not examined, scored PASS by the tally).

# S347 firmware: jerk-limited acceleration demand after INDI entry (D-Q56-ENTRY)

Commit: 5bc955f99b on pr/indi-control (worktree /tmp/indi_pr_control, not pushed), parent 56a25bc633.

## What changed
- IndiPositionLoop: reset() seeds the demand from the measured acceleration of the entry state (R(q) f + g).
  update() limits the vector change of the position/velocity demand (a_ref of the accel law) to J*dt per accepted cycle;
  releases for the rest of the activation on the first cycle the change is within J*dt; the next reset() re-arms.
  While limited, j_ref = actual demand change / dt (the library clamps it at 50 m/s^3); after release the setpoint jerk
  is used again. Rejected (held) cycles do not advance the limiter state.
- New Config::entry_jerk_limit_m_s3 (default 30), param MC_INDI_ENT_JERK (m/s^3, default 30, min 1, max 50),
  wired in McIndiControl::positionConfig(); isValidPositionConfig() requires finite and > 0.
- docs/en/flight_modes_mc/indi.md: param row + sentence under Entry.
- Existing tests that step the demand on the first cycle use an out-of-reach limit (1e6) in plainConfig() and the
  IndiControlCycleTest fixture; new tests cover the limit.

## Tests (build /tmp/indi_pr_control_build_s293, px4_sitl_test)
- unit-IndiPositionLoop: 42 passed (5 new: starts at measured accel and per-cycle change = J dt; rate feedforward follows
  the limited demand and ends with it; release then unlimited step; new entry re-arms; rejected cycle does not advance).
- unit-IndiControlCycle: 15 passed (config validation cases for 0 and NaN added).
- McIndiControl.cpp compiles (param wired).
- Break-check: limit disabled (caught_up = true) -> 4 of the 5 new tests failed (incl. the J dt per-cycle test);
  restored -> 42 passed. The release/unlimited-step test passes either way (by design it checks the unlimited step).
- astyle check (Tools/astyle/check_code_style.sh) clean on all changed C++ files.
- Environment: the regenerate step needed Python deps; installed kconfiglib, empy<4 etc. into /tmp/indi_pr_pydeps
  (use PYTHONPATH=/tmp/indi_pr_pydeps for ninja in that build dir).

## Not verified
- No simulation flown; default 30 m/s^3 is a placeholder until the N1 probe sets it.
- Stopping-distance effect (overturn criterion) and the collective step at 3 m/s not measured.
- Other module unit tests (Allocator, SetpointHold, ...) not re-run; they do not touch this code.

# Entry seed follow-up (MINOR-1..6 of ENTRY_KEY2.md)

Commit d56ef37328 on pr/indi-control (worktree /tmp/indi_pr_control), parent 5bc955f99b. Not pushed.

## Scheme (MINOR-1)
First-order running mean, tau 30 ms (about the delay of the 10 Hz second order INDI filter), fed with every
vehicle_acceleration sample also while the mode is inactive. reset() seeds BOTH the INDI filter reset and the demand
from that one value (bumpless). Chosen over warming the library filter because the library filter runs at the control
rate and only inside update(), so warming it needs a library change; the mean is local to IndiPositionLoop. Without
samples fed, reset() falls back to the state sample (existing tests and the cycle unchanged). A gap > 0.1 s restarts
the mean, non-finite samples are ignored.

## Files
IndiPositionLoop.{hpp,cpp} (sampleSpecificForce, seed, member default from Config()), IndiControlCycle.hpp (forward),
McIndiControl.{hpp,cpp} (feed on each new acceleration sample), mc_indi_control_params.yaml (long text, MINOR-2),
docs/en/flight_modes_mc/indi.md (link, MINOR-3; "averaged" added), IndiPositionLoopTest.cpp.
MINOR-4: member initialised from Config().entry_jerk_limit_m_s3; the yaml default stays a separate value (unavoidable).

## Tests added (unit-IndiPositionLoop 42 -> 48) and break-checks
| Test | Mutation | Result |
|---|---|---|
| EntryDemandStartsAtTheAccelerationOfATiltedAndYawedAttitude | no rotation | fails |
| same | transposed rotation | fails |
| EntryDemandChangesAlongTheDirectionOfTheStepNotPerAxis | per-axis clamp | fails (and the tilted test) |
| EntryLimitReleasesWhenTheRemainingStepIsWithinOneCycleOfJerk | release at 2x J dt | fails |
| same | release at 0.5x J dt | fails |
| EntryLimitDoesNotAdvanceWhenTheAccelerationLawRejectsTheCycle | demand advanced before accel update | fails |
| EntrySeedIsTheAverageOfTheSamplesBeforeEntryNotTheLastOne | seed from raw state sample | fails (with the gap test) |
| SpecificForceSamplesIgnoreNonFiniteValuesAndRestartAfterAGap | no gap restart | fails |
| same | non-finite sample not ignored | first version PASSED (hover seed 0 hid it); test changed to a nonzero seed, then fails |
Noisy seed test: uniform noise +-5 m/s^2 per axis at 1 kHz, last sample 7.8 m/s^2 off; seed error must be < 0.2 x that.
All mutations reverted; final tree clean and rebuilt.

## Counts (after)
IndiPositionLoop 48 (was 42), IndiControlCycle 15, IndiAccelControl 63, IndiAllocator 19, indi_rate_control_test 77,
IndiRateLoop 27, MeasuredRotor 15, SetpointHold 14. McIndiControl.cpp compiles. astyle check clean on the 6 C++ files.

## Not verified
No flight or simulation. The feed in McIndiControl (dt from timestamp_sample) has no unit test, build-checked only.
Stale average if vehicle_acceleration stops while the mode is inactive: entry is refused by the existing acceleration
age check, so not reachable in practice, but not tested. tau 30 ms is chosen, not tuned against measured vibration logs.

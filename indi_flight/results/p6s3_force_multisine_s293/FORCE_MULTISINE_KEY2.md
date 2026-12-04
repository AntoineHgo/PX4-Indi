# Key 2 review: force_multisine (commit 34c84d5322, feat/indi-flight)

Reviewer: independent, code against spec, no edits. Verdict: PASS, no BLOCKER, no MAJOR, 4 MINOR.
Ran: tests/test_disturbance_multisine.py 8/8, tests/test_g2_accel_cell.py 7/7.

## Checks
1. Bins/phases: disturbance.py:236-241 (`multisine_bins`) vs g2_key2_outer_s164.py:97-102. Compared numerically for
   Tp 10, 20, 12, 7.3, 15, 30: same bin count, frequencies equal to 1e-12, phases equal exactly (0.0), amplitude
   0.08/sqrt(n/2) equal. The Schroeder index (k+1)k/n matches the v1 arange(1..n)*arange(0..n-1)/n.
2. Frame/sign: MS_ENU disturbance.py:228 (x North -> gz +y, y East -> gz +x, z Down -> gz -z) is the exact inverse
   of g2_accel_cell.py:43-45 (NED = (fy, fx, -fz)). load_disturbance (:48-52) divides by mass, reads px4_time_s
   (+clock offset). Round trip gives the same sign on all three axes; z: fz = -m a, D = -fz = +a. L is not flipped.
3. Time origin: fn is called with tp = sim t - onset (disturbance.py:435,453), so the multisine starts at tp = 0 at
   the onset. The scorer takes t_a = first nonzero d sample and t_b = last nonzero (g2_accel_cell.py:123-127),
   scores periods 2..NP from t_a. Duration is NP*Tp, so the settling period is the first and is skipped. The origin
   is self-consistent (a(0) != 0, so t_a is the first logged tick).
4. CSV: disturbance.py:455 writes the same `wr` tuple that `apply(wr)` publishes (:453), at the clock tick time t.
   It is not a recomputation. The csv has 5 decimals (about 5e-6 N), the sent value is full precision. Negligible.
5. Other profiles: the diff has no removed lines apart from the usage text and the PROFILES dict line, which is
   extended. Added argparse options default None. The `--axis/--Tp/--np/--accel-amp` guard on other profiles and
   the `--duration` refusal for force_multisine are additive. gust_x `vel=` branch unchanged.
6. Tests: a wrong bin set is caught (test_bins_phases_amplitude_equal_v1 compares with K.schroeder; the FFT
   test checks energy on bins only). A flipped axis/sign is caught (test_enu_literal_mapping, FFT per axis, end
   to end through score_cell with known margins). A wrong time origin is NOT directly caught (see MINOR 2).

## Findings
- MINOR 1 (disturbance.py:454): the last nonzero logged sample is one tick before onset+NP*Tp, so the scorer's
  default Tp = (t_b - t_a)/NP is short by about dt/NP (periodicity resid 0.004 in the test with the default Tp, 0.000
  with Tp given). Run g2_accel_cell.py with --Tp explicit for the real run.
- MINOR 2 (test_disturbance_multisine.py:33-46): csv_rows/write_csv are a test re-implementation of the on_clock
  csv writer. The real on_clock (tp = t - onset, apply/csv pairing, clear row) is never exercised, so an error in
  the injector's time origin or in the pairing of the applied and logged value would not fail a test. The
  commit message says "not yet run in gz": the first gz run must check that disturbance.csv t_a equals onset +
  CLOCK_OFFSET_S within one tick and that the first row is nonzero.
- MINOR 3 (disturbance.py:236-238): bins use round(exp(log)) while v1 uses np.round(np.geomspace). Both are
  round-half-even and agree on all tested Tp, but a Tp that lands exactly on x.5 could differ by 1 bin through
  floating-point error. The test compares Tp 10 and 20 and others; add the Tp you will fly if it is not one of those.
- MINOR 4 (disturbance.py:453-455): the wrench is evaluated at tick time t and held over the next sim step, so
  the applied force lags the logged one by up to one step (about 1 ms at the sim step). It is an
  8 Hz band, so it is below 3 degrees of phase at 8 Hz for 1 ms; ignore it, or note it in the G2 margin error budget.

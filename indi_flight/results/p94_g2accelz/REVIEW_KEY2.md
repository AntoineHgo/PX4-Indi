test(indi-flight): P9.4.b key 2 review of the G2.ACCEL z cross-check

Verdict: AGREES WITH MINORS

Reviewed commit 39ce3f13c2 (bench/g2_accel_cell.py, bench/tests/test_g2_accel_cell.py) against D-OWNER-Q61 and the
GATES G2 paragraph "Cross-check with the linear model". Done before reading README_KEY1.md. Code left unchanged.

(1) Rule. AGREES. INVALID only when sel is empty, or not |dPM| <= 10 deg, or not |dGM| <= 3 dB (measured L = F_meas T_est
vs analytic F_model T_est, both through K.margins on the same kept bins). The per-bin 1.5 dB / 10 deg breach sets
x["per_bin_breach"], lists the bins and appends a flag, and does not touch res["valid"].
(2) Other logic unchanged. AGREES. The diff touches only the docstring, two constants plus a comment, and the xcheck block.
Margins, limits, drop window, crossover-side counts, T_PEAK and pass thresholds are not in the diff.
(3) Undefined PM/GM. AGREES. d_pm/d_gm are NaN if either side is NaN, and `not NaN <= tol` is True, so INVALID. GM uses
min(gm, plateau gm) as in GATES. With no phase crossover in either loop it compares the top-octave bound. If only one loop
has a crossing, NaN -> INVALID. Never a silent pass.
(4) Self-tests (run via `python3 tests/test_g2_accel_cell.py`, pytest is not installed; baseline 24/24). Mutations, each
restored with git checkout:
  - XCHK_PM_DEG 10 -> 30: 23/24 (caught)
  - XCHK_GM_DB 3 -> 30: 23/24 (caught)
  - GM condition removed: 23/24 (caught)
  - `not d_gm <= tol` -> `d_gm > tol` (NaN-unsafe): 24/24 NOT caught
  - `not d_pm <= tol` -> `d_pm > tol` (NaN-unsafe): 24/24 NOT caught
(5) Gaps and findings.
- MINOR-1: no test pins the NaN-is-not-a-pass behaviour (mutations above survive). Add a case with PM or GM undefined in
  one loop only and assert INVALID.
- MINOR-2: the model loop reuses T_est, so the check validates F (the outer law) only. A wrong T_est cancels in the
  difference. GATES asks for the same loop and the same parameters, so this is accepted, but the report should say it.
- MINOR-3: a per-bin breach leaves valid and pass True. "Explained in ANOMALIES.md before the cell counts" is enforced only
  by the flag text. A verdict script must refuse to count a cell with per_bin_breach and no ANOMALIES.md entry. Otherwise a
  cell would pass the code though not the GATES text.
- MINOR-4: both-NaN PM (no gain crossover) gives INVALID here. This is conservative, the cell is already INVALID through
  no_gc, and no harm results.
- No BLOCKER or MAJOR. No path found where a cell failing the GATES text passes, other than MINOR-3 (procedural). The reverse
  case (a cell INVALID though GATES-compliant) occurs only on NaN, which is conservative by design.

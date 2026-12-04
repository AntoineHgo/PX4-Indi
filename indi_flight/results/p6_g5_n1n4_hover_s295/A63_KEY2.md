# A-63 second-key review of b53b56014b (hole_report count_missing, mean non-gap step)

Verdict: APPROVE (no BLOCKER/MAJOR).

Test run: `python3 indi_flight/bench/tests/test_hole_report.py` -> ALL PASS (A63a-e ok).
Ad-hoc probes (not committed, quantised 10/11.25/12.5 ms grid): runs of 3/10/30 lost samples -> count_missing +3/+10/+30
vs gapless (exact); 10 unpaired duplicate stamps -> -10 (surplus seen); 3-level jitter 6/10/14 ms, no loss -> 0.

Findings
- MINOR: estimator excludes steps > 1.5x median and zeros. Under a heavy-tailed jitter whose legit steps exceed 1.5x
  median, the mean is biased low and span/per over-predicts (false "missing"). That is the same population
  find_gaps already calls gaps, so the two methods stay consistent; fail-safe direction, not a hidden loss.
- MINOR: excluding zero steps nudges the mean up when duplicates are dense; effect ~dups/n of a period, far below
  count_tol on the tested cases (-10 for 10 dups, undiminished).
- MINOR: A63d comment says "non-gap-sized place" but the 22.5 ms step is a gap by the 1.5x rule (A63b says so).
  The assertion (+1 vs gapless) is correct; only the wording is off.
- INFO: lost samples cannot be hidden by the mean: removed steps are >1.5x median so they stay out of the mean
  and enter only the span. Window edge unchanged (ts >= t_min before diff). Mixed-rate topics were already
  unsupported (median reference) and remain so; ok fallback to median when no steps qualify.
- A63a/b/c/e assert their claims (missing, count_disagree, pass flags); A63a premise check guards the setup.

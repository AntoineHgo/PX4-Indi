# Route check 101 (S425, 2026-12-11, supervisor: no verified DONE leaf in S423-S424)

Read: STATE, PLAN P8.4*/P8.5, JOURNAL tail 5, ANOMALIES head 60, QUESTIONS steps 4-5, p84b_campaign CELLS/CAMPAIGN/SUMMARY, RC100.

1. Shortest path? Yes. P8.4.b/c are the only leaves before P8.4.d and P8.5; nothing else is needed. The cost is flights only
   (53 lines x 4-6 min serial = ~4-5 h of SITL). The gap is a leaf-granularity problem: P8.4.b and P8.4.c are each ~26 runs and
   cannot close until the last one is in, so two sessions of driver/pre-test work showed no verified leaf.
2. Consequence of: the owner directive step 4 (3 speeds x vel steps x corners x 4 wind levels x gust x payload x 2 stacks x
   same seeds), with PLAN fixing seeds 1-3 for every cell, and the serial-flight rule (LESSONS_PROPOSED S86). The pre-test (S423-S424)
   was needed because wind9 and the 18 m/s gust were unflown (saturation unknown); it is a build cost, not a wrong turn.
3. Fresh start: put the pre-test s1 runs into the leaf as "seed 1 of 3" from the start, split the leaves per cell group
   (nominal / wind / gust+payload) so each closes on its own, and score with one summarize.py call per group. Not a different design.
4. Blocks next leaf (P8.4.b): only flights not yet made. CAMPAIGN.txt lists 53 runs, 5 have m_*.json; p84b_campaign/README.md
   (S424 "pretest close" agent) does not exist yet. No code or decision blocks it. A-74 (H1 INDI z_rms mean > 0.05 m, seeds 1-3)
   is read from lem5 seeds 1-3, which sit in P8.4.b.
5. Moved since RC100 (S420): P8.2.f1 DONE (S420), P8.2.f2/f3 DONE, freeze D-FREEZE-8bd32ce9 (S421), P8.2 DONE, P8.4.a DONE (S421).
   P8.4.b-d and P8.5 still TODO; P8.4 ACTIVE. No gate row moved (P6 verdicts stand until P8.5). New: A-74 opened.
6. Drop / simplify (no threshold lowered, no failure hidden):
   - CUT 4 runs: lem5 s1 indi/pid and wind3_o1lem s1 indi/pid are identical to p84a H1/H3 (CELLS: "= p84a h1", "= p84a h3").
     Score the p84a logs through the same track_metrics.py (same freeze sha, same scorer, same stream) instead of re-flying;
     record in README. If sha or scorer differ, fly them. 49 runs remain.
   - Do NOT cut wind9 or gust18: wind9 is the likely failure point, owner asks for "report whatever it is".
   - Seeds: keep 3 for lem5, lem6, lem_slow, vstep, corner (A-74 needs lem5 s1-3). Only if time presses (D-AUTO-C, recorded,
     stated in the note): wind3 and payload at seeds 1-2, since wind3 is bracketed by lem_slow/wind6. Saves 4 runs; not recommended
     before the first 30 are in.
   - Metrics: no change (already 5-6 keys per cell, one script).
   - SPLIT leaves now: P8.4.b = nominal (lem_slow, lem5, lem6, vstep, corner; 30 runs, minus the 2 lem5 s1 reuse runs),
     P8.4.c = wind3/6/9, gust18, payload (rest). Mark P8.4.b DONE when its 30 m_ jsons, check_cell clean, SUMMARY nominal rows
     and README are in. Order: fly nominal first, then wind. Batches of <= 20 runs per haiku agent, serial, skip existing m_.
   - Run lines for "pid" nominal seed 2-3 and indi seed 2-3 are independent per stack but not parallel (log holes).

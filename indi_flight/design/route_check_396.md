# Route check S396 (2026-12-07, supervisor: no new verified PLAN leaf for 2 sessions)

Read only STATE, open P6/P7 PLAN rows, last 5 DECISIONS, open ANOMALIES, JOURNAL tail, route_check_391. No agents, no runs.

1. Shortest path? Yes. Only P6.G3.B150 (~85/150) and P6.G3.PID60 (~35/60) are open. At ~3 min/run the batches need about
   3.3 h (B150, 65 runs) and 1.3 h (PID60), and the loops are the only critical path. The last two sessions were spent on
   scoring rules (item-2 keys, nav-skip). That work is on the path because it fixes the final scoring before the batch ends.
   It created no leaf by design: a G3 leaf closes only when the batch ends.
2. Difficulty is a consequence of: D-OWNER-Q40 B (150 runs, wind 0-8 / gust 12) plus the one-draw-at-a-time harness
   (A-66: parallel containers broke runs). Secondary: the disk-full stop of 2026-12-07 02:58 (about 1 h lost, fixed by the
   per-draw post step bcda3c42d6). The "no leaf for 2 sessions" flag is a CPU-time effect, not a design fault.
3. Fresh start: same binary 0986b4b7, same seed (D-G3P6-SEED). It would give g3p6_post.sh the key-1 `--skip-nav-change`
   flag and the early-exit key-1/key-2 wrappers from the first draw, so that no draw needs a hand re-score. It would also
   write post-run compression from day one. Nothing else.
5. Gate items moved since route_check_391 (then B150 47/150, nothing scored): G3 item 1 FAIL both keys on 058, 070 (PID
   ref 070 PASS, A-72 timing offset, cause closed); 062 0.189 s vs 0.2 s; item 2 rule settled (D-AUTO-B-G3NAVSKIP,
   D-AUTO-C-G3ITEM2KEYS; INDI 10 34 74, PID 21 count FAIL); PID item 4 fails every draw; A-71 item 5 INDI-only, bounded.
   No PLAN leaf changed. P6 rows G2/G5 stay FAILED (final).
6. Drop or simplify:
   - No new scoring-rule work: both rules are written; apply them only at the final tally (bench/g3p6_tally.py).
   - Early-exit draws: score with the two existing wrappers in one batch at the end, not per session (076, 079 and later).
   - No per-draw cause searches for item 1 or 2 FAILs (058/070 closed); count and list them in the tally.
   - No v2 drafting, no new probes (017, A-71, A-4/A-6 stay deferred), no agents until both status files print DONE.
   - Safe alternative to a parallel B150 worker: none that is safe. Use the wait for end-of-batch prep that touches no
     CPU: a single script that runs tally + wrappers + skip-nav re-score on the finished draws, run once. This is
     file work only (tail-end cost about minutes, not hours).
   - Sessions during the wait: commit status files and stop (one short session per ~1.5 h), to keep the session count low
     and the supervisor flag from forcing more agents.
Next: when both print DONE, commit metrics, run the end script, score items 1-5 B150 with PID60 alongside, write the leaves.

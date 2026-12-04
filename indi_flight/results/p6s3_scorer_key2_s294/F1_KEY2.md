# F1 key-2 check of f681ede503 (G2 accel scorer mass guard)
Verdict: F1 CLOSED. No new BLOCKER, no new MAJOR.

1. Mass source: run_scenario.py:1032-1082 merges scenario + CLI variant into `meta["model_variant"]`, set from
   `build_variant` rec, which holds `"scale": dict(spec)` (model_variant.py:57). The guard reads `model_variant.scale.mass`,
   the key the writer uses. disturbance.log line is `mass {af.mass:.4f} kg` (disturbance.py:463), matched by the guard regex.
   The log mass is the base SDF mass (disturbance.py started without the variant SDF), so base*scale is the flown mass.
2. Non-matching paths: scale off 1 by > 1 % -> reason. Used mass (log or --mass) off base*scale by > 1 % -> reason.
   Missing/unreadable run.json or log, no mass match, non-numeric scale -> OSError/ValueError/TypeError/AttributeError/KeyError caught -> reason.
   Every reason sets valid=False, pass=False on every axis. No rescaling anywhere. Test covers each branch.
3. Nominal: no variant, empty meta, or non-mass variant (tau) with matching mass returns None, so output is unchanged.
4. main(): the guard runs after all axes are scored and before markdown/json output; the loop covers every entry in out["axes"]
   and adds `mass_invalid`.
Run: `python3 indi_flight/bench/tests/test_g2_accel_cell.py` -> 14/14 passed.
Minor (not blocking): a NaN mass scale would pass both comparisons; no writer can produce it. A mass scale within 1 % of 1 is
accepted by design.

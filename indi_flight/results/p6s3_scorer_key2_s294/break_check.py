#!/usr/bin/env python3
"""Break-check of bench/tests/test_g2_accel_cell.py (S295): for each (test, mutation) a copy of the bench files gets ONE
textual change in g2_accel_cell.py, the named test must FAIL on the copy and PASS on the unmodified copy. The repo is not touched.
Run: python3 indi_flight/results/p6s3_scorer_key2_s294/break_check.py"""
import os
import shutil
import subprocess
import sys
import tempfile

BENCH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "bench"))
M = [  # (test, id, old, new)
    ("test_structure_B_known_margins", "B1 key-1 formula L=-c/(c+d)",
     "return -gcd * (gad - 1.0) / (gad * (gcd - 1.0))", "return -gcd / (gcd + 1.0)"),
    ("test_structure_B_known_margins", "B1 no measurement-filter compensation",
     "gad = gad / filter_response(f, a_filter)", "gad = gad"),
    ("test_crosscheck_breach_is_invalid", "B1 cross-check breach not invalidating",
     'if not sel.any() or x["worst_mag_db"] > XCHK_MAG_DB or x["worst_phase_deg"] > XCHK_PHASE_DEG:', "if False:"),
    ("test_crosscheck_breach_is_invalid", "B1 missing gains not invalidating",
     'res["valid"] = False; res["flags"].append("cross-check -c/a vs F impossible', 'res["flags"].append("cross-check -c/a vs F impossible'),
    ("test_wrong_mass_or_force_scale_not_pass", "B2 |T| > 1.25 not invalidating", "if not res[\"T_peak\"] <= T_PEAK_MAX:", "if False:"),
    ("test_no_gain_crossover_is_invalid", "B2 no gain crossover not invalidating",
     'res["valid"] = False\n        res["flags"].append("no gain crossover', 'res["flags"].append("no gain crossover'),
    ("test_no_phase_crossover_rule", "B2 GM '> X dB' accepted with X < 6", "if not (gm_gt >= GM_BOUND_MIN_DB):", "if False:"),
    ("test_no_phase_crossover_rule", "B2 no phase crossover -> pass needs bound (ok_gm ignores bound)",
     "ok_gm = bool((gm_gt >= GM_BOUND_MIN_DB) if no_pc else gm_eff >= GM_MIN_DB)", "ok_gm = True"),
    ("test_fewer_than_three_periods_refused", "M1 minimum periods 3 -> 1", "MIN_PERIODS = 3 ", "MIN_PERIODS = 1 "),
    ("test_run_validity_conditions", "M2 mode_active unchecked", '("mode_active", 1, "mode_active false"), ', ""),
    ("test_run_validity_conditions", "M2 allocator_valid unchecked", '("allocator_valid", 1, "allocator_valid false"),', ""),
    ("test_run_validity_conditions", "M2 setpoint_hold unchecked", '("setpoint_hold", 0, "setpoint_hold true")', ""),
    ("test_run_validity_conditions", "M2 allocator saturation unchecked", "if share > SAT_SHARE_MAX:", "if False:"),
    ("test_run_validity_conditions", "M2 rpm stale/frozen unchecked", "np.any(np.asarray(st[key])[m] != 0)", "False"),
    ("test_run_validity_conditions", "M2 landed unchecked", "if held or np.any(landed[(tl >= t0) & (tl < t1)]):", "if False:"),
    ("test_run_validity_conditions", "M2 status topic missing passes silently",
     'return ["indi_control_status missing: mode_active, setpoint_hold, allocator state not checkable"]', "return []"),
    ("test_run_validity_conditions", "M2 land_detected missing passes silently",
     'bad.append("vehicle_land_detected missing: landed not checkable")', "pass"),
    ("test_run_flags_and_periodicity_make_invalid", "M2 run flags not invalidating",
     'res["valid"] = False; res["flags"].append("run validity: " + fl)', 'res["flags"].append("run validity: " + fl)'),
    ("test_run_flags_and_periodicity_make_invalid", "M2 periodicity flag not invalidating",
     'res["valid"] = False\n        res["flags"].append(f"d not periodic', 'res["flags"].append(f"d not periodic'),
    ("test_run_flags_and_periodicity_make_invalid", "M2 c gap not invalidating",
     'res["valid"] = False; res["flags"].append(f"gap', 'res["flags"].append(f"gap'),
    ("test_accel_pipeline_rotation_and_filter", "a pipeline gravity sign", "+ np.array([0.0, 0.0, g])", "- np.array([0.0, 0.0, g])"),
    ("test_accel_pipeline_rotation_and_filter", "a pipeline filter order", "if kind[0] == 1 else", "if kind[0] == 2 else"),
]


def run(test, src):
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.join(td, "bench", "tests"))
        shutil.copy(os.path.join(BENCH, "g2_key2_outer_s164.py"), os.path.join(td, "bench"))
        shutil.copy(os.path.join(BENCH, "tests", "test_g2_accel_cell.py"), os.path.join(td, "bench", "tests"))
        open(os.path.join(td, "bench", "g2_accel_cell.py"), "w").write(src)
        p = subprocess.run([sys.executable, os.path.join(td, "bench", "tests", "test_g2_accel_cell.py"), test],
                           capture_output=True, text=True, cwd=td)
        return p.returncode


def main():
    src = open(os.path.join(BENCH, "g2_accel_cell.py")).read()
    bad = 0
    for test in sorted({m[0] for m in M}):
        rc = run(test, src)
        print(f"baseline {test}: {'PASS' if rc == 0 else 'FAIL'}")
        bad += rc != 0
    for test, name, old, new in M:
        if src.count(old) != 1:
            print(f"MUTATION NOT APPLICABLE ({src.count(old)} matches): {name}"); bad += 1; continue
        rc = run(test, src.replace(old, new))
        ok = rc != 0
        print(f"{'FAILS (good)' if ok else 'STILL PASSES (BAD)':20s} {test} <- {name}")
        bad += not ok
    print("break-check:", "OK" if not bad else f"{bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

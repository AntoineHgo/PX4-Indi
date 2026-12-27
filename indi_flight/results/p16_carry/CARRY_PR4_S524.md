# Carry to PR #4 upstream head (S524)
pr/indi-control 7e34cc404b (unchanged); pr/indi-control-upstream ba46c98254 -> 93c73f3c55 (local, not pushed).

## Commits (cherry-picks, original messages and Assisted-by trailer, no Co-Authored-By)
- 1d72d4780f from d910f1b3a4: docs, touchdown ramp and ESC report rate
- 93c73f3c55 from 8051a3aede: three comments
- 027fcd8a63 not carried: it only touches ModeActivationTest.cpp, absent upstream.

## Neutrality
- `git diff --stat ba46c98254..HEAD`: 4 files, +3 -5 (indi.md, IndiControlCycle.cpp/.hpp, IndiRateControl.cpp). PASS
- 3 sources: `g++ -fpreprocessed -dD -E -P` sha256 identical before and after. PASS
- `git diff pr/indi-control pr/indi-control-upstream -- src/modules/mc_indi_control`: 12 test files deleted, 3 CMakeLists lose only gtest lines. PASS
- Same command on msg: NOT test-only, as expected from a newer base (923020339e vs 7d362c6f38) but also:
  SimGroundTruth.msg and SimScheduleApplied.msg (and their CMake lines) are absent upstream, already at ba46c98254.
  IndiControlStatus.msg is identical.

## make check_format
- Control (host): astyle "Format checks passed", then rc 2: "fatal: bad object HEAD" in submodule mavlink (local copy
  defect, as G7_MECH_8051a3ae). `git diff --check 7d362c6f38 HEAD` and on the tree: rc 0.
- Upstream: `make check_format` NOT run: it needs prek, absent on host and in px4-indi-sim. Hooks run by hand on all tracked files:
  - Tools/astyle/check_code_style.sh (4988 C/C++, system astyle 3.1): rc 0
  - check_param_names.py, check_newlines.py, `git diff --check HEAD`: rc 0
  - shellcheck ROMFS, hook's args: rc 0 (host 0.9.0, hook pins 0.11.0)
  - validate_yaml.py on 279 module yaml (docker px4-indi-sim): rc 0
  - flake8: NOT run (not installed); `git diff 923020339e HEAD` touches no Tools/ or test/mavsdk file.

## Project ids/paths grep
Pattern: G7_MECH_84a82071 (b) plus G7_MECH_8051a3ae section 4; base..HEAD added lines, full files, names.
- Control (65 files) and upstream (39 files): 0 ids or paths. Hits are only "ownership"/"freeze" and product names
  (A1, P8, Q95, A55) in upstream docs. PASS
- Beyond the ask, commit messages: upstream clean; control history has internal ids (e.g. "D-P95-M1", "F-10").

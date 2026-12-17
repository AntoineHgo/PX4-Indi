# Build / test / style of pr/indi-control-upstream (f133b84f75, base 923020339e)

Image: px4-indi-sim. Wrapper: /tmp/p14u_docker.sh (docker run --rm, mounts /tmp/indi_upstream, timeout). Build dir /tmp/indi_upstream/build. No commit, no branch change.

## Submodules
`git submodule update --init --recursive` on host in /tmp/indi_upstream: OK, all 35 initialised (it did clone from GitHub; build needed them).

## 1. Build `make px4_sitl_indi`: OK
1923/1923 steps, 0 warnings/errors in the log. bin/px4 (62.6 MB) contains `mc_indi_control_main`, "mc_indi_control: cycle"; libmodules__mc_indi_control.a built.

## 2. Unit tests
- `make tests TESTFILTER=ndi` (px4_sitl_test): 7/7 passed: unit-IndiAccelControl, unit-IndiRateControl, unit-IndiAllocator, unit-IndiPositionLoop, unit-IndiRateLoop, functional-IndiAllocatorEffectiveness, unit-IndiControlCycle.
- Full ctest (filter cleared, same build dir): 281/281 passed, 0 failed. INDI-related passes: IndiAccelControl, IndiRateControl, MeasuredRotor, ModeActivation, ArmingCheckEvents, IndiAllocator, IndiPositionLoop, IndiRateLoop, IndiAllocatorEffectiveness, EstimatorResets, SetpointHold, IndiControlCycle (12 tests). Pre-existing HealthAndArmingChecks also passes.

## 3. Style
main now uses pre-commit hooks (.pre-commit-config.yaml; `make check_format` runs `prek run --all-files`). prek / pre-commit are NOT installed in the image or host; not installed (no pip install attempted). Ran the hook entries directly in the image on the files of `git diff --name-only 923020339e..HEAD` (49 files; C/C++ subset for astyle/param-names):
- astyle (Tools/astyle/check_code_style.sh): PASS
- newlines (check_newlines.py): PASS
- whitespace (`git diff --check 923020339e HEAD`): PASS
- validate-module-configs (validate_yaml.py on mc_indi_control_params.yaml): PASS
- param-names (Tools/astyle/check_param_names.py): **FAIL**, 30 members in src/modules/mc_indi_control/McIndiControl.hpp lines 244-283 (DEFINE_PARAMETERS), e.g.
  `McIndiControl.hpp:244: parameter member _param_g1_r should be named _param_mc_indi_g1_r`
  `...:283: _param_rpm_frz_t should be named _param_mc_indi_frz_t`
  Full list: 31 lines. Not fixed (per instructions). Fix is `Tools/astyle/check_param_names.py --fix`.

## Not run
- shellcheck and flake8 hooks (no .sh/.py files changed).
- Other hooks beyond those listed in .pre-commit-config.yaml were not exercised via prek itself.
- Only px4_sitl_indi and px4_sitl_test built; no NuttX board builds, no SITL flight.

## Param-names fix
- Renamed 30 DEFINE_PARAMETERS members (`Tools/astyle/check_param_names.py --fix`, e.g. `_param_g1_r` -> `_param_mc_indi_g1_r`) in 2 files: src/modules/mc_indi_control/McIndiControl.hpp (60 lines) and McIndiControl.cpp (50 lines). The unit tests do not reference the members; no other file changed. Rename only.
- Folded into the module commit via `fixup!` + `git rebase -i --autosquash 923020339e` (no fix-up history). Messages and single `Assisted-by: Claude Code (claude-opus-5-5)` trailer unchanged; per-commit file lists identical to before.
- SHAs (old -> new): 90d294af6a -> 216d3e0837 (module), 8203f356e3 -> cfcd394e02 (board), f133b84f75 -> 7f0f08ea6a (docs, new tip). The 4 earlier commits are unchanged. `git diff f133b84f75 HEAD` = only the 2 module files.
- Build `make px4_sitl_indi`: OK. Full ctest (`make tests`): 281/281 passed.
- Hooks on `git diff --name-only 923020339e..HEAD`: param-names PASS, astyle PASS, newlines PASS, validate_yaml (module_schema) PASS, git diff --check PASS. Old tip f133b84f75: param-names fails only on the 30 members (31 output lines), confirming it was the only failure.
- Not run: prek itself, shellcheck/flake8 (no such files), NuttX builds.

# P16 freeze checks (worktree /tmp/indi_pr_control, branch pr/indi-control)

## 1. Format (astyle, host /usr/bin/astyle)
- 41 .cpp/.hpp files from `git diff --name-only $(merge-base HEAD main) HEAD`
- clean 41, not clean 0

## 2. NuttX build px4_fmu-v5x_default: FAILED, rc 2
- INDI enabled temporarily by appending CONFIG_MODULES_MC_INDI_CONTROL=y to boards/px4/fmu-v5x/default.px4board; restored with git checkout (boards diff empty).
- px4-indi-sim image has no arm-none-eabi-g++ (CMake error); switched image to px4io/px4-dev:v1.16.0-rc1-258-g0369abd556 (the G7 image).
- Failure: olddefconfig error (tools/Unix.mk:726) then ninja stops at step 15 (NuttX .config copy). Root cause not visible in build/nuttx.log.
- build/px4_fmu-v5x_default was a dangling symlink to /tmp/g7_nuttx_84a8 (gone); replaced with a real empty dir.
- No flash usage line produced.

## 3. Not run
- Step 3 skipped: step 2 did not reach rc 0. Chain p16_refly not started.

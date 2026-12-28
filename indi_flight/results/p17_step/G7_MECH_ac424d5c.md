# G7 mechanical checks at ac424d5c20 (pr/indi-control) and 9ae56e5b04 (upstream candidate)

Logs: /tmp/indi_upstream/build/g7_logs/. Both worktrees clean afterwards (submodule contents ignored), no container left.
Flown binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4: sha256 47b8d27a...d41ac65 at start and end, not rebuilt.

**Deviation:** NuttX was built in px4io/px4-dev:v1.16.0-rc1-258-g0369abd556, not px4-indi-sim (no arm-none-eabi-gcc
there). Same image as p15_verify and p16_carry. Everything else ran in px4-indi-sim.

## ac424d5c20
- Stock modules vs main: empty diff. PASS.
- Format: `make check_format` prints "Format checks passed", then rc 2 on the broken mavlink submodule
  ("fatal: bad object HEAD", local copy). `git diff --check` (working tree and main..HEAD): rc 0.
- F-10, the 10 files changed since 8051a3aede (added lines, full content, names, commit messages): 0 project ids or
  paths. Only hits: `ownership` identifiers and the verb "freezes" in test files.
- Unit tests, run anew (ctest.log was older than the commit and had 11 of 12): 12/12 binaries, 411/411 gtest cases
  (IndiAccelControl 49 -> 52, others as at 8051a3aede).
- NuttX px4_fmu-v5x INDI, incremental: rc 0, 0 warnings. FLASH 2041752 B (98.90 %), 22632 B free, +156 B against
  2041596 B (p16_carry, 4d47c8d3b3). SRAM1 105500 B (+64 B). Default board not rebuilt.

## 9ae56e5b04
- Format: `make check_format` not run (needs prek, absent). Hooks run one by one on the 39 files of
  923020339e..HEAD (25 C/C++): param names, astyle, yaml, newlines, diff --check, shellcheck: all rc 0.
  shellcheck version differs from the pinned one possibly (not checked); flake8 not run.
- SITL px4_sitl_indi, incremental with mc_indi_control sources touched: rc 0, 0 warnings.
- NuttX px4_fmu-v5x INDI, incremental: rc 0, 0 warnings. FLASH 2054144 B (.bin size, 99.50 %), 10240 B free,
  +216 B against 2053928 B (p15_verify). SRAM1 105564 B.
- mc_indi_control compiler warnings: none (SITL and NuttX).

## NuttX local workarounds (removed afterwards)
Temporary boards/px4/fmu-v5x/indi.px4board (CONFIG_MODULES_MC_INDI_CONTROL=y) in both worktrees; throwaway
platforms/nuttx/NuttX/nuttx/.git/HEAD (172b8fd7) in indi_pr_control.

## Style read of the ac424d5c20 source diff: BLOCKER 0, MAJOR 0, MINOR 2
- MINOR IndiAccelControl.cpp, updateJerkDifference: local `change` (m/s^2) carries no unit in its name.
- MINOR IndiAccelControl.hpp: `kJerkHold`, whose comment this commit rewrites, has no `_s` suffix (older name).
Comments are short and explain non-obvious points; no project references.

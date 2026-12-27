# P15 builds and format hooks: pr/indi-control-upstream 65a0faf934 (worktree /tmp/indi_upstream)

## 1. px4_fmu-v5x: both link
Command: `indi_flight/bench/p15_verify/build_nuttx.sh <target>` (px4-dev:v1.16.0-rc1-258-g0369abd556, 6 cpus, 1800 s limit).

| target | result | FLASH_AXIM of 2016 KB | free | SRAM1 | ITCM |
|---|---|---|---|---|---|
| px4_fmu-v5x_default | rc 0, 0 warnings (incremental) | 2003964 B (97.07 %) | 60420 B | 105564 B | 13264 B |
| px4_fmu-v5x_indi | rc 0, 0 warnings (new build dir) | 2054704 B (99.53 %) | 9680 B | 105564 B | 13264 B |

- INDI cost: +50740 B flash, +0 B SRAM1 as reported by the linker. Static only; heap/stack use not measured. `size`: text +50720, data +20, bss +0.
- The branch has no v5x INDI variant. As in G7: temporary untracked `boards/px4/fmu-v5x/indi.px4board` holding
  `CONFIG_MODULES_MC_INDI_CONTROL=y`, removed after the build. Worktree status clean.
- G7 (84a82071) left 24096 B free with INDI; now 9680 B.

## Earlier link failure (`px4_mavlink_lib_version_binary` undefined)
- Stale generated header, not the source diff and not git access in the container: `build_git_version.h` (01:15:44) was
  older than the mavlink submodule checkout (.git written 01:19:53), so it had no MAVLINK_LIB_* defines.
- `src/lib/version/CMakeLists.txt` regenerates it only when the superproject HEAD/index change. That file is not in the
  branch diff. build_nuttx.sh now deletes the header before each build (also changed: --cpus 10 -> 6).
- Upstream main 923020339e was not built: the cause is in the local build directory, so no comparison was needed.

## 2. Format and file hooks on the 40 files of 923020339e..65a0faf934: pass
`make check_format` not run: it needs prek, absent on host and image (no install). The hooks of
.pre-commit-config.yaml were run one by one in px4-indi-sim (--network none, tree read-only):
- param-names, astyle 3.1 (25 C/C++ files), module yaml schema, newlines, `git diff --check` on the range: rc 0.
- shellcheck (ROMFS/.../rc.mc_apps, hook arguments): rc 0, with shellcheck 0.9.0; the hook pins 0.11.0.
- flake8: no matching file in the diff.

## 3. px4_sitl_default: builds, without INDI
- Scratch clone /tmp/p15_sitl at 65a0faf934, submodules cloned from the local git dirs (not flightgear_bridge or
  voxl2 libmodal-*). `make px4_sitl_default` in px4-indi-sim, 6 cpus, 570 s limit: rc 0, 1910 steps, 0 warnings.
- `# CONFIG_MODULES_MC_INDI_CONTROL is not set`; no mc_indi_control object; no mc_indi_control_main symbol in bin/px4.
- First attempt failed at configure: the nested submodule PX4-OpticalFlow/external/klt_feature_tracker was missing
  from the scratch clone (set-up only).

## Head ba46c98254 (S518)
- Tree /tmp/indi_upstream_c, detached at ba46c98254; submodules initialised (`git submodule update --init --recursive`).
- px4_fmu-v5x_indi: `docker run px4io/px4-dev:v1.16.0-rc1-258-g0369abd556 make px4_fmu-v5x_indi` (as build_nuttx.sh, 6 cpus, 1800 s), temp `boards/px4/fmu-v5x/indi.px4board` (`CONFIG_MODULES_MC_INDI_CONTROL=y`, removed after). rc 0, 0 warnings, 1355 steps.
- FLASH_AXIM 2053928 B of 2016 KB (99.49 %), 10456 B free; earlier 2054704 B (99.53 %), 9680 B free (-776 B).
- px4_sitl_default: `docker run px4-indi-sim make px4_sitl_default` (6 cpus): rc 0, 278 steps, bin/px4 linked; warning count not kept.
- px4-indi-sim has no arm-none-eabi toolchain (cmake fails), so the v5x build used px4-dev, as in section 1.

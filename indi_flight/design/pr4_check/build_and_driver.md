# PR #4 fix branch: builds and flight driver

Tree `/tmp/indi_upstream_c` (branch p15c_tmp, f9c0f35e04). Image `px4-indi-sim`.

## Submodules (all were uninitialized; recorded commits, verified with `git submodule status`)
    cd /tmp/indi_upstream_c && git submodule update --init --recursive src/modules/mavlink/mavlink \
      Tools/simulation/gz src/drivers/gps/devices src/lib/events/libevents src/lib/crypto/{monocypher,libtomcrypt,libtommath} \
      src/modules/uxrce_dds_client/Micro-XRCE-DDS-Client src/lib/cdrstream/{cyclonedds,rosidl} \
      src/lib/heatshrink/heatshrink src/modules/zenoh/zenoh-pico \
      src/modules/simulation/gz_plugins/optical_flow/PX4-OpticalFlow

## Rebuild
    indi_flight/bench/p15_fly/build.sh   # log: /tmp/indi_upstream_c/build/make.log
Script: docker run --user 1001:1001, HOME=/tmp, GIT_SUBMODULES_ARE_EVIL=1, mounts
tree rw, /home/ahugo/.ccache rw, REPO/.git ro; `make px4_sitl_indi`.

## Fly
    indi_flight/bench/p15_fly/run.sh <run_name>     # -> build/p15_fly/<run_name>.ulg

## Results
- SITL: PASS, 1923 steps, bin/px4 present, 0 lines with "warning:" in the whole log.
  Harmless noise: "could not lock config file .git/config: Read-only file system" (msg/CMakeLists.txt:489
  runs `git submodule sync` for cyclonedds and ignores the result).
- First attempt failed: PX4-OpticalFlow submodule missing (then added to the list above).
- NuttX fmu-v5x: NOT BUILT. The image has no ARM toolchain (`arm-none-eabi-gcc: command not found`, no
  arm-none-eabi-gcc* file in the image). The G7 precedent used px4io/px4-dev:v1.16.0-rc1-258-g0369abd556, which is
  not in `docker images`. No board file was edited. Flash size for this base is unknown.
- Format, files of `git diff --name-only 20ef24f7a2..HEAD`: no violation (astyle per file, final newline, trailing
  whitespace, `git diff --check`, param-names, module yaml schema). `make check_format` itself stops with
  "prek not found", so the pre-commit runner was not run.
- Flight proof_1 (build/p15_fly/proof_1.ulg): PASS. nav 4,17,4,23,18,4; 22.5 s in INDI; hover std xyz
  0.007/0.008/0.006 m; 3 m step: rise 0.82 s, overshoot 0.29 m, end error 0.02 m, |z| dev max 0.12 m;
  motors 0.48..0.73; esc_rpm mean 7343 (this base's gz bridge reports rpm).
- Max tilt 41.6 deg in the step (above 35 deg for 0.27 s; below 1 deg 5 s later). Stock MPC_TILTMAX_AIR
  default is 45. P14 saw 29-33 deg with a 2 m step.

## Unverified
- One flight only, no seed control; no PID comparison, no velocity/acceleration feedforward, no yaw step.
- NuttX build, flash/RAM fit.

## Head 65a0faf934

- Worktree `/tmp/indi_upstream_c` detached at 65a0faf934 (style(mc_indi_control): tidy blank lines and a comment); no modified sources before checkout.
- `indi_flight/bench/p15_fly/build.sh`: exit 0, 417/417 targets, 0 "warning:" lines, 0 compiler "error:" lines. Two "error:" lines are git submodule config locks on the read-only `.git` mount (noise, not build failures).
- `CONFIG_MODULES_MC_INDI_CONTROL=y` in `build/px4_sitl_indi/boardconfig`.
- `p15_fly/run.sh head_65a0faf934`: exit 0, stayed_in_indi true, end error 0.031 m.
- nav_states [4, 17, 4, 23, 18, 4]; INDI 23 s total; max tilt 42.3 deg (proof_1: 41.6).
- Hover std xyz 0.011 / 0.010 / 0.005 m (proof_1: 0.007 / 0.008 / 0.006).
- Step rise and overshoot not computed by the script; read from `build/p15_fly/head_65a0faf934.ulg` if needed.

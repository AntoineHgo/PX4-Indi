# INDI libraries moved into mc_indi_control (finding 23)

Branch `pr/indi-control-upstream` (/tmp/indi_upstream), base 2b86a3d527. Not pushed.
- 05bb8d05b3 `refactor(mc_indi_control): move the INDI libraries into the module`
- ba46c98254 `refactor(mc_indi_control): use ControlMath::bodyzToAttitude` (drops the private copy; no edit in mc_pos_control)
- The two functions were compared first: same operations and thresholds; only comments and the output (returned Quatf
  vs copy into `att_sp.q_d`) differ.

## SITL px4_sitl_indi (incremental in /tmp/indi_upstream_c, now detached at ba46c98254)
Both builds rc 0, 0 "warning:" lines. `.text` bytes; objects compared by md5 of `objdump -d -r` (script /tmp/h23cmp/h.sh).

| item | base 82bfd5e4bb (docs-only diff to 2b86a3d527) | 05bb8d05b3 | ba46c98254 |
|---|---|---|---|
| bin/px4 | 3325186 | 3325186 | 3324066 (-1120) |
| IndiAccelControl.o | 11790 (b76c83e78d33) | 11790 (same md5) | 10682 (3cee9e29f6d1), rodata 188 -> 184 |
| IndiRateControl.o | 15884 (4853652f2464) | 15884 (same md5) | unchanged |
| other INDI objects | - | same md5 | unchanged |

- Commit 2: the inlined copy is gone; `ControlMath::bodyzToAttitude` (already in bin/px4) is called. It is built
  without `MAX_CUSTOM_OPT_LEVEL`. Bit-equality of the two outputs was not tested.

## Hooks on the 11 changed files: pass
`git diff --check`, param-names, astyle (7 C/C++ files), newlines (in px4-indi-sim, no network, tree read-only).
No module yaml, shell or Python file changed.

## Smoke flight h23smoke on ba46c98254 (n=1): pass, nav 4,17,4,23,18,4, 22.6 s in INDI
| metric | h23smoke | earlier new head, n=3, mean [min, max] |
|---|---|---|
| hold std x / y / z (m) | 0.0105 / 0.0131 / 0.0046 | 0.0131 [0.0108, 0.0147] / 0.0102 [0.0087, 0.0116] / 0.0073 [0.0021, 0.0142] |
| rise 90 % (s) | 1.12 | 1.15 [1.13, 1.17] |
| overshoot (%) | 10.4 | 9.53 [9.43, 9.61] |
| settle 5 % (s) | 2.32 | 2.33 [2.32, 2.36] |
| end error (m) | 0.022 | 0.021 [0.015, 0.031] |
| max tilt (deg) | 41.8 | 41.4 [41.4, 41.5] |
| altitude deviation (m) | 0.124 | 0.130 [0.126, 0.138] |

Outside the earlier range: hold std x, y (slightly), rise, overshoot, max tilt, altitude deviation. Overshoot and tilt are
near the old-head group (9.87 [9.6, 10.1], 41.5 [41.3, 41.8]); one flight cannot separate this from run scatter.

## Not checked
NuttX (fmu-v5x default and indi), px4_sitl_default (INDI off), clean build, `make check_format` (no prek), other scenarios.

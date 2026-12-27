# PR #4 review programs (2026-12-26)

Standalone programs used in the review of PR #4 at 20ef24f7a2. They link the PR's own classes to a simple rigid-body
model: no sensor noise, ideal estimator, no Gazebo. They show a mechanism; they are not gate evidence.

```sh
PR_TREE=/tmp/<worktree> ./build.sh law/ground_contact.cpp /tmp/out/ground_contact && /tmp/out/ground_contact
```

`build.sh` options: `CYCLE=zero_base` and `ACCEL=ff_zeroed` link the reviewer's trial changes in `variants/` (copies of
the files at 20ef24f7a2, a diff against the tree shows the change). The rows labelled `PR` and `FIXED` differ only with
`CYCLE=zero_base`; with the default both use the tree. Checked 2026-12-26 on an export of 20ef24f7a2: all 19 build
and run, about 25 s in parallel for the whole set, `random_upsets` is the longest (5 s).

| Finding | Program | At 20ef24f7a2 |
|---|---|---|
| 1, 4 | `alloc/allocator_calls` | yaw-saturated base: roll scale 0; roll reversal keeps +0.26 where -0.26 is feasible |
| 1 | `alloc/yaw_gust_sweep`, `alloc/yaw_gust_scenarios` (`CYCLE=zero_base`) | 20 rad/s2 roll, 90 deg yaw: 40.2 deg against 2.4 deg |
| 1 | `law/random_upsets` | x500: 2 to 4 of 200 not recovered; 0 with `CYCLE=zero_base` |
| 3 | `law/ground_contact` (port of the land detector) | hover 0.137: 7.3 deg with the cut, 0 without; also payload-drop cases, not in the PR comment |
| 5, 6 | `law/inc_max_and_jerk_ff` (5: `ACCEL=ff_zeroed`), `law/inc_max_slope` | 55.4 / 59.8 / 52.4 deg; INC_MAX 8 tumbles |
| 7 | `alloc/thrust_unit` | gain 0.80: command 0.740, published 0.592 |
| 8 | `alloc/esc_rate` | 50 Hz: one of four motors in use as measured |
| 10 | `alloc/weak_motor` | hover 0.100, motor at 70 %: 51.6 deg |
| 11 | `alloc/return_blend` | state 0.337 against a true 0.440 |
| 12 | `alloc/errorcount_fuzz` | error count +1 per report: never usable |
| 18, 19 | `law/held_ff_and_frame` | 57.0 against 39.6 deg; cross-track 0.231 against 0.035 m; 232 deg/s with a 60 deg/s limit |
| 20 | `law/heading_reset` | rate setpoint kick 3.49 rad/s, 0 with the attitude reset first |
| S1 (K = 20) | `law/echo_k20`, `law/echo_k20_trace` | sustained saturated descent, cause unknown |
| must not change | `law/unsaturated_sync`, `law/sanity`, `law/wind_steady_state` | unsaturated delivery error 1e-7 |

`law/touchdown_stages` (2026-12-27) covers the second-key defects of the two-stage touchdown, the thrust limits under a
motor gain below 1 and a stalled position topic. It prints PASS/FAIL and exits non-zero on a failure: 10 fail at
495b5515d9, none at dd4eb90006. `Cfg::gain` in `sim.hpp` is the delivered thrust per command.

`law/touchdown_position_lost` (R1 recheck, scripted land detector flags) prints PASS/FAIL: 4 fail at 65a0faf934, none at 82bfd5e4bb.

Findings 2, 9, 13 to 17 and 21 to 31 were found by reading the code and docs, without a program.

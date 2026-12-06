# G5.2 seed 1 PID reference (p6_refly2)

Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 prefix 0986b4b7 (chain.sh SHA_PREFIX).

## Commands
```
docker ps -q --filter ancestor=px4-indi-sim | xargs -r docker stop
timeout 900 indi_flight/bench/run_wt_control.sh -n s337_g52_pid_s1 -t 700 \
  -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- \
  python3 build/p6_refly2/drive_shaped.py 4 g52_pid_s1 1 g52 pid > build/p6_refly2/run_g52_pid_s1.out
```
Output: build/p6_refly2/work/g52_pid_s1 (steps.json mode pid_offboard, nav 14). Flight rc=0.
Scoring (PYTHONPATH=/tmp/indi_pr_pydeps, from repo root), default nav flag, scorers unmodified:
- key 1: `python3 indi_flight/bench/g52_check.py build/p6_refly2/work/g52_pid_s1 --steps .../steps.json`
- key 2: `python3 indi_flight/bench/g51_g52_key2.py g52 build/p6_refly2/work/g52_pid_s1 --steps .../steps.json`

## Values (PID vs INDI s1, SCORES_G5A.md)
| metric | limit | PID k1 / k2 | INDI s1 k1 / k2 |
|---|---|---|---|
| z overshoot [m] | <= 0.3 | n/a / 0.026 | 0.000 / 0.000 |
| x overshoot [m] | <= 0.5 | n/a / 0.104 | 0.042 / 0.042 |
| x settle [s] | <= 4 | 4.30 / 4.301 | 4.06 / 4.059 |
| LOC | == 0 | 0 / 0 | 0 / 0 |
| nav_state | 14 (PID) / 23 (INDI) | 14 | 23 |

Key 1 prints only settle and verdict; key 2 prints all rows.

## Verdict
- key 1: FAIL (x settle 4.30 s > 4 s; other checks PASS)
- key 2: FAIL (x settle 4.301 s > 4 s; other checks PASS)

PID fails the same x settle limit on this seed, so the INDI G5.2 s1 miss is not INDI-specific in this scenario.

Scorer outputs: indi_flight/results/p6_refly2/g52_pid_s1.key1.txt and g52_pid_s1.key2.txt. Not committed.

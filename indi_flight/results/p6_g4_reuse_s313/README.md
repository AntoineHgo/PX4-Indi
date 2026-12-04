# P6 G4 reuse check (S313)

Question: can existing P6 logs score the G4 leaves as written, without new flights?
Read-only check; no sims, no flights.

## What G4 requires (as written)
- PLAN.tsv: `P6.G4.PROFILES` (hover + cruise, 3 noise profiles, R20/R4/C20/C4/clip) and `P6.G4.CHATTER` (chatter detector with PID guard). Both TODO.
- MODE_GATE_AMENDMENTS.md G4 table: profiles, hover 60 s, cruise lemniscate, metrics on `actuator_motors`; acro row DROPPED (27 runs become 18).
  Chatter: 20-100 Hz, skip 3 s around the entry edge only; PID guard: reference = stock position mode, same scenario and seed.
- GATES.md G4 FINAL: 3 profiles x 3 flights x 3 seeds (spread of 3 seeds). Profiles: quiet / typical / harsh.
- Noise flags (bench/run_scenario.py): `--vib-acc`, `--vib-gyr` (default 0.0), `--imu-noise-scale` (default 1.0), `--vib-rpm`, `--vib-nb`.
  Typical per the task: `--vib-acc 10 --vib-gyr 0 --imu-noise-scale 4.0`. Profile values: design/noise_profiles.md.

## What existing P6 runs used
- run.json files under results/p6_* (about 60); none contains a vib/noise key. No `--vib-*` or `--imu-noise-scale` flag appears in any p6 result or script.
- p6_g5_5_s311 batch_g55.sh / drive.py: scenarios o1-o7 (lemniscate, circle_z, lemniscate_gust, lemniscate_payload, zsine_com_shift, zsine_mass, lemniscate_tau2) and offb_vel_step; seed 1 present (seeds 2-3 in the script only), INDI and PID. Default noise (flags absent = 0 vibration, scale 1.0).
- Other p6 dirs (g2 accel, g5_2..g5_11, pretest, fw_kill): step, sine, saturation, link and hold scenarios; seeds 1-2 at most.

## Verdict per leaf
- P6.G4.PROFILES: NO. No run has a noise profile (no vib/noise flags); no hover-60 s or lemniscate-cruise run at the three profiles; seed count is 1 (not 3) in p6_g5_5_s311. The o1-o7 trajectories are not the G4 cruise row as written and lack the profile.
- P6.G4.CHATTER: NO. The detector needs harsh-profile runs (skip window per profile) and PID guard pairs with matching profile and seed. P6 pairs (indi_oN / pid_oN, seed 1) have default noise only.
- Earlier G4 evidence (freeze-10, S194 PASSED under old plan) is not P6 evidence and is on the pre-P6 stack; the P6 row is a retest.

## Minimal flight set for the G4 rows as written
- INDI, 18 runs: 3 profiles (quiet, typical, harsh) x 2 flights (hover 60 s, cruise lemniscate) x 3 seeds.
  Typical harsh flags: `--vib-acc 10 --vib-gyr 0 --imu-noise-scale 4.0`; quiet and harsh values per design/noise_profiles.md (S156 disposition; quiet vib amplitude 0.5 m/s^2 there, to confirm).
- PID guard reference, same profile, seed and scenario (Q20 rule): up to 18 PID stock-position runs. The freeze-10 G4 used g4_pid from results/freeze9_s183; that reuse is not valid for P6 unless the noise flags match, so new PID refs are needed for P6.
- Sources: indi_flight/PLAN.tsv lines 49-50; design/pr_review/MODE_GATE_AMENDMENTS.md G4 table; GATES.md G4 section and freeze-10 verdict (S194).

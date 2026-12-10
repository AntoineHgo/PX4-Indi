# Stock-PID rate/attitude gain sweep (P8.3 rate retune, model only, not flown)

Tool: `bench/pid_outer_model.py --rate-sweep` (new function `rate_sweep`; model equations untouched, self-test 7/7). Model: PID_GAIN_DESIGN.md. It over-predicts the measured stock rate loop by PM +7.1/+7.7 deg, GM +2.2 dB (D-P83-RATE-MARGIN), so the targets are rate PM >= 52 deg, GM >= 8.2 dB, roll and pitch; attitude loop PM >= 52 (45 + bias; the bias is not validated for the attitude loop, so it is applied as a precaution) and GM >= 8.2.

## Grid (90 points, I = 0.06 and MC_ROLL_P = MC_PITCH_P = 8 fixed, same gains on roll and pitch)
K {0.8, 1.0, 1.2} x P {0.02, 0.025, 0.03, 0.035, 0.04, 0.05} x D {0.0003, 0.0006, 0.0009, 0.0012, 0.0016}. 14 points meet all targets; ranked by lowest rate crossover (roll/pitch). Reference (stock): K 1, P 0.03, D 0.0006: PM 48.0/49.8, GM 11.0/11.6, fc 7.03/6.63 Hz (fails the target).

## Best candidates (roll / pitch)
| K | P | D | rate PM deg | rate GM dB | rate fc Hz | attitude PM deg |
|---|---|---|---|---|---|---|
| 1.2 | 0.02 | 0.0009 | 53.1 / 56.3 | 9.1 / 9.7 | 8.97 / 8.38 | 58.8 / 57.9 |
| 0.8 | 0.03 | 0.0012 | 55.2 / 58.1 | 9.8 / 10.4 | 8.28 / 7.74 | 62.0 / 61.1 |
| 1 | 0.025 | 0.0009 | 54.7 / 57.4 | 10.0 / 10.6 | 8.01 / 7.49 | 63.6 / 62.7 |
| 1 | 0.02 | 0.0009 | 61.4 / 64.3 | 10.7 / 11.3 | 7.47 / 6.94 | 56.2 / 55.2 |
| 1 | 0.025 | 0.0006 | 54.3 / 56.1 | 11.9 / 12.5 | 6.41 / 6.02 | 68.8 / 67.9 |

## Chosen: K 1, P 0.025, D 0.0009 (I 0.06, MC_ROLL_P 8 unchanged), file `bench/params/quad5in_pid_tuned.params`
Model margins roll / pitch: rate PM 54.7 / 57.4, GM 10.0 / 10.6 dB, fc 8.0 / 7.5 Hz (stock 7.0 / 6.6, +14 %); attitude PM 63.6 / 62.7, fc 1.35 Hz. Predicted measured (model minus bias): PM about 47 / 50, GM about 7.8 / 8.4 dB. Why: more D buys phase, lower P keeps GM, so crossover rises while PM clears the target; K stays 1 so the effective I (K*I) is unchanged and the outer-loop design (att P 8, PID_GAIN_DESIGN.md) still holds. K 1.2 / P 0.02 and K 0.8 / P 0.03 / D 0.0012 have 0.3-1 Hz more bandwidth but only 1-3 deg PM spare, or double the D (gyro noise), and change effective I. Att P stays 8: attitude PM is already 63.

## Reproduce
    python3 indi_flight/bench/pid_outer_model.py --rate-sweep --pm 52 --gm 8.2 --out /tmp/rate_sweep.csv   # defaults = the grid above
    python3 indi_flight/bench/pid_outer_model.py --params indi_flight/bench/params/quad5in_pid_tuned.params   # chosen set, full report

## Fly the 6 rate break-point cells (command only, not run)
Driver reads the gains from env PID_PARAMS (`results/p83a_pid_rate/drive_pid.py`, s333 driver plus the gains file); scorer is the s333 key-1 `g2_rate_cell.py`.

    R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi; P=$R/indi_flight/bench/params/quad5in_pid_tuned.params
    for axis in roll pitch; do for s in 1 2 3; do c=${axis}_800_s$s
      $R/indi_flight/bench/run_wt_control.sh -n p83t_$c -t 300 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e PID_PARAMS=$P -- python3 $R/indi_flight/results/p83a_pid_rate/drive_pid.py 4 $R/build/p83_pid_tuned/$c $s $axis 10 0.003 800
      $R/indi_flight/bench/run_wt_control.sh -n p83tscore_$c -t 600 -- python3 $R/indi_flight/bench/g2_rate_cell.py $R/build/p83_pid_tuned/$c --axis $axis --rate-hz 800 --out-json $R/indi_flight/results/p83a_pid_rate/key1_tuned/$c.json
    done; done

## Unverified
Model bias carried from one seed per axis; D 0.0009 raises gyro-noise/D-term activity (not in the model); `-e PID_PARAMS` pass-through of run_wt_control.sh to the container and the key-1 JSON dir existing are unchecked; the driver sets MC_INDI_EN=1 as in s333 (INDI mode not engaged).

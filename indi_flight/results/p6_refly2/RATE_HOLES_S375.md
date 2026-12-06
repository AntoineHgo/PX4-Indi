# G2.RATE hole check (S375), 15 cells

Rule (precedent: p6_refly_frozen_s337/README.md, lines 99-130):
- RE-FLY if a class missing fraction is over its bound (sim 0.05 %, controller 0.1 %).
- Whole-log single-hole > 10 ms FAIL alone is not a re-fly trigger.
- Holes > 5 ms outside the window: VALID. Holes > 5 ms inside the window: NEEDS LEAVE-OUT CHECK.

Sources per cell (folder `g2rate_<cell>/`): fractions and limits from `hole.json` `classes`; in-window holes from `hole.json` `holes_in_window.events`; window from `key1.json` `window_s` (equal to `hole.json` `holes_in_window.window_s` in all 15 cells); per-topic max from `hole.json` `topics[].max_hole_ms`. Logger fraction is 0 % in all 15 cells (`classes.logger`, limit 0.1 %).

| cell | sim frac (lim 0.05 %) | controller frac (lim 0.1 %) | holes > 5 ms in window (s: ms) | analysis window (s) | holes > 5 ms outside window | verdict |
|---|---|---|---|---|---|---|
| pitch_267hz_s1 | 0.0142 % | 1.2187 % (indi_control_status) | 0 | 76.58-106.58 | NOT FOUND (max 600 ms indi_control_status) | RE-FLY |
| pitch_400hz_s1 | 0.0071 % | 0.5445 % (indi_control_status) | 0 | 76.90-106.90 | NOT FOUND (max 271.25 ms indi_control_status) | RE-FLY |
| pitch_400hz_s2 | 0.0071 % | 0.0000 % | 0 | 76.62-106.62 | none (max 5.0 ms) | VALID |
| pitch_800hz_s1 | 0.0153 % | 0.0224 % | 0 | 76.83-106.83 | none (max 3.75 ms) | VALID |
| pitch_800hz_s2 | 0.0447 % | 0.0601 % | 15: 98.440 10.0; 98.450 10.0; 98.457 12.5 (6 topics); 98.483 6.25; 98.493 6.25; 98.501 6.25 (5 topics) | 76.70-106.70 | NOT FOUND (max 23.75 ms vehicle_local_position_setpoint, excluded topic) | NEEDS LEAVE-OUT CHECK |
| roll_267hz_s1 | 0.0425 % | 0.0235 % | 26: 84.186 6.25; 84.189 6.25; 84.205 6.25; 84.216 6.25; 84.228 10.0; 84.237 10.0; 84.246 10.0; 84.264 11.25; 84.275 10.0; 84.282 11.25; 84.289 8.75; 96.631 6.25; 96.650 6.25 (multi-topic at 84.2-84.3 s) | 77.09-107.09 | NOT FOUND (max 17.5 ms indi_control_status) | NEEDS LEAVE-OUT CHECK |
| roll_400hz_s1 | 0.0071 % | 0.0000 % | 0 | 76.79-106.79 | none (max 5.0 ms) | VALID |
| roll_400hz_s2 | 0.0094 % | 0.7110 % (indi_control_status) | 0 | 76.72-106.72 | NOT FOUND (max 353.75 ms indi_control_status) | RE-FLY |
| roll_800hz_s1 | 0.0271 % | 0.0353 % | 5: 87.573 6.25 (5 topics) | 76.74-106.74 | NOT FOUND (per-topic max 6.25 ms equals the in-window hole; no outside list) | NEEDS LEAVE-OUT CHECK |
| roll_800hz_s2 | 0.0083 % | 0.0281 % | 0 | 76.52-106.52 | none (max 5.0 ms) | VALID |
| yaw_267hz_s1 | 0.0071 % | 1.6405 % (indi_control_status) | 8: 77.483 6.25; 77.501 6.25 (3 topics); 94.485 6.25; 94.504 6.25 (3 topics) | 76.49-106.49 | NOT FOUND (max 803.75 ms indi_control_status) | RE-FLY |
| yaw_400hz_s1 | 0.0233 % | 0.0000 % | 8: 95.326 8.75; 95.336 8.75; 95.345 8.75 (6 topics) | 77.61-107.61 | NOT FOUND (no outside-window list in hole.json) | NEEDS LEAVE-OUT CHECK |
| yaw_400hz_s2 | 0.0071 % | 0.8988 % (indi_control_status) | 0 | 77.25-107.25 | NOT FOUND (max 438.75 ms indi_control_status) | RE-FLY |
| yaw_800hz_s1 | 0.0048 % | 0.0284 % | 0 | 76.35-106.35 | none (max 3.75 ms) | VALID |
| yaw_800hz_s2 | 0.0259 % | 0.0387 % | 0 | 76.98-106.98 | none (max 5.0 ms) | VALID |

Notes:
- RE-FLY (5): pitch_267hz_s1, pitch_400hz_s1, roll_400hz_s2, yaw_267hz_s1, yaw_400hz_s2. All are controller-class fraction over 0.1 %, from indi_control_status gaps.
- Whole-log FAIL cells not re-fly triggers by rule: pitch_800hz_s2 (single-hole > 10 ms), and the RE-FLY cells above.
- For the NEEDS LEAVE-OUT CHECK rows, the outside-window hole list is NOT FOUND in hole.json, so the leave-out check still needs the full gap scan. The "none" entries are based on per-topic max, which is at most 5.0 ms in the VALID cells.
- indi_control_status is not in the `holes_in_window` topic list, so its in-window gaps are not checked here. Irrelevant for the RE-FLY verdicts.
- Not a rule input: `sim-info` topics (`*_groundtruth`) show about 13.3-13.9 % missing on every 800 Hz cell (for example `hole.json` `topics`, pitch_800hz_s2 vehicle_attitude_groundtruth 13.84 %). They are absent from `classes`, and the rule gives no bound. Flagged for the owner, not used.

# XCHECK P7.6 B: chapters 06 and 07 against P6 results

Sources: design/v2_results_inventory.md, results/p6_refly2/SCORES_{RATE,ACCEL,STEP,G4}.md, results/p6_g3_b150/SCORES_P6_G3.md, GATES.md.
Result: no BLOCKER, no wrong number or verdict. Gate count 16 pass / 6 not passed / 1 not tested re-counted from the table: correct.
All rate-table cells (15), accel table cells (7 valid + invalid ranges), step ranges, G3 counts, G4 limits and worst values, G5.2/3/5/7/8/9/11, N1-N5 ranges match.

## Findings
- MAJOR (meaning): ch06 l.81 and ch07 l.~120 state "the rate gain K = 8.5" / "the gain was set to the highest value"; K 8.5 holds for roll and pitch only, yaw flew K_Y = 10 (firmware default). Fixed: qualified to roll/pitch, yaw gain 10 stated in ch06.
- MAJOR (wording vs gate): ch07 G4 "R20 and R4 are the effort ratios, C20 is the chatter measure". GATES.md l.364-366: R20/R4 = RMS rotor-speed ripple above a 20 Hz / 4 Hz low pass (percent of hover speed per the limit column), C20 = same on the motor command (0-1 thrust fraction). Fixed.
- MINOR: ch07 re-arm "first-second quantity": GATES G5.9 = first-second motor command change <= 5 % of full scale. Fixed in section text (table keeps the short form).
- MINOR: ch06 "Yaw has 3 to 6 deg more phase": actual 3.5-5.1 deg. Fixed to "about 3.5 to 5".
- MINOR: ch07 "misses 45 deg by about 13 deg": 45 - (30.51..32.84) = 12.2-14.5 (13.1 vs the valid-cell worst). Fixed to "13 to 14.5" (wording over xy valid cells; all-7 range is 12.2-14.5).
- MINOR: ch07 yaw truth settle 1278.75-2496.25 ms: text did not say it exceeds 1350 ms. Added.

## FLAG resolutions
1. ch06 PM vs K trend: inventory states only that 8.5 is the highest K with PM >= 45 (D-OWNER-K-RESPONSIVE); the direction was not tabulated. Softened to "a higher gain would leave no phase margin to spare"; flag deleted.
2. ch06 PM/DM vs rate: values verified (PM 46.93/46.48/46.24 roll; DM 29.77/26.66/24.04). Text already makes no causal claim and says the cause is open; flag deleted.
3. ch06 xy PM vs overshoot: link is not tested. Reworded to "separate measurements; consistent, but no test links them"; flag deleted.
4. ch07 yaw truth settling: 2496.25 ms > 1350 ms confirmed; gate scores estimated settle (1008.75-1058.75 ms, PASS). Text now states truth exceeds the limit and is not scored; flag deleted.
5. ch07 R20/R4/C20: corrected to GATES.md definitions, limits (hover R20 1/1.5/3 %, R4 3/4/6 %, cruise R20 x1.5 = 1.5/2.25/4.5 %, clip 0/0/0.1 %, C20 0.004/0.006/0.012) verified; flag deleted.
6. ch07 G5.9 first second: unit is percent of full scale (GATES l.402); fixed, flag deleted.
7. Derived G3 counts 102/102/100 of 121: item 2 121-19 = 102, item 4 121-19 = 102, item 5 121-21 = 100; SCORES combined columns agree (102/19, 102/19, 100/21). 73 pass-all, 52 fail >= 1 item, 25+4 early-exit split consistent (150-73-25 = 52). Correct.

## FIGS_S399 text-level items
- PID60 denominators: 60 (SCORES: "60/60 PID60 draws scored", "No PID early exits"). Confirmed.
- Accel cells at 800 Hz: SCORES_ACCEL.md limits line cites "2.5 ms at 800 Hz". True. No figure change needed.

unverified: G5.2 limits (0.3 m z / 0.5 m x overshoot, 4 s) and G5.5 per-trajectory limits (0.5 m, o2 0.5685 m) were taken from the inventory/summary without opening GATES; N3 "tilt <= 50 deg, 1 s" and N4 "ratio <= 1.1" not opened in GATES; PID 33 Hz line 4.96e-4 and probe values taken from inventory only; yaw K_Y 10 taken from the task note, not from a param dump; N4 hole re-fly and G5.9 key 2 stay as inventory "Unverified" items.

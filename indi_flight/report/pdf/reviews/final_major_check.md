# Targeted check of the MAJOR fixes (T-1, T-2, T-3, T-5, T-6, T-7)

Commit f67498da89, read only. No .tex edited, nothing built.

| T-n | Resolved | Evidence (source path and value) | New issue |
|---|---|---|---|
| T-1 | yes | chapters/03_inner_loop.tex:361 now "1 (flown); file holds 0", identical to chapters/A_parameters.tex:29; notes at A:48-51 say all flights except the G6 corner test used 1 and the file holds 0. | none |
| T-2 | yes | Table 6.1 (06_validation.tex:35-39) split into "repeat halted after 25 flights: earlier build (before the repair)" and "repair candidates and last attempt: repaired build; each attempt is described in sec:val_g3". Table 6.4 text at :262 says the repeat flights were made before the injector repair. Line 26 reads "most later ... re-flights". The G6 item 7 / G7 / G8 row is added. | MINOR: the new G6 item 7 / G7 / G8 row says "final configuration and head of the firmware-only branch (G7)". I confirmed G7 against GATES.md:933 (the G7 verdict). I did not check the wording for G6 item 7 and G8 against GATES.md. No development-trail references in the new text. |
| T-3 | yes | 06_validation.tex:425 now "G3 corner K3"; K3 is used at :218, :260, :285. grep finds no C3 left in 06 or 07. | none |
| T-5 | yes | 06:143 and :192 and 07_limits.tex:107 now say 267 Hz, matching 05_analysis (267 Hz) and 03_inner_loop (266.7 Hz). grep finds no 250 Hz left in 06 or 07. | none |
| T-6 | yes | 08_bringup.tex:30 now reads "In an early robustness pre-test with a wider mismatch range than the final campaign ... once the mismatch reached about 60 ms". "In the robustness campaign" is removed and no sign is asserted. Sources: JOURNAL.md:1534 (failing draws +95 / +84 ms), :1545 (limit above about +60 ms), and the wider draw U[-100,+100] ms per JOURNAL.md:1534 (GATES l.289, as quoted there). | none. The sign is still undefined in the text on purpose, which is acceptable. Requirement 4 and check 11 ("within 50 ms") are unchanged and consistent with the final campaign range. |
| T-7 | yes (with a caveat) | indi_report.pdf is tracked and was rewritten in f67498da89 (21:48). `pdfinfo` shows 93 pages, not the 41 of the stale copy. `pdftotext` finds K3 five times. | MINOR: the PDF has 93 pages, but T-7 quoted a 91-page reference build. I did not rebuild, so I cannot confirm that the PDF matches the current sources exactly. The extra pages are probably the later text edits. |

Out-of-scope observation (not checked, not graded): the same commit also changed the loop-timing check 9 in 08_bringup.tex:89 ("800 Hz (roll rate loop, outer loops) and 400 Hz (outer loops, pitch attitude)"). It is not one of the six items, and its source was not verified here.

Verdict: no open BLOCKER/MAJOR (two MINOR notes above, one unverified).

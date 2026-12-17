# APX history v4 (PLAN_V4 task 6)

Added: new section "From the owner review to the final freeze" at the end of
report/pdf_v4/chapters/B_review_changes.tex (existing appendix, existing "Freeze history" list).
Edited: the stale last bullet of "Freeze history" (G2/G4 re-fly on ba446c3a "being re-flown", PLACEHOLDER) now states it was done and superseded.

Sources: design/PR3_REVIEW_CHECK.tsv, design/PR3_FIX_PLAN.md, results/p12_pr3/FREEZE_95a59131.md, FREEZE_84a82071.md,
DECISIONS.md (D-OWNER-Q66, D-AUTO-B-N2DUP, D-OWNER-Q67, D-Q67-IMPL, D-FREEZE-84a82071, D-R3P-PART3), GATES.md (G3 verdict items 2, 5),
results/p12_refly/r3p/R3P_SPOT.md, commit a05f3f1625 message (G5 PASSED on 95a59131).

Placeholders: G2, G4, G5 numbers on 688d81b6: "[R3F: pending]" (no \todo macro in the preamble). C_traceability.tex untouched (rows wait for R3F).
Unverified in text: G2.RATE load-artefact cause (marked). G5 verdict on 95a59131 is cited from a commit message only (marked).
Not read: the C*_IMPL.md files (cited as a group only).

Build: report/pdf_v4/build.sh OK, no new errors or undefined references.

# Fixes for final_fresh_eyes.md

1. FIXED - "owner" voice removed: 01 Sec 1.2 (amended test definition), 06 method 6.1.4 (renamed "Amendments to test definitions"), G1.1, G2 reading, G3 table 6.4 ("Fixed box of 0.8 to 1.2"), tracking paragraph, item 5, G3 verdict, G6, 6.10 list; 07 (G3 intro, excluded corner, untested rows, parameter text); 09 Sec 9.2.
2. FIXED - "freeze/frozen firmware/commits" removed: 01 Sec 1.2 ("final configuration = validated firmware"), 05 intro. Blend-state and frozen-value uses kept (technical terms).
3. FIXED - "route" removed everywhere in ch 1-9 ("Last attempt", "firmware build"); "draw" defined at first use (06 Sec 6.3.1), "draws 0 to 3" now "the first four draws", "Re-fly" now "Repeat". Attempt history added to B.4 turning points (four attempts, one sentence).
4. FIXED - corners renamed K1..K6 (06 test text, Table 6.3 factors, Table 6.4, 6.3 paragraphs; 07 corner K3). Criteria renamed gates G1..G8 in Table 1.1 (header "Gate"), Sec 1.2 key result, Table 9.1, 09 text; "gate G_n = criterion C_n" sentence removed from 01 and 06 intro.
5. FIXED - 01 key result shortened to verdicts plus the two failures; scoring-method detail points to ch 6.
6. FIXED - Table G7 now placed with [!htbp]; in the build it falls under 6.8 (G7). The "Section 6.10" cross reference is the amendments section (kept, now unambiguous because 6.1.4 is retitled).
7. FIXED - "Owner box" replaced; "simulator holes" defined in G1.1; Latin-hypercube explained and "draw" defined in 6.3.1.
8. FIXED - "code diff" -> "verified by comparison with upstream code" (01 Sec 1.2), G7 rows (a), (f), (g): review-item counts and "zero project identifiers" removed ("no project-only code").
9. FIXED - 07 Sec 7.1.1 now states the saturation failure did not depend on the actuator time constant in the range tried, with cross reference to 9.2.
10. FIXED - 01 key result states why G2 passes: the amended definition judges rate and attitude loops on two spot cells plus 24 outer cells; unmeasured axes carried as a limit.
11. FIXED - new Table 6.1 (verdict versus firmware and simulator build) in 06 Sec 6.1.1, using only facts already stated in the chapter.
12. FIXED - Appendix B captions renamed "Standing project decisions" and "Firmware versions used during validation" (B.3, B.4/B.6 list in TOC).
13. FIXED - 09 Sec 9.2 now points to Sec 7.7 (sec:lim_unverified) where the main unverified claims are listed.
14. REJECTED - one negligible overfull box, no undefined references; no visible effect, nothing to fix.

Build (copy in /tmp/indi_pdf_fx, build.sh --no-figs): rc=0, 91 pages, 0 undefined references, 1 overfull box.

Residual grep hits in chapters 1-9 (pdftotext), pattern owner|freeze|frozen|route|amendment|S[0-9]{3}|Q[0-9]{1,2}\b|D-[A-Z]:
- owner, route, S/Q/D ids: none.
- "frozen"/"freeze" (blend frozen, frozen-value detector, telemetry freeze hook, stage hold): technical, OK.
- "feed-forward" matches "D-F" case-insensitively: false positive.
- "amendment/amended" (6.1.4, 6.10 "Amendments to the tests after the first run", G2/G3 table notes): legitimate test-definition term, OK.

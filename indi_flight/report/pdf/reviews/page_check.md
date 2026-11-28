# Page check of indi_report.pdf

Build: latexmk -lualatex -outdir=/tmp/indi_pdf_page main.tex (in-repo build/ untouched, figure step skipped). Succeeded, 93 pages. New PDF copied to indi_report.pdf.

Warnings before: 1 "Float too large" (16.56 pt), 1 Overfull hbox (1.25 pt). After: 0 Overfull, 0 Float too large, 0 undefined references, 0 "??" in the text.

Pages checked: 1 to 93 (all, via 8-page contact sheets rendered at 40 dpi).

## Defects
1. Float too large by 16.56 pt, reported "on input line 196", which is the end of chapters/02_background.tex (Table 2.2, Notation; the brief pointed at B_traceability.tex). Fixed: yes. Converted the tabularx float to a longtable (small, first column 5.2 cm, repeated header and foot). Wording unchanged. The table now breaks across two pages (9 and 10).
2. Overfull hbox 1.25 pt in Table B.1 (code map, chapters/B_traceability.tex, line 53, the sim_scenario_player path). Fixed: yes. Converted to a longtable, first column widened from 5.2 cm to 5.6 cm. The table now breaks across two pages (74, 75).
3. preamble.tex: added the longtable package.

## Remaining, not fixed (cosmetic, not defects of overflow)
- Several pages are half empty because floats move to the next page (for example 7, 12, 31, 52, 53, 77, 79). Not changed.
- No text in margins, no overlapping figures, no missing figures, no broken references seen at 40 dpi.

Verdict: no clear layout defects remain; both known warnings are gone.

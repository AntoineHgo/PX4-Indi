# INDI report v2 (PDF)

Build with one command from any directory:

    indi_flight/report/pdf_v2/build.sh

Result: `indi_flight/report/pdf_v2/indi_report_v2.pdf` (intermediates in `build/`, git-ignored).
Same toolchain as v1: `lualatex` and `latexmk`; no figure step yet.

## Rule

Every number in this report must trace to `indi_flight/design/v2_results_inventory.md` or a P6 results file.
v1 (`indi_flight/report/pdf/`) is history only and frozen: do not copy its numbers.

## Chapters

00 executive summary, 01 introduction and goals, 02 background, 03 system architecture (INDI as its own flight mode),
04 inner loop, 05 outer loop, 06 analysis, 07 validation method and results (G2-G5 retest), 08 limits,
09 hardware bring-up, 10 conclusion and outlook.
Appendices: A parameters, B owner code review and architecture change from v1, C traceability.

## Diagrams and figures

`preamble.tex` is a copy of v1 with new title metadata. `diagrams/` and `figures/` here are empty; no v1 diagram or figure
is referenced or copied yet. Copy a v1 file here only when v2 changes it; missing files print a framed placeholder.

Data figures are regenerated with `indi_flight/bench/report_figs_v2/make_all.sh` (runs the parser self-test, then the scripts; reads only committed result tables under `indi_flight/results/`, writes `figures/*.pdf`). TikZ diagrams in `diagrams/` build with the document.

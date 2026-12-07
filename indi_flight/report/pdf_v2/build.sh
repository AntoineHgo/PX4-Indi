#!/usr/bin/env bash
# Build the INDI report v2: latexmk (lualatex), then copy the PDF.
# Usage: build.sh
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"      # indi_flight/report/pdf_v2
mkdir -p "$here/build/chapters"
cd "$here"
latexmk -lualatex -interaction=nonstopmode -halt-on-error -outdir=build main.tex
cp "$here/build/main.pdf" "$here/indi_report_v2.pdf"
echo "== done: $here/indi_report_v2.pdf =="

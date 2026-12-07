#!/usr/bin/env bash
# Regenerate the v2 report figures into indi_flight/report/pdf_v2/figures/ from committed result tables.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
python3 -m pytest -q tests 2>/dev/null || python3 tests/test_parse.py
for f in fig_g2_margins fig_g3_b150 fig_g4_profiles; do python3 "$f.py"; done

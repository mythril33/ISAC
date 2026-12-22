#!/usr/bin/env bash
# Build paper.pdf: pandoc -> one self-contained HTML file -> PDF with headless Chromium.
# Needs pandoc (3.x) and Node with Playwright; no LaTeX. Math is rendered as MathML by the browser.
# paper.md is generated first by scripts/c3_paper.py from the section files and results/c3/summary.json.
#   uv run python scripts/c3_paper.py && docs/c3/paper/build.sh
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
pandoc paper.md -f markdown -t html5 --standalone --mathml --citeproc --bibliography refs.bib \
  --number-sections --resource-path ".:../../../results/c3" --embed-resources --css paper.css \
  --metadata link-citations=true -o paper.html
node topdf.js paper.html paper.pdf

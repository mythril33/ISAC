#!/usr/bin/env bash
# Build paper.pdf from paper.md: pandoc -> one self-contained HTML file -> PDF with headless Chromium.
# Needs pandoc (3.x) and Node with Playwright; no LaTeX. Math is rendered as MathML by the browser.
#   docs/c3/paper/build.sh            # writes paper.html and paper.pdf next to paper.md
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
pandoc paper.md -f markdown -t html5 --standalone --mathml --citeproc --bibliography refs.bib \
  --resource-path ".:../../../results/c3" --embed-resources --css paper.css \
  --metadata link-citations=true -o paper.html
node topdf.js paper.html paper.pdf

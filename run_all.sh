#!/usr/bin/env bash
# Regenerates every result and figure from scratch (about a minute).
set -euo pipefail
cd "$(dirname "$0")"
python3 src/simulation.py > /dev/null
python3 src/fig_conceptual.py
python3 src/fig_results.py
echo "Done. See results/ and figures/."

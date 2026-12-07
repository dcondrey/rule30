#!/bin/bash
# Final encoding checks: widths 2..14 for one update and width-8 orbits (encoding_checks.json),
# then width-10 orbits for 30 blocks (logs/orbit10/encoding_checks.json).
cd "$(dirname "$0")"
uv run --offline --no-project python check_encoding.py 14 8 40 > logs/check_encoding.log 2>&1
mkdir -p logs/orbit10
(cd logs/orbit10 && uv run --offline --no-project python ../../check_encoding.py 4 10 30 > ../check_encoding_orbit10.log 2>&1)
echo done > logs/checks.done

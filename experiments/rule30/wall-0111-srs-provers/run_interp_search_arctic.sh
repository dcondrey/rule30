#!/bin/bash
# Remaining arctic searches; the natural searches from dimension 2 up were stopped after dim 2 returned unknown.
cd "$(dirname "$0")"
while kill -0 "$1" 2>/dev/null; do sleep 30; done
for a in "arctic 3 4" "arctic 4 3"; do
  uv run --offline --no-project --with z3-solver python interp_search.py $a 3600 >> logs/interp_search.jsonl 2>> logs/interp_search.err
done

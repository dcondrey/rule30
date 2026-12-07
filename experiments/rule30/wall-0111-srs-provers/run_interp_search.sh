#!/bin/bash
# Bounded z3 searches for natural and arctic matrix interpretations of the full system.
cd "$(dirname "$0")"
for a in "natural 1 15" "arctic 1 15" "natural 2 7" "arctic 2 7" "natural 3 3" "arctic 3 4" "natural 4 2" "arctic 4 3"; do
  uv run --offline --no-project --with z3-solver python interp_search.py $a 3600 >> logs/interp_search.jsonl 2>> logs/interp_search.err
done

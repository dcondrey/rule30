#!/bin/zsh
# rank-search sweep; each run under its own timeout
cd "$(dirname "$0")"
for spec in "011 2 4" "001 2 3" "001 2 4" "011 3 3" "001 3 3" "011 2 5" "011 3 4" "001 2 5" "011 4 3" "001 3 4" "001 4 3" "011 4 4"; do
  for cls in nonneg signed; do
    echo "=== $spec $cls $(date +%H:%M:%S)"
    PYTHONDONTWRITEBYTECODE=1 timeout 900 uv run --no-project python rank_search.py ${=spec} $cls 2>&1 | grep -E '^\{"schedule|stall|wrote|Error|error' | cut -c1-700
    echo "exit ${pipestatus[1]}"
  done
done

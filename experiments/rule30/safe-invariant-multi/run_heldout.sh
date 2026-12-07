#!/bin/bash
# Held-out test of the combined certificate: T sets built from the S24 misses at width W_build,
# every seed of width W_test rerun. argv order: word W_build W_test mode.
cd "$(dirname "$0")"
for w in 0011 0001; do
  for a in "14 16 min" "14 16 w36" "14 18 min" "14 18 w36" "16 18 min" "16 18 w36"; do
    set -- $a
    echo "== $w build$1 test$2 $3"
    /usr/bin/time uv run python combined_certificate.py $w $1 $2 $3 2>&1 | grep -v "^{'L'\|^window36"
  done
done

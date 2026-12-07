#!/bin/bash
# 0111 census widths 20..28 at T=3000, each width split into 8 lane ranges run in parallel.
cd "$(dirname "$0")"
for W in 20 21 22 23 24 25 26 27 28; do
  total=$(( (1 << W) / 64 )); step=$(( total / 8 ))
  for k in 0 1 2 3 4 5 6 7; do
    lo=$(( k * step )); hi=$(( (k + 1) * step ))
    uv run python census_part.py 0111 $W $lo $hi 3000 parts/0111_W${W}_$k.json > parts/0111_W${W}_$k.log 2>&1 &
  done
  wait
  uv run python merge_parts.py 0111 $W >> census_0111_parts.log 2>&1
done
echo DONE >> census_0111_parts.log

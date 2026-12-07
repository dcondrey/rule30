#!/bin/sh
# All N = 1e9 runs (k = 2): c, Bernoulli seeds 1..20, Champernowne. Single core.
set -e
W=../../attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin
for s in c champ $(seq -f 'bern:%g' 1 20); do
  ./decim_collide "$s" 1000000000 2 $W > "runs/$(echo $s | tr : _)_N2_k2.jsonl"
done
echo done

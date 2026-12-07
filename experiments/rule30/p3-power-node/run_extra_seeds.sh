#!/bin/sh
# Fifteen more Bernoulli seeds (6..20) at N = 33,464,991 and 1e9, k = 2. Single core.
set -e
W=../../attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin
for i in $(seq 6 20); do
  ./decim_collide "bern:$i" 33464991 2 $W > "runs/bern_${i}_N1_k2.jsonl"
  ./decim_collide "bern:$i" 1000000000 2 $W > "runs/bern_${i}_N2_k2.jsonl"
done
echo done

#!/bin/sh
# Part A runs. Single core, sequential. Output: runs/*.jsonl
set -e
W=../../attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin
N1=33464991
N2=1000000000
mkdir -p runs
for s in c bern:1 bern:2 bern:3 bern:4 bern:5 tm champ rule90 rule150 rule210 dlog dpow:3 dpow:4 ebit; do
  for k in 2 6 10; do
    ./decim_collide "$s" $N1 $k $W > "runs/$(echo $s | tr : _)_N1_k$k.jsonl"
  done
done
for s in c bern:1 bern:2 bern:3 bern:4 bern:5 champ; do  # superseded by run_n2.sh (20 seeds, sub-bucket boundary fix)
  ./decim_collide "$s" $N2 2 $W > "runs/$(echo $s | tr : _)_N2_k2.jsonl"
done
echo done

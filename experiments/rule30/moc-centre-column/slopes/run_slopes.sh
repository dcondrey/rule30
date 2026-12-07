#!/bin/bash
# T in 2^14 2^16 2^18 2^20; Q=64; M per line, and per block-shuffled line (blocks of 256 bits)
cd "$(dirname "$0")"
D=${SLOPE_DIR:-<scratch>
mkdir -p "$D" results
for k in 14 16 18 20; do
  T=$((1<<k)); mkdir -p "$D/$k"
  ./slopes $T 64 "$D/$k"
  seq 0 128 | xargs -P 8 -I{} sh -c "echo {} \$(../moc file $D/$k/s_{}.bin $T | tail -1 | cut -d' ' -f2) \$(../moc shuf $D/$k/s_{}.bin $T | tail -1 | cut -d' ' -f2)" | sort -n > results/M_$k.txt
done
echo finished > results/DONE

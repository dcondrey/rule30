#!/bin/bash
cd "$(dirname "$0")"
D=<scratch>
for k in 22; do
  seq 0 128 | xargs -P 5 -I{} ./mline.sh $D $k {} | sort -n > results/M_$k.txt
  seq 0 128 | xargs -P 5 -I{} ./mperm.sh $D $k {} | sort -n > results/Mperm_$k.txt
  echo done $k > results/DONE_$k
done

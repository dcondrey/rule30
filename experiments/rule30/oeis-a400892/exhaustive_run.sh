#!/bin/bash
# usage: exhaustive_run.sh n_min n_max [parts]   -> prints "n count" for each n, from the bitmaps of exhaustive.c
set -euo pipefail
cd "$(dirname "$0")"
cc -O3 -march=native -o exhaustive exhaustive.c
parts=${3:-10}
D=$(mktemp -d)
for n in $(seq "$1" "$2"); do
  for p in $(seq 0 $((parts-1))); do ./exhaustive "$n" "$p" "$parts" "$D/bm_${n}_$p.bin" & done
  wait
  python3 -I -c "
import sys,glob
n=$n; acc=None
for f in sorted(glob.glob('$D/bm_${n}_*.bin')):
    b=int.from_bytes(open(f,'rb').read(),'little'); acc=b if acc is None else acc|b
print(n, bin(acc).count('1'))"
  rm -f "$D"/bm_${n}_*.bin
done
rmdir "$D"

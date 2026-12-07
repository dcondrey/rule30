#!/bin/bash
# Extend the exact period-two response language (phase 0) from n = 64 to NMAX with 22 subtree workers, then merge.
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
N=${NMAX:-70}; K=22; U="uv run --no-project --with python-sat --with numpy python -B"
for i in $(seq 0 $((K-1))); do
  [ -f logs/response_language_sat_n${N}_part${i}of${K}.json ] || $U response_language_sat_split.py worker $N 64 $i $K 0 > logs/lang_w$i.log 2>&1 &
done
wait
$U response_language_sat_split.py merge $N 64 $K 0 > logs/lang_merge_$N.log 2>&1 && touch LANG_DONE_$N

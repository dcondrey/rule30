#!/bin/bash
# Continuation queue (periods 17 and 18 by default): Rule 30 sweep, Rule 210 control, certification. Resumable per stage via DONE markers.
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
W=${WORKERS:-20}
U="uv run --no-project --with python-sat --with numpy python -B"
for P in ${PERIODS:-17 18}; do
  [ -f done-sweep-r30-$P ] || { rm -f cones-r30-$P.jsonl; $U sweep.py 30 200 $W cones-r30-$P.json $P > cones-r30-$P.log 2>&1 && touch done-sweep-r30-$P; }
  [ -f done-sweep-r210-$P ] || { rm -f cones-r210-$P.jsonl; $U sweep.py 210 200 $W cones-r210-$P.json $P > cones-r210-$P.log 2>&1 && touch done-sweep-r210-$P; }
  [ -f done-cert-$P ] || { $U certify_words.py $W cones-r30-$P.json certify-$P.json > certify-$P.log 2>&1 && touch done-cert-$P; }
done
touch DONE2

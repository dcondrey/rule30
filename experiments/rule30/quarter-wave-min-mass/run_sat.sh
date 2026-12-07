#!/bin/zsh
# Runs sat_min_mass.py for n=1,5,...; per-n timeout $2 seconds; stops after two timeouts.
out=sat-results.jsonl; fails=0
for ((n=1; n<=$1; n+=4)); do
  if timeout $2 uv run --no-project python sat_min_mass.py $n 1 >> $out; then :; else
    echo "{\"n\": $n, \"timeout_seconds\": $2}" >> $out; fails=$((fails+1)); [[ $fails -ge 2 ]] && break
  fi
done

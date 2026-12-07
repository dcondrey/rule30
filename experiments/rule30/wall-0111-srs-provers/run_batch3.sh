#!/bin/bash
# Batch 3: matchbox with its non-termination lanes removed (strategies/c3_nonohs.strat), 4 h, after the
# MnM 4 h run has released its memory. Both competition-strategy matchbox runs ran out of heap in the
# non-termination search; the no-loop argument of RESULTS.md section 5 makes that search futile here.
cd "$(dirname "$0")"
until [ -f logs/full4h_mnm.log ] && grep -q '^# exit' logs/full4h_mnm.log; do sleep 60; done
prob=$(readlink -f srs/wall0111_rule30.ari); dir=$(pwd); log=logs/full4h_matchbox_nonohs.log; t=14400
img=jwaldmann/termcomp2026-mbox:27-06-2026.c3
{
  echo "# tool=matchbox strategy=strategies/c3_nonohs.strat sha256=$(sha256sum strategies/c3_nonohs.strat | cut -d' ' -f1) image=$img digest=$(nerdctl image inspect "$img" --format '{{index .RepoDigests 0}}')"
  echo "# problem=$prob sha256=$(sha256sum "$prob" | cut -d' ' -f1) timeout=$t"
  echo "# start=$(date -u +%FT%TZ)"
} > $log
start=$(date +%s); name="srs-matchbox-nonohs-$start"
timeout --kill-after=30 $((t + 120)) nerdctl run --rm --name "$name" --cpus 4 --memory 16g --entrypoint "" -v "$dir:$dir" -w "$dir" "$img" \
  /app/pure-matchbox +RTS -N4 -M12G -RTS -S "$dir/strategies/c3_nonohs.strat" --print-proof --print-lanes --print-stats --category SRS_Relative --timeout "$t" "$prob" >> $log 2>&1
rc=$?
nerdctl rm -f "$name" > /dev/null 2>&1
echo "# exit=$rc wall_seconds=$(( $(date +%s) - start )) end=$(date -u +%FT%TZ)" >> $log

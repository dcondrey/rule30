#!/bin/bash
# Every 30 s, record the cumulative CPU time (cgroup cpu.stat usage_usec) of each running prover container.
# The last sample per container name bounds the CPU time that run received.
cd "$(dirname "$0")"
base=/sys/fs/cgroup/user.slice/user-501.slice/user@501.service/user.slice
while true; do
  nerdctl ps --no-trunc --format '{{.ID}} {{.Names}}' | while read -r id name; do
    f=$base/nerdctl-$id.scope/cpu.stat
    [ -f "$f" ] && echo "$(date -u +%FT%TZ) $name $(awk '/^usage_usec/{print $2}' "$f")"
  done >> logs/cpu_samples.txt
  sleep 30
done

#!/bin/zsh
# Parallel driver for census_scale.py: P parts per width, then merge.  Usage: census_drive.sh P
set -u
P=${1:-6}
cd "$(dirname "$0")"
run() {  # W M
  local W=$1 M=$2
  for i in $(seq 0 $((P-1))); do
    uv run --no-project --with numpy python census_scale.py "$W" "$M" "$i" "$P" > "census_scale_w${W}_M${M}_part${i}.log" 2>&1 &
  done
  wait
  uv run --no-project --with numpy python census_scale.py "$W" "$M" merge "$P" > "census_scale_w${W}_M${M}.log" 2>&1
  echo "merge rc=$?" >> "census_scale_w${W}_M${M}.log"
  rm -f census_scale_w${W}_M${M}_part*.npy
}
# validation: width 16 must reproduce max Z 26, distinct 31779, tail 17
run 16 4096
grep -q "max Z 26 " census_scale_w16_M4096.log && grep -q "distinct traces 31779" census_scale_w16_M4096.log && grep -q "max tail run 17" census_scale_w16_M4096.log || { echo "VALIDATION FAILED" >> census_drive.log; exit 1; }
echo "validation PASS $(date)" >> census_drive.log
for spec in "22 4096" "24 4096" "26 4096" "28 4096" "30 1024"; do
  set -- ${=spec}
  echo "start W=$1 M=$2 $(date)" >> census_drive.log
  run "$1" "$2"
  echo "done  W=$1 M=$2 $(date): $(tail -3 census_scale_w$1_M$2.log | head -1 | cut -c1-200)" >> census_drive.log
done

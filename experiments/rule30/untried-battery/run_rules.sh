#!/bin/bash
cd "$(dirname "$0")"
D=<scratch>
mkdir -p "$D" out/rules
one() { R=$1; mkdir -p "$D/$R"; ./slopes_rule 262144 32 $R "$D/$R"
  for j in $(seq 0 64); do
    m=$(perl -e 'alarm 90; exec @ARGV' ./moc file "$D/$R/s_$j.bin" 262144 2>/dev/null | tail -1 | cut -d' ' -f2); echo "$j ${m:-TIMEOUT}"
  done > out/rules/M_$R.txt; }
export -f one; export D
printf '%s\n' 30 86 135 149 45 75 89 101 90 150 110 22 | xargs -P 5 -I{} bash -c 'one {}'
echo finished > out/rules/DONE

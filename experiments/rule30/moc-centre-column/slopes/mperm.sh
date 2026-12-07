#!/bin/bash
D=$1; k=$2; j=$3; T=$((1<<k)); here="$(cd "$(dirname "$0")" && pwd)"
a=$(perl -e 'alarm 150; exec @ARGV' "$here/../moc" perm "$D/$k/s_$j.bin" $T 2>/dev/null | tail -1 | cut -d' ' -f2)
echo "$j ${a:-TIMEOUT}"

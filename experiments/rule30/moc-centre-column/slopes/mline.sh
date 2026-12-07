#!/bin/bash
# usage: mline.sh DIR K J ; prints "J M Mshuf"; a run longer than 150 s prints TIMEOUT (quadratic suffix-link walks occur on near-periodic lines)
D=$1; k=$2; j=$3; T=$((1<<k)); here="$(cd "$(dirname "$0")" && pwd)"
a=$(perl -e 'alarm 150; exec @ARGV' "$here/../moc" file "$D/$k/s_$j.bin" $T 2>/dev/null | tail -1 | cut -d' ' -f2)
b=$(perl -e 'alarm 150; exec @ARGV' "$here/../moc" shuf "$D/$k/s_$j.bin" $T 2>/dev/null | tail -1 | cut -d' ' -f2)
echo "$j ${a:-TIMEOUT} ${b:-TIMEOUT}"

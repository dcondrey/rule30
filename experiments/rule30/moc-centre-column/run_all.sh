#!/bin/bash
# order: controls, data, null
cd "$(dirname "$0")"
./moc file <scratch> 134217728 > out/centre_2e27.txt
./moc shuf <scratch> 134217728 > out/shuf_2e27.txt
./moc tm 1048576 > out/tm_2e20.txt
seq 1 1000 | xargs -P 6 -I{} sh -c './moc rand {} 1048576 > out/null20_{}.txt'
seq 2001 2100 | xargs -P 3 -I{} sh -c './moc rand {} 16777216 > out/null24_{}.txt'
for i in 3001 3002 3003 3004 3005 3006 3007 3008 3009 3010; do ./moc rand $i 134217728 > out/null27_$i.txt; done
echo finished > out/DONE

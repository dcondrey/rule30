#!/bin/bash
cd "$(dirname "$0")"
D=<scratch>
# wait until the last line file is written (slopes writes all files at the end)
until [ -s $D/24/s_128.bin ] && [ $(stat -f %z $D/24/s_128.bin) -eq 2097152 ]; do sleep 20; done
sleep 5
seq 1 127 | xargs -P 6 -I{} ./mline.sh $D 24 {} | sort -n > results/M_24.txt
seq 1 127 | xargs -P 6 -I{} ./mperm.sh $D 24 {} | sort -n > results/Mperm_24.txt
echo done 24 > results/DONE_24

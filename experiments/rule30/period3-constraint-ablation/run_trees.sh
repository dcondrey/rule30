#!/bin/bash
# Tree censuses of each relaxation (2 jobs at a time). Binary: cc -O2 -o $A ablate.c
A=${ABL:-./abl}   # build: cc -O2 -o abl ablate.c
cd "$(dirname "$0")"
run() { tag=$1; shift; /usr/bin/time -p $A "$@" > tree-$tag.txt 2> tree-$tag.time; }
(run full-K20 30 011 7 3 tree 20 700; run rule210-K20 210 011 7 3 tree 20 700; run rule226-K20 226 011 7 3 tree 20 700;
 run p1only-K14 30 011 18 4 tree 14 700; run 001-K12 30 001 7 3 tree 12 700; run 010-K12 30 010 7 3 tree 12 700 ) &
(run p2only-K14 30 011 36 4 tree 14 700; run guard0only-K11 30 011 6 4 tree 11 700; run guard1only-K11 30 011 48 4 tree 11 700;
 run b0p1-K10 30 011 2 4 tree 10 700; run b0p2-K10 30 011 4 4 tree 10 700; run b1p1-K10 30 011 16 4 tree 10 700; run b1p2-K10 30 011 32 4 tree 10 700) &
wait

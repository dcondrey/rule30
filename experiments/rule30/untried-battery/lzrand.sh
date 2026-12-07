#!/bin/bash
cd "$(dirname "$0")"; ./lz rand $1 16777216 > out/lz_null_$1.txt

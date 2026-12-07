#!/bin/sh
# Kernel-closure runs at L=4; two at a time.
cd "$(dirname "$0")"
run() { ( time ./m3_kernel_closure "m2_data/$1.bin" > "m3_$1.log" ) 2> "m3_$1.time"; }
run rule30_L4_T8192 & run random_null_L4_T4096 & wait
run rule30_L4_T16384 & run newton2_L4_T4096 & wait
run newton2_L4_T8192 & run random_null_L4_T8192 & wait

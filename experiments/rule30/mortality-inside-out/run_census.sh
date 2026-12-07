#!/bin/bash
cd "$(dirname "$0")"
run() { uv run --offline --no-project --with numpy python class_census.py "$1" "$2" "$3" 4 > "class_census_$1@$2.log" 2>&1; }
run 01 0 40 & run 01 1 40 & run 011 0 40 & run 011 1 40 & run 011 2 40 & run 0111 0 44 & run 001 0 30 &
wait; echo all done

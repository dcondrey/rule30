#!/bin/bash
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
while pgrep -f "[s]ustain_sat.py" > /dev/null; do sleep 30; done
cp ../finite-row-sustain/generated/allwords.out allwords_first_pass.out
uv run --no-project --with python-sat --with numpy python -B sustain_ext.py allwords_first_pass.out 70 100 8.5 22 ext_results.jsonl > ext.log 2>&1
touch EXT_DONE

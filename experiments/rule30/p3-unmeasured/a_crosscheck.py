"""Gate 2 for part (a): the C stepper agrees with Python k_digits.

Runs `a_kstep 8 16 65536` (dump mode, 32 digits) and compares every residue
against iterated `p3_itinerary_conjugacy.k_digits`. Run with `python -B`.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from p3_itinerary_conjugacy import k_digits  # noqa: E402


def decode(hexstr, digits):
    out = []
    for i in range(0, len(hexstr), 2):
        b = int(hexstr[i:i+2], 16)
        out.extend((b >> (2*j)) & 3 for j in range(4))
    return out[:digits]


def main():
    binary, steps, nbytes = sys.argv[1], 65536, 8
    proc = subprocess.run([binary, str(nbytes), '16', str(steps)], capture_output=True,
                          text=True, check=True, timeout=600)
    lines = proc.stdout.splitlines()
    assert len(lines) == steps, len(lines)
    cur = [0]*(4*nbytes)
    for t, line in enumerate(lines, 1):
        rec = json.loads(line)
        cur, _ = k_digits(cur)
        assert rec['t'] == t and decode(rec['residue'], 4*nbytes) == cur, t
    result = {'gate': 'C stepper equals k_digits', 'steps': steps, 'digits': 4*nbytes,
              'status': 'PASS'}
    (HERE / 'a_crosscheck.json').write_text(json.dumps(result, indent=1)+'\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()

"""Summarise ancestry_runs logs: where Z(r,s) meets the radius-(r+s) bound, and Z(r,s)-r by s window."""
import re
import sys

for fn in sys.argv[1:]:
    for line in open(fn):
        if ' s:Z' not in line:
            continue
        r = int(re.match(r'r=(\d+)', line).group(1))
        pts = [tuple(map(int, m)) for m in re.findall(r' (\d+):(\d+)/(\d+)', line)]
        att = [s for s, z, b in pts if z == b]
        win = []
        for lo, hi in [(3, 7), (8, 15), (16, 31), (32, 63), (64, 127), (128, 199)]:
            win.append(max(z for s, z, b in pts if lo <= s <= hi) - r)
        print(f"r={r:2d} bound attained at s={att}  max Z(r,s)-r over s in [3,7],[8,15],[16,31],[32,63],[64,127],[128,199]: {win}")

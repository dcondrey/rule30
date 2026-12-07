#!/usr/bin/env python3
"""Which centre-column tail periods do finite rows realise under each rule?

Every row supported in cells -W..W, W <= max_width, is run for ``steps``
steps; the last ``tail`` centre bits are tested for the least period <= 8.
Writes ``ca-period-census.json``.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rule210_control import ca_step_int  # noqa: E402

MAX_PERIOD = 8


def tail_period(rule_number, bits, width, steps, tail):
    offset = steps + width + 2
    x = bits << (offset - width)
    mask = (1 << (2 * offset + 1)) - 1
    col = []
    for _ in range(steps):
        col.append((x >> offset) & 1)
        x = ca_step_int(rule_number, x) & mask
    t = col[-tail:]
    for per in range(1, MAX_PERIOD + 1):
        if all(t[i] == t[i + per] for i in range(len(t) - per)):
            return per, "".join(map(str, t[-per:]))
    return None, None


def main():
    max_width = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    steps, tail = 300, 150
    out = {"max_width": max_width, "steps": steps, "tail": tail, "max_period": MAX_PERIOD, "rules": {}}
    t0 = time.time()
    for rule_number in (30, 210, 90, 150):
        counts = Counter()
        witnesses = {}
        for width in range(max_width + 1):
            for bits in range(1 << (2 * width + 1)):
                if width and not (bits >> (2 * width)) & 1 and not bits & 1:
                    continue
                per, word = tail_period(rule_number, bits, width, steps, tail)
                key = f"{per}:{word}" if per else "none"
                counts[key] += 1
                if key not in witnesses:
                    witnesses[key] = {"width": width, "bits": bits}
            print(rule_number, width, dict(counts), round(time.time() - t0), flush=True)
        out["rules"][str(rule_number)] = {"counts": dict(counts), "witnesses": witnesses}
    out["wall_seconds"] = round(time.time() - t0, 1)
    (HERE / "ca-period-census.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()

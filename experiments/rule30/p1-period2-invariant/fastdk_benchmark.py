#!/usr/bin/env python3
"""Time-only benchmark of fastdk_core.d_k_table_fast at increasing n
(fast method only, no brute-force comparison -- brute force is
intractable at these n). Used to decide how far we can push n within
the available runtime budget. Prints incrementally (flush=True) so it
can be tailed while running in the background.
"""
from __future__ import annotations

import sys
import time

from fastdk_core import d_k_table_fast


def main():
    ns = [int(x) for x in sys.argv[1:]] or [18, 20, 22, 24, 26, 28, 30]
    for n in ns:
        for tail in (2, 3):
            t0 = time.perf_counter()
            table, rows, max_survival = d_k_table_fast(n, tail, 0)
            dt = time.perf_counter() - t0
            k_star = next((k for k, f, d in table if d < f), None)
            gamma = rows - max_survival
            print(
                f"n={n:3d} c={tail} r=0  time={dt:8.2f}s  k_star={k_star}  "
                f"max_survival={max_survival}  rows={rows}  gamma={gamma}",
                flush=True,
            )


if __name__ == "__main__":
    main()

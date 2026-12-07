"""NIST SP 800-22 block protocol at 10^9 bits, K = 100,000 blocks of 10^4.

Registered as Test E in PREREGISTRATION-billion-scale-battery.md DEVIATIONS D5.

The subtests and the meta-scoring are IMPORTED from the a18 arm's
`test3_nist.py`, not reimplemented: same `all_subtests`, same `meta`, same ten
p-value streams, same seven documented omissions. Only the depth changes, from
`K = 100` blocks over `10^6` bits to `K = 100,000` over `10^9`.

That is where the power comes from. NIST scores the pass proportion against
`1 - alpha +/- 3 sqrt(alpha(1-alpha)/K)`, which tightens as `sqrt(K)`:

    K = 100      ->  [0.9602, 1.0198]      (a18)
    K = 100,000  ->  [0.98906, 0.99094]    (here, 22x narrower)

`meta()` computes that interval from `K` itself, so the tightening needs no
change to the imported code and cannot be got wrong here.

    uv run python billion_nist_block.py <bits.bin> <N> <label> <outdir> [--blocks M]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

A18 = (pathlib.Path(__file__).resolve().parents[1]
       / "attack-series/frontier_attack/a18_cryptanalysis")
sys.path.insert(0, str(A18))

from test3_nist import NOT_IMPLEMENTED, STREAMS, all_subtests, meta  # noqa: E402

BLOCK = 10_000
_BITS: np.ndarray | None = None


def _init(path: str, n: int) -> None:
    global _BITS
    raw = np.fromfile(path, dtype=np.uint8, count=(n + 7) // 8)
    _BITS = np.unpackbits(raw, bitorder="little")[:n]


def _score(args: tuple[int, int]) -> list:
    lo, hi = args
    out = []
    for s in range(lo, hi):
        b = _BITS[s * BLOCK:(s + 1) * BLOCK]
        r = all_subtests(b)
        out.append([r[k] for k in STREAMS])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("bits")
    ap.add_argument("n", type=int)
    ap.add_argument("label")
    ap.add_argument("outdir")
    ap.add_argument("--blocks", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()

    n = a.n
    nblocks = a.blocks or n // BLOCK
    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    chunks = [(i, min(i + 200, nblocks)) for i in range(0, nblocks, 200)]
    rows: list[list] = []
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init,
                             initargs=(a.bits, nblocks * BLOCK)) as ex:
        for k, part in enumerate(ex.map(_score, chunks)):
            rows.extend(part)
            if (k + 1) % 50 == 0:
                done = len(rows)
                print(f"[{a.label}] {done}/{nblocks} blocks ({time.time() - t0:.0f}s)", flush=True)

    arr = list(zip(*rows))
    per_stream = {name: meta(list(vals)) for name, vals in zip(STREAMS, arr)}

    out = {
        "schema": "rule30.billion-nist-block.v1",
        "preregistration": "PREREGISTRATION-billion-scale-battery.md (DEVIATIONS D5, Test E)",
        "label": a.label, "source": a.bits, "N": nblocks * BLOCK,
        "block_bits": BLOCK, "K": nblocks,
        "imported_from": "a18_cryptanalysis/test3_nist.py (all_subtests, meta, STREAMS)",
        "per_stream": per_stream,
        "not_implemented": NOT_IMPLEMENTED,
        "summary": {
            "streams_failing_pass_proportion":
                [s for s, v in per_stream.items() if not v["proportion_ok"]],
            "streams_failing_uniformity_P_T":
                [s for s, v in per_stream.items() if not v["P_T_ok"]],
        },
        "seconds": time.time() - t0,
    }
    (outdir / f"{a.label}_nist.json").write_text(json.dumps(out, indent=2) + "\n")
    bad_p = out["summary"]["streams_failing_pass_proportion"]
    bad_u = out["summary"]["streams_failing_uniformity_P_T"]
    print(f"[{a.label}] K={nblocks} interval={per_stream['monobit']['nist_interval']} "
          f"prop_fail={bad_p} unif_fail={bad_u} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()

"""Adversarial sampling for crossing relay restorations after a forced +2 step."""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import random

from defect_interactions import capture
from defect_rank import inverse_prefix


HERE = Path(__file__).resolve().parent


def forced_prefixes() -> tuple[int, ...]:
    return tuple(source >> 7 for source in inverse_prefix(2 + 256 + 32768, 21)
                 if source & 127 == 2 and source >> 7 & 127 != 2)


def search_batch(job: tuple[int, int, int]) -> dict:
    batch, draws, limit = job
    prefixes = forced_prefixes()
    widths = (16, 32, 64, 128, 256)
    rng = random.Random(202610150000 + batch)
    unresolved = 0
    reuse = None
    longest = None
    for index in range(draws):
        prefix = prefixes[index % len(prefixes)]
        width = widths[(index // len(prefixes)) % len(widths)]
        seed = prefix | (rng.getrandbits(width) << 18)
        result = capture(seed, limit)
        record = {"seed": str(seed), "batch": batch, "draw": index,
                  "tail_bits": width, "capture": asdict(result)}
        unresolved += int(result.block is None)
        if longest is None or (result.block or limit + 1) > (longest["capture"]["block"] or limit + 1):
            longest = record
        if reuse is None and result.first_reuse is not None:
            reuse = record
        if result.first_crossing is not None:
            return {"batch": batch, "draws": index + 1, "unresolved": unresolved,
                    "crossing": record, "reuse": reuse, "longest": longest}
    return {"batch": batch, "draws": draws, "unresolved": unresolved,
            "crossing": None, "reuse": reuse, "longest": longest}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--draws-per-worker", type=int, default=100000)
    parser.add_argument("--block-limit", type=int, default=500)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.workers <= 22 or args.draws_per_worker < 1 or args.block_limit < 1:
        parser.error("positive sampling bounds and at most 22 workers are required")
    records = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [(worker, args.draws_per_worker, args.block_limit) for worker in range(args.workers)]
        for record in pool.map(search_batch, jobs):
            records.append(record)
            print(json.dumps(record), flush=True)
    report = {"prefix_bits": 18, "prefixes": forced_prefixes(),
              "block_limit": args.block_limit, "batches": records,
              "scope": "Reproducible targeted sampling with a forced initial +2 relay step. "
                       "An absent crossing is not a universal noncrossing theorem.",
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("relay_crossing_search.py", "defect_interactions.py",
                                      "defect_rank.py", "zero_suffix.py", "survivors.py")}}
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()

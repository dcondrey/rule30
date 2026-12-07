"""Independent scalar-table replay of every stored subset transition."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "family-seam"))
import itertools

import verify_strip as independent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, required=True)
    args = parser.parse_args()
    width = args.width
    start = time.monotonic()
    path = HERE / f"graph-w{width}.npz"
    data = np.load(path)
    offsets, edges = data["offsets"], data["edges"]
    if "rows" in data:
        rows = data["rows"]
    else:
        deltas = data["row_deltas"]
        rows = np.empty_like(deltas)
        for a, b in itertools.pairwise(offsets):
            np.cumsum(deltas[a:b], dtype=np.uint32, out=rows[a:b])
    table = independent.tables(width, 30)
    checked = empty = 0
    for a, edge in enumerate(edges):
        source = rows[offsets[a] : offsets[a + 1]]
        assert len(source) and np.all(source & 1) and np.all(source[1:] > source[:-1])
        for g, b in enumerate(edge, 1):
            if b == -2:
                continue
            image = independent.image(source, "0" * g + "1", table)
            if b == -1:
                assert not len(image), (a, g)
                empty += 1
            else:
                assert np.array_equal(image, rows[offsets[b] : offsets[b + 1]]), (
                    a,
                    g,
                    b,
                )
            checked += 1
        if a and a % 1000 == 0:
            print(
                json.dumps(
                    {"width": width, "expanded": a, "seconds": time.monotonic() - start}
                ),
                flush=True,
            )
    summary = json.loads((HERE / f"results-w{width}.json").read_text())
    assert (
        len(edges) == summary["expanded"] and len(offsets) - 1 == summary["discovered"]
    )
    if summary["closed"]:
        assert len(edges) == len(offsets) - 1 and checked == 4 * len(edges)
    out = {
        "width": width,
        "closed": summary["closed"],
        "checked_edges": checked,
        "empty_edges": empty,
        "graph_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "scalar_table_source_sha256": hashlib.sha256(
            Path(independent.__file__).read_bytes()
        ).hexdigest(),
        "seconds": time.monotonic() - start,
    }
    (HERE / f"verification-w{width}.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()

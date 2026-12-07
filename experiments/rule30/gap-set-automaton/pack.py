"""Lossless artifact packing, with exact round-trip checks and provenance."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--widths", type=int, nargs="+", default=[20, 24])
    parser.add_argument("--certificates-only", action="store_true")
    args = parser.parse_args()
    for width in args.widths:
        report = HERE / f"cones-w{width}.json"
        data = json.loads(report.read_text())
        packed = 0
        for record in data["cycles"]:
            for query in record["queries"]:
                if query["status"] != "certified_unsat":
                    continue
                files = {}
                raw_hashes = query.get("uncompressed_sha256", {})
                for name, wanted in query["files"].items():
                    path = HERE / name
                    assert digest(path) == wanted
                    if name.endswith(".gz"):
                        files[name] = wanted
                        continue
                    raw = path.read_bytes()
                    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
                    assert gzip.decompress(compressed) == raw
                    target = path.with_suffix(path.suffix + ".gz")
                    target.write_bytes(compressed)
                    files[str(target.relative_to(HERE))] = digest(target)
                    raw_hashes[str(target.relative_to(HERE))] = wanted
                    path.unlink()  # Own freshly produced artifact, replaced losslessly.
                    packed += 1
                query["files"] = files
                query["uncompressed_sha256"] = raw_hashes
        report.write_text(json.dumps(data, indent=2) + "\n")
        if args.certificates_only:
            print(
                json.dumps({"width": width, "compressed_certificate_files": packed}),
                flush=True,
            )
            continue
        path = HERE / f"graph-w{width}.npz"
        verification = HERE / f"verification-w{width}.json"
        check = json.loads(verification.read_text())
        old_hash = digest(path)
        assert check["graph_sha256"] == old_hash
        archive = np.load(path)
        if "rows" in archive:
            rows = archive["rows"]
            offsets = archive["offsets"]
            deltas = rows.copy()
            deltas[1:] -= rows[:-1]
            deltas[offsets[:-1]] = rows[offsets[:-1]]
            restored = np.empty_like(rows)
            for a, b in itertools.pairwise(offsets):
                np.cumsum(deltas[a:b], dtype=np.uint32, out=restored[a:b])
            assert np.array_equal(restored, rows)
            edges, depths = archive["edges"], archive["depths"]
            archive.close()
            np.savez_compressed(
                path, offsets=offsets, row_deltas=deltas, edges=edges, depths=depths
            )
            check.update(
                graph_sha256=digest(path),
                original_encoding_sha256=old_hash,
                encoding="per-subset uint32 deltas",
                exact_encoding_roundtrip_checked=True,
            )
            verification.write_text(json.dumps(check, indent=2) + "\n")
        print(
            json.dumps(
                {
                    "width": width,
                    "compressed_certificate_files": packed,
                    "graph_bytes": path.stat().st_size,
                }
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()

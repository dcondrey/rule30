"""Check initial universes, graph provenance, packed proofs and SAT witnesses.

This supplements the full independent edge replay; it does not replace it.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ladder-rung2"))
from periodic_neighbor_probe import numeric_rho


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    graphs = []
    for width in (20, 24):
        path = HERE / f"graph-w{width}.npz"
        archive = np.load(path)
        summary = json.loads((HERE / f"results-w{width}.json").read_text())
        verification = json.loads((HERE / f"verification-w{width}.json").read_text())
        assert digest(path) == verification["graph_sha256"]
        edges, offsets = archive["edges"], archive["offsets"]
        assert summary["closed"] and edges.shape == (summary["discovered"], 4)
        assert verification["checked_edges"] == edges.size
        assert np.all((edges >= -1) & (edges < len(edges)))
        initial = summary["seed_ids"]["universe"]
        assert initial == 0
        a, b = offsets[initial : initial + 2]
        if "rows" in archive:
            universe = archive["rows"][a:b]
        else:
            universe = np.cumsum(archive["row_deltas"][a:b], dtype=np.uint32)
        assert np.array_equal(universe, np.arange(1, 1 << width, 2, dtype=np.uint32))
        reachable = set(summary["seed_ids"].values())
        stack = list(reachable)
        while stack:
            for target in edges[stack.pop()]:
                if target >= 0 and int(target) not in reachable:
                    reachable.add(int(target))
                    stack.append(int(target))
        assert len(reachable) == len(edges)
        for gaps in ((1,), (2,), (4,), (4, 1)):
            state, phase, visited = initial, 0, set()
            while (state, phase) not in visited:
                visited.add((state, phase))
                state = int(edges[state, gaps[phase] - 1])
                assert state >= 0
                phase = (phase + 1) % len(gaps)
        graphs.append(
            {
                "width": width,
                "graph_sha256": digest(path),
                "exact_initial_universe": True,
                "all_states_reachable_from_seeds": True,
                "four_necklaces_survive_from_universe": True,
            }
        )

    packed, original, sat = 0, 0, 0
    for name in (
        "cones-w20.json",
        "cones-w24.json",
        "prior-cones.json",
        "selected-cones.json",
    ):
        report = json.loads((HERE / name).read_text())
        for record in report["cycles"]:
            for query in record["queries"]:
                if query["status"] == "certified_unsat":
                    assert query["proof_checked"]
                    for filename, wanted in query["files"].items():
                        path = HERE / filename
                        assert digest(path) == wanted
                        if filename.endswith(".gz"):
                            raw = gzip.decompress(path.read_bytes())
                            assert (
                                hashlib.sha256(raw).hexdigest()
                                == query["uncompressed_sha256"][filename]
                            )
                            packed += 1
                        else:
                            original += 1
                elif query["status"] == "finite_sat":
                    initial = query["initial_row"]
                    assert len(initial) == 2 * len(query["word"]) - 1
                    seed = sum(int(bit) << i for i, bit in enumerate(initial))
                    assert numeric_rho(seed, len(query["word"])) == query["word"]
                    sat += 1

    refined = json.loads((HERE / "refined-w24.json").read_text())
    for filename, wanted in refined["cone_report_sha256"].items():
        assert digest(Path(filename)) == wanted
    check = json.loads((HERE / "refinement-verification-w24.json").read_text())
    assert digest(HERE / "refined-w24.json") == check["refinement_report_sha256"]
    assert digest(HERE / "refined-graph-w24.npz") == check["graph_sha256"]
    for row in json.loads((HERE / "families.json").read_text()):
        filename = (
            f"graph-w{row['width']}.npz"
            if row["model"] == "strip"
            else "refined-graph-w24.npz"
        )
        assert digest(HERE / filename) == row["graph_sha256"]
    out = {
        "graphs": graphs,
        "packed_certificate_files_checked": packed,
        "existing_certificate_files_checked": original,
        "finite_sat_witnesses_replayed": sat,
        "refinement_provenance_checked": True,
        "family_graph_hashes_checked": True,
    }
    (HERE / "artifact-verification.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()

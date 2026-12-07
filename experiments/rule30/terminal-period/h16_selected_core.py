"""Minimize rho units in the one already-refuted wildcard-graph witness.

This is one candidate-criterion check, not a longer period census. It does not
continue a counterexample-guided refinement loop. The parent cone has its own
frozen-checked DRUP proof; this additional sparse core has solver UNSAT checking
and independently forward-replayed SAT witnesses for every single deletion.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from core_analysis import clause_metadata, minimal_assumptions, parse_dimacs

HERE = Path(__file__).resolve().parent


def family_coverage(mask):
    """Prove this selected mask kills only k=0 in the graph's pumped family."""
    checks = []
    for k in range(10):
        word = "00001" * 2 + "001" * (k + 2)
        starts = [s for s in range(len(word))
                  if all(c == "?" or word[(s + i) % len(word)] == c
                         for i, c in enumerate(mask))]
        assert starts == ([0] if k == 0 else [])
        checks.append({"k": k, "rho": word, "matching_starts": starts})
    # For k>=10 the (001) run has length>=36, longer than this 35-symbol
    # mask. Every window meets at most one 0000100001 block; all relative
    # starts around that block and all three pure-001 phases occur here.
    template = "001" * 12 + "00001" * 2 + "001" * 12
    matching = [s for s in range(len(template) - len(mask) + 1)
                if all(c == "?" or template[s + i] == c for i, c in enumerate(mask))]
    assert len(mask) == 35 and matching == []
    return {"family": "rho_k = 00001 00001 (001)^(k+2), k>=0",
            "conclusion": "The selected h16 sparse mask matches exactly k=0; every k>=1 avoids it",
            "finite_cases_k_0_through_9": checks,
            "uniform_k_at_least_10": {
                "argument": "The separating (001) run has length>=36>35, so a window meets at most one AA block; the template contains every such window and every pure-001 phase",
                "template": template, "checked_window_starts": len(template) - len(mask) + 1,
                "matching_starts": matching}}


def main():
    source = HERE / "core-factor-cone-results.json"
    data = json.loads(source.read_text())
    assert data["rho"] == "0000100001001001" and data["h"] == 16
    cnf = HERE / "core-factor-cones/h16-0000100001001001.cnf"
    for name, expected in data["files"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == expected
    clauses = parse_dimacs(cnf)
    metadata = clause_metadata(data["forbidden_prefix"], clauses)
    started = time.monotonic()
    core = minimal_assumptions(data["forbidden_prefix"], clauses, metadata)
    out = {"registration": __doc__, "rho": data["rho"], "h": 16,
           "prefix_length": 51, "forbidden_prefix": data["forbidden_prefix"],
           "minimal_rho_assumptions": core, "elapsed_seconds": time.monotonic() - started,
           "family_coverage": family_coverage(core["normalized_mask"]),
           "parent_certificate_hashes": data["files"],
           "source_results_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
           "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "core_analysis_sha256": hashlib.sha256((HERE / "core_analysis.py").read_bytes()).hexdigest(),
           "sparse_core_drup_certified": False}
    (HERE / "h16-selected-core.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"h": 16, "mask": core["mask"], "span": core["span"],
                      "elapsed_seconds": out["elapsed_seconds"]}), flush=True)


if __name__ == "__main__":
    main()

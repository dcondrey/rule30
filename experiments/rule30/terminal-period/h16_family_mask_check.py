"""Bounded factor check with a stabilization proof for one pumping family."""

from __future__ import annotations

import hashlib
import json

import factor_graph as f
from core_factor_graph import cyclic_mask_hits


def main():
    source = f.HERE / "h16-selected-core.json"
    core = json.loads(source.read_text())
    mask = core["minimal_rho_assumptions"]["normalized_mask"]
    assert len(mask) == 35
    records = []
    for k in range(11):
        word = "00001" * 2 + "001" * (k + 2)
        matches = cyclic_mask_hits(word, [mask])
        assert bool(matches) == (k == 0)
        records.append({"k": k, "h": len(word), "mask_matches": matches})
    out = {
        "scope": "One core versus a graph-derived family; no new cone or necklace census",
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "mask": mask, "mask_evidence": "solver-checked selected core; see source certification status",
        "family": "0000100001 (001)^(k+2)", "bounded_checks": records,
        "all_k_conclusion": "The mask matches k=0 and misses every k>=1",
        "uniform_reason": (
            "For k>=10 the (001) background has length3(k+2)>=36, greater than "
            "the mask span35. A length35 window can meet at most one marked "
            "block P=0000100001. Windows meeting P depend only on their offset "
            "relative to P, and windows missing P are periodic001 windows. "
            "All these windows occur already at k=10, so their set is constant "
            "for k>=10. The checks k=1..10 therefore cover all k>=1."
        ),
    }
    (f.HERE / "h16-family-mask-results.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

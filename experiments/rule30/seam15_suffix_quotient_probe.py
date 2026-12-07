"""Test whether a fixed-width chronological window of an index-15 guarded-lift
column determines its next-depth outcome. Pre-registered in
PREREGISTRATION-seam15-suffix-quotient.md. Reads saved layers only; no new orbits.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

SEED = 0
PERMUTATIONS = 1000
PROPOSED_WIDTH = 6


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pairs(q: int, n: int) -> list[int]:
    return [(q >> (2*j+1)) & 3 for j in range(n)]


def key(q: int, n: int, k: int, family: str) -> tuple:
    p, ps = q & 1, pairs(q, n)
    if family == "newest-k":
        return tuple(ps[n-k:])
    if family == "newest-k+p":
        return (p,) + tuple(ps[n-k:])
    if family == "oldest-k":
        return (p,) + tuple(ps[:k])
    raise ValueError(family)


def load_layer(base: Path, layer: dict) -> tuple[int, list[int], list[tuple]]:
    """Old survivors and their outcome (reachable sheets, live sheets)."""
    depth, n = layer["depth"], layer["old_depth"]
    files = layer["files"]
    for name in ("routes", "cover"):
        path = base / files[name]["path"]
        if digest(path) != layer["data_sha256"][name]:
            raise SystemExit(f"sha256 mismatch for {path}")
    routes = np.fromfile(base / files["routes"]["path"], dtype="<u8").reshape(-1, 6)
    cover = np.fromfile(base / files["cover"]["path"], dtype="<u8").reshape(-1, 8)
    old = sorted({int(q) for q in routes[routes[:, 2] == 0][:, 0]})
    if len(old) != layer["old_survivors"]:
        raise SystemExit(f"depth {depth}: {len(old)} terminal states, manifest says {layer['old_survivors']}")
    low, shift, old_set = (1 << (2*n+1)) - 1, 2*n+1, set(old)
    reach: dict[int, dict[int, bool]] = defaultdict(dict)
    for row in cover:
        state, live = int(row[0]), int(row[6]) == depth
        q, sheet = state & low, state >> shift
        if sheet > 3 or q not in old_set:
            raise SystemExit(f"depth {depth}: cover row {state} does not lift an old survivor")
        if reach[q].setdefault(sheet, live) != live:
            raise SystemExit(f"depth {depth}: sheet {sheet} of {q} has conflicting liveness")
    outcomes = [(tuple(sorted(reach[q])), tuple(sorted(s for s, v in reach[q].items() if v)))
                for q in old]
    return n, old, outcomes


def classes(old: list[int], n: int, k: int, family: str) -> list[list[int]]:
    groups: dict[tuple, list[int]] = defaultdict(list)
    for i, q in enumerate(old):
        groups[key(q, n, k, family)].append(i)
    return list(groups.values())


def mixed_count(groups: list[list[int]], labels: np.ndarray) -> int:
    return sum(1 for g in groups if len(set(labels[g].tolist())) > 1)


def permutation_pass_rate(groups: list[list[int]], labels: np.ndarray, rng) -> float:
    passes = sum(mixed_count(groups, rng.permutation(labels)) == 0 for _ in range(PERMUTATIONS))
    return passes / PERMUTATIONS


def witnesses(groups, old, outcomes, labels):
    found = []
    for g in groups:
        if len(set(labels[g].tolist())) < 2:
            continue
        first = g[0]
        other = next(i for i in g if labels[i] != labels[first])
        found.append({
            "columns": [old[first], old[other]],
            "outcomes": [{"reachable": list(outcomes[first][0]), "live": list(outcomes[first][1])},
                         {"reachable": list(outcomes[other][0]), "live": list(outcomes[other][1])}],
        })
    return found


def analyze(primary_path: Path) -> dict:
    primary = json.loads(primary_path.read_text())
    if primary["schema"] != "rule30.two-block-guarded-lift.v1":
        raise SystemExit("unexpected primary schema")
    base = primary_path.parent
    rng = np.random.default_rng(SEED)
    layers = []
    for layer in primary["layers"]:
        n, old, outcomes = load_layer(base, layer)
        distinct = sorted(set(outcomes))
        labels = np.array([distinct.index(o) for o in outcomes])
        per_family = {}
        for family in ("newest-k", "newest-k+p", "oldest-k"):
            rows, k_min = [], None
            for k in range(n+1):
                groups = classes(old, n, k, family)
                mixed = mixed_count(groups, labels)
                rows.append({"k": k, "classes": len(groups),
                             "non_singleton": sum(len(g) > 1 for g in groups), "mixed": mixed})
                if mixed == 0 and k_min is None:
                    k_min = k
            entry = {"k_min": k_min, "sweep": rows}
            for label, k in (("at_k_min", k_min), ("at_proposed", PROPOSED_WIDTH)):
                if k is None or k > n:
                    continue
                groups = classes(old, n, k, family)
                entry[label] = {"k": k, "non_singleton": sum(len(g) > 1 for g in groups),
                                "permutation_zero_mixed_rate": permutation_pass_rate(groups, labels, rng)}
            if family == "newest-k":
                entry["proposed_width_witnesses"] = witnesses(
                    classes(old, n, PROPOSED_WIDTH, family), old, outcomes, labels)
            per_family[family] = entry
        layers.append({"new_depth": layer["depth"], "old_depth": n, "old_survivors": len(old),
                       "distinct_outcomes": len(distinct), "families": per_family})

    primary_k = [L["families"]["newest-k"]["k_min"] for L in layers]
    ns = [L["old_depth"] for L in layers]
    k1 = any(L["families"]["newest-k"]["sweep"][PROPOSED_WIDTH]["mixed"] > 0 for L in layers)
    k2 = all(a < b for a, b in zip(primary_k, primary_k[1:])) or primary_k == ns
    fam = [L["families"]["newest-k"] for L in layers]
    positive = (len(set(primary_k)) == 1 and primary_k[0] <= PROPOSED_WIDTH
                and all(f["at_k_min"]["non_singleton"] > 0 for f in fam)
                and all(f["at_k_min"]["permutation_zero_mixed_rate"] < 0.05 for f in fam))
    return {
        "schema": "rule30.seam15-suffix-quotient-probe.v1",
        "preregistration": "PREREGISTRATION-seam15-suffix-quotient.md",
        "primary": primary_path.name,
        "primary_sha256": digest(primary_path),
        "source_sha256": digest(Path(__file__)),
        "seed": SEED,
        "permutations": PERMUTATIONS,
        "layers": layers,
        "verdict": {"primary_k_min": primary_k, "old_depths": ns,
                    "K1_width6_kill": k1, "K2_no_fixed_width": k2, "P_positive": positive},
        "scope": "One-step outcome consistency on three saved complete layers. Necessary, not sufficient, for a bisimulation quotient. No mortality or all-depth claim.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path, default=Path(__file__).with_name("capacity18-guarded-15.json"))
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("seam15-suffix-quotient-probe.json"))
    args = parser.parse_args()
    result = analyze(args.primary.resolve())
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["verdict"], indent=2))


if __name__ == "__main__":
    main()

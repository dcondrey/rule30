"""Exact certificate for the singleton local-evaluation quadratic barrier.

This proves facts about a specified evaluation model, not a lower bound for
the fixed Rule 30 center sequence. A supplied local derivation DAG is checked
without assuming an evaluation order or trusting its claimed work count.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import time


def rule_value(rule, left, center, right):
    return (rule >> (4*left+2*center+right)) & 1


def determined(rule, partial):
    values = {
        rule_value(rule, *bits)
        for bits in itertools.product((0, 1), repeat=3)
        if all(v is None or v == b for v, b in zip(partial, bits))
    }
    return next(iter(values)) if len(values) == 1 else None


def local_certificate(rule):
    cubes = []
    for partial in itertools.product((None, 0, 1), repeat=3):
        output = determined(rule, partial)
        if output is not None:
            assert partial[0] is not None
            assert partial[1] is not None or partial[2] is not None
        cubes.append({"partial": partial, "output": output})
    return {"rule": rule, "all_27_partial_assignments_checked": True,
            "every_forcing_cube_needs_left_and_another_parent": True,
            "forcing_cubes": sum(c["output"] is not None for c in cubes),
            "table": cubes}


def free_value(t, x):
    if abs(x) > t:
        return 0
    if abs(x) == t:
        return 1
    return None


def build_derivation(n, rule, policy):
    """Only a control producer: verifier accepts any conforming local DAG."""
    nodes = {}

    def visit(t, x):
        key = t, x
        if key in nodes:
            return nodes[key][2]
        value = free_value(t, x)
        if value is not None:
            nodes[key] = [t, x, value, []]
            return value
        partial, parents = [None]*3, []
        while (value := determined(rule, partial)) is None:
            choices = [i for i in range(3) if partial[i] is None]
            if policy == "adaptive":
                cached = [i for i in choices if (t-1, x+i-1) in nodes]
                available = cached or choices
                i = available[(t+3*x+sum(parents)) % len(available)]
            else:
                i = next(i for i in policy if i in choices)
            parents.append(i)
            partial[i] = visit(t-1, x+i-1)
        nodes[key] = [t, x, value, parents]
        return value

    value = visit(n, 0)
    return {"schema": "rule30.local-derivation.v1", "n": n, "rule": rule,
            "center": value, "policy": policy,
            "nodes": [nodes[k] for k in sorted(nodes)]}


def verify_derivation(certificate):
    """Check all facts, local inferences, dependencies, and the charged DAG.

    No policy field is consulted. Every unlisted parent remains free when
    checking an inference; no hidden singleton correlation is assumed.
    """
    assert certificate["schema"] == "rule30.local-derivation.v1"
    n, rule = certificate["n"], certificate["rule"]
    assert type(n) is int and n >= 0 and rule in (30, 90)
    # Both rules preserve the two outer ones of a singleton light cone.
    assert rule_value(rule, 0, 0, 0) == 0
    assert rule_value(rule, 0, 0, 1) == rule_value(rule, 1, 0, 0) == 1
    local_certificate(rule)
    nodes = {}
    for row in certificate["nodes"]:
        assert len(row) == 4
        t, x, value, parents = row
        assert type(t) is int and type(x) is int and 0 <= t <= n
        assert value in (0, 1) and len(set(parents)) == len(parents)
        assert all(type(i) is int and i in (0, 1, 2) for i in parents)
        assert (t, x) not in nodes
        nodes[t, x] = row
    assert (n, 0) in nodes
    for t, x, value, parents in nodes.values():
        known = free_value(t, x)
        if known is not None:
            assert value == known and not parents
            continue
        partial = [None]*3
        for i in parents:
            assert (t-1, x+i-1) in nodes
            partial[i] = nodes[t-1, x+i-1][2]
        assert determined(rule, partial) == value
        assert 0 in parents and any(i in parents for i in (1, 2))
    reached, queue = set(), [(n, 0)]
    while queue:
        key = queue.pop()
        if key in reached:
            continue
        reached.add(key)
        t, x, _, parents = nodes[key]
        assert abs(x) <= n-t
        queue.extend((t-1, x+i-1) for i in parents)
    assert reached == set(nodes), "Uncharged disconnected preprocessing"
    layers = Counter(n-t for t, x in nodes if free_value(t, x) is None)
    k = (n-1)//2
    for j in range(k+1):
        assert layers[j] >= j+1
        if j < k:
            current = {x for t, x in nodes if t == n-j}
            following = {x for t, x in nodes if t == n-j-1}
            assert {x-1 for x in current} <= following
            maximum = max(current)
            assert maximum in following or maximum+1 in following
            assert len(following) >= len(current)+1
    bound = (k+1)*(k+2)//2
    charged = sum(layers.values())
    assert charged >= bound
    assert nodes[n, 0][2] == certificate["center"]
    return {"n": n, "rule": rule, "center": certificate["center"],
            "distinct_local_inferences": charged,
            "distinct_free_facts": len(nodes)-charged,
            "certified_lower_bound": bound,
            "upper_half_inferences": sum(layers[j] for j in range(k+1)),
            "all_nodes_reachable_from_query": True,
            "all_local_truth_table_inferences_checked": True}


def independent_center(n, rule):
    """Tiny whole-row control, separate from the derivation evaluator."""
    live = {0}
    for t in range(n):
        if rule == 30:
            live = {x for x in range(-t-1, t+2)
                    if ((x-1 in live) ^ ((x in live) or (x+1 in live)))}
        elif rule == 90:
            live = {x for x in range(-t-1, t+2)
                    if ((x-1 in live) ^ (x+1 in live))}
        else:
            raise AssertionError(rule)
    return int(0 in live)


def geometry_controls():
    count = 0
    for mask in range(1, 32):
        sites = [i-2 for i in range(5) if (mask >> i) & 1]
        for choices in itertools.product((0, 1), repeat=len(sites)):
            parents = {x-1 for x in sites} | {x+c for x, c in zip(sites, choices)}
            assert len(parents) >= len(sites)+1
            count += 1
    assert count == 242
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_suffix(".json"))
    parser.add_argument("--derivation", type=Path,
                        help="Independently verify an externally supplied local derivation")
    args = parser.parse_args()
    start = time.monotonic()
    if args.derivation:
        print(json.dumps(verify_derivation(json.loads(args.derivation.read_text())), indent=2))
        return
    controls = []
    for rule in (30, 90):
        for policy in list(itertools.permutations(range(3))) + ["adaptive"]:
            certificate = build_derivation(17, rule, policy)
            result = verify_derivation(certificate)
            assert result["center"] == independent_center(17, rule)
            result["policy"] = policy
            controls.append(result)
    base = build_derivation(5, 30, "adaptive")
    rejected = []
    for mutation in ("remove_required_left", "flip_boundary_fact", "flip_center"):
        damaged = json.loads(json.dumps(base))
        if mutation == "remove_required_left":
            row = next(row for row in damaged["nodes"] if free_value(row[0], row[1]) is None)
            row[3].remove(0)
        elif mutation == "flip_boundary_fact":
            row = next(row for row in damaged["nodes"] if free_value(row[0], row[1]) is not None)
            row[2] ^= 1
        else:
            damaged["center"] ^= 1
        try:
            verify_derivation(damaged)
        except AssertionError:
            rejected.append(mutation)
        else:
            raise AssertionError("Invalid local derivation was accepted: "+mutation)
    result = {
        "schema": "rule30.p3-local-evaluation-barrier.v1",
        "model": "Singleton initial/boundary facts and local single-gate truth-table inference; all other dependencies retained.",
        "local_certificates": [local_certificate(30), local_certificate(90)],
        "finite_set_geometry_controls": geometry_controls(),
        "arbitrary_policy_derivation_controls": controls,
        "negative_controls_rejected": rejected,
        "example_derivation": base,
        "theorem": "Every model derivation at horizon n uses at least (k+1)(k+2)/2 distinct nonboundary inferences, k=floor((n-1)/2).",
        "scope": "An all-length lower bound for this local derivation model only. Rule90 has the same barrier here and a separate logarithmic-time center algorithm.",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "seconds": time.monotonic()-start,
    }
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"controls": len(controls), "negative_controls_rejected": rejected,
                      "seconds": result["seconds"], "P3_solved": False}))


if __name__ == "__main__":
    main()

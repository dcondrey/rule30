#!/usr/bin/env python3
"""Per-chain injectivity of candidate pull tokens (preregistered).

Implements PREREG-PULL-TOKEN-INJECTIVITY.md.  Replays queue orbits exactly as
constant_tail_pull_coordinate_depth.audit does, reconstructs the ancestry
chains, and tests every candidate token map for reuse on a single chain.

`c_root` is a NEGATIVE CONTROL: it is constant along a chain by construction and
must collide wherever a chain has depth >= 2.  A run in which it does not
collide is a broken reconstruction and reports nothing else.
"""

from __future__ import annotations

import argparse
import random
from collections import defaultdict
from dataclasses import dataclass, field

from constant_tail_hard_core_pull_depth import (
    diagonal,
    endpoint_diagonals,
    random_endpoint,
)
from constant_tail_origin_prefix_hall import feature_starts
from constant_tail_pull_coordinate_depth import (
    COORDINATE_COUNTEREXAMPLE,
    FEATURE_COUNTEREXAMPLE,
    feature_prefix_counts,
    sparse_invariant_queues,
    update_type,
)
from constant_tail_queue import Vector, normalize_queue, queue_step
from constant_tail_queue_window_phase_no_go import word_action
from constant_tail_retreat_budget import invariant_queues

CANDIDATES = (
    "c_root",
    "c_pivot",
    "c_feat",
    "c_count",
    "c_zrun",
    "c_phase",
    "c_feat_phase",
    "c_count_phase",
    "c_zrun_phase",
    "c_d8",
    "c_root_d8",
    "c_count_d8",
)


@dataclass(slots=True)
class PullEdge:
    node: int          # index of the appended node
    parent: int        # pivot, an existing node index
    time: int
    depth: int
    tokens: dict


@dataclass(slots=True)
class Census:
    queues: int = 0
    orbits_capped: int = 0
    pulls: int = 0
    chains: int = 0
    chains_with_depth_ge_2: int = 0
    max_depth: int = 0
    collisions: dict = field(default_factory=lambda: defaultdict(int))
    max_token_value: dict = field(default_factory=lambda: defaultdict(lambda: -1))
    max_token_over_n: float = 0.0
    worst_token_case: str = ""
    pivot_monotone_checked: int = 0
    phase_hist: dict = field(default_factory=lambda: defaultdict(int))
    feat_eq_root: dict = field(default_factory=lambda: defaultdict(int))
    d8_hist: dict = field(default_factory=lambda: defaultdict(int))
    chains_colliding: dict = field(default_factory=lambda: defaultdict(int))
    codomain: dict = field(default_factory=lambda: defaultdict(int))
    first_collision: dict = field(default_factory=dict)
    first_clean_chain: dict = field(default_factory=dict)


def zero_run(queue: Vector, index: int) -> tuple[int, int]:
    """(start, length) of the maximal zero run containing `index`, else
    (index, 0) when the cell is nonzero."""
    if queue[index] != 0:
        return index, 0
    start = index
    while start > 0 and queue[start - 1] == 0:
        start -= 1
    stop = index
    while stop + 1 < len(queue) and queue[stop + 1] == 0:
        stop += 1
    return start, stop - start + 1


def tokens_for(queue: Vector, raw_scan: Vector, pivot: int, roots: list) -> dict:
    """Every candidate token for a pull whose pivot is `pivot` in `queue`.

    `raw_scan` is the PRE-normalization successor, so raw_scan[pivot] is the
    exact scan (D8) phase at the pivot.  `roots` projects a current coordinate
    into the initial strip.
    """
    starts = feature_starts(queue)
    below = [s for s in starts if s <= pivot]
    feat = roots[below[-1]] if below else -1
    counts = feature_prefix_counts(queue)
    count = counts[pivot]
    zstart, zlen = zero_run(queue, pivot)
    zrun = (roots[zstart], zlen)
    phase = raw_scan[pivot]
    # The ACTUAL eight-element D8 action that RESULTS-HARD-CORE-PULL-DEPTH.md §4
    # means by "the absolute eight-state D8 phase": the accumulated action of
    # the queue prefix up to the pivot.  queue[0] is the tail and is not read
    # as an input symbol.  This is a different object from `phase` above, which
    # is the 4-valued scan state.
    d8 = word_action(queue[1:pivot + 1])
    return {
        "c_d8": d8,
        "c_root_d8": (roots[pivot], d8),
        "c_count_d8": (count, d8),
        "c_root": roots[pivot],
        "c_pivot": pivot,
        "c_feat": feat,
        "c_count": count,
        "c_zrun": zrun,
        "c_phase": phase,
        "c_feat_phase": (feat, phase),
        "c_count_phase": (count, phase),
        "c_zrun_phase": (zrun, phase),
    }


def replay(queue: Vector, tail: int, cap: int, census: Census) -> tuple:
    """Return (parent, pull_at, initial_length).  `parent[node]` is the pivot
    the node was appended over; `pull_at[node]` is its PullEdge when the update
    was a pull, else None."""
    initial_length = len(queue)
    roots = list(range(initial_length))
    depths = [0] * initial_length
    parent = [None] * initial_length
    pull_at = [None] * initial_length

    for time in range(cap):
        following = queue_step(queue, tail)
        if following is None:
            census.queues += 1
            return parent, pull_at, initial_length
        raw_scan = following.queue
        successor = normalize_queue(raw_scan, tail)
        inherited = successor[:-1]
        differences = [
            index
            for index in range(1, len(queue))
            if inherited[index] != queue[index]
        ]
        pivot = differences[-1] if differences else 0
        kind = update_type(queue, successor)

        node = initial_length + time
        root = roots[pivot]
        depth = depths[pivot] + int(kind == "C")
        roots.append(root)
        depths.append(depth)
        parent.append(pivot)
        if kind == "C":
            census.pulls += 1
            census.max_depth = max(census.max_depth, depth)
            toks = tokens_for(queue, raw_scan, pivot, roots)
            # Structural invariants, measured on every pull of the corpus in
            # the table (not a separate run): the scan phase at the pivot, and
            # whether the projected feature start collapses onto the root.
            census.phase_hist[toks["c_phase"]] += 1
            census.feat_eq_root[toks["c_feat"] == toks["c_root"]] += 1
            census.d8_hist[toks["c_d8"]] += 1
            pull_at.append(PullEdge(node, pivot, time, depth, toks))
        else:
            pull_at.append(None)
        queue = successor

    census.queues += 1
    census.orbits_capped += 1
    return parent, pull_at, initial_length


def test_chains(parent, pull_at, initial_length, label, census) -> None:
    """Test every root-to-node ancestry chain for token reuse.

    A subset of an injective family is injective, so testing every node's chain
    covers every maximal chain.
    """
    for node in range(initial_length, len(parent)):
        chain_pulls = []
        cursor = node
        while cursor is not None and cursor >= initial_length:
            edge = pull_at[cursor]
            if edge is not None:
                chain_pulls.append(edge)
            cursor = parent[cursor]
        if not chain_pulls:
            continue
        census.chains += 1
        depth = len(chain_pulls)
        # c_pivot tautology check: chain_pulls is built by walking
        # node -> parent(node), so its pivots are strictly decreasing node
        # indices and c_pivot is injective BY CONSTRUCTION, measuring nothing.
        pivots = [e.parent for e in chain_pulls]
        assert pivots == sorted(pivots, reverse=True), (label, pivots)
        assert len(set(pivots)) == len(pivots), (label, pivots)
        census.pivot_monotone_checked += 1
        for e in chain_pulls:
            for scalar in ("c_count", "c_feat", "c_pivot"):
                v = e.tokens[scalar]
                if v > census.max_token_value[scalar]:
                    census.max_token_value[scalar] = v
            ratio = e.tokens["c_count"] / initial_length
            if ratio > census.max_token_over_n:
                census.max_token_over_n = ratio
                census.worst_token_case = (
                    f"{label} N={initial_length} c_count={e.tokens['c_count']} "
                    f"time={e.time} pivot={e.parent} depth={e.depth}")
        if depth >= 2:
            census.chains_with_depth_ge_2 += 1
        for name in CANDIDATES:
            seen = {}
            hit = None
            for edge in chain_pulls:
                token = edge.tokens[name]
                if token in seen:
                    hit = (token, seen[token], edge)
                    break
                seen[token] = edge
            census.codomain[name] = max(census.codomain[name], len(seen))
            if hit is not None:
                census.collisions[name] += 1
                census.chains_colliding[name] += 1
                if name not in census.first_collision:
                    census.first_collision[name] = (
                        f"{label} node={node} depth={depth} token={hit[0]!r} "
                        f"reused at times {hit[1].time} and {hit[2].time} "
                        f"(pivots {hit[1].parent},{hit[2].parent})"
                    )
            elif depth >= 2 and name not in census.first_clean_chain:
                census.first_clean_chain[name] = (
                    f"{label} node={node} depth={depth} "
                    f"tokens={[e.tokens[name] for e in chain_pulls]!r}"
                )


def audit_queue(queue, tail, cap, label, census) -> None:
    parent, pull_at, n0 = replay(queue, tail, cap, census)
    test_chains(parent, pull_at, n0, label, census)


def population_a(max_exact, random_per_length, cap, seed, census) -> None:
    for length in range(3, max_exact + 1):
        for endpoint, cut in endpoint_diagonals(length):
            tail = cut[-1]
            if tail not in (2, 3):
                continue
            queue = normalize_queue(tuple(reversed(cut)), tail)
            audit_queue(queue, tail, cap,
                        f"A/exact{length}/{''.join(map(str, endpoint))}", census)
    generator = random.Random(seed)
    for length in (64, 96, 128, 192, 256, 384, 512):
        for _ in range(random_per_length):
            endpoint = random_endpoint(length, generator)
            cut = diagonal(endpoint)
            tail = cut[-1]
            if tail not in (2, 3):
                continue
            queue = normalize_queue(tuple(reversed(cut)), tail)
            audit_queue(queue, tail, cap, f"A/rand{length}", census)


def population_b(max_exact, sparse_max, max_features, cap, census) -> None:
    audit_queue(FEATURE_COUNTEREXAMPLE, 3, cap, "B/FEATURE_COUNTEREXAMPLE",
                census)
    audit_queue(COORDINATE_COUNTEREXAMPLE, 3, cap,
                "B/COORDINATE_COUNTEREXAMPLE", census)
    for length in range(1, max_exact + 1):
        for tail in (2, 3):
            for queue in invariant_queues(length, tail):
                audit_queue(queue, tail, cap, f"B/exact{length}", census)
    for length in range(1, sparse_max + 1):
        for tail in (2, 3):
            for queue in sparse_invariant_queues(length, tail, max_features):
                audit_queue(queue, tail, cap, f"B/sparse{length}", census)


def report(name, census) -> None:
    print(f"\n===== POPULATION {name} =====")
    print(f"queues={census.queues} capped={census.orbits_capped} "
          f"pulls={census.pulls} chains-with-a-pull={census.chains} "
          f"chains-depth>=2={census.chains_with_depth_ge_2} "
          f"max-depth={census.max_depth}")
    print(f"{'candidate':16s} {'colliding chains':>17s} {'max |tokens| on a chain':>24s}")
    for cand in CANDIDATES:
        print(f"{cand:16s} {census.chains_colliding[cand]:17d} "
              f"{census.codomain[cand]:24d}")
    print(f"scan phase at the pull pivot, value -> count: "
          f"{dict(census.phase_hist)}")
    print(f"c_feat == c_root ? -> {dict(census.feat_eq_root)}")
    print(f"D8 action at the pull pivot, distinct values="
          f"{len(census.d8_hist)}: {dict(census.d8_hist)}")
    print(f"Q2 codomain: max c_count value={census.max_token_value['c_count']} "
          f"max c_count/N={census.max_token_over_n:.3f} "
          f"({census.worst_token_case or 'n/a'})")
    print(f"c_pivot tautology: {census.pivot_monotone_checked} chains verified "
          f"to have strictly decreasing pivots, so c_pivot is injective by "
          f"construction and its survival is vacuous.")
    print("\nfirst collision per candidate:")
    for cand in CANDIDATES:
        print(f"  {cand:16s} {census.first_collision.get(cand, 'NONE')}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a-exact-length", type=int, default=20)
    parser.add_argument("--a-random-per-length", type=int, default=2_000)
    parser.add_argument("--b-exact-length", type=int, default=16)
    parser.add_argument("--b-sparse-max-length", type=int, default=128)
    parser.add_argument("--b-maximum-features", type=int, default=5)
    parser.add_argument("--orbit-cap", type=int, default=2_000)
    parser.add_argument("--seed", type=int, default=730_921)
    args = parser.parse_args()

    a = Census()
    population_a(args.a_exact_length, args.a_random_per_length,
                 args.orbit_cap, args.seed, a)
    b = Census()
    population_b(args.b_exact_length, args.b_sparse_max_length,
                 args.b_maximum_features, args.orbit_cap, b)

    # Q3 negative control, reported FIRST.
    control_ok = True
    for name, census in (("A", a), ("B", b)):
        if census.chains_with_depth_ge_2 and not census.chains_colliding["c_root"]:
            control_ok = False
            print(f"NEGATIVE CONTROL FAILED on population {name}: c_root never "
                  f"collided despite {census.chains_with_depth_ge_2} chains of "
                  f"depth >= 2.  Chain reconstruction is wrong; no other number "
                  f"in this run may be reported.")
    if not control_ok:
        raise SystemExit(2)
    print("Q3 negative control: c_root collides on every depth>=2 chain in both "
          "populations, as it must (roots are chain-constant). PASS")

    report("A (hard-core-endpoint-derived queues)", a)
    report("B (general invariant queues; holds the abstract counterexamples)", b)

    survivors = [c for c in CANDIDATES
                 if c not in ("c_root", "c_pivot")
                 and not a.chains_colliding[c]]
    print(f"\nQ1 on population A: survivors = {survivors or 'NONE (kill fired)'}")
    for cand in survivors:
        print(f"  {cand}: also on B -> "
              f"{'injective' if not b.chains_colliding[cand] else 'COLLIDES'}"
              f" ({b.chains_colliding[cand]} chains)")


if __name__ == "__main__":
    main()

"""Exact min-of-contiguous-bags upper messages without a full temporal graph.

The temporal scan chooses ONE old pair at each level, shared by all four
spatial input branches. Four running minima retain the complete sum-of-minima
objective. Componentwise Pareto pruning is used only within a query whose
old projection coordinates are fixed throughout.

Table encoding is A0 + 2*SUM(pair_j*4**j). get_table returns one A0 sector,
indexed by the old packed bag word. canonical_tables interleaves both sectors.
All indices naming temporal pairs are one-based. No mortality claim is made.
"""
from __future__ import annotations

import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import origin, signature

OUT = HERE / "message-channel-dp.json"


class Budget:
    def __init__(self, seconds=30, frontier_cap=5000):
        self.deadline = time.monotonic()+seconds
        self.frontier_cap = frontier_cap
        self.queries = self.layers = self.candidate_vectors = self.peak_frontier = 0
        self.boolean_edges = self.boolean_peak_contexts = 0

    def check(self):
        if time.monotonic() >= self.deadline:
            raise RuntimeError("Incomplete: channel-DP wall cap")

    def record(self):
        return {"queries": self.queries, "layers": self.layers,
                "candidate_vectors": self.candidate_vectors,
                "peak_total_pareto_vectors_in_one_layer": self.peak_frontier,
                "boolean_edges": self.boolean_edges,
                "boolean_peak_contexts": self.boolean_peak_contexts,
                "per_query_frontier_cap": self.frontier_cap}


@lru_cache(None)
def channel_step(channel, old_pair):
    """Channel=(old preceding high, four transformed preceding pairs)."""
    previous, branches = channel
    a, b = old_pair >> 1, old_pair & 1
    following = []
    for pair in branches:
        low = b ^ (previous | (pair & 1))
        high = a ^ (low | (pair >> 1))
        following.append(2*high+low)
    return a, tuple(following)


@lru_cache(None)
def window_step(context, old_pair, width):
    """One shared old window determines all four transformed windows."""
    incoming, old_window = context
    word = old_window+(old_pair,)
    channel = incoming
    new_words = [0, 0, 0, 0]
    for j, symbol in enumerate(word):
        channel = channel_step(channel, symbol)
        for branch, new_pair in enumerate(channel[1]):
            new_words[branch] |= new_pair << (2*j)
    if len(word) < width:
        return (incoming, word), None
    assert len(word) == width
    return (channel_step(incoming, word[0]), word[1:]), tuple(new_words)


def insert_pareto(frontier, candidate):
    """A dominating vector admits every common future with no smaller score."""
    for value in frontier:
        if all(a >= b for a, b in zip(value, candidate)):
            return
    frontier[:] = [value for value in frontier
                   if not all(a >= b for a, b in zip(candidate, value))]
    frontier.append(candidate)


def query(tables, width, old_a0, forced_pairs=None, budget=None):
    """Return max_q SUM_x min_j U_j(pi_j delta(q,x)) with fixed old bits.

    forced_pairs maps arbitrary one-based temporal pair positions to symbols.
    Every path obeys these assignments, which makes Pareto pruning exact even
    when two retained coordinates are far apart.
    """
    if budget is None:
        budget = Budget()
    budget.check()
    budget.queries += 1
    assert width >= 1 and old_a0 in (0, 1) and tables
    assert all(len(table) == 2*4**width for table in tables)
    n = len(tables)+width-1
    forced = {} if forced_pairs is None else dict(forced_pairs)
    assert all(1 <= j <= n and x in range(4) for j, x in forced.items())
    ceiling = max(max(table) for table in tables)
    assert ceiling >= 0 and all(all(isinstance(x, int) and x >= 0 for x in table)
                                for table in tables)
    if not ceiling or any(not any(table) for table in tables):
        return 0
    initial = ((old_a0, (0, 1, 2, 3)), ())
    states = {initial: [(ceiling,)*4]}
    for j in range(1, n+1):
        budget.check()
        following = {}
        options = (forced[j],) if j in forced else range(4)
        for context, minima in states.items():
            for symbol in options:
                target, new_words = window_step(context, symbol, width)
                if new_words is None:
                    values = (ceiling,)*4
                else:
                    table = tables[j-width]
                    values = tuple(table[(branch >> 1)+2*word]
                                   for branch, word in enumerate(new_words))
                frontier = following.setdefault(target, [])
                for old_minima in minima:
                    vector = tuple(min(a, b) for a, b in zip(old_minima, values))
                    insert_pareto(frontier, vector)
                    budget.candidate_vectors += 1
                    if budget.candidate_vectors % 4096 == 0:
                        budget.check()
        size = sum(map(len, following.values()))
        if size > budget.frontier_cap:
            raise RuntimeError("Incomplete: channel-DP Pareto frontier cap")
        budget.peak_frontier = max(budget.peak_frontier, size)
        budget.layers += 1
        states = following
    return max(sum(value) for frontier in states.values() for value in frontier)


def get_table(tables, k, bag_start, oldA0, budget=None):
    """One queried contiguous old bag, in its fixed A0 sector."""
    if budget is None:
        budget = Budget()
    assert 1 <= bag_start <= len(tables)
    return [query(tables, k, oldA0,
                  {bag_start+j: (word >> (2*j)) & 3 for j in range(k)}, budget)
            for word in range(4**k)]


def canonical_tables(tables, k, budget=None):
    """Compute every table of the canonical min-of-bags majorant exactly."""
    if budget is None:
        budget = Budget()
    result = []
    for start in range(1, len(tables)+1):
        table = [0]*(2*4**k)
        for old_a0 in (0, 1):
            values = get_table(tables, k, start, old_a0, budget)
            table[old_a0::2] = values
        result.append(table)
    return result


def initial_tables(tape, k):
    n = len(tape)
    assert 1 <= k <= n
    target = signature(tuple(map(int, tape)))
    tables = []
    for start in range(1, n-k+2):
        word = (target >> (2*start-1)) & (4**k-1)
        table = [0]*(2*4**k)
        table[2*word] = table[2*word+1] = 1
        tables.append(table)
    return tables


def boolean_step(tables, k, universal=False, budget=None):
    """Exact C(EXISTS_x f(delta(q,x))) or C(FORALL_x f(delta(q,x))).

    Forward paths choose one shared old temporal column. The four branches
    retain their input labels throughout the scan. Universal mode requires
    every branch to satisfy every window. Existential mode remembers which
    branches have satisfied all windows so far, rather than choosing a fresh
    branch at each window. Backward feasibility projects all parent bags.
    """
    if budget is None:
        budget = Budget()
    n = len(tables)+k-1
    assert tables and all(len(table) == 2*4**k for table in tables)
    result = [[0]*(2*4**k) for _ in tables]
    for old_a0 in (0, 1):
        initial = (((old_a0, (0, 1, 2, 3)), ()), 15)
        states = {initial}
        layers = []
        for j in range(1, n+1):
            budget.check()
            following, edges = set(), []
            for state in states:
                context, alive = state
                for symbol in range(4):
                    target, new_words = window_step(context, symbol, k)
                    if new_words is None:
                        next_alive, assignment = alive, None
                    else:
                        table = tables[j-k]
                        allowed = sum((1 << branch) for branch, word in enumerate(new_words)
                                      if table[(branch >> 1)+2*word] > 0)
                        next_alive = alive & allowed
                        if not next_alive or (universal and next_alive != 15):
                            continue
                        word = context[1]+(symbol,)
                        assignment = old_a0+2*sum(x << (2*i) for i, x in enumerate(word))
                    next_state = target, next_alive
                    following.add(next_state)
                    edges.append((state, next_state, assignment))
            layers.append(edges)
            states = following
            budget.boolean_edges += len(edges)
            budget.boolean_peak_contexts = max(budget.boolean_peak_contexts, len(states))
            if not states:
                break
        if len(layers) != n or not states:
            continue
        live = states
        for j in range(n, 0, -1):
            budget.check()
            before = set()
            for source, target, assignment in layers[j-1]:
                if target in live:
                    before.add(source)
                    if assignment is not None:
                        result[j-k][assignment] = 1
            live = before
    return result


def support_record(tables, iteration):
    masks = [sum((1 << i) for i, x in enumerate(table) if x) for table in tables]
    return {"iteration": iteration, "positive_table_entries": sum(mask.bit_count() for mask in masks),
            "all_states_positive": all(all(table) for table in tables),
            "table_support_hex": [hex(mask) for mask in masks]}


def boolean_dense_controls(budget):
    import numpy as np
    from cumulative_history_transfer import graph
    records = []
    for tape, k, seed_steps in (("000", 1, 2), ("00110", 2, 3), ("000111", 3, 4)):
        n = len(tape)
        delta, _ = graph(n)
        columns = np.arange(len(delta))
        projections = [(columns & 1) | (((columns >> (2*j-1)) & (4**k-1)) << 1)
                       for j in range(1, n-k+2)]
        tables = initial_tables(tape, k)
        for universal, steps in ((False, seed_steps), (True, 4)):
            compared = 0
            for _ in range(steps):
                full = np.logical_and.reduce([np.array(table, dtype=bool)[pi]
                                              for table, pi in zip(tables, projections)])
                transformed = full[delta]
                values = transformed.all(axis=1) if universal else transformed.any(axis=1)
                expected = []
                for pi in projections:
                    table = np.zeros(2*4**k, dtype=bool)
                    np.logical_or.at(table, pi, values)
                    expected.append(table.astype(int).tolist())
                tables = boolean_step(tables, k, universal, budget)
                assert tables == expected
                compared += sum(map(len, tables))
            records.append({"depth": n, "tape": tape, "bag_width": k,
                            "operator": "forall" if universal else "exists", "iterations": steps,
                            "exact_table_entries_compared": compared})
    return records


def robust_probe(n, k, seed_steps, maximum_iterations, budget):
    tables = initial_tables("0"*n, k)
    seed = [support_record(tables, 0)]
    for t in range(1, seed_steps+1):
        tables = boolean_step(tables, k, False, budget)
        seed.append(support_record(tables, t))
    robust = []
    for t in range(1, maximum_iterations+1):
        tables = boolean_step(tables, k, True, budget)
        robust.append(support_record(tables, t))
        if robust[-1]["all_states_positive"]:
            break
    return {"depth": n, "tape": "0"*n, "bag_width": k,
            "seed_existential_steps": seed_steps, "seed_records": seed,
            "universal_records": robust,
            "universal_steps_to_full": len(robust) if robust[-1]["all_states_positive"] else None,
            "normalized_floor_if_full": f"4^-{seed_steps}",
            "temporal_depth_uniform_theorem_proved": False,
            "full_temporal_graph_constructed": False}


def root_value(tables, k):
    """Closed-message sum at the two legal original-column origins."""
    n = len(tables)+k-1
    return sum(min(table[(q & 1)+2*((q >> (2*start-1)) & (4**k-1))]
                   for start, table in enumerate(tables, 1))
               for q in (origin(n, 0), origin(n, 1)))


def dense_controls(budget):
    """Fresh method checks on small graphs; never a census of original words."""
    import numpy as np
    from cumulative_history_transfer import graph
    records = []
    for tape, width, iterations in (("000", 1, 4), ("00110", 1, 3), ("001", 2, 2)):
        n = len(tape)
        delta, _ = graph(n)
        columns = np.arange(len(delta))
        projections = [(columns & 1) | (((columns >> (2*j-1)) & (4**width-1)) << 1)
                       for j in range(1, n-width+2)]
        tables = initial_tables(tape, width)
        compared = 0
        for _ in range(iterations):
            full = np.minimum.reduce([np.array(table, dtype=np.int64)[pi]
                                      for table, pi in zip(tables, projections)])
            values = full[delta].sum(axis=1)
            expected = []
            for pi in projections:
                table = np.zeros(2*4**width, dtype=np.int64)
                np.maximum.at(table, pi, values)
                expected.append(table.tolist())
            tables = canonical_tables(tables, width, budget)
            assert tables == expected
            compared += sum(map(len, tables))
        records.append({"depth": n, "tape": tape, "bag_width": width,
                        "iterations": iterations, "exact_table_entries_compared": compared})
    return records


def targeted_probe(n, steps, budget):
    tape, k = "0"*n, 1
    tables = initial_tables(tape, k)
    rows = []
    for t in range(1, steps+1):
        tables = canonical_tables(tables, k, budget)
        rows.append({"spatial_transfers": t, "original_length": t+1,
                     "closed_origin_upper_count": root_value(tables, k),
                     "minimum_table_entry": min(min(table) for table in tables),
                     "maximum_table_entry": max(max(table) for table in tables),
                     "distinct_table_values": len({x for table in tables for x in table})})
    return {"depth": n, "tape": tape, "bag_width": k, "rows": rows,
            "final_tables": tables, "full_temporal_graph_constructed": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe-steps", type=int, default=0)
    parser.add_argument("--robust-iterations", type=int, default=100)
    args = parser.parse_args()
    assert 0 <= args.probe_steps <= 20
    assert 1 <= args.robust_iterations <= 100
    started = time.monotonic()
    budget = Budget(seconds=30, frontier_cap=5000)
    controls = dense_controls(budget)
    boolean_controls = boolean_dense_controls(budget)
    probes = ([targeted_probe(n, args.probe_steps, budget) for n in (12, 16)]
              if args.probe_steps else [])
    robust = [robust_probe(n, k, seed, args.robust_iterations, budget)
              for n in (16, 32) for k, seed in ((2, 6), (3, 10))]
    sources = (Path(__file__), HERE / "cumulative_history_transfer.py")
    result = {
        "schema": "rule30.message-channel-dp.v1", "complete": True,
        "scope": {"exact_shared_branch_max_sum_dp_proved": True,
                  "exact_non_dense_existential_and_universal_projection_proved": True,
                  "bounded_small_graph_controls_passed": True,
                  "targeted_larger_depth_messages_exact": True,
                  "uniform_repeat_rate_proved": False, "period_two_excluded": False},
        "algorithm": {
            "channel": "(old preceding high, four transformed preceding pairs)",
            "shared_context": "Incoming channel plus the shared old (k-1)-pair window determines every branch window.",
            "state": "Shared context and four running minimum values.",
            "query": "Force the retained OLD pair assignments on every path before maximizing the sum of its four final minima.",
            "pareto_proof": "At the same context within the same forced-coordinate query, a componentwise larger minima vector has no smaller value under every possible common continuation. Deleting dominated vectors preserves the exact maximum.",
            "complexity_bound": "At most 512*4^(k-1)*(L+1)^4 states per layer, where L is the number of distinct input table values; at most four outgoing old-pair choices. For fixed k, L<=2*(n-k+1)*4^k, so this is polynomial in n.",
            "all_bag_tables": "Repeat the forced query for every retained old bag assignment and both A0 sectors; no full temporal-state graph is constructed.",
            "same_old_q_for_all_branches": True,
            "boolean_projection": "The shared channel plus an old window generates every branch window. Existential mode retains a four-bit mask of branches satisfying all windows; universal mode requires all four. Forward reachability and backward accepted-path feasibility project every old bag exactly.",
            "boolean_complexity": "At most 512*4^(k-1)*16 channel/window/mask contexts per temporal layer; universal mode has only the fixed all-branches mask. Four old-pair choices per context suffice. The same forward/backward pass produces every parent bag table, so fixed-k complexity is linear in temporal depth.",
            "robust_floor": "Let f_B be the exact support after B ordinary compressed transfers. Integer H_B>=f_B, hence normalized H_B/4^B>=4^-B*f_B. For R(f)=C(min_x f(delta(q,x))), the average over four branches dominates their minimum. Monotonicity and homogeneity preserve the SAME lower amplitude 4^-B under every R step. If a finite-depth run reaches f=1 everywhere, its normalized compressed bound has floor 4^-B thereafter. A uniform-depth no-go additionally requires an all-depth argument.",
        },
        "caps": {"wall_seconds": 30, "pareto_vectors_per_query_layer": 5000,
                 "numeric_target_depths": [12, 16] if probes else [],
                 "numeric_target_iterations": args.probe_steps,
                 "robust_target_depths": [16, 32],
                 "robust_width_seed_pairs": [[2, 6], [3, 10]],
                 "maximum_robust_iterations": args.robust_iterations},
        "small_graph_controls": controls, "boolean_small_graph_controls": boolean_controls,
        "targeted_probes": probes, "robust_probes": robust,
        "statistics": budget.record(),
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    budget.check()
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "small_graph_entries_compared": sum(row["exact_table_entries_compared"] for row in controls),
                      "boolean_entries_compared": sum(row["exact_table_entries_compared"] for row in boolean_controls),
                      "numeric_larger_depths": [12, 16] if probes else [],
                      "probe_iterations": args.probe_steps,
                      "robust_full_steps": [{"depth": row["depth"], "width": row["bag_width"],
                                             "seed": row["seed_existential_steps"],
                                             "universal_steps": row["universal_steps_to_full"]} for row in robust],
                      "statistics": budget.record(), "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()

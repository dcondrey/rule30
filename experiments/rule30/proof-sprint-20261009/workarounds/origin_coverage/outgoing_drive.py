from __future__ import annotations

import hashlib
import json
from pathlib import Path

from finite_bridge import origin
from origin_defects import driven, full_history, packed_completion

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
DRIVE_WORD = 12


def word_bits(word):
    return [(word >> t) & 1 for t in range(4)]


def controlled(row, word):
    history = [row]
    for boundary in word_bits(word):
        row = ((row << 1) | boundary) ^ (row | (row >> 1))
        history.append(row)
    return history


def transfer(row, width, word):
    rows = controlled(row, word)
    outgoing = sum(((rows[t] >> (width - 1)) & 1) << t for t in range(4))
    return rows[-1] & ((1 << width) - 1), outgoing


def table(width):
    return [list(transfer(u + (r << width), width, alpha))
            for alpha in range(16) for u in range(1 << width) for r in range(16)]


def cascade_case(seed, width, blocks, onset=None):
    rows = driven(seed, 4*blocks)
    tails = [rows[0] >> width]
    prefixes = [rows[0] & ((1 << width) - 1)]
    schedule = []
    inner_histories = []
    for k in range(blocks):
        beta = sum(((rows[4*k+t] >> (width - 1)) & 1) << t for t in range(4))
        inner = controlled(tails[-1], beta)
        assert inner == [row >> width for row in rows[4*k:4*k+5]]
        tails.append(inner[-1])
        prefixes.append(rows[4*k+4] & ((1 << width) - 1))
        schedule.append(beta)
        inner_histories.append([hex(row) for row in inner])
    result = {"seed": str(seed), "width": width, "blocks": blocks,
              "right_rows_hex": [hex(row) for row in rows], "prefixes": prefixes,
              "tails_hex": [hex(row) for row in tails], "outgoing_drive_words": schedule,
              "complete_inner_histories_hex": inner_histories,
              "singleton_origin": onset is not None,
              "infinite_center_compatibility": False}
    if onset is not None:
        history = origin(onset)
        assert seed == history[-1] >> (onset + 1)
        future = full_history(history[-1], 4*blocks)
        errors = [(row >> (onset + t) & 1) ^ word_bits(DRIVE_WORD)[t % 4]
                  for t, row in enumerate(future)]
        columns = packed_completion(rows)
        defects = [(history[-1] >> onset & 1) ^ 0]
        defects += [(column & 1) ^ (history[-1] >> (onset - j) & 1 if j <= onset else 0)
                    for j, column in enumerate(columns[1:], 1)]
        result.update(onset=onset,
                      complete_singleton_history_hex=[hex(row) for row in history + future[1:]],
                      actual_center_errors=errors, origin_defects=defects,
                      inverse_columns_hex=[hex(column) for column in columns],
                      first_mismatch=next((t for t, bit in enumerate(errors) if bit), None))
    return result


def potential_graph(rewrite):
    vertices = [u for u in range(128) if u & 3]
    edges = []
    for u in vertices:
        for r in range(256):
            p, q = rewrite["transitions"][256*u+r]
            tail = controlled(r, DRIVE_WORD)[-1]
            edges.append((u, p, r, q, (tail ^ q) - tail))
    distance = {u: 0 for u in vertices}
    predecessor = {}
    changed = None
    for _ in vertices:
        changed = None
        for u, p, r, q, delta in edges:
            if distance[p] < distance[u] + delta:
                distance[p] = distance[u] + delta
                predecessor[p] = (u, p, r, q, delta)
                changed = p
        if changed is None:
            potential = {str(u): -distance[u] for u in vertices}
            assert all(potential[str(u)] - potential[str(p)] >= delta
                       for u, p, r, q, delta in edges)
            return {"vertices": len(vertices), "edges": len(edges),
                    "positive_cycle": None, "potential": potential,
                    "whole_orbit_rank_proved": False}
    for _ in vertices:
        changed = predecessor[changed][0]
    end, current = changed, changed
    cycle = []
    while True:
        edge = predecessor[current]
        cycle.append(edge)
        current = edge[0]
        if current == end:
            break
    cycle.reverse()
    assert sum(edge[-1] for edge in cycle) > 0
    assert all(edge[1] == cycle[(i+1) % len(cycle)][0] for i, edge in enumerate(cycle))
    return {"vertices": len(vertices), "edges": len(edges), "potential": None,
            "positive_cycle": [{"prefix": u, "next_prefix": p, "tail": r,
                                "fault": q, "tail_increment": delta,
                                "combined_rows_hex": [hex(row) for row in controlled(u + 128*r, DRIVE_WORD)],
                                "unfaulted_tail_rows_hex": [hex(row) for row in controlled(r, DRIVE_WORD)]}
                               for u, p, r, q, delta in cycle],
            "whole_orbit_rank_proved": False,
            "cycle_is_one_legal_orbit": False}


def main():
    rewrite = json.loads((HERE / "relay_rewrite.json").read_text())
    loops = []
    for u in range(128):
        if not u & 3:
            continue
        for r in range(256):
            p, q = rewrite["transitions"][256*u+r]
            tail = controlled(r, DRIVE_WORD)[-1]
            increment = (tail ^ q) - tail
            if p == u and increment > 0:
                loops.append((u + (r << 7), u, r, q, increment))
    smallest = min(loops) if loops else None
    if smallest is not None:
        seed, u, r, q, increment = smallest
        rank = {"seed": seed, "prefix": u, "tail": r, "fault": q,
                "tail_increment": increment,
                "combined_rows_hex": [hex(row) for row in controlled(seed, DRIVE_WORD)],
                "unfaulted_tail_rows_hex": [hex(row) for row in controlled(r, DRIVE_WORD)]}
    else:
        rank = None
    births = []
    for r in range(16):
        if r & 3:
            seed = 6 + 8*r
            p, beta = transfer(seed, 3, DRIVE_WORD)
            assert (p, beta) == (7, 13)
            births.append({"tail_prefix": r, "prefix": p, "outgoing_drive_word": beta})
    changed = None
    for seed in range(512):
        if seed & 7 != 6 or not (seed >> 3) & 3:
            continue
        rows = driven(seed, 8)
        beta = [transfer(rows[4*k], 3, DRIVE_WORD)[1] for k in range(2)]
        repeated = controlled(rows[4] >> 3, beta[0])[-1]
        actual = rows[8] >> 3
        if beta[0] != beta[1] and repeated != actual:
            changed = {"seed": seed, "outgoing_drive_words": beta,
                       "repeated_word_tail_hex": hex(repeated), "actual_tail_hex": hex(actual),
                       "right_rows_hex": [hex(row) for row in rows]}
            break
    assert changed is not None
    sources = [Path(__file__), HERE / "origin_defects.py", HERE / "finite_bridge.py",
               HERE / "PREREGISTRATION.md", HERE / "relay_rewrite.json"]
    data = {"tables": {str(width): table(width) for width in (3, 7)},
            "table_order": "alpha, prefix u, four tail bits r; bits read low cell/early time first",
            "prefix_potential_self_loop": rank, "increasing_self_loop_count": len(loops),
            "prefix_potential_graph": potential_graph(rewrite),
            "birth_output_cones": births, "repeated_birth_drive_counterexample": changed,
            "complete_cascade_controls": [cascade_case(changed["seed"], 3, 16)]
            + [cascade_case(origin(T)[-1] >> (T + 1), width, 16, T)
               for T in (6, 20) for width in (3, 7)],
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "scope": "Exact outgoing-drive factorization and finite counterexamples; no termination rank",
            "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in sources}}
    (HERE / "outgoing_drive.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"local_transfer_cones": sum(len(value) for value in data["tables"].values()),
                      "prefix_potential_self_loop": rank, "birth_output_cones": len(births),
                      "prefix_potential_graph": data["prefix_potential_graph"],
                      "repeated_birth_drive_counterexample": changed,
                      "all_onset_exclusion_proved": False}))


if __name__ == "__main__":
    main()

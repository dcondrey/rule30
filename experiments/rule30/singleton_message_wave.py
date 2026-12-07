"""A positive all-depth precision floor for singleton minimum upper messages.

For alpha=0^n, n>=3, normalized canonical singleton messages are >=5/64
at every column after n spatial transfers. Local wave witnesses and an exact
depth-four base, together with the proved inverse-front factorization, certify
all temporal depths. This is a message obstruction, not a mortality result.
"""
from __future__ import annotations

from itertools import product
import hashlib
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "singleton-message-wave.json"
from terminal_window_message_certificate import channel_certificate, full_column, local


def zero_signature(n):
    return sum((0 if j % 2 else 3) << (2*j-1) for j in range(1, n+1))


def singleton_envelope(values, n):
    tables = [[0]*8 for _ in range(n)]
    for q, value in enumerate(values):
        for j in range(n):
            i = (q & 1) + 2*((q >> (2*j+1)) & 3)
            tables[j][i] = max(tables[j][i], value)
    lifted = [min(tables[j][(q & 1) + 2*((q >> (2*j+1)) & 3)]
                  for j in range(n)) for q in range(len(values))]
    return lifted, tables


def base_certificate():
    records = []
    for n in (3, 4):
        size, target = 2*4**n, zero_signature(n)
        value = [int(q in (target, target+1)) for q in range(size)]
        edges = [[full_column(q, n, x) for x in range(4)] for q in range(size)]
        levels = []
        for step in range(1, 4):
            required = [sum(value[z] for z in row) for row in edges]
            value, tables = singleton_envelope(required, n)
            assert all(a >= b for a, b in zip(value, required))
            levels.append({"spatial_step": step, "tables": tables})
        allowed = [q for q in range(size) if n == 3 or ((q >> 8) & 1) == 0]
        minimum = min(value[q] for q in allowed)
        assert minimum == 5
        records.append({"temporal_depth": n, "columns": size,
                        "three_step_tables": levels,
                        "base_cylinder": "all columns" if n == 3 else "A4=0",
                        "minimum_numerator": minimum, "denominator": 64})
    return records


def inverse_tail_cycle():
    memories = [(0, 0, 0)]*3
    rows = []
    for j in range(1, 7):
        output = 0 if j % 2 else 3
        for t in range(3):
            old_a, new_a, new_b = memories[t]
            u, v = output >> 1, output & 1
            a, b = u ^ (v | new_a), v ^ (old_a | new_b)
            memories[t] = (a, u, v)
            output = 2*a+b
        rows.append({"temporal_layer": j, "third_inverse_pair": output,
                     "three_inverse_memories": tuple(memories)})
    assert rows[3]["three_inverse_memories"] == rows[5]["three_inverse_memories"]
    assert [r["third_inverse_pair"] for r in rows] == [0, 1, 3, 0, 3, 0]
    return {"rows": rows, "cycle_starts_after_layer": 4, "cycle_period": 2,
            "tail_pairs_from_layer_five": "3,0,3,0,...", "A4": 0}


def wave_local_identities():
    reset_records, interface_records = [], []
    # A physical cut satisfies u=p XOR(v OR a_previous_new), so these
    # are exactly its possible old-high/new-pair triples.
    cuts = {(p, p ^ (v | a), v) for p, v, a in product((0, 1), repeat=3)}
    assert len(cuts) == 6
    for p, u, v in sorted(cuts):
        first = local(p, 1, 1-p, 2*u+v)  # old pair3-p
        assert first < 2
        second = local(1, 0, 0, first)   # old pair0
        assert second == 3
        third = local(0, 1, 1, second)  # old pair3
        fourth = local(1, 0, 0, third)  # old pair0
        assert (third, fourth) == (0, 3)
        reset_records.append({"cut": (p, u, v), "old_interface": (3-p, 0),
                              "new_interface": (first, second)})
    for A, B in product((0, 1), repeat=2):
        p, entering = (B, 0) if A == 0 else (0, 2)
        first = local(p, A, B, entering)
        second = local(A, 0, 1-A, first)
        assert first < 2 and second == 3
        interface_records.append({"pinned_pair": 2*A+B, "constant_channel": (p, entering),
                                  "following_old_pair": 1-A, "new_pairs": (first, second)})
    return {"physical_cut_reset_cases": reset_records,
            "arbitrary_interface_pair_cases": interface_records}


def wave_indicator(q, n, d):
    if d < n and ((q >> (2*(d+1))) & 1):
        return 0
    return int(all(((q >> (2*j-1)) & 3) == (3 if (j-d) % 2 == 0 else 0)
                   for j in range(d+2, n+1)))


def constant_prefix(A0, d, boundary, entering):
    """Finite targeted witness constructor; all-length existence uses closure."""
    states = {(A0, (0, 1, 2, 3)): ()}
    for _ in range(d):
        following = {}
        for (p, function), word in states.items():
            for uv in range(4):
                u, v = uv >> 1, uv & 1
                channel = u, tuple(local(p, u, v, x) for x in function)
                following.setdefault(channel, word + (uv,))
        states = following
    return states[boundary, (entering,)*4]


def completion(A0, n, d, pinned_layer, pinned_pair):
    pairs = [0]*n
    if pinned_layer == d+1:
        A, B = pinned_pair >> 1, pinned_pair & 1
        p, entering = (B, 0) if A == 0 else (0, 2)
        pairs[:d] = constant_prefix(A0, d, p, entering)
        pairs[d] = pinned_pair
        if d+1 < n:
            pairs[d+1] = 1-A
    elif pinned_layer == d+2:
        A = 1-pinned_pair
        pairs[:d] = constant_prefix(A0, d, 0, 2*A)
        pairs[d], pairs[d+1] = 2*A, pinned_pair
    else:
        if pinned_layer <= d:
            pairs[pinned_layer-1] = pinned_pair
        pairs[d] = 3-(pairs[d-1] >> 1)
        if d+1 < n:
            pairs[d+1] = 0
    for j in range(d+3, n+1):
        pairs[j-1] = 3 if (j-d) % 2 else 0
    assert pairs[pinned_layer-1] == pinned_pair
    return A0 + sum(uv << (2*j-1) for j, uv in enumerate(pairs, 1))


def bounded_wave_completions():
    checks = 0
    for n in range(4, 9):
        for d in range(3, n):
            for A0 in (0, 1):
                for j in range(1, n+1):
                    allowed = (range(4) if j <= d+1 else (0, 1) if j == d+2
                               else (3 if (j-d) % 2 else 0,))
                    for pair in allowed:
                        q = completion(A0, n, d, j, pair)
                        assert q & 1 == A0
                        assert ((q >> (2*j-1)) & 3) == pair
                        assert all(wave_indicator(full_column(q, n, x), n, d)
                                   for x in range(4))
                        checks += 1
    return {"singleton_projection_witnesses": checks,
            "all_four_original_inputs_per_witness": True,
            "tested_depths": [4, 5, 6, 7, 8]}


def main():
    started = time.monotonic()
    base = base_certificate()
    tail = inverse_tail_cycle()
    _, channels = channel_certificate()
    local_identities = wave_local_identities()
    witnesses = bounded_wave_completions()
    assert time.monotonic() - started < 15
    sources = [Path(__file__), HERE / "terminal_window_message_certificate.py",
               ROOT / "docs/rule30/RESULTS-inverse-message-front.md",
               ROOT / "docs/rule30/RESULTS-terminal-window-message-obstruction.md"]
    result = {
        "scope": {"all_n_singleton_canonical_floor_proved": True,
                  "wider_bag_classes_excluded": False, "desired_count_bound_refuted": False,
                  "finite_frontier_mortality_proved": False},
        "theorem": {"tape": "0^n", "n_at_least": 3, "spatial_transfers_at_least": "n",
                    "normalized_global_floor": "5/64", "fixed_original_root_floor": "5/64"},
        "finite_base": base, "canonical_inverse_tail": tail,
        "constant_channel_dependency": channels, "wave_local_identities": local_identities,
        "bounded_completion_checks": witnesses,
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources}, "elapsed_seconds": time.monotonic() - started}
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"base_floor": "5/64", "all_n_at_least": 3,
                      "wave_witnesses": witnesses["singleton_projection_witnesses"],
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()

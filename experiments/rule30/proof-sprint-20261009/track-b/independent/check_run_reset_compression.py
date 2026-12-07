"""Exact run/reset and physical defect-cone checks; no P1 closure."""
from __future__ import annotations

from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
INVERSE = ROOT / "experiments/rule30/local-manifold-coordinates/inverse_order_checks.py"
FORWARD = ROOT / "experiments/rule30/right-response-target/check_targets.py"
FRONTIER = HERE / "check_correlated_frontier.py"
inverse = runpy.run_path(str(INVERSE))
maps = inverse["inverse_pair_maps"](30)
rule_bit = inverse["rule_bit"]
forward = runpy.run_path(str(FORWARD))
predecessors = runpy.run_path(str(FRONTIER))["predecessors"]
DFA = ((1, 0), (1, 2), (4, 3), (1, 1), (5, 5), (5, 5))
IMAGES = (
    ({0, 1, 2, 3}, {0, 1, 2}),
    ({0, 2, 3}, {0, 3}, {0, 2}),
    ({1, 2},), ({0, 1},), ({2, 3},),
    ({0}, {1}, {2}, {3}),
)


def reset_product() -> tuple[int, int]:
    initial = (0, frozenset(range(4)))
    pending = deque([initial])
    seen = {initial}
    transitions = 0
    while pending:
        state, image = pending.popleft()
        assert set(image) in IMAGES[state]
        assert (len(image) == 1) == (state == 5)
        for bit in (0, 1):
            child = (DFA[state][bit], frozenset(maps[bit][s] for s in image))
            assert set(child[1]) in IMAGES[child[0]]
            transitions += 1
            if child not in seen:
                seen.add(child)
                pending.append(child)
    return len(seen), transitions


def primitive(word: tuple[int, ...]) -> tuple[int, ...]:
    for length in range(1, len(word) + 1):
        if len(word) % length == 0 and word == word[:length] * (len(word) // length):
            return word[:length]
    raise AssertionError("nonempty periodic word required")


def cyclic_step(word: tuple[int, ...]) -> tuple[int, ...]:
    n = len(word)
    return tuple(rule_bit(30, word[(j + 1) % n], word[j], word[(j - 1) % n])
                 for j in range(n))


def periodic_parents(word: tuple[int, ...]) -> set[tuple[int, ...]]:
    result = set()
    for state in range(4):
        positions = {}
        parts = []
        while state not in positions:
            positions[state] = len(parts)
            emitted = []
            for bit in word:
                state = maps[bit][state]
                emitted.append(state >> 1)
            parts.append(tuple(emitted))
        start = positions[state]
        cycle = tuple(itertools.chain.from_iterable(parts[start:]))
        assert len(cycle) <= 3 * len(word)
        aligned = primitive((cycle[-1],) + cycle[:-1])
        target = word * (len(cycle) // len(word))
        assert cyclic_step(aligned) * (len(cycle) // len(aligned)) == target
        result.add(aligned)
    return result


def defect_terminal_set(w: tuple[int, ...], r: int, q: int,
                        k: int, rule: int) -> set[int]:
    width = len(w) * q + 1
    continuation = (w[r:] + w[:r]) * q
    frontier = set()
    for block in range(1 << width):
        row = block
        for boundary in continuation:
            row = forward["step_table"](row, boundary, rule)
        if (block ^ row) & 1:
            frontier.add(block)
    earlier = w * k + w[:r]
    for boundary in reversed(earlier):
        branches = [parent for block in frontier
                    for parent in predecessors(block, width, boundary, rule)]
        assert len(branches) == len(set(branches))
        frontier = set(branches)
        width += 1
    return frontier


def main() -> None:
    graph_states, graph_edges = reset_product()
    run_checks = 0
    motifs = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 1))
    for entering in range(4):
        for bit in (0, 1):
            for length in (0, 1, 2, 3, 4, 5, 6, 7, 31, 32, 33, 127, 128, 129):
                state = entering
                actual = []
                for _ in range(length):
                    state = maps[bit][state]
                    actual.append(state >> 1)
                expected = ([int(entering != 0)] * length if bit == 0
                            else [motifs[entering][j % 3] for j in range(length)])
                assert actual == expected
                if bit == 0 and length >= 2:
                    assert state == (0 if entering == 0 else 3)
                run_checks += 1

    period_checks = 0
    for length in range(1, 8):
        for word in itertools.product((0, 1), repeat=length):
            assert periodic_parents(word)
            period_checks += 1

    chain = [(1,)]
    for _ in range(24):
        parents = periodic_parents(chain[-1])
        chain.append(max(parents, key=lambda word: (len(word), word)))
    assert len(set(chain)) == len(chain)
    embedded = []
    embedding_checks = 0
    for depth, word in enumerate(chain):
        period = len(word)
        terminal_time = 2 * period + depth + 3
        seed = sum(word[(-j) % period] << (j - 1)
                   for j in range(1, terminal_time + 2))
        row = seed
        periodic_row = word
        drive = []
        for clock in range(terminal_time):
            boundary = periodic_row[0]
            drive.append(boundary)
            previous_row = row
            row = forward["step_table"](previous_row, boundary, 30)
            assert row == forward["step_packed"](previous_row, boundary, 30)
            periodic_row = cyclic_step(periodic_row)
            cone_width = terminal_time - clock
            expected = sum(periodic_row[(-j) % period] << (j - 1)
                           for j in range(1, cone_width + 1))
            assert row & ((1 << cone_width) - 1) == expected
            embedding_checks += 1
        assert row & 1 == 0
        assert not any(drive[depth + 1:])
        # Reconstruct only the actual successful queue branch, keeping every clock.
        physical = seed
        history = [physical]
        for boundary in drive:
            physical = forward["step_packed"](physical, boundary, 30)
            history.append(physical)
        block = 0
        width = 1
        for clock in range(terminal_time - 1, -1, -1):
            actual_parent = history[clock] & ((1 << (width + 1)) - 1)
            assert actual_parent in predecessors(block, width, drive[clock], 30)
            block = actual_parent
            width += 1
            embedding_checks += 1
        assert block == seed
        embedded.append({"depth": depth, "primitive_period": period,
                         "terminal_time": terminal_time,
                         "word_high_to_low": "".join(map(str, word)),
                         "boundary_word": "".join(map(str, drive))})

    defect_cases = defect_seed_checks = 0
    for rule in (30, 90):
        for p in range(1, 4):
            for w in itertools.product((0, 1), repeat=p):
                for r in range(p):
                    if w[r]:
                        continue
                    for q in (1, 2):
                        for k in (0, 1):
                            terminal = defect_terminal_set(w, r, q, k, rule)
                            cone_width = p * (k + q) + r + 1
                            expected = set()
                            for seed in range(1 << cone_width):
                                row = seed
                                for boundary in w * k + w[:r]:
                                    row = forward["step_packed"](row, boundary, rule)
                                earlier = row & 1
                                for boundary in (w[r:] + w[:r]) * q:
                                    row = forward["step_packed"](row, boundary, rule)
                                if earlier != row & 1:
                                    expected.add(seed)
                                defect_seed_checks += 1
                            assert terminal == expected
                            defect_cases += 1
    control_checks = 0
    for q in (1, 2, 3, 7, 15, 31):
        for exponent in range(q.bit_length() + 2, q.bit_length() + 6):
            k = (1 << exponent) - q
            assert (k.bit_length() - 1) % 2 != ((k + q).bit_length() - 1) % 2
            control_checks += 1
    transport_checks = 0
    for a, c, r, da, dc, dr in itertools.product((0, 1), repeat=6):
        actual = rule_bit(30, a, c, r) ^ rule_bit(30, a ^ da, c ^ dc, r ^ dr)
        assert actual == (da ^ ((1 ^ r) * dc) ^ ((1 ^ c) * dr) ^ (dc * dr))
        assert (rule_bit(90, a, c, r) ^ rule_bit(90, a ^ da, c ^ dc, r ^ dr)
                == da ^ dr)
        transport_checks += 2
    front_checks = 0
    for j in (2, 3, 4, 7, 15):
        for common in range(16):
            baseline = common << (j - 2)
            for upper_difference in (0, 1, 2, 3):
                delta = (1 | (upper_difference << 1)) << (j - 1)
                for boundary in (0, 1):
                    left = forward["step_table"](baseline, boundary, 30)
                    right = forward["step_table"](baseline ^ delta, boundary, 30)
                    defect = left ^ right
                    assert defect & ((1 << (j - 2)) - 1) == 0
                    assert (defect >> (j - 2)) & 1 == 1 ^ (common & 1)
                    front_checks += 1
    receipt = {
        "scope": "Complete reset criterion and exact cones; LIFO, unary regularity and P1 open.",
        "reset_product_states": graph_states,
        "reset_product_transitions": graph_edges,
        "run_emission_checks": run_checks,
        "periodic_output_words_checked": period_checks,
        "physical_embedding_and_backward_checks": embedding_checks,
        "periodic_ancestor_examples": embedded,
        "defect_word_phase_gap_cases": defect_cases,
        "defect_physical_seed_checks": defect_seed_checks,
        "rule90_log_parity_defect_checks": control_checks,
        "paired_local_transport_checks": transport_checks,
        "nonlinear_front_gate_checks": front_checks,
        "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (Path(__file__).resolve(), INVERSE, FORWARD, FRONTIER)},
    }
    (HERE / "run_reset_compression_checks.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in ("periodic_ancestor_examples", "source_sha256")}))


if __name__ == "__main__":
    main()

"""Finite certificate for the all-length reduction in RESULTS.md."""

import argparse
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXPECTED = {
    "00000000000", "00111001110", "01110011100", "10011100111",
    "11001110011", "11100111001", "11111111111",
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def image(word):
    return tuple((30 >> (4 * a + 2 * b + c)) & 1
                 for a, b, c in zip(word, word[1:], word[2:]))


def admitted(word):
    for time in range(5):
        if any(word[i:i + 3] == (0, 1, 0) for i in range(len(word) - 2)):
            return False
        if time < 4:
            word = image(word)
    return True


def periodic_center_controls():
    counts = {}
    for rule in (30, 90):
        cones = cutoff_fibers = negative_controls = 0
        for period in range(1, 4):
            depth = period + 1
            horizon = depth + 1
            width = horizon + 1
            for right in product((0, 1), repeat=width):
                rows = []
                for word in product((0, 1), repeat=period):
                    center = [word[t % period] for t in range(horizon + 1)]
                    current = tuple(right)
                    first = [current[0]]
                    for t in range(horizon):
                        extended = (center[t],) + current
                        current = tuple((rule >> (4 * a + 2 * b + c)) & 1
                                        for a, b, c in zip(extended, extended[1:], extended[2:]))
                        first.append(current[0])
                    columns = {0: center, 1: first}
                    for j in range(0, -depth, -1):
                        columns[j - 1] = [
                            columns[j][t + 1] ^ (
                                (columns[j][t] | columns[j + 1][t])
                                if rule == 30 else columns[j + 1][t])
                            for t in range(len(columns[j]) - 1)
                        ]
                    initial = tuple(columns[j][0] for j in range(-depth, 1)) + right
                    evolved = initial
                    for t in range(period + 1):
                        require(evolved[depth - t] == center[t],
                                "periodic-center finite cone disagrees")
                        if t < period:
                            evolved = tuple((rule >> (4 * a + 2 * b + c)) & 1
                                            for a, b, c in zip(evolved, evolved[1:], evolved[2:]))
                    block = initial[depth - period + 1:depth + 1]
                    rows.append((word, initial, block))
                    cones += 1
                require(len({row[2] for row in rows}) == 1 << period,
                        "p-cell block does not recover the phase word")
                for coordinate in (-period - 1, -period):
                    fibers = {}
                    for _, row, _ in rows:
                        index = coordinate + depth
                        tail = row[index + 1:]
                        fibers.setdefault(tail, set()).add(row[index])
                    require(all(len(values) == 1 for values in fibers.values()),
                            "left-of-interface conditional fiber is nondeterministic")
                    cutoff_fibers += len(fibers)
                coordinate = -period + 1
                fibers = {}
                for _, row, _ in rows:
                    index = coordinate + depth
                    fibers.setdefault(row[index + 1:], set()).add(row[index])
                require(any(len(values) == 2 for values in fibers.values()),
                        "off-by-one entropy-cutoff control was not rejected")
                negative_controls += 1
        counts[str(rule)] = dict(
            finite_cones=cones,
            deterministic_cutoff_fibers=cutoff_fibers,
            off_by_one_cutoff_rejections=negative_controls,
        )
    return counts


def two_phase_controls():
    width = 6
    output_laws = [Counter(), Counter()]
    center_fibers = [dict(), dict()]
    negative_fibers = 0
    for bits in product((0, 1), repeat=width):
        row = lambda i: 1 - bits[0] if i == -1 else (bits[i] if 0 <= i < width else 0)
        shifted = lambda i: row(i - 1)
        returned = lambda i: shifted(i - 1) ^ shifted(i + 1)
        output_laws[0][tuple(shifted(i) for i in range(width + 1))] += 1
        output_laws[1][tuple(returned(i) for i in range(-1, width))] += 1
        require(returned(0) == row(0) and shifted(0) == 1 - row(0),
                "two-phase center does not have the fixed alternating word")
        for i in range(-3, width):
            require(returned(i) == (row(i - 2) ^ row(i)),
                    "two-step data formula differs")
        for phase, current in enumerate((row, shifted)):
            tail = tuple(current(i) for i in range(1, width))
            center_fibers[phase].setdefault(tail, Counter())[current(0)] += 1
            for i in range(-3, 0):
                expected = 1 - current(0) if phase == 0 and i == -1 else 0
                require(current(i) == expected, "negative-site data not determined by strict right tail")
                negative_fibers += 1
    require(all(len(law) == 1 << width and set(law.values()) == {1}
                for law in output_laws), "two-phase finite block laws not uniform")
    expected_support = {(1 - bits[0],) + bits for bits in product((0, 1), repeat=width)}
    require(all(set(law) == expected_support for law in output_laws),
            "fixed-word two-phase law has the wrong boundary pair")
    require(all(fiber[0] == fiber[1] > 0 for fiber in center_fibers[0].values()),
            "phase-zero center not conditionally fair")
    require(all(set(fiber) == {1 - tail[0]} for tail, fiber in center_fibers[1].items()),
            "phase-one center not conditionally deterministic")
    for a, b, c in product((0, 1), repeat=3):
        require(((240 >> (4 * a + 2 * b + c)) & 1) == a,
                "right-shift numbered rule mismatch")
    return dict(width=width, input_blocks=1 << width,
                output_blocks_per_phase=[len(law) for law in output_laws],
                center_conditional_fibers=[len(fibers) for fibers in center_fibers],
                negative_site_controls=negative_fibers,
                clock_conditioned_e0="1/2", good_inverse_step_gap=2,
                fixed_primitive_center_word="01, up to phase",
                scope="Two distinct data rules with a known alternating clock; not Rule30.")


def verify():
    edges = {"".join(map(str, word)) for word in product((0, 1), repeat=11)
             if admitted(word)}
    require(len(edges) == 48, "admitted edge count differs")
    rounds = [len(edges)]
    while True:
        sources = {word[:-1] for word in edges}
        targets = {word[1:] for word in edges}
        remaining = {word for word in edges
                     if word[:-1] in targets and word[1:] in sources}
        if remaining == edges:
            break
        edges = remaining
        rounds.append(len(edges))
    require(edges == EXPECTED, "essential graph differs from full certificate")
    successors = {}
    for word in edges:
        require(word[:-1] not in successors, "branching in final graph")
        successors[word[:-1]] = word[1:]
    require(set(successors) == set(successors.values()), "not a permutation graph")
    unseen = set(successors)
    cycle_lengths = []
    while unseen:
        first = min(unseen)
        state = first
        length = 0
        while state in unseen:
            unseen.remove(state)
            length += 1
            state = successors[state]
        require(state == first, "final component not a simple cycle")
        cycle_lengths.append(length)
    require(sorted(cycle_lengths) == [1, 1, 5], "unexpected final cycles")

    def periodic_image(word):
        row = tuple(map(int, word))
        return "".join(str((30 >> (4 * row[(i - 1) % len(row)]
                                    + 2 * row[i] + row[(i + 1) % len(row)])) & 1)
                       for i in range(len(row)))

    require(periodic_image("0") == "0", "zero background")
    require(periodic_image("1") == "0", "one background")
    phases = {"00111"[i:] + "00111"[:i] for i in range(5)}
    for word in phases:
        require(periodic_image(word) == word[2:] + word[:2], "five-phase rotation")
    return {"status": "PASS", "input_words_checked": 2048,
            "pruning_edge_counts": rounds, "essential_edges": sorted(edges),
            "essential_cycle_lengths": sorted(cycle_lengths),
            "periodic_center_controls": periodic_center_controls(),
            "two_phase_bounded_recovery_control": two_phase_controls(),
            "scope": "Complete finite graph certificate and finite-cone index controls; written proofs cover all right tails, invariant avoidance decomposition, and the all-period finite entropy interface. Finite cone ensembles are not asserted invariant."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    options = parser.parse_args()
    result = verify()
    result["sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                        for name in ("RESULTS.md", "verify.py")}
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if options.write_receipt:
        (HERE / "verification.json").write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()

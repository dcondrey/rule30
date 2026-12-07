from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def transfer(row: int, mask: int) -> int:
    for phase, boundary in enumerate((0, 0, 1, 1)):
        row = ((row << 1) | boundary) ^ row ^ (row >> 1) ^ (
            (row & (row >> 1)) if mask >> phase & 1 else 0)
    return row


def anf(values: list[int]) -> list[int]:
    coefficients = values[:]
    for bit in range(5):
        for index in range(32):
            if index >> bit & 1:
                coefficients[index] ^= coefficients[index ^ (1 << bit)]
    return [index for index, coefficient in enumerate(coefficients) if coefficient]


def partition(states, table):
    classes = {s: s & 1 for s in states}
    rounds = []
    while True:
        signatures = {s: (s & 1, *(classes[t] for t in table[s])) for s in states}
        labels = {signature: i for i, signature in enumerate(sorted(set(signatures.values())))}
        refined = {s: labels[signatures[s]] for s in states}
        rounds.append(len(labels))
        same = all((classes[a] == classes[b]) == (refined[a] == refined[b])
                   for a in states for b in states)
        classes = refined
        if same:
            return classes, rounds


def distinguishing_word(a, b, table):
    queue, seen = [(a, b, [])], {(a, b)}
    for a, b, word in queue:
        if a & 1 != b & 1:
            return word
        for incoming in range(16):
            pair = table[a][incoming], table[b][incoming]
            if pair not in seen:
                seen.add(pair)
                queue.append((*pair, word + [incoming]))
    return None


def main():
    records = []
    for mask in range(16):
        table = [[transfer(prefix | (incoming << 5), mask) & 31
                  for incoming in range(16)] for prefix in range(32)]
        closed = all(table[s][u] & 3 for s in range(32) if s & 3 for u in range(16))
        states = [s for s in range(32) if not closed or s & 3]
        classes, rounds = partition(states, table)
        groups = [[s for s in states if classes[s] == c] for c in range(max(classes.values()) + 1)]
        sensitive = []
        quotient = []
        for group in groups:
            source = group[0]
            targets = [classes[t] for t in table[source]]
            quotient.append({"members": group, "output": source & 1, "targets": targets})
            choices = next(((a, b) for a in range(16) for b in range(a + 1, 16)
                            if targets[a] != targets[b]), None)
            if choices:
                a, b = choices
                left, right = table[source][a], table[source][b]
                word = distinguishing_word(left, right, table)
                assert word is not None
                sensitive.append({"class": classes[source], "source": source,
                                  "incoming": [a, b], "successors": [left, right],
                                  "distinguishing_suffix": word})
        first = [transfer(s, mask) & 1 for s in range(32)]
        assert all(table[s][u] & 1 == first[s] for s in range(32) for u in range(16))
        terms = anf(first)
        records.append({"mask": mask, "lambda_by_phase": [(mask >> p) & 1 for p in range(4)],
                        "A_closed": closed, "states": states, "transfer": table,
                        "x1_anf_monomials": terms,
                        "degree": max((term.bit_count() for term in terms), default=0),
                        "refinement_class_counts": rounds, "quotient": quotient,
                        "tail_sensitive_classes": sensitive, "autonomous": not sensitive})
        print(json.dumps({"mask": mask, "A_closed": closed, "classes": len(groups),
                          "sensitive_classes": len(sensitive), "degree": records[-1]["degree"]}), flush=True)
    (HERE / "phase_probe.json").write_text(json.dumps({
        "schema": "rule30.period4.phase-ablation.v1", "records": records,
        "scope": "Exact input-driven five-cell machines; arbitrary incoming words are not actual right-tail dynamics."
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()

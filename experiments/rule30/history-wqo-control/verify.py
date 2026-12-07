#!/usr/bin/env python3
"""Check the one fixed-origin subsequence and finite strip controls."""

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
TAPE = (0, 0, 1, 0, 1, 0, 0)
SEED = (2, 0, 0, 0, 1)
EMBEDDING = (0, 1, 3, 6, 7, 8, 9)
MEMORY_TABLE = (
    (0, 6, 5, 7),
    (6, 6, 7, 7),
    (6, 0, 7, 5),
    (0, 0, 5, 5),
    (4, 2, 1, 3),
    (2, 2, 3, 3),
    (2, 4, 3, 1),
    (4, 4, 1, 1),
)


def boolean_scan(word, initial=(0, 0, 0)):
    u, v, p = initial
    emitted = []
    memories = [initial]
    for x in word:
        a, b = x >> 1, x & 1
        v = v ^ (p | b)
        u = u ^ (v | a)
        p = a
        emitted.append(2 * u + v)
        memories.append((u, v, p))
    return tuple(emitted), (u, v, p), tuple(memories)


def table_scan(word):
    memory = 0
    emitted = []
    memories = [(0, 0, 0)]
    for x in word:
        memory = MEMORY_TABLE[memory][x]
        emitted.append(memory >> 1)
        memories.append((memory >> 2, (memory >> 1) & 1, memory & 1))
    return tuple(emitted), memories[-1], tuple(memories)


def original(assignment, length=5):
    return (2 | (assignment & 1),) + tuple(
        2 * ((assignment >> (2 * i - 1)) & 1)
        + ((assignment >> (2 * i)) & 1)
        for i in range(1, length)
    )


def run(word, scan, guard="both", append="fixed", tape=TAPE):
    rows = [word]
    for s in tape:
        emitted, (u, v, _), _ = scan(rows[-1])
        if guard == "both" and (u != s or v != s):
            break
        if guard == "high" and u != s:
            break
        rows.append(emitted + (3 - (s if append == "fixed" else u),))
    return rows


def embedding_matches(first, second, positions, compatible=lambda a, b: a == b):
    return (
        len(positions) == len(first)
        and all(0 <= j < len(second) for j in positions)
        and all(a < b for a, b in zip(positions, positions[1:]))
        and all(compatible(x, second[j]) for x, j in zip(first, positions))
    )


def find_embedding(first, second, compatible=lambda a, b: a == b):
    positions = []
    cursor = 0
    for x in first:
        while cursor < len(second) and not compatible(x, second[cursor]):
            cursor += 1
        if cursor == len(second):
            return None
        positions.append(cursor)
        cursor += 1
    return tuple(positions)


def cell_functions(histories, time, original_length=5):
    return [tuple(rows[time][j] for rows in histories) for j in range(original_length + time)]


def support(function):
    return sum(
        1 << bit
        for bit in range(9)
        if any(function[x] != function[x ^ (1 << bit)] for x in range(512))
    )


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    report = HERE / "RESULTS.md"
    report_sha = digest(report)
    if args.report_sha is not None and args.report_sha != report_sha:
        raise SystemExit("Report fingerprint mismatch")
    if args.write and args.report_sha is None:
        raise SystemExit("--write requires --report-sha")

    for memory, transitions in enumerate(MEMORY_TABLE):
        initial = (memory >> 2, (memory >> 1) & 1, memory & 1)
        for x, expected in enumerate(transitions):
            _, (u, v, p), _ = boolean_scan((x,), initial)
            assert 4 * u + 2 * v + p == expected

    expected_rows = [
        "20001", "213103", "2121303", "21321032", "212100303",
        "2132221032", "21212100303", "213203130303",
    ]
    rows = run(SEED, boolean_scan)
    assert ["".join(map(str, w)) for w in rows] == expected_rows
    assert rows == run(SEED, table_scan)
    _, terminal, _ = boolean_scan(rows[-1])
    assert terminal[0] != terminal[1]
    assert embedding_matches(rows[2], rows[7], EMBEDDING)
    assert not embedding_matches(rows[2], rows[7], EMBEDDING[:-1] + (10,))

    originals = [original(x) for x in range(512)]
    guarded = [run(w, boolean_scan) for w in originals]
    assert guarded == [run(w, table_scan) for w in originals]
    accepted = [w for w, history in zip(originals, guarded) if len(history) == 8]
    accepted_names = sorted("".join(map(str, w)) for w in accepted)
    assert accepted_names == ["20001", "20020", "20021", "21001", "21020", "21021"]
    counts = [sum(len(h) > t for h in guarded) for t in range(8)]
    distinct = [len({h[t] for h in guarded if len(h) > t}) for t in range(8)]
    assert counts == [512, 128, 56, 6, 6, 6, 6, 6]
    assert distinct == [512, 12, 5, 1, 1, 1, 1, 1]
    common = [h for h in guarded if len(h) == 8]
    earlier_class = {i for i, h in enumerate(guarded) if len(h) > 2}
    later_class = {i for i, h in enumerate(guarded) if len(h) > 7}
    assert later_class < earlier_class
    assert all(h[2] == rows[2] and h[7] == rows[7] for h in common)
    assert embedding_matches(cell_functions(common, 2), cell_functions(common, 7), EMBEDDING)
    weak_histories = [run(w, boolean_scan, guard="high") for w in originals]
    weak_counts = [sum(len(h) > t for h in weak_histories) for t in range(8)]
    assert weak_counts != counts

    formal = {}
    for append in ("fixed", "autonomous"):
        histories = [run(w, boolean_scan, guard="none", append=append) for w in originals]
        assert histories == [run(w, table_scan, guard="none", append=append) for w in originals]
        first, second = cell_functions(histories, 2), cell_functions(histories, 7)
        assert find_embedding(first, second) is None
        supp_first, supp_second = list(map(support, first)), list(map(support, second))
        first_labels, second_labels = list(zip(rows[2], supp_first)), list(zip(rows[7], supp_second))
        assert find_embedding(first_labels, second_labels) is None
        inclusive = find_embedding(
            first_labels, second_labels,
            lambda a, b: a[0] == b[0] and a[1] & ~b[1] == 0,
        )
        if append == "autonomous":
            assert inclusive == EMBEDDING
        formal[append] = {
            "exact_function_embedding": False,
            "equal_support_symbol_embedding": False,
            "support_inclusion_embedding": inclusive,
            "time2_support_masks": supp_first,
            "time7_support_masks": supp_second,
        }

    short_rows = run((2, 0, 1), boolean_scan)
    assert ["".join(map(str, w)) for w in short_rows] == ["201", "2103", "21303"]
    assert short_rows == run((2, 0, 1), table_scan)
    cut_memories = []
    for t in range(3):
        assert rows[t][:2] + rows[t][4:] == short_rows[t]
        _, _, memories = boolean_scan(rows[t])
        assert boolean_scan(rows[t]) == table_scan(rows[t])
        cut_memories.append([memories[2], memories[4]])
    assert cut_memories == [[(0, 1, 0), (0, 1, 0)]] * 2 + [[(0, 1, 0), (1, 0, 0)]]
    assert boolean_scan(rows[2])[1][:2] == (1, 1)
    assert boolean_scan(short_rows[2])[1][:2] == (1, 0)
    assert len(run((2, 0, 1), boolean_scan, guard="high")) > len(short_rows)

    tape7 = tuple(map(int, "0001101011"))
    originals7 = [original(x, 7) for x in range(8192)]
    histories7 = [run(w, boolean_scan, tape=tape7) for w in originals7]
    assert histories7 == [run(w, table_scan, tape=tape7) for w in originals7]
    counts7 = [sum(len(h) > t for h in histories7) for t in range(11)]
    assert counts7 == [8192, 2048, 674, 60, 60, 60, 60, 60, 60, 60, 60]
    distinct7 = [len({h[t] for h in histories7 if len(h) > t}) for t in range(11)]
    assert distinct7 == [8192, 70, 15, 1, 1, 1, 1, 1, 1, 1, 1]
    classes7 = [{i for i, h in enumerate(histories7) if len(h) > t} for t in range(11)]
    assert all(c == classes7[3] for c in classes7[4:])
    common7 = [h for h in histories7 if len(h) == 11]
    expected_rows7 = [
        "2000001", "21313103", "212121303", "2132030303", "21210321032",
        "213221213032", "2121213210303", "21320303221032", "212103212100303",
        "2132212132221032", "21212132121213032",
    ]
    rows7 = run(tuple(map(int, expected_rows7[0])), boolean_scan, tape=tape7)
    assert ["".join(map(str, w)) for w in rows7] == expected_rows7
    assert all(h[3:] == rows7[3:] for h in common7)
    embedding7 = (0, 1, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16)
    assert tape7[3] == tape7[4] == tape7[8] == tape7[9] == 1
    assert classes7[5] == classes7[10]
    assert embedding_matches(cell_functions(common7, 5, 7), cell_functions(common7, 10, 7), embedding7)
    assert not embedding_matches(rows7[5], rows7[10], (0, 1, 5) + embedding7[3:])
    assert boolean_scan(rows7[-1]) == table_scan(rows7[-1])
    assert boolean_scan(rows7[-1])[1] == (1, 0, 1)
    inherited_path = HERE.parent / "fixed-origin-history-count.json"
    inherited = json.loads(inherited_path.read_text())
    inherited_length7 = next(r for r in inherited["by_length"] if r["initial_length"] == 7)
    inherited_plateaus = inherited_length7["plateau_repeat_edges"]
    assert {"before": "0001", "after": "00011", "count": 60} in inherited_plateaus
    assert {"before": "000110101", "after": "0001101011", "count": 60} in inherited_plateaus

    receipt = {
        "status": "PASS",
        "scope": "Two retained fixed legal origins and prescribed tapes; complete 512-member and 8192-member original universes with chronological guards, and separately specified off-guard maps for the length-five control; no survival census or infinite-history claim.",
        "report_sha256": report_sha,
        "checker_sha256": digest(Path(__file__)),
        "literal_memory_table_gates": 32,
        "original_assignments": 512,
        "scalar_tape": "0010100",
        "rows": expected_rows,
        "next_update_rejected": True,
        "repeat_times": [2, 7],
        "embedding": EMBEDDING,
        "common_accepted_originals": accepted_names,
        "prefix_original_counts": counts,
        "prefix_distinct_endpoint_counts": distinct,
        "common_class_full_function_embedding": True,
        "intrinsic_restriction_order": {
            "earlier_class_size": len(earlier_class),
            "later_class_size": len(later_class),
            "strict_domain_inclusion": True,
            "restricted_function_embedding": EMBEDDING,
            "well_quasi_order_proof": "Written finite-domain pigeonhole plus finite-alphabet Higman; not inferred from this control.",
        },
        "formal_domains": formal,
        "strip_deleted_rows": ["201", "2103", "21303"],
        "strip_cut_memories": cut_memories,
        "same_class_control": {
            "original_length": 7,
            "scalar_tape": "0001101011",
            "original_assignments": 8192,
            "prefix_original_counts": counts7,
            "prefix_distinct_endpoint_counts": distinct7,
            "same_ancestor_class_times": list(range(3, 11)),
            "accepted_originals": sorted("".join(map(str, w)) for w, h in zip(originals7, histories7) if len(h) == 11),
            "coalescence_time": 3,
            "rows": expected_rows7,
            "repeat_times": [5, 10],
            "previous_scalar": 1,
            "embedding": embedding7,
            "equal_actual_domains": True,
            "complete_cell_functions_embed": True,
            "corrupted_embedding_rejected": True,
            "next_terminal_memory": [1, 0, 1],
            "next_update_rejected": True,
            "scope_limit": "Earlier comparison time5 is below original length7. No all-time survivor or full chronological-causal embedding is asserted.",
            "retained_witness_provenance": {
                "path": "experiments/rule30/fixed-origin-history-count.json",
                "sha256": digest(inherited_path),
                "pointer": "by_length[initial_length=7].plateau_repeat_edges",
                "use": "Selection provenance only; all original classes, endpoint functions and embeddings independently recomputed here.",
            },
        },
        "negative_controls": {
            "corrupted_embedding_rejected": True,
            "one_sided_guard_rejected": True,
            "one_sided_guard_prefix_counts": weak_counts,
            "third_strip_update_rejected": True,
        },
    }
    if args.write:
        (HERE / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "original_domains": [512, 8192], "accepted_classes": [6, 60], "repeat_pairs": [[2, 7], [5, 10]], "strip_failure_update": 3, "report_sha256": report_sha}))


if __name__ == "__main__":
    main()

"""Focused replay of holonomy collisions and the exact rank-domain correction.

Only the three retained witness pairs are evaluated.  Literal defect slots
are retained, including identity defects.  The written index count proves
the all-length rank; these finite controls verify the named collisions,
their original guards, and that the concrete queues grow while scenarios
are deleted.  Neither rank proves queue mortality or bounds repeats.

Default checks the deterministic receipt; --write regenerates it.
"""
from pathlib import Path
import argparse
import hashlib
import json

from constant_tail_holonomy_defect_closure import code, defect, scenario_rows
from constant_tail_scale import hard_core_extension_length
from rank_zero_separator import hard_core

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.relative_to(ROOT)
RECEIPT = HERE / "holonomy-rank-scope-verification.json"


def observed_keys(states, tail):
    defects = tuple(code(defect(a.affine, b.affine))
                    for a, b in zip(states, states[1:]))
    anchor = (code(states[-1].affine), defects)
    return {
        "defects": (tail, defects),
        "anchored": (tail, anchor),
        "boundary": (tail, anchor, tuple(x.previous for x in states)),
        "two-ended-1": (tail, anchor, tuple((x.queue[0], x.queue[-1]) for x in states)),
        "queues": (tail, tuple(x.queue for x in states)),
    }


def rank(layer, key):
    if layer == "defects":
        return len(key[1])
    if layer == "queues":
        return len(key[1]) - 1
    return len(key[1][1])


def controls():
    cases = [
        ("12122222", "12222222", 2, 1, "anchored"),
        ("121212222", "122212222", 2, 0, "boundary"),
        ("1212221222122", "1221221222122", 3, 0, "two-ended-1"),
    ]
    results = []
    queue_growth_checks = 0
    projected_rank_checks = 0
    for first, second, tail, row, collision_layer in cases:
        before, after, survivors = [], [], []
        for digits in (first, second):
            word = tuple(map(int, digits))
            assert hard_core(word)
            n = len(word)
            scenarios = [scenario_rows(word, k, tail) for k in range(n+1)]
            extension = tuple(x.forced for x in scenarios[0])
            survival = hard_core_extension_length(word, extension)
            required = survival if tail == 2 else max(0, survival-1)
            assert 0 <= row < min(required, n), (digits, survival, row)
            survivors.append(survival)
            current = [scenarios[k][row] for k in range(row, n+1)]
            following = [scenarios[k][row+1] for k in range(row+1, n+1)]
            before.append(observed_keys(current, tail))
            after.append(observed_keys(following, tail))
            for layer in before[-1]:
                assert rank(layer, before[-1][layer]) == n-row
                assert rank(layer, after[-1][layer]) == n-row-1
                projected_rank_checks += 1
            # Matched scenarios survive the deletion, but each concrete
            # dependency queue has gained a cell, rather than lost one.
            for k in range(row+1, n+1):
                assert len(scenarios[k][row+1].queue) == len(scenarios[k][row].queue)+1
                queue_growth_checks += 1
        assert before[0][collision_layer] == before[1][collision_layer]
        assert after[0]["defects"] != after[1]["defects"]
        # A deterministic next-defect function is impossible, but the
        # universal strict rank inequality holds for both successors.
        results.append({
            "words": [first, second], "tail": tail, "row": row,
            "collision_layer": collision_layer, "survival_lengths": survivors,
            "rank_before": len(first)-row, "rank_after": len(first)-row-1,
            "different_successor_defects": [x["defects"][1] for x in after],
        })
    return dict(collision_pairs=results, projected_rank_checks=projected_rank_checks,
                retained_queue_growth_checks=queue_growth_checks)


def main(write):
    paths = [BASE / name for name in (
        "RESULTS-HOLONOMY-DEFECT-CLOSURE.md", "verify_holonomy_rank_scope.py",
        "constant_tail_holonomy_defect_closure.py", "constant_tail_scale.py",
        "dyadic_periodicity_analyzer.py", "rank_zero_separator.py")]
    receipt = dict(status="PASS", evidence="written all-length proof with focused finite controls",
                   scope="Fixed-source scenario-deletion relation only; no queue mortality or repeat bound",
                   controls=controls(),
                   source_sha256={str(p): hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    # JSON normalization makes tuples in exact affine coordinates comparable.
    receipt = json.loads(json.dumps(receipt))
    if write:
        RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n")
    else:
        assert receipt == json.loads(RECEIPT.read_text()), "Receipt differs; inspect before regenerating"
    print(json.dumps({"status": "PASS", "collision_pairs": 3,
                      "projected_rank_checks": receipt["controls"]["projected_rank_checks"],
                      "retained_queue_growth_checks": receipt["controls"]["retained_queue_growth_checks"],
                      "receipt": str(RECEIPT.relative_to(ROOT))}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    main(p.parse_args().write)

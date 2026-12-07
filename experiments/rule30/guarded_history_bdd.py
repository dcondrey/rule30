"""Verify exact original-history BDD counts and selected complete subtrees.

This is a bounded symbolic computation, not a larger original-frontier census.
The arbitrary-cut identity is uniform in length; the saved subtree conclusions
are finite and restricted to their stated initial history classes.

Requires Python, NumPy (already used by the transfer verifier), and a C++17
compiler with unsigned 128-bit integers. No SAT or external BDD package needed.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, origin, signature
from weighted_history_endpoints import independent_endpoint_count, load_oracle, oracle_step, repeats

CPP = HERE / "guarded_history_bdd.cpp"
OLD_ARTIFACT = HERE / "weighted-history-endpoints.json"

# Each includes ALL original length-r frontiers with the prescribed prefix.
# Cut choices only affect resource usage; they are not mathematical hypotheses.
CASES = [
    (22, 8, "000111111"),
    (24, 8, "000111000"),
    (29, 10, "000111000"),
    (32, 10, "000111000"),
    (35, 11, "000111000"),
    (29, 10, "000111111"),
    (32, 10, "001110000"),
]

# Discovery used SAT to find representatives; verification below uses no SAT.
# Each tuple is (endpoint after nine updates, original representative, weight).
WITNESSES = [
    (32, "000111000011100000", 8839609056, [
        ("30312121310303131021322121310303203030303",
         "33023121212312103330101331013131", 8839609056),
    ]),
    (35, "000111000011000000", 1239750743616, [
        ("21320303203103210321032222121310303203030303",
         "21213133313331123121333101212233133", 293998812408),
        ("21320303203103210321030322121310303203030303",
         "21212100212221021322013101130301121", 945751931208),
    ]),
]


def run_native(binary, mode, r, cut, tape, deadline, allow_incomplete=False, seconds=None):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise RuntimeError("Overall time cap: no completed artifact")
    seconds = min(35.0, remaining) if seconds is None else seconds
    proc = subprocess.run(
        [str(binary), mode, str(r), str(cut), tape, str(seconds)],
        capture_output=True, text=True, timeout=min(seconds + 3, 59), check=False,
    )
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    if not rows or rows[-1].get("kind") != "summary":
        raise RuntimeError(f"Native counter failed: {proc.stderr}")
    summary = rows.pop()
    if not summary["complete"] and not allow_incomplete:
        raise RuntimeError(f"Incomplete counter: {summary}")
    assert proc.returncode == (0 if summary["complete"] else 2)
    return rows, summary


def frozen_controls(binary, oracle, deadline):
    originals = memberships = 0
    records = []
    for r in range(1, 5):
        classes = defaultdict(dict)
        for first in (2, 3):
            for tail in product(range(4), repeat=r - 1):
                word = (first,) + tail
                initial = "".join(map(str, word))
                originals += 1
                tape = ""
                classes[tape][initial] = initial
                for _ in range(60):
                    result = oracle_step(word, oracle)
                    if result is None:
                        break
                    word, scalar = result
                    tape += str(scalar)
                    classes[tape][initial] = "".join(map(str, word))
                else:
                    raise RuntimeError("Lifetime cap in new-engine controls")
        for cut in sorted({1, r}):
            rows, summary = run_native(binary, "tree", r, cut, "", deadline)
            actual = {row["tape"]: dict(row["members"]) for row in rows}
            assert actual == dict(classes), (r, cut)
            for row in rows:
                assert int(row["count"]) == len(row["members"])
                memberships += len(row["members"])
            records.append({"r": r, "cut": cut, "history_classes": len(actual)})
    # A pending prefix must not be reported as fully counted after a resource cap.
    _, capped = run_native(binary, "tree", 32, 10, "000111000", deadline,
                           allow_incomplete=True, seconds=1e-12)
    assert not capped["complete"] and capped["base_count"] is None
    assert capped["completed_prefix"] == "" and capped["status"] == "time_cap"
    rows, empty = run_native(binary, "tree", 1, 1, "0000", deadline)
    assert empty["complete"] and int(empty["base_count"]) == 0
    assert not any(row["kind"] == "node" for row in rows)
    return {"originals": originals, "membership_and_endpoint_comparisons": memberships,
            "cuts": records, "cap_control": capped, "empty_prefix_control": empty}


def summarize_tree(rows, summary):
    assert summary["complete"] and summary["mode"] == "tree"
    root, r = summary["requested_prefix"], summary["r"]
    counts = {row["tape"]: int(row["count"]) for row in rows if row["kind"] == "node"}
    assert counts[root] == int(summary["base_count"])
    assert len(counts) == summary["visits"]
    mortality = 0
    for tape, count in counts.items():
        assert tape.startswith(root) and count > 0
        if tape != root:
            assert tape[:-1] in counts
        deaths = count - counts.get(tape + "0", 0) - counts.get(tape + "1", 0)
        assert deaths >= 0
        mortality += deaths
    assert mortality == counts[root]
    ratios = {t: Fraction(c * 2**repeats(t), 2**(2*r-1)) for t, c in counts.items()}
    best = max(ratios, key=ratios.get)
    # No assertion of the candidate is needed by the counting algorithm.
    # A counterexample would be retained in this field of the artifact.
    violations = {t: str(v) for t, v in ratios.items() if v > 1}
    for row in rows:
        count = int(row["count"])
        expected = count * 2**repeats(row["tape"]) <= 2**(2*r-1)
        assert row["one_bit_passes"] == expected
    return {**summary, "max_N": max(map(len, counts)),
            "max_D": max(map(repeats, counts)), "mortality_mass": str(mortality),
            "largest_one_bit_ratio": str(ratios[best]), "largest_ratio_tape": best,
            "one_bit_violations": violations, "records": rows}


def old_endpoint_checks(trees, oracle, deadline):
    """Recompute every old endpoint weight, then compare the complete new trees."""
    prior = json.loads(OLD_ARTIFACT.read_text())
    checks = []
    for witness in prior["witnesses"]:
        r = witness["initial_length"]
        prefix = witness["full_target_tape"][:9]
        expected = Counter()
        endpoints = []
        for record in witness["endpoint_classes_after_nine_updates"]:
            word = tuple(map(int, record["endpoint"]))
            independent = independent_endpoint_count(word, prefix, oracle, deadline)
            count = independent["ancestors"]
            assert count == record["original_ancestors"]
            tape = prefix
            for _ in range(60):
                expected[tape] += count
                result = oracle_step(word, oracle)
                if result is None:
                    break
                word, scalar = result
                tape += str(scalar)
            else:
                raise RuntimeError("Lifetime cap in endpoint check")
            assert tape == record["full_scalar_tape"]
            endpoints.append({"endpoint": record["endpoint"], "independent_count": independent})
        actual = {row["tape"]: int(row["count"]) for row in trees[r, prefix]["records"]
                  if row["kind"] == "node"}
        assert actual == dict(expected)
        checks.append({"r": r, "prefix": prefix, "all_tree_counts_match": True,
                       "independently_recomputed_endpoints": endpoints})
    return checks


def transfer_root_checks(trees, deadline):
    """A different engine counts every selected nine-symbol root over all originals."""
    import numpy as np

    _, incoming = graph(9)
    values = np.zeros(len(incoming), dtype=np.uint64)
    values[origin(9, 0)] = values[origin(9, 1)] = 1
    rows = []
    for r in range(1, max(key[0] for key in trees) + 1):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap in independent root transfer")
        for (length, tape), tree in trees.items():
            if length == r:
                q = signature(tuple(map(int, tape)))
                count = int(values[q]) + int(values[q + 1])
                assert count == int(tree["base_count"])
                rows.append({"r": r, "prefix": tape, "ancestors": str(count)})
        if r < max(key[0] for key in trees):
            # Sum of the entire array would overflow at these original lengths.
            # Every individual four-term entry is checked before its uint64 sum.
            assert int(values.max()) <= (2**64 - 1) // 4
            values = values[incoming].sum(axis=1, dtype=np.uint64)
    return rows


def new_fiber_checks(trees, oracle, deadline):
    rows = []
    for r, target, expected, fibers in WITNESSES:
        prefix = target[:9]
        tree = trees[r, prefix]
        bdd_count = next(int(row["count"]) for row in tree["records"]
                         if row["kind"] == "node" and row["tape"] == target)
        assert bdd_count == expected
        assert len({endpoint for endpoint, _, _ in fibers}) == len(fibers)
        total = 0
        certificates = []
        for endpoint, original, weight in fibers:
            assert len(original) == r and len(endpoint) == r + 9
            word = tuple(map(int, original))
            assert word[0] in (2, 3)
            for index, scalar in enumerate(map(int, target), 1):
                result = oracle_step(word, oracle)
                assert result is not None and result[1] == scalar
                word = result[0]
                if index == 9:
                    assert "".join(map(str, word)) == endpoint
            count = independent_endpoint_count(tuple(map(int, endpoint)), prefix, oracle, deadline)
            assert count["ancestors"] == weight
            total += weight
            certificates.append({"endpoint": endpoint, "representative_original": original,
                                 "independent_count": count})
        # The disjoint frozen-oracle endpoint fibers cover the BDD's whole count.
        assert total == bdd_count
        rows.append({"r": r, "tape": target, "D": repeats(target), "ancestors": total,
                     "one_bit_ratio": str(Fraction(total * 2**repeats(target), 2**(2*r-1))),
                     "endpoint_fibers": certificates})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "guarded-history-bdd.json")
    parser.add_argument("--seconds", type=float, default=120)
    args = parser.parse_args()
    if not 0 < args.seconds <= 300:
        parser.error("--seconds must be in (0, 300]")
    start = time.monotonic()
    deadline = start + args.seconds
    compiler = shutil.which("c++")
    if compiler is None:
        raise RuntimeError("C++17 compiler required")
    oracle = load_oracle()
    with tempfile.TemporaryDirectory(prefix="rule30-history-bdd-") as temporary:
        binary = Path(temporary) / "guarded_history_bdd"
        subprocess.run([compiler, "-std=c++17", "-O2", "-Wall", "-Wextra", "-Wpedantic",
                        str(CPP), "-o", str(binary)], check=True, timeout=30)
        controls = frozen_controls(binary, oracle, deadline)
        trees = {}
        for r, cut, prefix in CASES:
            rows, summary = run_native(binary, "tree", r, cut, prefix, deadline)
            tree = summarize_tree(rows, summary)
            trees[r, prefix] = tree
            print(f"r={r}, prefix={prefix}: {tree['base_count']} originals, "
                  f"{tree['visits']} nodes, max N={tree['max_N']}, max D={tree['max_D']}", flush=True)
        old_checks = old_endpoint_checks(trees, oracle, deadline)
        root_checks = transfer_root_checks(trees, deadline)
        new_checks = new_fiber_checks(trees, oracle, deadline)
    sources = [Path(__file__).resolve(), CPP, HERE / "weighted_history_endpoints.py",
               HERE / "cumulative_history_transfer.py", HERE / "panel/cert33.py", OLD_ARTIFACT]
    artifact = {
        "schema": "rule30-guarded-history-bdd-v1", "complete": True,
        "scope": "Exact counts and complete continuations of the listed original history classes only; "
                 "the unrestricted cumulative inequality and mortality remain open.",
        "original_variable_invariant": "Every guard is conjoined over the same 2*r-1 original variables.",
        "controls": controls, "trees": list(trees.values()),
        "old_endpoint_checks": old_checks, "independent_transfer_root_counts": root_checks,
        "new_independent_fiber_checks": new_checks,
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
        "seconds": time.monotonic() - start,
    }
    args.output.write_text(json.dumps(artifact, indent=2) + "\n")
    print(f"Saved {args.output}; unrestricted inequality remains open.")


if __name__ == "__main__":
    main()

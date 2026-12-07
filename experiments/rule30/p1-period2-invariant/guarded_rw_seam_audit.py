"""Exact obstruction to completing RW descent from four cut guards.

Two directed witnesses retain the RW length, terminal pull, and the stronger
full endpoint grammar avoiding 11 and 22222. Their FIRST four cut cells are
constant, but no grammar-admissible prepend fills the new descent seam.
Their full cuts are explicitly nonconstant: neither witness refutes RW.
No source census or SAT solver is used.
"""
from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path
import signal
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
from dyadic_periodicity_analyzer import (
    BOUNDARY, cone_local, inverse_terminal_cone,
)


def local(left, right):
    """Independent H,E Boolean formula for the four-state local kernel."""
    hl, hr = left >> 1, right >> 1
    el, er = 1 ^ hl ^ (left & 1), 1 ^ hr ^ (right & 1)
    h = hr ^ 1 ^ el ^ (el & hl)
    e = er ^ (hr & (hl ^ el))
    return 2 * h + (1 ^ h ^ e)


def inverse_diagonal(endpoint):
    """Second-order local triangle, independent of inverse-feed composition."""
    size = len(endpoint)
    if not size:
        return ()
    older = tuple(x ^ 3 for x in endpoint)
    answer = [older[0]]
    if size == 1:
        return tuple(answer)
    newer = tuple(local(endpoint[i], older[i + 1]) for i in range(size - 1))
    answer.append(newer[0])
    for depth in range(2, size):
        current = tuple(local(older[i + 1], newer[i + 1])
                        for i in range(size - depth))
        answer.append(current[0])
        older, newer = newer, current
    return tuple(answer)


def wedge(endpoint, depth):
    assert 0 <= depth <= len(endpoint)
    word = inverse_diagonal(endpoint)
    for _ in range(depth):
        word = tuple(local(a, b) for a, b in zip(word, word[1:]))
    return word


def text(word):
    return "".join(map(str, word))


def grammar(word):
    value = text(word)
    return set(word) <= {1, 2} and "11" not in value and "22222" not in value


CASES = (
    (3, 2, 3, "121", "2122122", "3333231", "31"),
    (7, 0, 2, "1222121", "222122122", "222213000", "33"),
)


def verify():
    started = time.monotonic()
    assert tuple(x ^ 3 for x in range(4)) == BOUNDARY
    assert all(local(a, b) == cone_local(a, b) for a, b in product(range(4), repeat=2))
    reference_controls = set()
    records = []
    for n, r, c, source_text, continuation_text, expected_cut, expected_seam in CASES:
        source = tuple(map(int, source_text))
        continuation = tuple(map(int, continuation_text))
        endpoint = source + continuation
        assert len(source) == n and len(endpoint) == 2 * n + r + 2
        assert grammar(endpoint) and endpoint[-3:-1] == (1, 2)
        cut = wedge(endpoint, n)
        assert text(cut) == expected_cut
        assert cut[:4] == (c,) * 4 and cut != (c,) * len(cut)
        pulls = [i for i in range(len(endpoint) - 2) if endpoint[i:i + 2] == (1, 2)]
        assert pulls[-1] == len(endpoint) - 3
        gap = pulls[-1] - pulls[-2]
        k = (gap - r + 2) // 3
        next_r = r + 3 * k - gap
        assert gap == 3 and k == 1 and next_r == r
        assert n > k and len(endpoint) - gap >= n
        reference_controls.update((source, endpoint))
        prepends = []
        for prepend in product((1, 2), repeat=k):
            valid = grammar(prepend + source)
            row = {"prepend": text(prepend), "grammar_admissible": valid}
            if valid:
                whole = wedge(prepend + endpoint, n - k)
                seam = wedge(prepend + source, n - k)
                shortened = prepend + endpoint[:-gap]
                candidate_cut = wedge(shortened, n - k)
                # Literal controls for the uniform rotated-Peel and causal identities.
                assert whole[2*k:] == cut
                assert whole[:2*k] == seam
                assert candidate_cut == whole[:-gap] == seam + cut[:-gap]
                assert len(shortened) == 2 * (n - k) + next_r + 2
                assert grammar(shortened) and shortened[-3:-1] == (1, 2)
                assert text(seam) == expected_seam and seam != (c,) * (2*k)
                row.update({"seam": text(seam), "required_seam": str(c) * (2*k),
                            "seam_passes": False, "shortened_endpoint": text(shortened),
                            "shortened_cut": text(candidate_cut),
                            "inherited_cut": text(cut[:-gap]),
                            "exact_seam_plus_inherited_cut_identity": True})
                reference_controls.update((prepend + source, prepend + endpoint, shortened))
            prepends.append(row)
        assert sum(row["grammar_admissible"] for row in prepends) == 1
        records.append({"n": n, "r": r, "c": c, "W": source_text,
                        "Q": continuation_text, "f": text(endpoint), "full_cut": text(cut),
                        "initial_constant_cut_cells": 4,
                        "all_endpoint_symbols_binary": True,
                        "full_endpoint_avoids_11_and_22222": True,
                        "terminal_pull_suffix": text(endpoint[-3:]),
                        "nonfinal_pull_positions": pulls, "last_pull_gap": gap,
                        "descent_k": k, "descent_n": n-k, "descent_r": next_r,
                        "all_prepend_candidates": prepends,
                        "is_RW_counterexample": False})
    for word in reference_controls:
        assert inverse_diagonal(word) == inverse_terminal_cone(word)
    sources = (Path(__file__).resolve(), HERE / "dyadic_periodicity_analyzer.py",
               HERE / "RESULTS-ROTATED-PEEL-IDENTITY.md")
    return {
        "schema": "rule30.guarded-rw-seam-audit.v1", "complete": True,
        "scope": "Exact counterexamples to first-four-cut-guard seam completion, not RW counterexamples",
        "local_kernel_truth_table_entries": 16, "boundary_entries": 4,
        "independent_diagonal_vs_inverse_feed_controls": len(reference_controls),
        "witnesses": records,
        "uniform_identity": "P^(n-k) I(v f[:-d]) = P^(n-k) I(v W) concatenated with (P^n I(f))[:-d]",
        "uniform_identity_hypotheses": "W=f[:n], |v|=k, 0<=k<n, and len(f)-d>=n",
        "proof_scope": "Uniform identity follows from iterated rotated Peel and prefix causality; these two finite controls are not its proof",
        "source_hashes": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sources},
        "elapsed_seconds": time.monotonic() - started,
    }


def main():
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("20 second verification cap")))
    signal.alarm(20)
    result = verify()
    (HERE / "guarded-rw-seam-audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "exact_witnesses": len(result["witnesses"]),
                      "independent_controls": result["independent_diagonal_vs_inverse_feed_controls"],
                      "elapsed_seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    main()

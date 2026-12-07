"""Exact finite certificates for the all-length homogeneous RW exclusion.

The proof uses local sections and complete autonomous restart cycles. Small
word controls check identities only; this does not run an RW horizon census.
All arithmetic is finite, integral, and standard-library only.
"""

from __future__ import annotations

import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BOUNDARY = (3, 2, 1, 0)
PHI = ((0, 1, 3, 2), (3, 2, 1, 0), (3, 2, 0, 1), (3, 2, 1, 0))
R1 = (0, 1, 3, 2)
R2 = (1, 0, 2, 3)


def text_word(word):
    return "".join(map(str, word))


def hard_core(word):
    return all(x in (1, 2) for x in word) and all(
        not (a == b == 1) for a, b in zip(word, word[1:]))


def inverse_terminal(endpoint):
    """Literal second-order inverse-cone diagonal; empty word is allowed."""
    if not endpoint:
        return ()
    older = tuple(BOUNDARY[x] for x in endpoint)
    result = [older[0]]
    if len(endpoint) == 1:
        return tuple(result)
    newer = tuple(PHI[endpoint[j]][BOUNDARY[endpoint[j + 1]]]
                  for j in range(len(endpoint) - 1))
    result.append(newer[0])
    for height in range(2, len(endpoint)):
        current = tuple(PHI[older[j + 1]][newer[j + 1]]
                        for j in range(len(endpoint) - height))
        result.append(current[0])
        older, newer = newer, current
    return tuple(result)


def terminal(cut):
    """Invert the literal prefix-causal diagonal, one endpoint symbol at a time."""
    endpoint = ()
    for value in cut:
        choices = [endpoint + (q,) for q in range(4)
                   if inverse_terminal(endpoint + (q,))[-1] == value]
        assert len(choices) == 1
        endpoint = choices[0]
    assert inverse_terminal(endpoint) == tuple(cut)
    return endpoint


def peel(cut):
    return tuple(PHI[a][b] for a, b in zip(cut, cut[1:]))


def morph(endpoint):
    return terminal(peel(inverse_terminal(endpoint)))


def power(function, word, n):
    for _ in range(n):
        word = function(word)
    return word


def restart(a, word):
    return morph((a,) + tuple(word))


def inverse_restart(a, word):
    """Unique v with F(av)=word, by a fixed-first-state Peel lift."""
    image_cut = inverse_terminal(word)
    lifted = [BOUNDARY[a]]
    for output in image_cut:
        lifted.append(PHI[lifted[-1]].index(output))
    endpoint = terminal(tuple(lifted))
    assert endpoint[0] == a
    return endpoint[1:]


def section_certificates():
    assert all(sorted(row) == list(range(4)) for row in PHI)
    records = []
    for q, following in [(2, a) for a in range(4)] + [(1, 1)]:
        middle = PHI[q][BOUNDARY[following]]
        output = R2[following] if q == 2 else 1
        assert BOUNDARY[output] == PHI[BOUNDARY[q]][middle]
        assert PHI[output] == PHI[middle]
        records.append({"prefix": q, "following": following,
                        "middle": middle, "output": output})
    first_outputs = [[BOUNDARY[PHI[BOUNDARY[q]][PHI[q][BOUNDARY[a]]]]
                      for a in range(4)] for q in range(4)]
    assert tuple(first_outputs[1]) == R1
    assert tuple(first_outputs[2]) == R2
    return {"permutation_rows": 4, "local_section_squares": records,
            "first_output_table": first_outputs}


def exact_cycle(c, length, expected_period):
    initial = terminal((c,) * length)
    word = initial
    seen, orbit = {}, []
    while word not in seen:
        assert len(orbit) < 4 ** length
        seen[word] = len(orbit)
        orbit.append(word)
        previous = word
        word = inverse_restart(2, word)
        assert restart(2, word) == previous
    assert word == initial
    assert seen[word] == 0
    assert len(orbit) == expected_period
    assert all(not hard_core(w) for w in orbit)
    return {"constant_target": c, "quotient_length": length,
            "initial_word": text_word(initial), "preperiod": 0,
            "period": len(orbit), "hard_core_states": 0,
            "ordered_cycle": list(map(text_word, orbit)),
            "return_word": text_word(word),
            "forward_inverse_transition_checks": len(orbit)}


def independent_cycle_controls(cycles):
    """Compare against the older inverse-feed implementation and restart map."""
    sys.path.insert(0, str(HERE / "p1-period2-invariant"))
    from dyadic_periodicity_analyzer import terminal_cone
    from endpoint_restart_cocycle import tail_step

    targets = transitions = 0
    for record in cycles:
        c, length = record["constant_target"], record["quotient_length"]
        old = terminal_cone((c,) * length)
        assert text_word(old) == record["initial_word"]
        targets += 1
        for state in record["ordered_cycle"]:
            assert text_word(old) == state
            old = tail_step(old)
            transitions += 1
        assert text_word(old) == record["return_word"]
    return {"independent_initial_targets": targets,
            "independent_cycle_transitions": transitions,
            "method": "Older inverse-feed terminal_cone and endpoint_restart_cocycle.tail_step; not the new literal diagonal inversion."}


def short_guard_cases():
    records = []
    for n, r in ((1, 0), (1, 1), (2, 0)):
        for c in (2, 3):
            m = n + r + 2
            q = power(lambda w: inverse_restart(2, w), terminal((c,) * m), n)
            full = (2,) * n + q
            cut = power(peel, inverse_terminal(full), n)
            assert cut == (c,) * m
            assert not hard_core((2,) + q)
            records.append({"n": n, "r": r, "c": c, "continuation": text_word(q),
                            "complete_cut": text_word(cut),
                            "hard_core_with_junction": False,
                            "terminal_12a": full[-3:-1] == (1, 2)})
    assert [row["continuation"] for row in records] == [
        "003", "110", "0032", "1100", "1013", "0210"]
    return records


def small_identity_controls():
    prefix_checks = inverse_checks = first_change_checks = 0
    suffixes = [(q,) for q in range(4)] + list(product(range(4), repeat=2))
    for a in (1, 2):
        for suffix in suffixes:
            assert restart(a, inverse_restart(a, suffix)) == suffix
            inverse_checks += 1
            for n in (1, 2, 3):
                left, right = (a,) * n + suffix, suffix
                for t in range(n + 1):
                    assert left == (a,) * (n - t) + right
                    prefix_checks += 1
                    if t < n:
                        left, right = morph(left), restart(a, right)
    for length in range(2, 7):
        for word in product((1, 2), repeat=length):
            image = morph(word)
            change = next((j for j in range(1, length) if word[j] != word[0]), None)
            if change is None:
                assert image == (word[0],) * (length - 1)
            else:
                marker = 3 if word[0] == 1 else 0
                assert image[:change] == (word[0],) * (change - 1) + (marker,)
            assert all(q in (1, 2) for q in image) == (change is None)
            first_change_checks += 1
    # Direct full-constancy controls, not searches over source populations.
    guarded = []
    for n in (1, 2, 3):
        for r in (0, 1, 2):
            for c in (2, 3):
                for a in (1, 2):
                    m = n + r + 2
                    target = terminal((c,) * m)
                    q = power(lambda w: inverse_restart(a, w), target, n)
                    full = (a,) * n + q
                    assert power(morph, full, n) == target
                    cut = power(peel, inverse_terminal(full), n)
                    assert cut == (c,) * m
                    assert not hard_core((a,) + q)
                    guarded.append({"n": n, "r": r, "c": c, "source_symbol": a,
                                    "forced_continuation": text_word(q),
                                    "all_constant_cut_cells": len(cut),
                                    "hard_core_with_junction": False,
                                    "terminal_12a": full[-3:-1] == (1, 2)})
    return {"whole_word_restart_identities": prefix_checks,
            "restart_inverse_identities": inverse_checks,
            "first_change_controls": first_change_checks,
            "guarded_homogeneous_controls": guarded}


def coalescence_certificate(left, right, steps):
    """Universal common-tail proof by finite exact prefix propagation.

    Represent two cut rows as left+z and right+z, with shared arbitrary z.
    Equal final prefix states give an identical next boundary, so one Peel
    shortens both prefixes. Otherwise expose all four possibilities for the
    next common symbol. This finite closure retains their complete coupling.
    """
    states = {(tuple(left), tuple(right))}
    layers = []
    branches = 0
    for _ in range(steps):
        following = set()
        for a, b in states:
            if a == b:
                following.add(((), ()))
            elif a[-1] == b[-1]:
                following.add((peel(a), peel(b)))
                branches += 1
            else:
                for x in range(4):
                    following.add((peel(a + (x,)), peel(b + (x,))))
                    branches += 1
        states = following
        layers.append([[text_word(a), text_word(b)] for a, b in sorted(states)])
    assert all(a == b for a, b in states)
    return {"initial_cut_prefixes": [text_word(left), text_word(right)],
            "peel_steps": steps, "ordered_pair_layers": layers,
            "local_branches_checked": branches, "all_shared_suffixes_coalesce": True}


def prefix_rewrite_controls():
    records = []
    suffixes = [()] + [(x,) for x in range(4)] + list(product(range(4), repeat=2))
    for left, right in (((1, 2, 2), (2, 2, 2)), ((2, 1, 2, 2), (2, 2, 2, 2))):
        left_cut, right_cut = inverse_terminal(left), inverse_terminal(right)
        certificate = coalescence_certificate(left_cut, right_cut, 3)
        for suffix in suffixes:
            a, b = left + suffix, right + suffix
            ia, ib = inverse_terminal(a), inverse_terminal(b)
            assert ia[len(left):] == ib[len(right):]
            assert power(peel, ia, 3) == power(peel, ib, 3)
            assert power(morph, a, 3) == power(morph, b, 3)
        records.append({"left_prefix": text_word(left), "right_prefix": text_word(right),
                        "local_certificate": certificate,
                        "finite_suffix_controls": len(suffixes)})
    q = (1, 2, 1, 2, 1, 2, 1)
    words = [(2, 2, 1, 2, 2) + q, (2,) * 5 + q]
    cuts, endpoints = [], []
    for word in words:
        assert len(word) == 12
        assert hard_core(word[4:])
        assert word[-3:-1] == (1, 2)
        cuts.append(text_word(power(peel, inverse_terminal(word), 5)))
        endpoints.append(text_word(power(morph, word, 5)))
    assert cuts == ["2321330", "3021330"]
    assert endpoints == ["1333210", "0333210"]
    return {"safe_prefix_rules": records,
            "failed_left_context": {"n": 5, "r": 0, "sources": ["22122", "22222"],
                                    "common_continuation": text_word(q),
                                    "hard_core_junction_and_terminal_12a": True,
                                    "complete_cut_rows": cuts, "F5_outputs": endpoints,
                                    "both_cut_rows_nonconstant": True,
                                    "scope": "Refutes unqualified context substitution, not RW or a full-constancy-conditioned implication."}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=HERE / "rw-homogeneous-source-exclusion.json")
    args = parser.parse_args()
    start = time.monotonic()
    result = {"scope": "Exact finite certificates for both all-length homogeneous RW source exclusions; general RW/SEP and period two remain open.",
              "sections": section_certificates(),
              "cycles": [exact_cycle(2, 5, 32), exact_cycle(3, 5, 16), exact_cycle(3, 2, 4)],
              "short_cases": short_guard_cases(),
              "controls": small_identity_controls()}
    result["independent_cycles"] = independent_cycle_controls(result["cycles"])
    result["prefix_rewrites"] = prefix_rewrite_controls()
    inputs = [Path(__file__), ROOT / "docs/rule30/RESULTS-rw-homogeneous-source-exclusion.md",
              HERE / "p1-period2-invariant/RESULTS-ENDPOINT-RESTART-COCYCLE.md",
              HERE / "p1-period2-invariant/RESULTS-DLP-ROTATED-WEDGE.md",
              HERE / "p1-period2-invariant/dyadic_periodicity_analyzer.py",
              HERE / "p1-period2-invariant/endpoint_restart_cocycle.py",
              HERE / "p1-period2-invariant/core_craig_morph.py",
              HERE / "p1-period2-invariant/RESULTS-ENDPOINT-SECTION-MACHINE.md"]
    result["source_sha256"] = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in inputs}
    result["elapsed_seconds"] = round(time.monotonic() - start, 6)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output),
                      "section_squares": len(result["sections"]["local_section_squares"]),
                      "cycle_transitions": sum(c["period"] for c in result["cycles"]),
                      "short_guard_cases": len(result["short_cases"]),
                      "restart_identities": result["controls"]["whole_word_restart_identities"],
                      "guarded_controls": len(result["controls"]["guarded_homogeneous_controls"])}))


if __name__ == "__main__":
    main()

"""Exact binary block freedom inside the two-update canonical language.

For every m >= 0, the 2**m words 32001 {00000,10001}**m are
irreducible, survive the guarded tape 01, and have distinct second images.
The proof is by concatenating three finite normal-automaton paths that end
at the same state. No claim about later survival or repeat rates is made.
"""
from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, step
from canonical_ancestry_certificate import column, normal_transition, normal_word
from lower_multiplicity_certificate import bulk

OUT = HERE / "canonical-binary-blocks.json"
PREFIX = tuple(map(int, "32001"))
BLOCKS = (tuple(map(int, "00000")), tuple(map(int, "10001")))
ZERO = ((0, 0, 0, 0, 0), 0)


def text(word):
    return "".join(map(str, word))


def normal_path(word, legal_origin=False):
    """Store every transition, including a separately admitted legal origin."""
    state, rows = ZERO, []
    for i, x in enumerate(word):
        if legal_origin and i == 0:
            assert x in (2, 3)
            q, y = column(state[0], x)
            following = q, 0
        else:
            answer = normal_transition(state, x)
            assert answer is not None, (word, i, state)
            following, y = answer
        rows.append({"before": state, "input": x, "second_output": y,
                     "after": following})
        state = following
    assert state == ZERO
    return rows


def frozen_bulk(word, oracle):
    """Drop only the frozen oracle's appended birth symbol; impose no guard."""
    aa, bb, _, _ = oracle([x >> 1 for x in word], [x & 1 for x in word], 1)
    return tuple(2*a+b for a, b in zip(aa[:-1], bb[:-1]))


def local_certificate(oracle):
    records = []
    expected = (("30310", "32100"), ("00000", "00000"),
                ("31310", "32100"))
    for i, (word, (first_text, second_text)) in enumerate(zip((PREFIX,)+BLOCKS, expected)):
        path = normal_path(word, legal_origin=i == 0)
        first, first_memory = bulk(word)
        second, second_memory = bulk(first)
        assert first_memory == second_memory == (0, 0, 0)
        assert text(first) == first_text and text(second) == second_text
        assert frozen_bulk(word, oracle) == first
        assert frozen_bulk(first, oracle) == second
        assert tuple(row["second_output"] for row in path) == second
        records.append({"role": "prefix" if i == 0 else f"block_{i-1}",
                        "word": text(word), "first_bulk_output": text(first),
                        "second_bulk_output": text(second),
                        "first_exit_memory": first_memory,
                        "second_exit_memory": second_memory,
                        "normal_automaton_path": path})
    # Full first image appends 3 after a zero terminal pair. In the second
    # scan, that 3 emits 3 and ends at (1,1), hence scalar 1 and birth 2.
    assert bulk((3,), (0, 0, 0)) == ((3,), (1, 1, 1))
    return records


def guarded_controls(oracle):
    """Seven short compositional controls; no census of arbitrary originals."""
    records = []
    for m in range(3):
        endpoints = set()
        for choices in product((0, 1), repeat=m):
            original = PREFIX + tuple(x for b in choices for x in BLOCKS[b])
            assert len(original) == 5+5*m and normal_word(original)
            current, tape = original, ""
            for _ in range(2):
                result = oracle_step(current, oracle)
                assert result == step(current) and result is not None
                current, scalar = result
                tape += str(scalar)
            expected = "32100" + "".join("00000" if b == 0 else "32100" for b in choices) + "32"
            assert tape == "01" and text(current) == expected
            endpoints.add(current)
            records.append({"binary_choices": list(choices), "original": text(original),
                            "guarded_tape": tape, "second_image": text(current)})
        assert len(endpoints) == 2**m
    return records


def main():
    started = time.monotonic()
    oracle = load_oracle()
    local = local_certificate(oracle)
    controls = guarded_controls(oracle)
    assert time.monotonic()-started < 10, "Incomplete: exact certificate wall cap"
    sources = (Path(__file__), HERE / "panel/cert33.py",
               HERE / "aperiodic_mortality_audit.py",
               HERE / "canonical_ancestry_certificate.py",
               HERE / "lower_multiplicity_certificate.py")
    result = {
        "schema": "rule30.canonical-binary-blocks.v1", "complete": True,
        "scope": {"all_nonnegative_block_counts_proved": True,
                  "irreducibility_proved": True,
                  "distinct_guarded_two_step_fibers_proved": True,
                  "later_survival_asserted": False,
                  "repeat_rate_proved": False, "period_two_excluded": False},
        "original_language": "32001 {00000,10001}^m",
        "parameter": "every integer m >= 0", "original_length": "5+5m",
        "distinct_originals_and_two_step_fibers": "2^m",
        "first_two_guarded_scalars": "01", "common_normal_state": ZERO,
        "second_image_formula": "32100 phi(b_1)...phi(b_m) 32",
        "phi": {"0": "00000", "1": "32100"},
        "proof": [
            "The legal prefix and each block follow accepted normal transitions and end at the same state.",
            "Concatenation therefore gives an irreducible original for every binary block word.",
            "Both bulk terminal pairs are zero, so the actual first two guarded scalars are 01.",
            "The second output blocks have equal length and differ, so the second images decode every binary choice uniquely.",
            "Consequently all 2^m originals belong to distinct E_2 fibers at the same original length.",
        ],
        "local_paths": local, "independent_guarded_controls": controls,
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "local_symbols_checked": sum(len(row["word"]) for row in local),
                      "frozen_bulk_scans": 2*len(local),
                      "guarded_original_controls": len(controls),
                      "all_length_binary_block_freedom_proved": True,
                      "repeat_rate_proved": False,
                      "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()

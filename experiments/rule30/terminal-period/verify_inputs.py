"""Replay rung-4 input evidence without extending the necklace census."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RULE30 = HERE.parent
RUNG2 = RULE30 / "ladder-rung2"
TRACE = RULE30 / "p1-period2-invariant"
sys.path[:0] = [str(RUNG2), str(TRACE)]

from controls import rule90_control
from right_trace_forbidden import language_table, numeric_rho
from torus import build_torus, col_word, verify_torus, word_to_int


def cyclic_contains(word, factor):
    length = len(word) + len(factor) - 1
    return factor in (word * ((length + len(word) - 1) // len(word)))[:length]


def main():
    source = RUNG2 / "periodic-neighbor-results.json"
    original = json.loads(source.read_text())
    source_checks = {}
    for relative, expected in original["source_sha256"].items():
        actual = hashlib.sha256((RULE30 / relative).read_bytes()).hexdigest()
        assert actual == expected, relative
        source_checks[relative] = actual
    assert source_checks["ladder/ladder.py"] == (
        "589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e"
    )
    table = language_table(10)
    assert table == original["initial_language_table"]
    factors = [w for row in table for w in row["minimal_forbidden"]]
    certificates = {}
    for record in original["candidates"]:
        cert = record["certificate"]
        for kind in ("cnf", "drup"):
            actual = hashlib.sha256((RUNG2 / cert[kind]).read_bytes()).hexdigest()
            assert actual == cert[kind + "_sha256"]
        initial = record["preceding_prefix_witness"]["initial_row"]
        seed = sum(int(bit) << i for i, bit in enumerate(initial))
        prefix = record["forbidden_prefix"]
        assert numeric_rho(seed, len(prefix) - 1) == prefix[:-1]
        certificates[record["rho"]] = prefix
    positives = {}
    for word, record in original["positive_tori"].items():
        period = record["T"]
        width, columns = build_torus(
            word_to_int("01" * (period // 2)),
            word_to_int(record["V"]), period, 30,
        )
        assert verify_torus(columns, width, period, 30)[0]
        sampled = col_word(columns, width, period, 1)[::2]
        canonical = min(sampled[i:] + sampled[:i] for i in range(len(sampled)))
        assert canonical == word
        # Replay a sufficiently wide prefix of the actual spatially periodic
        # initial row with the frozen driven numeric implementation.
        length = 3 * len(word)
        initial = "".join(col_word(columns, width, period, x)[0]
                          for x in range(1, 2 * length))
        seed = sum(int(bit) << i for i, bit in enumerate(initial))
        assert numeric_rho(seed, length) == sampled * 3
        positives[word] = {**record, "numeric_rho_samples": length,
                           "initial_right_prefix": initial}
    full_regression = []
    rows = []
    for expected_row in original["period_rows"]:
        h = expected_row["h"]
        counts = {"h": h, "primitive_necklaces": 0, "factor_killed": 0,
                  "cone_killed": 0, "known_realized": 0, "undecided": 0}
        for value in range(1 << h):
            word = f"{value:0{h}b}"
            rotations = [word[i:] + word[:i] for i in range(h)]
            if len(set(rotations)) != h or word != min(rotations):
                continue
            counts["primitive_necklaces"] += 1
            obstruction = next((f for f in factors if cyclic_contains(word, f)), None)
            if obstruction is not None:
                status = "factor_killed"
            elif word in positives:
                status = "known_realized"
            else:
                assert word in certificates, word
                obstruction = certificates[word]
                assert cyclic_contains(word, obstruction)
                status = "cone_killed"
            counts[status] += 1
            full_regression.append({"h": h, "rho": word, "status": status,
                                    "obstruction": obstruction})
        assert all(counts[k] == expected_row[k] for k in counts), counts
        rows.append(counts)
    assert len(full_regression) == 4720
    controls = rule90_control(6)
    assert all(r["L90_bijective"] and r["torus_ok"] for r in controls)
    out = {
        "input_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "frozen_source_sha256": source_checks,
        "certificate_pairs_hash_checked": len(certificates),
        "preceding_prefix_witnesses_replayed": len(certificates),
        "frozen_language_recomputed_through_length": 10,
        "frozen_factors": factors,
        "positive_tori": positives,
        "period_rows": rows,
        "necklaces_checked": len(full_regression),
        "excluded_necklaces": sum(r["status"] != "known_realized"
                                  for r in full_regression),
        "rule90_existing_control": controls,
        "full_regression": full_regression,
    }
    path = HERE / "input-verification.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ("full_regression", "positive_tori")}, indent=2))


if __name__ == "__main__":
    main()

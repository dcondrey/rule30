"""Verify an all-length obstruction to ranks from inverse branching counts.

An independent Boolean scan certifies a zero-output loop in four cascaded
transducers. Frozen direct_step replays the two base families and selected
insertions. The loop proves the result for every insertion length; the finite
replays are independent checks, not an extrapolation to arbitrary lengths.

This excludes nonnegative ranks with a unit drop on every repeat of one chosen
phase, and strict ranks in any well-founded order. It does not exclude arbitrary
strictly decreasing nonnegative real-valued functions (for example, 1 / R).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORACLE_PATH = HERE.parent / "panel" / "cert33.py"
PREFIX = (3, 2, 0, 1, 0, 1, 1, 0)
INSERTIONS = (0, 1, 2, 3, 7, 16, 33, 64, 127, 256, 1000)
ZERO_MEMORY = (0, 0, 0)


def load_oracle():
    """Load the unchanged reference macro without running its certificate."""
    spec = importlib.util.spec_from_file_location("branch_pump_oracle", ORACLE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load frozen oracle: {ORACLE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def local_scan(memory, symbol):
    """Independent Boolean implementation; memory order is (u, v, alpha)."""
    u, v, previous_a = memory
    a, b = symbol >> 1, symbol & 1
    v ^= previous_a | b
    u ^= v | a
    return (u, v, a), 2 * u + v


def pipeline(word, memories=(ZERO_MEMORY,) * 4):
    """Scan the same columns through four bulk updates, with no terminal test."""
    rows = [[] for _ in range(4)]
    for symbol in word:
        next_memories = []
        for stage, memory in enumerate(memories):
            memory, symbol = local_scan(memory, symbol)
            next_memories.append(memory)
            rows[stage].append(symbol)
        memories = tuple(next_memories)
    return memories, tuple(tuple(row) for row in rows)


def frozen_step(word, direct_step):
    a = [symbol >> 1 for symbol in word]
    b = [symbol & 1 for symbol in word]
    aa, bb, survives, scalar = direct_step(a, b, 1)
    result = tuple(2 * high + low for high, low in zip(aa, bb, strict=True))
    return result, bool(survives), scalar


def crossing_counts(word):
    """Count interior rise/fall factors, omitting the appended final symbol.

    The relevant index is 1 <= i < len(word)-2. The rise/fall of v between
    i and i+1 contributes only when u changes between i-1 and i.
    """
    u = [symbol >> 1 for symbol in word]
    v = [symbol & 1 for symbol in word]
    rises = sum(
        u[i] != u[i - 1] and v[i] == 0 and v[i + 1] == 1
        for i in range(1, len(word) - 2)
    )
    falls = sum(
        u[i] != u[i - 1] and v[i] == 1 and v[i + 1] == 0
        for i in range(1, len(word) - 2)
    )
    return rises, falls


def replay_four(seed, direct_step):
    word = tuple(seed)
    rows = [word]
    scalars = []
    for _ in range(4):
        word, survives, scalar = frozen_step(word, direct_step)
        assert survives, (seed, scalars)
        rows.append(word)
        scalars.append(scalar)
    return rows, scalars


def check_inverse_formula(direct_step):
    """Compare the product formula with full legal predecessor enumeration."""
    records = []
    total = 0
    for source_length in range(2, 9):
        actual = Counter()
        for first in (2, 3):
            for tail in product(range(4), repeat=source_length - 1):
                word, survives, _ = frozen_step((first,) + tail, direct_step)
                if survives:
                    actual[word] += 1
        for word, count in actual.items():
            scalar = 3 - word[-1]
            rises, falls = crossing_counts(word)
            assert count == 2 ** (1 + scalar + rises) * 3**falls
            total += 1
        records.append({"source_length": source_length, "distinct_images": len(actual)})
    return {"distinct_images_checked": total, "by_source_length": records}


def rows_hash(rows):
    payload = json.dumps(rows, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def verify():
    direct_step = load_oracle()
    memories, prefix_rows = pipeline(PREFIX)
    assert memories == (ZERO_MEMORY,) * 4
    assert prefix_rows[2][-2:] == prefix_rows[3][-2:] == (0, 0)
    loop_memories, loop_rows = pipeline((0,), memories)
    assert loop_memories == memories
    assert loop_rows == ((0,),) * 4

    configurations = (
        (0, (1, 0, 1, 2, 0, 0), [1, 1, 0, 0], (2, 5), 17),
        (1, (2, 0, 1, 0, 1, 0, 1), [0, 0, 1, 1], (3, 4), 18),
    )
    families = []
    replay_count = 0
    for scalar, tail, expected_scalars, counts, minimum_length in configurations:
        base_rows, base_scalars = replay_four(PREFIX + tail, direct_step)
        assert base_scalars == expected_scalars
        assert base_scalars[-2:] == [scalar, scalar]
        assert crossing_counts(base_rows[3]) == crossing_counts(base_rows[4])
        assert crossing_counts(base_rows[3]) == counts
        for stage in range(1, 5):
            assert base_rows[stage][: len(PREFIX)] == prefix_rows[stage - 1]
        samples = []
        for insertion in INSERTIONS:
            seed = PREFIX + (0,) * insertion + tail
            rows, scalars = replay_four(seed, direct_step)
            assert scalars == expected_scalars
            for stage in range(1, 5):
                expected = (
                    base_rows[stage][: len(PREFIX)]
                    + (0,) * insertion
                    + base_rows[stage][len(PREFIX) :]
                )
                assert rows[stage] == expected, (scalar, insertion, stage)
            assert all(row[0] == 3 for row in rows)
            assert len(rows[3]) == minimum_length + insertion
            assert len(rows[4]) == minimum_length + insertion + 1
            assert crossing_counts(rows[3]) == crossing_counts(rows[4]) == counts
            replay_count += 1
            samples.append(
                {
                    "inserted_zeros": insertion,
                    "source_length": len(rows[3]),
                    "target_length": len(rows[4]),
                    "five_rows_sha256": rows_hash(rows),
                }
            )
        families.append(
            {
                "repeat_scalar": scalar,
                "sector": 1,
                "tail": tail,
                "first_four_scalars": base_scalars,
                "base_rows": base_rows,
                "source_image_level": 3,
                "fixed_crossing_counts": counts,
                "every_source_length_at_least": minimum_length,
                "finite_replays": samples,
            }
        )

    return {
        "status": "verified",
        "claim": {
            "domain": "Third images of arbitrary finite legal frontiers under Z",
            "features": ["N_rise", "N_fall", "last_scalar", "sector", "length"],
            "excluded_rank": (
                "A nonnegative rank dropping at least one on every repeat of "
                "either specified phase. The construction also "
                "excludes strict descent in any well-founded order"
            ),
            "arbitrary_strict_nonnegative_real_rank_excluded": False,
            "original_lone_seed_provenance_claimed": False,
            "actual_infinite_frontier_trajectory_claimed": False,
        },
        "inverse_formula": {
            "scope": "Legal Z images of length at least three",
            "formula": "predecessors = 2^(1+s+N_rise) * 3^N_fall",
            "counted_indices": "1 <= i < length-2; omit appended final symbol",
            "rise": "u_i != u_(i-1), v_i=0, v_(i+1)=1",
            "fall": "u_i != u_(i-1), v_i=1, v_(i+1)=0",
            "finite_check": check_inverse_formula(direct_step),
        },
        "loop_certificate": {
            "prefix": PREFIX,
            "prefix_output_rows": prefix_rows,
            "exit_memories_u_v_alpha": memories,
            "last_two_symbols_rows_three_and_four": [
                prefix_rows[2][-2:],
                prefix_rows[3][-2:],
            ],
            "loop_input": [0],
            "loop_output_rows": loop_rows,
            "loop_exit_memories_u_v_alpha": loop_memories,
            "insertion_cut": len(PREFIX),
            "all_length_argument": (
                "The zero-memory loop inserts zeros in each of four genuine "
                "successors, preserving every terminal guard and appended "
                "symbol. The two-zero end contexts preserve crossing counts "
                "at both insertion seams. Induction proves each family for "
                "every nonnegative insertion length."
            ),
        },
        "families": families,
        "frozen_four_macro_replays": replay_count,
        "sources_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (Path(__file__).resolve(), ORACLE_PATH)
        },
    }


def main():
    result = verify()
    output = HERE / "branch-pump.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": result["status"],
                "output": str(output.relative_to(ROOT)),
                "frozen_four_macro_replays": result["frozen_four_macro_replays"],
                "inverse_images_checked": result["inverse_formula"]["finite_check"][
                    "distinct_images_checked"
                ],
            }
        )
    )


if __name__ == "__main__":
    main()

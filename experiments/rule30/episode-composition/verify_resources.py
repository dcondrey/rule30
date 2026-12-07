"""Check inverse fibers, boundary propagation, and the finite repeat census."""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

from episodes import reverse_suffix, transport
from resources import has_birth_pattern, inverse_count

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "image-dfa"))
sys.path.insert(0, str(HERE.parent / "panel"))
from cert33 import direct_step
from image_dfa import final_symbol, macro, trans_step


def legal_words(n):
    for head in (2, 3):
        for tail in itertools.product(range(4), repeat=n - 1):
            yield (head,) + tail


def independent_step(word):
    a, b, alive, scalar = direct_step([x >> 1 for x in word], [x & 1 for x in word], 1)
    result = tuple(2 * x + y for x, y in zip(a, b)) if alive else None
    assert result == macro(word)
    return result, scalar if alive else None


def replay(word, tape):
    start = word
    states = [word]
    for wanted in tape:
        word, scalar = independent_step(word)
        assert word is not None and scalar == wanted
        states.append(word)
    carried = transport(start, (), tape)
    assert carried.accepted and carried.word == word
    return states


def check_fibers():
    ambient = guarded = legal = nonimage = 0
    for n in range(8):
        for scalar in (0, 1):
            counts = Counter(
                reverse_suffix(w, scalar) for w in itertools.product(range(4), repeat=n)
            )
            for output, expected in counts.items():
                assert inverse_count(output, scalar) == expected
                ambient += 1
            if n <= 5:
                for memory in range(8):
                    expected = Counter()
                    for word in itertools.product(range(4), repeat=n):
                        h, out = memory, []
                        for symbol in word:
                            emitted, h = trans_step(h, symbol)
                            out.append(emitted)
                        if final_symbol(h) == 3 - scalar:
                            expected[tuple(out) + (3 - scalar,)] += 1
                    for output in counts:
                        assert inverse_count(output, scalar, memory) == expected[output]
                        guarded += 1
            if n <= 4:
                for output in itertools.product(range(4), repeat=n + 1):
                    assert inverse_count(output, scalar) == counts[output]
                    nonimage += 1
            expected = Counter()
            if n:
                for word in legal_words(n):
                    following, actual_scalar = independent_step(word)
                    if following is not None and scalar == actual_scalar:
                        expected[following] += 1
            for output in counts:
                assert inverse_count(output, scalar, 0, True) == expected[output]
                legal += 1
    return {
        "ambient": ambient,
        "guarded": guarded,
        "legal_origin": legal,
        "all_candidate_outputs": nonimage,
    }


def census(maximum=12):
    starts = image_zero_runs = one_runs = pairs = 0
    rows, violations = [], []
    for n in range(1, maximum + 1):
        best = None
        for initial in legal_words(n):
            starts += 1
            word, tape, states = initial, [], [initial]
            for _ in range(256):
                following = macro(word)
                if n <= 6:
                    assert independent_step(word)[0] == following
                if following is None:
                    break
                tape.append(3 - following[-1])
                word = following
                states.append(word)
            else:
                raise RuntimeError("Census horizon reached: inconclusive")
            runs = [(s, sum(1 for _ in group)) for s, group in itertools.groupby(tape)]
            onset = 0
            for i, (scalar, length) in enumerate(runs):
                state = states[onset]
                size = len(state)
                if scalar == 0 and size >= 3 and has_birth_pattern(state):
                    assert length <= size - 3
                    image_zero_runs += 1
                if scalar == 1 and size >= 2:
                    assert length <= size - 2
                    one_runs += 1
                if i + 1 < len(runs):
                    pairs += 1
                    if length + runs[i + 1][1] > size + 1:
                        violations.append(
                            {
                                "candidate": "pair",
                                "initial": initial,
                                "onset": onset,
                                "runs": runs[i : i + 2],
                            }
                        )
                onset += length
            repeats = len(tape) - len(runs)
            record = {
                "word": "".join(map(str, initial)),
                "N": len(tape),
                "runs": len(runs),
                "repeats": repeats,
            }
            if best is None or repeats > best["repeats"]:
                best = record
            if repeats > n - 1:
                violations.append(
                    {"candidate": "repeat_budget", "initial_length": n, **record}
                )
        row = {
            "initial_length": n,
            "cumulative_starts": starts,
            "maximum_repeats": best,
        }
        rows.append(row)
        print(json.dumps(row), flush=True)
    return {
        "starts": starts,
        "image_zero_runs": image_zero_runs,
        "one_runs": one_runs,
        "episode_pairs": pairs,
        "rows": rows,
        "candidate_violations": violations,
    }


def witnesses():
    first = replay(tuple(map(int, "20000013")), (1, 1, 1, 0))
    second = replay(tuple(map(int, "20000111")), (0, 1, 1, 0))
    assert first[-1] == second[-1]
    credit = replay(tuple(map(int, "200110")), (1, 0, 1, 1, 1))
    state = credit[-1]
    assert state[-1 - 8] >> 1 == 1
    assert state[-1 - 7] & 1 == 0
    drifts = []
    for seed, tape, expected in [
        ("302", (0, 0), (2, 12)),
        ("20001", (0, 0, 1, 0, 1, 0, 0), (648, 216)),
    ]:
        states = replay(tuple(map(int, seed)), tape)
        counts = tuple(inverse_count(w, 3 - w[-1], 0, True) for w in states[-2:])
        assert counts == expected
        drifts.append(
            {
                "initial": seed,
                "tape": tape,
                "last_two_counts": counts,
                "last_two_states": states[-2:],
            }
        )
    assert inverse_count((0, 3), 0) == 4
    singleton = []
    for symbol in range(4):
        trial = transport((2, 0), (symbol,), (0,))
        if trial.accepted and trial.suffix == (0, 3):
            singleton.append(symbol)
    assert singleton == [1]
    exception = replay((3,), (1, 0))
    return {
        "history_collision": {"first": first, "second": second},
        "nonaccumulating_credit": credit,
        "inverse_count_drift": drifts,
        "ambient_four_guarded_one": singleton,
        "length_two_exception": exception,
    }


def main():
    result = {"fibers": check_fibers(), "witnesses": witnesses(), "census": census()}
    files = [
        HERE / "resources.py",
        HERE / "verify_resources.py",
        HERE / "episodes.py",
        HERE.parent / "image-dfa/image_dfa.py",
        HERE.parent / "panel/cert33.py",
    ]
    hashes = {
        str(p.relative_to(HERE.parent.parent.parent)): hashlib.sha256(
            p.read_bytes()
        ).hexdigest()
        for p in files
    }
    assert (
        hashes["experiments/rule30/image-dfa/image_dfa.py"]
        == "ce1f09b2968b15ded0310d4266dfb809326804f0183064bdd298786083bfeecb"
    )
    assert (
        hashes["experiments/rule30/panel/cert33.py"]
        == "fc723bdceb17641934264d158c49952d89400e207312a11d9ab4007e63e4637f"
    )
    result["source_sha256"] = hashes
    (HERE / "resources-verification.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                "fibers": result["fibers"],
                "starts": result["census"]["starts"],
                "candidate_violations": result["census"]["candidate_violations"],
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()

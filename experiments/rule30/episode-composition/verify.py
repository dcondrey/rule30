"""Independent frozen-oracle checks of the episode law and sharpened bound."""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

from episodes import episode, itinerary, reverse_suffix, step_parts, transport

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "panel"))
sys.path.insert(0, str(HERE.parent / "image-dfa"))
from cert33 import direct_step
from image_dfa import final_symbol, macro, trans_step


def direct(word):
    a, b, alive, scalar = direct_step([x >> 1 for x in word], [x & 1 for x in word], 1)
    following = tuple(2 * u + v for u, v in zip(a, b)) if alive else None
    assert following == macro(word)
    return following, scalar if alive else None


def legal_words(n):
    for first in (2, 3):
        for suffix in itertools.product(range(4), repeat=n - 1):
            yield (first,) + suffix


def direct_tape(word, tape):
    for wanted in tape:
        following, scalar = direct(word)
        if following is None or scalar != wanted:
            return None
        word = following
    return word


def encoded(row):
    return {
        **row,
        "prefix": "".join(map(str, row["prefix"])),
        "suffix": "".join(map(str, row["suffix"])),
    }


def main():
    # Independently invert all 32 local transitions as Boolean identities.
    local = 0
    for memory in range(8):
        u, v, alpha = memory >> 2, (memory >> 1) & 1, memory & 1
        for symbol in range(4):
            output, following = trans_step(memory, symbol)
            a, b = symbol >> 1, symbol & 1
            up, vp = output >> 1, output & 1
            assert u == up ^ (vp | a)
            assert v == vp ^ (alpha | b)
            assert following & 1 == a
            local += 1

    # No legal-origin restriction here: every possible entering memory.
    accepted_reverse = empty_reverse = 0
    for n in range(8):
        for word in itertools.product(range(4), repeat=n):
            for entering in range(8):
                h, out = entering, []
                for symbol in word:
                    emitted, h = trans_step(h, symbol)
                    out.append(emitted)
                appended = final_symbol(h)
                if appended is not None:
                    scalar = 3 - appended
                    assert reverse_suffix(word, scalar) == tuple(out) + (appended,)
                    accepted_reverse += 1
                    empty_reverse += not n

    splits = 0
    for n in range(1, 8):
        for word in legal_words(n):
            expected, scalar = direct(word)
            for cut in range(1, n + 1):
                for candidate in (0, 1):
                    p, s, guard = step_parts(word[:cut], word[cut:], candidate)
                    assert guard == (expected is not None and scalar == candidate)
                    if guard:
                        assert p + s == expected
                    splits += 1

    # Every chronological binary tape of lengths 0..6, every internal temporal
    # split, every spatial cut: includes invalid tapes and recovery after failure.
    tapes = compositions = endpoint_only = 0
    endpoint_witness = None
    for n in range(1, 5):
        for word in legal_words(n):
            for cut in range(1, n + 1):
                p, s = word[:cut], word[cut:]
                for length in range(7):
                    for tape in itertools.product((0, 1), repeat=length):
                        expected = direct_tape(word, tape)
                        whole = transport(p, s, tape)
                        assert whole.accepted == (expected is not None)
                        if whole.accepted:
                            assert whole.word == expected
                        if whole.guards and whole.guards[-1] and not whole.accepted:
                            endpoint_only += 1
                            if endpoint_witness is None:
                                endpoint_witness = {
                                    "seed": "".join(map(str, word)),
                                    "cut": cut,
                                    "tape": tape,
                                    "guards": whole.guards,
                                }
                        for seam in range(length + 1):
                            first = transport(p, s, tape[:seam])
                            second = transport(first.prefix, first.suffix, tape[seam:])
                            assert second.word == whole.word
                            assert first.guards + second.guards == whole.guards
                            assert whole.accepted == (
                                first.accepted and second.accepted
                            )
                            compositions += 1
                        tapes += 1

    # Exhaust complete small starts with the independent oracle. Check the
    # phase-specific bound at every maximal episode, including late onsets.
    seeds = successful = runs = 0
    by_length = []
    for n in range(1, 10):
        longest = 0
        for word in legal_words(n):
            seeds += 1
            state, scalars, states = word, [], [word]
            for _ in range(64):
                following, scalar = direct(state)
                if following is None:
                    break
                scalars.append(scalar)
                states.append(following)
                state = following
                successful += 1
            else:
                raise RuntimeError("Oracle horizon reached; no extinction verdict")
            longest = max(longest, len(scalars))
            onset = 0
            expected_episodes = []
            for scalar, same in itertools.groupby(scalars):
                length = sum(1 for _ in same)
                assert length <= n + onset - 1 + scalar
                expected_episodes.append((scalar, length, states[onset + length]))
                onset += length
                runs += 1
            # Complete factorized episode integration on all seeds through7;
            # larger oracle census tests the new uniform-bound consequence.
            if n <= 7:
                for cut in (1, n):
                    actual = itinerary(word, cut)
                    live = [row for row in actual if row["length"]]
                    assert [
                        (row["scalar"], row["length"], row["prefix"] + row["suffix"])
                        for row in live
                    ] == expected_episodes
                    assert actual[-1]["reason"] == "death"
        by_length.append({"initial_length": n, "maximum_successful_macros": longest})

    reset_seed = tuple(map(int, "3000002"))
    first = transport(reset_seed, (), (0, 0, 1))
    assert first.accepted and first.word == tuple(map(int, "3210321032"))
    actual = episode(first.prefix, first.suffix)
    reset = episode(first.prefix, ())
    assert (actual["scalar"], actual["length"]) == (0, 1)
    assert (reset["scalar"], reset["length"]) == (0, 2)
    # A metadata-only reset can fail even with equal lengths and sectors.
    metadata_examples = []
    for a, b in (("100011", "010101"), ("100100", "001000")):
        word = tuple(2 * int(x) + int(y) for x, y in zip(a, b))
        next_word, scalar = direct(word)
        assert scalar == 1
        following_episode = episode(next_word, ())
        metadata_examples.append(
            {
                "seed": "".join(map(str, word)),
                "post_first": "".join(map(str, next_word)),
                "sector": next_word[0] & 1,
                "first_scalar": scalar,
                "next_episode": encoded(following_episode),
            }
        )
    assert [x["next_episode"]["length"] for x in metadata_examples] == [1, 2]

    source_hashes = {
        str(p.relative_to(HERE.parent.parent.parent)): hashlib.sha256(
            p.read_bytes()
        ).hexdigest()
        for p in (
            HERE.parent / "image-dfa/image_dfa.py",
            HERE.parent / "panel/cert33.py",
            HERE / "episodes.py",
            HERE / "verify.py",
        )
    }
    assert (
        source_hashes["experiments/rule30/image-dfa/image_dfa.py"]
        == "ce1f09b2968b15ded0310d4266dfb809326804f0183064bdd298786083bfeecb"
    )
    assert (
        source_hashes["experiments/rule30/panel/cert33.py"]
        == "fc723bdceb17641934264d158c49952d89400e207312a11d9ab4007e63e4637f"
    )
    result = {
        "local_reverse_identities": local,
        "accepted_arbitrary_memory_reverse_scans": accepted_reverse,
        "accepted_empty_reverse_scans": empty_reverse,
        "spatial_split_scalar_checks": splits,
        "prescribed_tape_checks": tapes,
        "temporal_composition_checks": compositions,
        "endpoint_only_false_acceptances": endpoint_only,
        "endpoint_only_witness": endpoint_witness,
        "exact_seed_census": seeds,
        "successful_macros": successful,
        "phase_bound_episode_checks": runs,
        "census": by_length,
        "reset_witness": {
            "seed": "3000002",
            "prior_tape": "001",
            "prefix": "3210321",
            "suffix": "032",
            "actual": encoded(actual),
            "reset": encoded(reset),
        },
        "equal_metadata_examples": metadata_examples,
        "illustrated_itinerary": [encoded(row) for row in itinerary(reset_seed)],
        "source_sha256": source_hashes,
    }
    (HERE / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in result.items() if not isinstance(v, (dict, list))}
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()

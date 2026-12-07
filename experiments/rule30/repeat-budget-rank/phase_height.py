"""A phase-dependent height, exact switch resets, and its balance identity.

The scalar and height describe the terminal birth pattern of a finite legal
Z-frontier. Negative spatial sites are zero: virtual inward depths are part
of the definition. This rank decreases at repeated scalars; switches can
replenish it. It is not a mortality certificate.
"""

from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def has_birth_pattern(word):
    """Whether the last two symbols have the shape of a successful output."""
    return len(word) >= 2 and word[-1] in (2, 3) and word[-2] == 3 * (3 - word[-1])


def height(word):
    """Return H, using zero bits at every virtual depth d >= len(word).

    H is the greatest h with A_1..A_(h+1) and B_1..B_h equal to
    q XOR ((d-1) mod 2). The domain is the legal birth-pattern relaxation;
    historical membership in the one-step image is a separate property.
    """
    if not word or word[0] not in (2, 3) or any(x not in range(4) for x in word):
        raise ValueError("A frontier is a nonempty legal word over 0,1,2,3")
    if not has_birth_pattern(word):
        raise ValueError("The frontier must have the terminal birth pattern")
    size = len(word)
    scalar = 3 - word[-1]
    first_a = first_b = None
    for depth in range(1, size + 3):
        site = size - 1 - depth
        a = word[site] >> 1 if site >= 0 else 0
        b = word[site] & 1 if site >= 0 else 0
        expected = scalar ^ ((depth - 1) & 1)
        if first_a is None and a != expected:
            first_a = depth
        if first_b is None and b != expected:
            first_b = depth
    assert first_a is not None and first_b is not None
    result = min(first_a - 2, first_b - 1)
    assert 0 <= result <= size - 1
    return result


# Keep the notation used by the mathematical statement directly callable.
H = height


def rho(word):
    """The nonnegative phase rank len(word)-1-H(word)."""
    return len(word) - 1 - height(word)


def describe(word):
    h = height(word)
    return {
        "word": "".join(map(str, word)),
        "length": len(word),
        "scalar": 3 - word[-1],
        "H": h,
        "rho": len(word) - 1 - h,
    }


def _load(path, name):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def verify():
    """Exhaustive finite checks accompanying the separate uniform proof."""
    macro_path = HERE.parent / "image-dfa/image_dfa.py"
    direct_path = HERE.parent / "panel/cert33.py"
    macro_module = _load(macro_path, "phase_height_frozen_macro")
    direct_module = _load(direct_path, "phase_height_frozen_direct")

    def step(word):
        a, b, alive, scalar = direct_module.direct_step(
            [x >> 1 for x in word], [x & 1 for x in word], 1
        )
        following = tuple(2 * x + y for x, y in zip(a, b)) if alive else None
        assert following == macro_module.macro(word)
        return following, scalar if alive else None

    def legal_words(size):
        for head in (2, 3):
            for tail in itertools.product(range(4), repeat=size - 1):
                yield (head,) + tail

    def edge_record(word, following, seed, onset):
        old = describe(word)
        new = describe(following)
        return {
            "before": old,
            "after": new,
            "change": new["rho"] - old["rho"],
            "seed": "".join(map(str, seed)),
            "onset": onset,
        }

    counts = {
        "legal_starts": 0,
        "successful_updates": 0,
        "raw_birth_starts": 0,
        "raw_birth_repeat_checks": 0,
        "image_transitions": 0,
        "repeat_transitions": 0,
        "switch_transitions": 0,
        "balance_prefix_checks": 0,
        "same_phase_return_checks": 0,
    }
    image_states = set()
    witnesses = {
        "smallest_positive_switch": None,
        "largest_switch_in_census": None,
        "tight_repeat": None,
        "strict_repeat": None,
    }
    maximum_switch = -1
    for size in range(1, 10):
        for seed in legal_words(size):
            counts["legal_starts"] += 1
            word = seed
            first_rank = None
            repeats = excess = switch_sum = 0
            arrivals = {}
            for onset in range(128):
                following, scalar = step(word)
                if onset == 0 and has_birth_pattern(word):
                    counts["raw_birth_starts"] += 1
                    old_h = height(word)
                    old_scalar = 3 - word[-1]
                    if following is not None:
                        new_h = height(following)
                        if scalar == old_scalar:
                            assert new_h >= old_h + 2
                            counts["raw_birth_repeat_checks"] += 1
                        elif scalar == 1:
                            assert new_h == 1
                        elif old_h >= 1:
                            assert new_h == 2
                        else:
                            assert new_h >= 3
                if following is None:
                    break

                counts["successful_updates"] += 1
                image_states.add(following)
                new_h = height(following)
                new_rank = len(following) - 1 - new_h
                assert 3 - following[-1] == scalar
                # A successful one forces A_1=1 and A_2=0, hence H>=1.
                # This excludes the H=0 birth-pattern relaxation on M_1.
                if scalar == 1:
                    assert new_h >= 1
                if first_rank is None:
                    first_rank = new_rank
                else:
                    counts["image_transitions"] += 1
                    old_h = height(word)
                    old_scalar = 3 - word[-1]
                    old_rank = len(word) - 1 - old_h
                    assert new_rank - old_rank == 1 + old_h - new_h
                    row = edge_record(word, following, seed, onset)
                    if scalar == old_scalar:
                        counts["repeat_transitions"] += 1
                        gain = new_h - old_h - 2
                        assert gain >= 0
                        repeats += 1
                        excess += gain
                        key = "tight_repeat" if gain == 0 else "strict_repeat"
                        if witnesses[key] is None:
                            witnesses[key] = row
                    else:
                        counts["switch_transitions"] += 1
                        expected_height = 1 if scalar == 1 else 2
                        assert new_h == expected_height
                        credit = 1 + old_h - new_h
                        assert credit >= 0
                        switch_sum += credit
                        if credit > maximum_switch:
                            maximum_switch = credit
                            witnesses["largest_switch_in_census"] = row
                        previous = witnesses["smallest_positive_switch"]
                        if credit > 0 and (
                            previous is None
                            or (len(word), row["before"]["word"])
                            < (previous["before"]["length"], previous["before"]["word"])
                        ):
                            witnesses["smallest_positive_switch"] = row
                        assert new_rank == len(following) - 1 - expected_height
                        if scalar in arrivals:
                            old_size, old_value = arrivals[scalar]
                            assert new_rank - old_value == len(following) - old_size
                            assert new_rank > old_value
                            counts["same_phase_return_checks"] += 1
                        arrivals[scalar] = (len(following), new_rank)

                # D counts repeats between successful emissions; E is the
                # additional height increase on repeats, J the switch credit.
                assert new_rank == first_rank - repeats - excess + switch_sum
                counts["balance_prefix_checks"] += 1
                word = following
            else:
                raise RuntimeError("Census horizon reached; no death verdict")

    return_seed = tuple(map(int, "20001"))
    word = return_seed
    previous_scalar = None
    return_rows = []
    for onset in range(8):
        following, scalar = step(word)
        if following is None:
            break
        if previous_scalar == 0 and scalar == 1:
            return_rows.append({"update": onset + 1, **describe(following)})
        word, previous_scalar = following, scalar
    assert [(x["update"], x["rho"]) for x in return_rows] == [(3, 6), (5, 8)]

    short, scalar = step((3, 2))
    assert short == (3, 0, 3) and scalar == 0
    assert height((3, 2)) == 1 and height(short) == 2
    assert rho((3, 2)) == rho(short) == 0
    relaxed = (3, 3, 2)
    assert height(relaxed) == 0
    assert all(step(w)[0] != relaxed for w in legal_words(2))

    refill_family = []
    for k in (1, 2, 3, 8, 64):
        predecessor = (3,) + (2,) * (4 * k - 1)
        source, first_scalar = step(predecessor)
        target, next_scalar = step(source)
        assert first_scalar == 0 and next_scalar == 1
        assert source == (3, 0) * (2 * k) + (3,)
        assert target == (3, 2, 1, 0) * k + (3, 2)
        assert height(source) == 4 * k and rho(source) == 0
        assert height(target) == 1 and rho(target) == 4 * k
        refill_family.append(
            {
                "k": k,
                "legal_predecessor": "".join(map(str, predecessor)),
                "source": describe(source),
                "target": describe(target),
                "switch_credit": 4 * k,
            }
        )

    files = [Path(__file__).resolve(), macro_path, direct_path]
    hashes = {
        str(path.relative_to(HERE.parents[2])): hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
        for path in files
    }
    assert hashes["experiments/rule30/image-dfa/image_dfa.py"] == (
        "ce1f09b2968b15ded0310d4266dfb809326804f0183064bdd298786083bfeecb"
    )
    assert hashes["experiments/rule30/panel/cert33.py"] == (
        "fc723bdceb17641934264d158c49952d89400e207312a11d9ab4007e63e4637f"
    )
    return {
        "scope": "Finite verification; uniform arguments are stated in the report",
        "maximum_initial_length": 9,
        "counts": counts,
        "distinct_image_states": len(image_states),
        "complete_one_step_image_lengths": {"minimum": 2, "maximum": 10},
        "balance": "rho_N = rho_1 - D - E + sum_switch J",
        "witnesses": witnesses,
        "same_phase_return": {"seed": "20001", "arrivals": return_rows},
        "virtual_boundary_example": [describe((3, 2)), describe(short)],
        "raw_birth_pattern_outside_image": describe(relaxed),
        "unbounded_refill_family": {
            "formula": "3 2^(4k-1) -> (30)^(2k) 3 -> (3210)^k 32",
            "scalars": [0, 1],
            "rank_change_at_switch": "4k",
            "checked_instances": refill_family,
        },
        "source_sha256": hashes,
    }


def main():
    result = verify()
    (HERE / "phase-height.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                "counts": result["counts"],
                "distinct_images": result["distinct_image_states"],
            }
        )
    )


if __name__ == "__main__":
    main()

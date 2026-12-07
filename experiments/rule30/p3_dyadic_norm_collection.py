"""One exact P8 collection, with paid marked-readout and erasure controls.

Ordinary composition is used: the rightmost alpha acts first.  The six
identities use La bR = (L[a,b]L^-1) Lb aR.  They certify this specified
stable even/odd collection, not a universal obstruction to other algorithms.
No trajectory census or new sequence prefix is generated.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def raw_a(value: int, width: int, inverse: bool = False) -> int:
    """Independent original binary Mealy scan, including inverse decoding."""
    next_states = ((0, 2), (0, 2), (1, 2))
    toggles = (0, 1, 1)
    state = result = 0
    for position in range(width):
        supplied = (value >> position) & 1
        source = supplied ^ toggles[state] if inverse else supplied
        output = source if inverse else source ^ toggles[state]
        result |= output << position
        state = next_states[state][source]
    return result


def alpha(index: int, value: int, width: int) -> int:
    for _ in range(index):
        value = raw_a(value, width, True)
    value ^= 1
    for _ in range(index):
        value = raw_a(value, width)
    return value


def word_action(word: list[int], value: int, width: int) -> int:
    for index in reversed(word):
        value = alpha(index, value, width)
    return value


def correction_action(correction: dict, value: int, width: int) -> int:
    prefix = correction["prefix"]
    i, j = correction["pair"]
    # Every alpha is an involution; inverses reverse the prefix order.
    return word_action(prefix + [i, j, i, j] + prefix[::-1], value, width)


def collect_eight() -> tuple[list[int], list[dict]]:
    word = list(range(8))
    corrections = []
    for target in (2, 4, 6):
        position = word.index(target)
        while position and word[position - 1] & 1:
            prefix = word[:position - 1]
            i, j = word[position - 1:position + 1]
            before = word.copy()
            word[position - 1], word[position] = j, i
            corrections.append({"prefix": prefix, "pair": [i, j],
                                "before": before, "after": word.copy()})
            position -= 1
    return word, corrections


def H(value: int) -> int:
    return (value >> 2) ^ ((value >> 1) | value)


def local_H(value: int) -> int:
    """Separate scalar radius-two Boolean implementation of one H step."""
    output = 0
    for position in range(value.bit_length()):
        lower = (value >> position) & 1
        middle = (value >> (position + 1)) & 1
        upper = (value >> (position + 2)) & 1
        output |= (upper ^ (middle | lower)) << position
    return output


def marked_readouts(value: int) -> dict:
    initial = value
    observed = {}
    for step in range(7):
        if step == 5:
            observed["n13"] = (value >> 1) & 1
        if step == 6:
            observed["n14"] = value & 1
        assert H(value) == local_H(value)
        value = H(value)
    return {"input": initial, "readouts": observed,
            "meaning": "bit1 H^5 and bit0 H^6; actual singleton interpretation only for P8(0)"}


def verify() -> dict:
    # All alpha_0,...,alpha_7 fix bits15 and higher, so18 retains high controls.
    width = 18
    word, corrections = collect_eight()
    assert word == [0, 2, 4, 6, 1, 3, 5, 7]
    assert [c["pair"] for c in corrections] == [[1, 2], [3, 4], [1, 4],
                                                  [5, 6], [3, 6], [1, 6]]
    swap_checks = 0
    for correction in corrections:
        for value in (0, 1, 3, 25712, (1 << 17) | 19):
            expected = word_action(correction["before"], value, width)
            after = word_action(correction["after"], value, width)
            assert correction_action(correction, after, width) == expected
            swap_checks += 1

    terminal = word_action(word, 0, width)

    def evaluation(omitted: int | None = None) -> int:
        value = terminal
        for index in reversed(range(len(corrections))):
            if index != omitted:
                value = correction_action(corrections[index], value, width)
        return value

    actual = word_action(list(range(8)), 0, width)
    assert evaluation() == actual == 25712
    # One independently organized identity check, not a recorded orbit prefix.
    direct_b = 0
    for _ in range(8):
        direct_b = raw_a(direct_b, width) ^ 1
    assert direct_b == actual
    actual_marks = marked_readouts(actual)
    assert actual_marks["readouts"] == {"n13": 1, "n14": 0}
    omissions = []
    for index, expected in ((2, 25676), (4, 26540), (5, 28428)):
        changed = evaluation(index)
        assert changed == expected
        marks = marked_readouts(changed)
        assert marks["readouts"] == {"n13": 1, "n14": int(index != 2)}
        omissions.append({"correction_number": index + 1,
                          "prefix": corrections[index]["prefix"],
                          "pair": corrections[index]["pair"],
                          "modified_output": changed, "xor_actual": actual ^ changed,
                          "marked_readouts": marks["readouts"],
                          "is_another_singleton_trajectory": False})

    # First nonadjacent correction is erased before either marked observation.
    left, right = actual, omissions[0]["modified_output"]
    erasure = []
    for time in range(6):
        erasure.append({"time": time, "actual": left, "modified": right,
                        "difference": left ^ right})
        if time < 5:
            assert left != right
        else:
            assert left == right == 28519
        assert H(left) == local_H(left) and H(right) == local_H(right)
        left, right = H(left), H(right)
    assert [row["difference"] for row in erasure] == [60, 25, 15, 12, 1, 0]

    # Complete cylinder identity: above bit5 the two H evolutions always
    # agree; their low6 outputs after5 steps depend only on low16 inputs.
    # The proof therefore covers every common 2-adic tail.  These are only
    # directed implementation controls of that finite-cone argument.
    tail_controls = 0
    for tail in (1, 3):
        left, right = actual + (tail << 16), omissions[0]["modified_output"] + (tail << 16)
        for _ in range(5):
            left, right = H(left), H(right)
        assert left == right
        tail_controls += 1

    # Universal local difference law; each x-bit and each difference independent.
    difference_checks = 0
    for x0, x1, x2, d0, d1, d2 in itertools.product((0, 1), repeat=6):
        actual_difference = (x2 ^ (x1 | x0)) ^ ((x2 ^ d2) ^ ((x1 ^ d1) | (x0 ^ d0)))
        expression = d2 ^ ((1 ^ x0) & d1) ^ ((1 ^ x1) & d0) ^ (d0 & d1)
        assert actual_difference == expression
        # If there are no differences above this position, a common next1 erases it.
        if d1 == d2 == 0 and x1 == 1:
            assert expression == 0
        difference_checks += 1

    root = Path(__file__).resolve().parents[2]
    sources = [Path(__file__).resolve(),
               root / "docs/rule30/RESULTS-p3-defect-derived-series.md",
               root / "docs/rule30/RESULTS-p3-actual-b-query.md"]
    return {"status": "PASS",
            "scope": "One exact actual P8 collection; two omitted nonadjacent corrections change the n14 readout; no universal algorithm lower bound",
            "ordinary_composition": "rightmost factor acts first",
            "width": width, "directed_swap_checks": swap_checks,
            "all_local_difference_checks": difference_checks,
            "collected_word": word, "corrections": corrections,
            "actual": actual_marks, "omissions": omissions,
            "C3_complete_integer_coalescence": erasure,
            "C3_all_tail_identity": "H^5(25712+2^16 z)=H^5(25676+2^16 z), every z in Z_2",
            "all_tail_identity_proof": "Agreement above5 is preserved by H; low6 outputs after5 steps use only low16 inputs",
            "directed_common_tail_controls": tail_controls,
            "all_length_erasure_lemma": "If x,y agree above j and their common bit j+1 is1, Hx,Hy agree at every index>=j; chronological guards must be retained",
            "coalescence_permanent_reason": "H is a deterministic complete integer map",
            "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in sources}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-dyadic-norm-collection.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "swap_checks": result["directed_swap_checks"],
                      "local_difference_checks": result["all_local_difference_checks"]}))

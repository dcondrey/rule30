"""Exact controls for finite-row ancestry and observable decoder separation."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
UPDATE_SOURCE = ROOT / "experiments/rule30/right-response-target/check_targets.py"
INVERSE_SOURCE = ROOT / "experiments/rule30/local-manifold-coordinates/inverse_order_checks.py"
ORACLE_SOURCE = ROOT / "rule30_orchestrator/oracle.py"
updates = runpy.run_path(str(UPDATE_SOURCE))
inverses = runpy.run_path(str(INVERSE_SOURCE))
oracle = runpy.run_path(str(ORACLE_SOURCE))
step = updates["step_table"]
packed = updates["step_packed"]


def parent(row: int, rule: int = 30) -> tuple[int, int]:
    if type(row) is not int or row < 0:
        raise ValueError("nonnegative integer row required")
    if rule not in (30, 90):
        raise ValueError("unsupported control rule")
    maps = inverses["inverse_pair_maps"](rule)
    state = predecessor = 0
    for j in range(row.bit_length() - 1, -1, -1):
        state = maps[(row >> j) & 1][state]
        left = state >> 1
        if j:
            predecessor |= left << (j - 1)
    return predecessor, state >> 1


def code(row: int, rule: int = 30) -> tuple[int, ...]:
    reverse = []
    while row:
        previous, boundary = parent(row, rule)
        assert previous.bit_length() == row.bit_length() - 1
        reverse.append(boundary)
        row = previous
    return tuple(reversed(reverse))


def decode(word: tuple[int, ...], rule: int = 30) -> int:
    row = 0
    for boundary in word:
        exact = step(row, boundary, rule)
        assert exact == packed(row, boundary, rule)
        row = exact
    return row


def image(maps: list[list[int]], word: tuple[int, ...]) -> tuple[int, ...]:
    states = list(range(4))
    for bit in word:
        states = [maps[bit][state] for state in states]
    return tuple(states)


def main() -> None:
    bijection_checks = 0
    for rule in (30, 90):
        for row in range(1 << 11):
            previous, boundary = parent(row, rule)
            assert step(previous, boundary, rule) == row
            assert decode(code(row, rule), rule) == row
            assert len(code(row, rule)) == row.bit_length()
            if row:
                assert code(row, rule)[0] == 1
            bijection_checks += 1
        for width in range(1, 9):
            rows = {decode((1,) + tail, rule)
                    for tail in itertools.product((0, 1), repeat=width - 1)}
            assert rows == set(range(1 << (width - 1), 1 << width))

    witnesses = []
    delay_checks = 0
    for m in range(33):
        word = code(1 << m)
        row = decode(word)
        samples = []
        for k in range(m + 5):
            assert (row & 1) == int(k >= m)
            samples.append(row & 1)
            row = step(row, 0, 30)
            delay_checks += 1
        witnesses.append({"m": m, "chronological_code": "".join(map(str, word)),
                          "zero_continuation_samples": samples})
    distinguishing_pairs = 0
    for m in range(16):
        for n in range(m + 1, 17):
            assert decode(code(1 << m) + (0,) * m) & 1
            assert not decode(code(1 << n) + (0,) * m) & 1
            distinguishing_pairs += 1

    singleton = 1
    right = 0
    centers = []
    for t in range(49):
        assert right == (singleton >> (t + 1))
        assert code(right) == tuple(centers)
        boundary = (singleton >> t) & 1
        centers.append(boundary)
        right = step(right, boundary, 30)
        singleton = oracle["packed_step"](singleton)

    maps30 = inverses["inverse_pair_maps"](30)
    maps90 = inverses["inverse_pair_maps"](90)
    assert maps30 == [[0, 2, 3, 3], [2, 0, 1, 1]]
    short = [word for length in range(4)
             for word in itertools.product((0, 1), repeat=length)]
    assert all(len(set(image(maps30, word))) > 1 for word in short)
    reset4 = [word for word in itertools.product((0, 1), repeat=4)
              if len(set(image(maps30, word))) == 1]
    assert reset4 == [(0, 1, 0, 0), (0, 1, 0, 1)]
    assert image(maps30, (0, 1, 0, 0)) == (3,) * 4
    assert image(maps30, (0, 1, 0, 1)) == (1,) * 4
    assert len(set(image(maps30, (1,) * 48))) == 3
    assert all(len(set(mapping)) == 4 for mapping in maps90)
    for width in (1, 2, 3, 4, 5, 6, 7, 31, 128):
        assert parent((1 << width) - 1)[0] & 1 == int(width % 3 == 2)

    receipt = {
        "status": "finite controls pass; P1 unresolved",
        "finite_ancestry_checks": bijection_checks,
        "isolated_seed_delay_checks": delay_checks,
        "distinguishing_pairs": distinguishing_pairs,
        "same_orbit_chronological_prefix_checks": 49,
        "inverse_pair_maps_rule30": maps30,
        "inverse_pair_maps_rule90": maps90,
        "shortest_reset_words_high_to_low": ["".join(map(str, w)) for w in reset4],
        "delay_witnesses": witnesses,
        "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (Path(__file__).resolve(), UPDATE_SOURCE,
                                       INVERSE_SOURCE, ORACLE_SOURCE)},
    }
    (HERE / "chronological_decoder_checks.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: v for k, v in receipt.items()
                      if k not in ("delay_witnesses", "source_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()

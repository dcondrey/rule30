"""Exact local and initialized controls for second-round Newton halving."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REPORT = "docs/rule30/RESULTS-p3/RESULTS-p3-newton-strip-floquet.md"
CHECKER = "experiments/rule30/newton-round2-halving/verify.py"
OLD_PREFIX_BYTES = 7234
OLD_PREFIX_SHA256 = "61db65f5bcf5389e22a60a8905c247d86635c8c0a51f38939c62e2319105e633"


def gate(bits):
    left, middle, right = bits
    return (30 >> (4 * left + 2 * middle + right)) & 1


def linearized(reference, current):
    value = gate(reference)
    for k in range(3):
        toggled = list(reference)
        toggled[k] ^= 1
        value ^= (gate(toggled) ^ gate(reference)) & (current[k] ^ reference[k])
    return value


def recurrence(reference, current):
    a, b, c = reference
    x, y, z = current
    return x ^ ((1 ^ c) & y) ^ ((1 ^ b) & z) ^ (b & c)


def blocked(a, b, c, e0, e1, e2, o0, o1, o2):
    return (
        e0 ^ ((1 ^ c) & e1) ^ ((1 ^ b) & e2) ^ (c & o1) ^ (b & (1 ^ c)),
        o0 ^ o1 ^ ((1 ^ a) & (1 ^ b) & o2) ^ (b & e0) ^ (a & e1) ^ (b & (1 ^ a)),
    )


def compose_fine(bits):
    a, b, c, e0, e1, e2, o0, o1, o2 = bits
    reference = {0: a, -2: b, -4: c}
    current = {0: e0, -2: e1, -4: e2, 1: o0, -1: o1, -3: o2}
    ref1 = {i: reference.get(i, 0) ^ reference.get(i - 1, 0) ^ reference.get(i - 2, 0) for i in range(-2, 2)}
    cur1 = {i: linearized(tuple(reference.get(i - k, 0) for k in range(3)), tuple(current.get(i - k, 0) for k in range(3))) for i in range(-2, 2)}
    return tuple(linearized(tuple(ref1[i - k] for k in range(3)), tuple(cur1[i - k] for k in range(3))) for i in (0, 1))


def bit(row, j):
    return (row >> j) & 1 if j >= 0 else 0


def additive(row):
    return row ^ (row << 1) ^ (row << 2)


def fine_step(reference, current):
    width = max(reference.bit_length(), current.bit_length()) + 2
    return sum(linearized(tuple(bit(reference, i - k) for k in range(3)), tuple(bit(current, i - k) for k in range(3))) << i for i in range(width))


def blocked_step(driver, even, odd):
    width = max(driver.bit_length(), even.bit_length(), odd.bit_length()) + 2
    values = [blocked(*(bit(driver, j - k) for k in range(3)), *(bit(even, j - k) for k in range(3)), *(bit(odd, j - k) for k in range(3))) for j in range(width)]
    return tuple(sum(pair[k] << j for j, pair in enumerate(values)) for k in range(2))


def projected(driver, even, odd, rows):
    width = max(driver.bit_length(), even.bit_length(), odd.bit_length())
    return sum(((rows[bit(driver, j)][0] & bit(even, j)) ^ (rows[bit(driver, j)][1] & bit(odd, j))) << j for j in range(width))


def split(row):
    return tuple(sum(bit(row, 2 * j + parity) << j for j in range((row.bit_length() + 1) // 2)) for parity in range(2))


def verify():
    raw = (ROOT / REPORT).read_bytes()
    assert hashlib.sha256(raw[:OLD_PREFIX_BYTES]).hexdigest() == OLD_PREFIX_SHA256
    triples = list(itertools.product(range(2), repeat=3))
    orientation_rejections = 0
    for reference, current in itertools.product(triples, repeat=2):
        assert linearized(reference, current) == recurrence(reference, current)
        orientation_rejections += linearized(reference[::-1], current[::-1]) != recurrence(reference, current)
    assert orientation_rejections > 0
    corrupted_rejections = 0
    for bits in itertools.product(range(2), repeat=9):
        expected = compose_fine(bits)
        assert blocked(*bits) == expected, bits
        corrupted = (expected[0] ^ (bits[2] & bits[7]), expected[1])
        corrupted_rejections += corrupted != expected
    assert corrupted_rejections > 0
    projection_witnesses = []
    nonzero = [(1, 0), (0, 1), (1, 1)]
    for r0, r1 in itertools.product(nonzero, repeat=2):
        rows = (r0, r1)
        base_output = projected(7, *blocked_step(1, 1, 0), rows)
        witnesses = []
        for site, observed in ((1, 1), (2, 2), (1, 2)):
            changed = (1 ^ (r0[1] << site), r0[0] << site)
            assert projected(1, *changed, rows) == projected(1, 1, 0, rows)
            changed_output = projected(7, *blocked_step(1, *changed), rows)
            if bit(changed_output ^ base_output, observed):
                witnesses.append(dict(input_site=site, output_site=observed, channel_xor=list(reversed(r0))))
        assert witnesses, rows
        projection_witnesses.append(dict(r0=r0, r1=r1, witnesses=witnesses))
    fine_reference = fine_current = 1
    fine_rows = [1]
    for _ in range(4):
        fine_reference, fine_current = additive(fine_reference), fine_step(fine_reference, fine_current)
        fine_rows.append(fine_current)
    assert fine_rows[2] == 25 and fine_rows[4] == 385
    driver, even, odd = 1, 1, 0
    coarse_rows = [dict(n=0, driver=driver, even=even, odd=odd)]
    for n in range(2):
        width = max(driver.bit_length(), even.bit_length(), odd.bit_length()) + 2
        odd_fine = 0
        for j in range(width):
            a, b = bit(driver, j), bit(driver, j - 1)
            odd_fine |= (bit(even, j) ^ bit(even, j - 1) ^ ((1 ^ b) & bit(odd, j - 1))) << (2 * j)
            odd_fine |= (bit(odd, j) ^ bit(even, j) ^ ((1 ^ a) & bit(odd, j - 1))) << (2 * j + 1)
        assert odd_fine == fine_rows[2 * n + 1]
        even, odd = blocked_step(driver, even, odd)
        driver = additive(driver)
        assert (even, odd) == split(fine_rows[2 * n + 2])
        coarse_rows.append(dict(n=n + 1, driver=driver, even=even, odd=odd))
    assert coarse_rows[1] == dict(n=1, driver=7, even=5, odd=2)
    assert coarse_rows[2] == dict(n=2, driver=21, even=17, odd=8)
    collision = [dict(n=n, j=j, value=[bit(coarse_rows[n][key], j) for key in ("driver", "even", "odd")]) for n, j in ((1, 1), (2, 2))]
    assert [c["value"] for c in collision] == [[1, 0, 1], [1, 0, 0]]
    return dict(
        status="PASS",
        source_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in (REPORT, CHECKER)},
        original_sections=dict(sections="1-5", prefix_bytes=OLD_PREFIX_BYTES, prefix_sha256=OLD_PREFIX_SHA256, older_controls_replayed=False),
        local_derivative_cases=64,
        two_step_local_cases=512,
        negative_controls=dict(reflected_orientation_rejections=orientation_rejections, omitted_cO1_term_rejections=corrupted_rejections),
        projection_choices=9,
        projection_witnesses=projection_witnesses,
        fine_rows=fine_rows,
        coarse_rows=coarse_rows,
        actual_collision=collision,
        scope="Exact local identities and finite initialized witnesses. Universal projection witnesses use arbitrary channels, not reachable initialized states. No automaticity, general summary exclusion, or P3 work bound follows.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    result = verify()
    encoded = json.dumps(result, indent=2) + "\n"
    if args.write_receipt:
        Path(__file__).with_name("verification.json").write_text(encoded)
    print(encoded, end="")

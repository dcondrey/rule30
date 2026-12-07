"""Independent local and singleton controls for controlled Rule 30 secants."""

import argparse
from datetime import datetime, timezone
import hashlib
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def gate(bits):
    left, center, right = bits
    return (30 >> (4 * left + 2 * center + right)) & 1


def step(row):
    if not row:
        return set()
    return {i for i in range(min(row) - 1, max(row) + 2)
            if gate(tuple(int(i + offset in row) for offset in (-1, 0, 1)))}


def add(a, b):
    return tuple(x ^ y for x, y in zip(a, b))


def multiply(a, b):
    return tuple((a[2 * i] & b[j]) ^ (a[2 * i + 1] & b[2 + j])
                 for i in range(2) for j in range(2))


def controlled(x, y, v, theta):
    dc, dr = x[1] ^ y[1], x[2] ^ y[2]
    baseline = v[0] ^ ((1 ^ x[2]) & v[1]) ^ ((1 ^ y[1]) & v[2])
    minor = (dr & v[1]) ^ (dc & v[2])
    return baseline ^ (theta & minor)


def matrix_update(x, y, v, theta):
    matrices = [(yi, vi, 0, xi) for xi, yi, vi in zip(x, y, v)]
    nonlinear = (multiply(matrices[1], matrices[2]) if theta == 0
                 else multiply(matrices[2], matrices[1]))
    return add(add(add(matrices[0], matrices[1]), matrices[2]), nonlinear)


def local_controls():
    triples = list(product((0, 1), repeat=3))
    counts = {"actual_controlled_secants": 0, "matrix_product_orders": 0,
              "controlled_common_conjugacy": 0, "next_lag_neighborhoods": 0}
    obstructions = set()
    for x, y in product(triples, repeat=2):
        d = tuple(a ^ b for a, b in zip(x, y))
        for theta in (0, 1):
            assert controlled(x, y, d, theta) == gate(x) ^ gate(y)
            counts["actual_controlled_secants"] += 1
            for v in triples:
                actual = matrix_update(x, y, v, theta)
                expected = (gate(y), controlled(x, y, v, theta), 0, gate(x))
                assert actual == expected
                counts["matrix_product_orders"] += 1
            for scalar in (0, 1):
                u = (1, scalar, 0, 1)
                v = tuple(scalar & bit for bit in d)
                for xi, yi, vi in zip(x, y, v):
                    assert multiply(multiply(u, (yi, 0, 0, xi)), u) == (yi, vi, 0, xi)
                expected = multiply(multiply(u, (gate(y), 0, 0, gate(x))), u)
                assert matrix_update(x, y, v, theta) == expected
                counts["controlled_common_conjugacy"] += 1

    for x, y, z in product(triples, repeat=3):
        d = tuple(a ^ b for a, b in zip(x, y))
        e = tuple(a ^ b for a, b in zip(y, z))
        residual = e[1] & (d[2] ^ e[2])
        minor = (d[2] & e[1]) ^ (d[1] & e[2])
        source = (1 ^ d[1]) & (1 ^ d[2]) & e[1] & e[2]
        actual = gate(y) ^ gate(z)
        for theta in (0, 1):
            assert actual ^ controlled(x, y, e, theta) == residual ^ (theta & minor)
        selected = residual if minor else 0
        assert actual == controlled(x, y, e, selected) ^ source
        assert source == int(all(actual != controlled(x, y, e, theta)
                                 for theta in (0, 1)))
        if source:
            obstructions.add((d[1], d[2], e[1], e[2]))
        counts["next_lag_neighborhoods"] += 1
    assert obstructions == {(0, 0, 1, 1)}
    return {**counts, "unique_obstruction": [0, 0, 1, 1]}


def singleton_controls():
    rows = [{0}]
    for _ in range(5):
        rows.append(step(rows[-1]))
    assert rows[:5] == [{0}, {-1, 0, 1}, {-2, -1, 2},
                       {-3, -2, 0, 1, 2, 3}, {-4, -3, 0, 4}]
    cases = []
    for lag in (1, 2):
        x, y, z = rows[0], rows[lag], rows[2 * lag]
        d, e = x ^ y, y ^ z
        d_next, e_next = rows[1] ^ rows[lag + 1], rows[lag + 1] ^ rows[2 * lag + 1]
        source, selected_sites, forced, controlled_d = set(), set(), set(), set()
        for i in range(-2 * lag - 2, 2 * lag + 3):
            dc, dr = int(i in d), int(i + 1 in d)
            ec, er = int(i in e), int(i + 1 in e)
            residual = ec & (dr ^ er)
            minor = (dr & ec) ^ (dc & er)
            local_source = (1 ^ dc) & (1 ^ dr) & ec & er
            theta = residual if minor else 0
            if local_source:
                source.add(i)
            if theta:
                selected_sites.add(i)
            words = [tuple(int(i + offset in row) for offset in (-1, 0, 1))
                     for row in (x, y, d, e)]
            if controlled(words[0], words[1], words[3], theta) ^ local_source:
                forced.add(i)
            if controlled(words[0], words[1], words[2], theta):
                controlled_d.add(i)
        assert forced == e_next
        assert controlled_d == d_next
        front = -2 * lag
        front_d = [int(front + offset in d) for offset in (0, 1)]
        front_e = [int(front + offset in e) for offset in (0, 1)]
        if lag == 1:
            assert (front_d, front_e) == ([0, 1], [1, 0])
            assert front not in source and front in selected_sites
            assert source == set()
        else:
            assert (front_d, front_e) == ([0, 0], [1, 1])
            assert source == {front}
        cases.append({"lag": lag, "time": 0, "front": front,
                      "front_D": front_d, "front_E": front_e,
                      "unavoidable_source": sorted(source),
                      "selected_theta_sites": sorted(selected_sites),
                      "next_E": sorted(e_next)})
    return cases


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = {
        "status": "PASS",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Local algebra and two literal singleton front controls; no late-observability or P1 bound.",
        "local_controls": local_controls(),
        "singleton_front_controls": singleton_controls(),
        "sha256": {name: digest(HERE / name) for name in
                   ("RESULTS.md", "verify_controlled_polarization.py")},
    }
    if args.write:
        (HERE / "controlled_polarization_verification.json").write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"],
                      "local_controls": result["local_controls"],
                      "singleton_lags": [1, 2], "receipt_written": args.write},
                     sort_keys=True))


if __name__ == "__main__":
    main()

from __future__ import annotations

import hashlib
import json
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def block_scalar(seed: int, mask: int) -> int:
    row = [(seed >> i) & 1 for i in range(seed.bit_length())]
    for phase, boundary in enumerate((0, 0, 1, 1)):
        rule = 30 if mask >> phase & 1 else 150
        extended = [boundary, *row, 0, 0]
        row = [(rule >> (4 * extended[i] + 2 * extended[i + 1] + extended[i + 2])) & 1
               for i in range(len(row) + 1)]
    return sum(bit << i for i, bit in enumerate(row))


def separates(a: int, b: int, table) -> bool:
    work, visited = deque([(a, b)]), {(a, b)}
    while work:
        a, b = work.popleft()
        if (a ^ b) & 1:
            return True
        for u in range(16):
            pair = table[a][u], table[b][u]
            if pair not in visited:
                visited.add(pair)
                work.append(pair)
    return False


def verify_record(record):
    mask = record["mask"]
    assert record["lambda_by_phase"] == [(mask >> p) & 1 for p in range(4)]
    table = [[block_scalar(s | (u << 5), mask) & 31 for u in range(16)] for s in range(32)]
    assert table == record["transfer"]
    closed = all(table[s][u] & 3 for s in range(32) if s & 3 for u in range(16))
    assert closed == record["A_closed"]
    states = [s for s in range(32) if not closed or s & 3]
    assert states == record["states"]
    terms = record["x1_anf_monomials"]
    assert len(terms) == len(set(terms)) and all(0 <= term < 32 for term in terms)
    assert record["degree"] == max((term.bit_count() for term in terms), default=0)
    for s in range(32):
        value = sum((s & term) == term for term in terms) & 1
        assert all(table[s][u] & 1 == value for u in range(16))
    quotient = record["quotient"]
    assert sorted(s for q in quotient for s in q["members"]) == states
    classes = {s: c for c, q in enumerate(quotient) for s in q["members"]}
    for c, q in enumerate(quotient):
        assert q["members"] and len(q["targets"]) == 16
        for s in q["members"]:
            assert q["output"] == s & 1
            assert q["targets"] == [classes[t] for t in table[s]]
        for other in range(c):
            assert separates(q["members"][0], quotient[other]["members"][0], table), "not minimal"
    expected = {c for c, q in enumerate(quotient) if len(set(q["targets"])) > 1}
    assert expected == {w["class"] for w in record["tail_sensitive_classes"]}
    assert record["autonomous"] == (not expected)
    for w in record["tail_sensitive_classes"]:
        source = w["source"]
        assert classes[source] == w["class"]
        a, b = w["incoming"]
        assert 0 <= a < b < 16
        left, right = table[source][a], table[source][b]
        assert [left, right] == w["successors"] and classes[left] != classes[right]
        word = w["distinguishing_suffix"]
        assert len(word) <= len(states) ** 2
        for u in word:
            assert 0 <= u < 16
            left, right = table[left][u], table[right][u]
        assert (left ^ right) & 1, "suffix does not distinguish"
    return {"mask": mask, "classes": len(quotient), "sensitive": len(expected), "A_closed": closed}


def v2(value: int) -> int:
    return (value & -value).bit_length() - 1


def linear_trace():
    row, coefficients = 4, {0: 1}
    samples = []
    for k in range(513):
        expected = v2(k + 1) & 1
        assert row & 1 == expected
        assert coefficients.get(1, 0) == expected
        if k < 32:
            samples.append(expected)
        row = block_scalar(row, 0)
        next_coefficients = {}
        for site in coefficients:
            for target in (site - 1, site, site + 1):
                next_coefficients[target] = next_coefficients.get(target, 0) ^ 1
        coefficients = {site: 1 for site, value in next_coefficients.items() if value}
    witnesses = []
    for period in range(1, 257):
        m = max(period.bit_length() + 4, 9)
        if m % 2 == v2(period) % 2:
            m += 1
        k = (1 << m) - 1
        assert k > 256 and (1 << m) > period
        assert (v2(k + 1) ^ v2(k + period + 1)) & 1
        witnesses.append({"period": period, "index": k, "bits": [v2(k + 1) & 1, v2(k + period + 1) & 1]})
    return {"direct_blocks": 513, "prefix": samples, "period_witnesses": witnesses,
            "scope": "Finite validation of the all-time formula proved in RESULTS.md; no finite trace is the aperiodicity proof."}


def main():
    data = json.loads((HERE / "phase_probe.json").read_text())
    records = data["records"]
    assert [r["mask"] for r in records] == list(range(16))
    summaries = [verify_record(r) for r in records]
    for s in range(512):
        target = block_scalar(s, 0)
        e, p = s & 1, ((s >> 2) ^ (s >> 4)) & 1
        assert target & 1 == e ^ p
        assert ((target >> 2) ^ (target >> 4)) & 1 == p ^ ((s >> 6) & 1) ^ ((s >> 8) & 1)
    malformed = json.loads(json.dumps(records[-1]))
    malformed["tail_sensitive_classes"][0]["distinguishing_suffix"] = []
    rejected = False
    try:
        verify_record(malformed)
    except AssertionError:
        rejected = True
    assert rejected, "negative control accepted"
    left, right = 27, 59
    waits = []
    for seed in (left, right):
        row = seed
        for k in range(1, 129):
            row = block_scalar(row, 15)
            if (row ^ seed) & 1:
                waits.append(k)
                break
    assert waits == [2, 4]
    receipt = {"verified": True, "machines": summaries, "negative_control_rejected": rejected,
               "old_first_return_control": waits, "linear_control": linear_trace(),
               "linear_two_bit_map_checked": 512,
               "source_sha256": {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (HERE / "phase_probe.py", HERE / "verify_phase.py")}}
    (HERE / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"verified": True, "machines": len(summaries), "direct_linear_blocks": 513}))


if __name__ == "__main__":
    main()

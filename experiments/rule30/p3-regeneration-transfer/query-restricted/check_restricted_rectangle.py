"""Independent original-rule verification of query-restricted D1 rectangles.

Finite checks validate the constructor and archived witnesses, not o(n) work.
The original p3-regeneration-transfer/check.py remains unchanged and is run
separately. This checker writes only restricted_verification.json.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from restricted_rectangle import RestrictedRectangle, selected_center


def truth(left: int, center: int, right: int) -> int:
    return (30 >> (4 * left + 2 * center + right)) & 1


def independent_rectangle(q: list[int], driver: list[int]) -> tuple[list[int], list[int]]:
    row = q[:]
    upper = []
    for generator in driver:
        state = generator
        following = []
        for digit in row:
            a, b = digit & 1, digit >> 1
            c, d = int(state == 2), int(state == 1)
            new = truth(a, c, d) + 2 * truth(b, a, c)
            following.append(new)
            state = new if new < 2 else 2
        upper.append(state)
        row = following
    return row, upper


def singleton_centers(horizon: int) -> list[int]:
    row = {0}
    centers = []
    for time in range(horizon + 1):
        centers.append(int(0 in row))
        if time != horizon:
            row = {j for j in range(-time - 1, time + 2)
                   if truth(int(j - 1 in row), int(j in row), int(j + 1 in row))}
    return centers


def profile(engine: RestrictedRectangle, q: int) -> tuple:
    result = []
    for code in range(9):
        driver = engine.words.literal([code % 3, code // 3])
        final = engine.words.expand(engine.transport(q, driver, "v"))
        output = engine.words.expand(engine.transport(q, driver, "q"))
        result.append((tuple(final), tuple(output[-2:])))
    return tuple(result)


def small_blocks() -> dict:
    engine = RestrictedRectangle()
    checks = 0
    for height in range(5):
        for width in range(5):
            if height + width > 5:
                continue
            for q in itertools.product(range(4), repeat=height):
                for v in itertools.product(range(3), repeat=width):
                    qr, vr = engine.words.literal(list(q)), engine.words.literal(list(v))
                    expected_q, expected_v = independent_rectangle(list(q), list(v))
                    newq = engine.transport(qr, vr, "q")
                    newv = engine.transport(qr, vr, "v")
                    assert engine.words.expand(newq) == expected_q
                    assert engine.words.expand(newv) == expected_v
                    assert engine.words.literal(expected_q) == newq
                    assert engine.words.literal(expected_v) == newv
                    if height:
                        assert engine.transport(qr, vr) == expected_q[-1]
                    checks += 1
    return {"complete_rectangle_cases": checks,
            "local_rule_basis": "two Rule 30 truth-table updates, not PERM",
            "canonical_ID_round_trips": 2 * checks}


def preserved_witnesses(legacy: dict) -> dict:
    classes = ("whole_seam_quotient_failure", "split_seam_quotient_failure",
               "native_transport_profile_failure")
    retained = []
    for label in classes:
        group = legacy["dyadic_seams"][label]
        engines = []
        for original in group["witnesses"]:
            height = original["height"]
            engine = RestrictedRectangle()
            roots = []
            for certificate in original["independent_original_rule_certificates"]:
                width = certificate["width"]
                q = engine.alternating_query(height, width, "q")
                out = engine.words.expand(q)
                assert out == certificate["seam"]
                assert engine.alternating_query(height, width) == out[-1]
                roots.append(q)
                retained.append({"group": label, "height": height, "width": width,
                                 "physical_clock": certificate["physical_clock"],
                                 "all_seam_digits_checked": height,
                                 "last_two": out[-2:],
                                 "physical_C_row_sha256": hashlib.sha256(
                                     str(certificate["complete_physical_C_row"]).encode()).hexdigest()})
            assert engine.words.expand(roots[0]) == original["source_seam"]
            assert engine.words.expand(roots[1]) == original["after_02_seam"]
            if label == "native_transport_profile_failure":
                before, after = profile(engine, roots[0]), profile(engine, roots[1])
                assert before == (((1, 2), (1, 2)),) * 9
                expected_after = (1, 2) if original["width"] == 60 else (2, 2)
                assert after == (((1, 2), expected_after),) * 9
            if label == "split_seam_quotient_failure":
                right = engine.words.nodes[roots[0]][2]
                driver = engine.words.literal([2, 1])
                actual = engine.words.expand(engine.transport(right, driver, "q"))
                expected = [0, 1] if original["width"] == 20 else [2, 1]
                assert actual[-2:] == expected
                assert actual == original["after_02_seam"][height // 2:]
            engines.append(engine)
        if label == "whole_seam_quotient_failure":
            assert [row["last_two"] for row in retained if row["group"] == label and row["width"] in (550, 1574)] == [[1, 0], [2, 2]]
    assert len(retained) == 14
    return {"complete_physical_seam_certificates": len(retained), "certificates": retained,
            "scope": "same saved source states, not nearby or substitute seeds"}


def selected_checks() -> dict:
    budgets = [(h, h + e) for h in (16, 32, 64, 128, 256, 512, 1024) for e in (0, 1)]
    directed = [2 * h + 1 + (width - h) for h, width in budgets]
    times = sorted(set(range(129)) | set(directed))
    expected = singleton_centers(max(times))
    measurements = []
    for n in times:
        answer = selected_center(format(n, "b"))
        assert answer["center"] == expected[n], (n, answer, expected[n])
        if n in directed:
            measurements.append(answer)
    # These controls ensure the source constructor does not expand the large axis.
    huge = []
    for height, width, result in ((1 << 80, 1, 0), (1, 1 << 80, 3)):
        engine = RestrictedRectangle()
        assert engine.alternating_query(height, width) == result
        assert engine.metrics()["demanded_boundary_pairs"] < 1000
        huge.append({"height": str(height), "width": str(width), "last_pair": result,
                     **engine.metrics()})
    rejected = 0
    for word in ("", "00", "01", "2", "-1", 3, None):
        try:
            selected_center(word)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("Noncanonical clock accepted")
    return {"independent_singleton_center_cases": len(times), "maximum_clock": max(times),
            "cold_start_center_construction_counts": measurements,
            "compressed_source_controls": huge, "rejected_binary_inputs": rejected,
            "asymptotic_status": "No sublinear bound inferred from finite counts"}


def main() -> None:
    here = Path(__file__).resolve()
    constructor = here.with_name("restricted_rectangle.py")
    legacy_path = here.parent.parent / "verification.json"
    legacy_source = here.parent.parent / "check.py"
    legacy = json.loads(legacy_path.read_text())
    legacy_hash = hashlib.sha256(legacy_source.read_bytes()).hexdigest()
    assert legacy["source_sha256"] == legacy_hash
    report = {"status": "PASS", "scope": "exact demand-restricted constructor; no prize result",
              "constructor_sha256": hashlib.sha256(constructor.read_bytes()).hexdigest(),
              "checker_sha256": hashlib.sha256(here.read_bytes()).hexdigest(),
              "legacy_checker_sha256": legacy_hash,
              "legacy_receipt_sha256": hashlib.sha256(legacy_path.read_bytes()).hexdigest(),
              "finite_blocks": small_blocks(), "saved_witnesses": preserved_witnesses(legacy),
              "selected_queries": selected_checks()}
    here.with_name("restricted_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "constructor_sha256": report["constructor_sha256"],
                      "checker_sha256": report["checker_sha256"],
                      "rectangle_cases": report["finite_blocks"]["complete_rectangle_cases"],
                      "physical_seam_certificates": report["saved_witnesses"]["complete_physical_seam_certificates"],
                      "center_cases": report["selected_queries"]["independent_singleton_center_cases"],
                      "maximum_center_clock": report["selected_queries"]["maximum_clock"]}, indent=2))


if __name__ == "__main__":
    main()

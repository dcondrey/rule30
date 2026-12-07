"""Original-rule checks of the exact one-axis consumer and all saved seams."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from axis_observer import AxisRectangle, selected_center
from check_restricted_rectangle import independent_rectangle, singleton_centers


def rectangle_checks() -> dict:
    engine, cases = AxisRectangle(), 0
    for height in range(5):
        for width in range(5):
            if height + width > 5:
                continue
            for q in itertools.product(range(4), repeat=height):
                for v in itertools.product(range(3), repeat=width):
                    qr, vr = engine.words.literal(list(q)), engine.words.literal(list(v))
                    expected_q, expected_v = independent_rectangle(list(q), list(v))
                    if height:
                        assert engine.transport(qr, vr) == expected_q[-1]
                    assert engine.words.expand(engine.transport(qr, vr, "q")) == expected_q
                    assert engine.words.expand(engine.transport(qr, vr, "v")) == expected_v
                    cases += 1
    assert cases == 3101
    checks = 0
    for length in range(6):
        for driver in itertools.product(range(3), repeat=length):
            root = engine.words.literal(list(driver))
            for digit in range(4):
                expected, _ = independent_rectangle([digit], list(driver))
                assert engine.words.actions[root][digit] == expected[-1]
                checks += 1
        if length:
            for q in itertools.product(range(4), repeat=length):
                root = engine.words.literal(list(q))
                for generator in range(3):
                    expected, _ = independent_rectangle(list(q), [generator])
                    assert engine.words.tails[root][generator] == expected[-1]
                    checks += 1
    bad = engine.words.literal([0, 3, 2])
    for mode in ("q", "v", "corner"):
        try:
            engine.transport(4, bad, mode)
        except ValueError:
            pass
        else:
            raise AssertionError("An invalid generator escaped the observer")
    return {"complete_rectangle_cases": cases, "independent_metadata_cases": checks,
            "invalid_generator_fields_rejected": 3}


def seam_checks(legacy: dict) -> dict:
    certificates, digits = 0, 0
    for label in ("whole_seam_quotient_failure", "split_seam_quotient_failure", "native_transport_profile_failure"):
        for witness in legacy["dyadic_seams"][label]["witnesses"]:
            for certificate in witness["independent_original_rule_certificates"]:
                engine = AxisRectangle()
                output = engine.alternating_query(witness["height"], certificate["width"], "q")
                assert engine.words.expand(output) == certificate["seam"]
                assert engine.alternating_query(witness["height"], certificate["width"]) == certificate["seam"][-1]
                certificates += 1
                digits += witness["height"]
    assert (certificates, digits) == (14, 18944)
    return {"complete_physical_seam_certificates": certificates, "all_seam_digits_checked": digits}


def center_checks() -> dict:
    directed = [2 * height + 1 + offset for height in (16, 32, 64, 128, 256, 512, 1024) for offset in (0, 1)]
    times = sorted(set(range(129)) | set(directed))
    expected = singleton_centers(max(times))
    counts = []
    for n in times:
        answer = selected_center(format(n, "b"))
        assert answer["center"] == expected[n], n
        if n in directed:
            counts.append(answer)
    huge = []
    for height, width, digit in ((1 << 80, 1, 0), (1, 1 << 80, 3)):
        engine = AxisRectangle()
        assert engine.alternating_query(height, width) == digit
        assert len(engine.cache) == 1
        assert len(engine.words.nodes) < 1000
        huge.append({"height": str(height), "width": str(width), "corner": digit, **engine.metrics()})
    demand = AxisRectangle()
    q = demand.words.literal([1, 3, 0])
    v = demand.words.literal([2])
    demand.transport(q, v)
    assert demand.cache[q, v][0] is None and demand.cache[q, v][1] is None
    for bad in ("", "00", "01", "2", "-1", 3, None):
        try:
            selected_center(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("A noncanonical clock was accepted")
    return {"independent_center_cases": len(times), "maximum_clock": max(times),
            "cold_start_counts": counts, "huge_axis_controls": huge,
            "undemanded_fields_absent": True,
            "asymptotic_status": "No growing-diagonal sublinear bound"}


def main() -> None:
    here = Path(__file__).resolve()
    bound = [here, here.with_name("axis_observer.py"), here.with_name("restricted_rectangle.py"),
             here.with_name("check_restricted_rectangle.py"), here.parent.parent / "check.py",
             here.parent.parent / "verification.json"]
    hashes = {str(path.relative_to(here.parent.parent)): hashlib.sha256(path.read_bytes()).hexdigest() for path in bound}
    legacy = json.loads(bound[-1].read_text())
    assert legacy["source_sha256"] == hashes["check.py"]
    result = {"status": "PASS", "schema": "rule30.axis-observer.v1", "bound_sha256": hashes,
              "rectangles": rectangle_checks(), "seams": seam_checks(legacy), "centers": center_checks()}
    here.with_name("axis_verification.json").write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({"status": "PASS", "rectangles": result["rectangles"], "seams": result["seams"],
                      "center_cases": result["centers"]["independent_center_cases"]}, indent=2))


if __name__ == "__main__":
    main()

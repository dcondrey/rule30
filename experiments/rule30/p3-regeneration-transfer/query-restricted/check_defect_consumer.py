"""Independent truth-table checks of the singleton backward defect consumer."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from check_restricted_rectangle import truth
from defect_consumer import DEFECT, DefectConsumer, selected_center


def step(row: set[int], rule: int) -> set[int]:
    if not row:
        return set()
    return {site for site in range(min(row) - 1, max(row) + 2)
            if (rule >> (4 * int(site - 1 in row) + 2 * int(site in row) +
                         int(site + 1 in row))) & 1}


def physical_rows(horizon: int) -> list[set[int]]:
    rows = [{0}]
    for _ in range(horizon):
        rows.append(step(rows[-1], 30))
    return rows


def reference_defect(rows: list[set[int]], start: int, width: int) -> set[int]:
    linear = rows[start]
    for _ in range(width):
        linear = step(linear, 150)
    return linear ^ rows[start + width]


def linear_controls() -> dict:
    for left, center, right in itertools.product(range(2), repeat=3):
        assert truth(left, center, right) == left ^ center ^ right ^ (center & right)
    cases = 0
    for length in range(6):
        for bits in itertools.product(range(2), repeat=length):
            row = {site for site, bit in enumerate(bits) if bit}
            for exponent in range(4):
                jump = 1 << exponent
                output = row
                for _ in range(jump):
                    output = step(output, 150)
                predicted = {site - jump for site in row} ^ row ^ {site + jump for site in row}
                assert output == predicted
                cases += 1
    return {"original_rule_local_identity_cases": 8, "dyadic_linear_identity_cases": cases}


def source_checks(rows: list[set[int]]) -> dict:
    engine = DefectConsumer()
    cells = defects = 0
    for time in range(33):
        for site in range(-time - 2, time + 3):
            assert engine.cell(time, site) == int(site in rows[time]), (time, site)
            cells += 1
    for end in range(25):
        for start in range(end + 1):
            width = end - start
            expected = reference_defect(rows, start, width)
            for site in range(-end - 1, end + 2):
                assert engine.defect(start, width, site) == int(site in expected), (start, width, site)
                defects += 1
    huge = 1 << 80
    boundary = DefectConsumer()
    assert boundary.cell(huge, huge) == 1
    assert boundary.cell(huge, huge + 1) == 0
    assert boundary.defect(0, huge, -huge) == 0
    assert boundary.defect(0, huge, huge - 1) == 0
    assert boundary.metrics()["descriptor_records"] == 4
    return {"complete_source_cell_cases": cells, "source_defect_cases": defects,
            "maximum_cell_clock": 32, "maximum_defect_end": 24,
            "huge_source_boundary_control": {"time": str(huge), **boundary.metrics()}}


def cancellation_witness(rows: list[set[int]]) -> dict:
    witnesses = []
    for quarter in (1, 2):
        end, width = 4 * quarter, 3 * quarter
        mask = {0}
        terms = []
        for age in range(width):
            time = end - 1 - age
            for site in sorted(mask):
                terms.append({"time": time, "site": site,
                              "pair_value": int(site in rows[time] and site + 1 in rows[time])})
            mask = step(mask, 150)
        full = sum(term["pair_value"] for term in terms) % 2
        central = sum(int(0 in rows[time] and 1 in rows[time])
                      for time in range(quarter, end)) % 2
        linear_sites = (-3 * quarter, -2 * quarter, 0, 2 * quarter, 3 * quarter)
        linear_values = [int(site in rows[quarter]) for site in linear_sites]
        assert linear_values == [0, 0, int(0 in rows[quarter]), 0, 0]
        assert int(0 in rows[end]) == int(0 in rows[quarter]) ^ full
        assert DefectConsumer().defect(quarter, width) == full
        witnesses.append({"quarter_clock": quarter, "final_clock": end,
                          "quarter_center": int(0 in rows[quarter]), "actual_center": int(0 in rows[end]),
                          "linear_sites": linear_sites, "linear_values": linear_values,
                          "full_defect": full, "central_line_defect": central,
                          "descriptor_terms": terms,
                          "complete_physical_rows": [sorted(row) for row in rows[:end + 1]]})
    assert witnesses[0]["full_defect"] == witnesses[0]["central_line_defect"] == 0
    assert witnesses[1]["quarter_center"] == 0 and witnesses[1]["actual_center"] == 1
    assert witnesses[1]["full_defect"] == 1 and witnesses[1]["central_line_defect"] == 0
    assert [(term["time"], term["site"]) for term in witnesses[1]["descriptor_terms"]
            if term["pair_value"]] == [(5, -2), (5, 0), (3, 0)]
    return {"candidate": "erase off-axis defect terms after pulling the quarter-scale linear consumer",
            "first_tested_dyadic_failure": 8, "repair": "retain the full recursive defect consumer",
            "witnesses": witnesses,
            "scope": "This cancellation candidate fails; no general quarter-scale reduction is refuted"}


def center_checks(rows: list[set[int]]) -> dict:
    times = sorted(set(range(65)) | {127, 128, 129})
    cases = []
    for time in times:
        answer = selected_center(format(time, "b"))
        assert answer["center"] == int(0 in rows[time]), time
        if time >= 4 and time & (time - 1) == 0:
            cases.append(answer)
    lower_bound_controls = []
    for exponent in range(2, 8):
        time = 1 << exponent
        engine = DefectConsumer()
        assert engine.cell(time) == int(0 in rows[time])
        required = {(DEFECT, start, 1, 0) for start in range(time // 2, time)}
        assert required <= engine.cache.keys()
        lower_bound_controls.append({"time": time, "mandatory_distinct_central_product_records": len(required),
                                     **engine.metrics()})
    rejected = 0
    for bad in ("", "00", "01", "2", "-1", 3, None):
        try:
            selected_center(bad)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("Noncanonical binary clock accepted")
    engine = DefectConsumer()
    for method, arguments in ((engine.cell, (-1,)), (engine.cell, (True,)),
                              (engine.cell, (1, False)), (engine.defect, (-1, 1)),
                              (engine.defect, (0, -1)), (engine.defect, (0, True)),
                              (engine.defect, (0, 1, 1.0))):
        try:
            method(*arguments)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("Invalid consumer coordinate accepted")
    return {"cold_start_center_cases": len(times), "maximum_clock": max(times),
            "dyadic_counts": cases, "linear_descriptor_lower_bound_controls": lower_bound_controls,
            "invalid_inputs_rejected": rejected,
            "asymptotic_status": "At least n/2 distinct product descriptors for dyadic n>=4 in this evaluator"}


def main() -> None:
    here = Path(__file__).resolve()
    root = here.parents[4]
    baseline_path = here.with_name("defect_consumer_baseline.json")
    baseline = json.loads(baseline_path.read_text())
    protected = {}
    for name, expected in baseline["protected_sha256"].items():
        actual = hashlib.sha256((root / name).read_bytes()).hexdigest()
        assert actual == expected, f"Protected file changed: {name}"
        protected[name] = actual
    canonical = root / "docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md"
    document = canonical.read_text()
    section_start = document.index("### 8.8 Backward defect consumers")
    state_start = document.index("## 9. Proof state D1", section_start)
    original = document[:section_start] + document[state_start:]
    added_state = original.index("**Backward-consumer continuation (section 8.8).**")
    original_state = original.index("**Observable continuation (section 8.7).**", added_state)
    original = original[:added_state] + original[original_state:]
    assert hashlib.sha256(original.encode()).hexdigest() == baseline["canonical_D1_before_sha256"]
    paths = [here, here.with_name("defect_consumer.py"), here.with_name("restricted_rectangle.py"),
             here.with_name("check_restricted_rectangle.py"), baseline_path,
             canonical]
    hashes = {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    rows = physical_rows(129)
    report = {"status": "PASS", "schema": "rule30.defect-consumer.v1", "bound_sha256": hashes,
              "protected_files_unchanged_sha256": protected, "previous_D1_bytes_preserved": True,
              "linear": linear_controls(),
              "source": source_checks(rows), "cancellation": cancellation_witness(rows),
              "centers": center_checks(rows),
              "scope": "Exact all-n consumer, failed central-only cancellation, no o(n), gate or prize proof"}
    here.with_name("defect_consumer_verification.json").write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({"status": report["status"], "linear": report["linear"],
                      "source_cell_cases": report["source"]["complete_source_cell_cases"],
                      "source_defect_cases": report["source"]["source_defect_cases"],
                      "center_cases": report["centers"]["cold_start_center_cases"],
                      "cancellation_witness_clock": 8, "protected_files_unchanged": len(protected)}, indent=2))


if __name__ == "__main__":
    main()

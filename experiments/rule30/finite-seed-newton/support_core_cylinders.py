"""Check the reflected support charge on existing complete-core capture cylinders."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from sparse_core import CERTIFICATE, CoreCapture, capture_witness, children, decode
from support_stop_cylinders import first_difference, physical_history
from zero_suffix import cap_prefix_width, cap_states


HERE = Path(__file__).resolve().parent


def core_history(core: int, blocks: int) -> tuple[tuple[int, int], ...]:
    assert normalize(core) == (0, core)
    result = [(0, core)]
    debt = 0
    for _ in range(blocks):
        change, core = core_step(core)
        debt += change
        result.append((debt, core))
    return tuple(result)


def verify_node(node: CoreCapture) -> tuple[dict, tuple[tuple[int, int], ...]]:
    assert normalize(node.seed)[0] == 0
    states = core_history(node.seed, node.block)
    caps = cap_states()
    assert all(core & 16383 not in caps for _, core in states[:-1])
    assert states[-1][1] & 16383 == node.cap
    assert states[-1][0] == node.debt
    minimum = min(debt for debt, _ in states)
    assert minimum == node.minimum_debt
    shield = 1 - minimum
    buffered = assemble(shield, node.seed)
    rows = physical_history(buffered, node.block)
    assert tuple(normalize(row) for row in rows) == tuple(
        (shield + debt, core) for debt, core in states)
    assert all(shield + debt >= 1 for debt, _ in states)
    explicit = 7 * (shield + node.debt) + 14
    assert cap_prefix_width(rows[-1]) == explicit
    bound = node.cone_width
    assert bound >= first_difference(node.seed) + 7
    assert explicit + 4 * node.block == 7 * shield + bound
    forced = (node.seed & ((1 << bound) - 1)).bit_count()
    maximum = units = running_minimum = 0
    first_failed = None
    for k, (debt, _) in enumerate(states[:-1]):
        if k:
            units += int(debt - states[k - 1][0] == 1)
        running_minimum = min(running_minimum, debt)
        reflected = units + running_minimum
        maximum = max(maximum, reflected)
        if reflected > forced and first_failed is None:
            first_failed = k
    return ({"core": str(node.seed), "first_X": node.block, "guard": bound,
             "shield": shield, "forced_core_ones": forced,
             "maximum_reflected_units_before_X": maximum,
             "first_failed_cylinder_endpoint": first_failed}, states)


def audit() -> dict:
    tree = decode(json.loads(CERTIFICATE.read_text()))
    expected = {0}
    levels = []
    failures = []
    for depth, level in enumerate(tree):
        assert len(level) == len({node.seed for node in level})
        assert {node.seed for node in level} == expected
        records = []
        excluded = 0
        for node in level:
            assert node.seed.bit_count() == depth
            if normalize(node.seed)[0]:
                assert node.cone_width >= 7 and node.seed & 127 == 2
                excluded += 1
                continue
            record, _ = verify_node(node)
            records.append(record)
            if record["first_failed_cylinder_endpoint"] is not None:
                failures.append(record)
        levels.append({"initial_core_ones": depth, "nodes": len(level),
                       "normalized_cylinders": len(records), "excluded_relay_heads": excluded,
                       "maximum_original_guard": max(node.cone_width for node in level),
                       "maximum_reflected_units_before_X": max(
                           record["maximum_reflected_units_before_X"] for record in records),
                       "records": records})
        if depth < len(tree) - 1:
            expected = {child for node in level for child in children(node)}
    switches = []
    for core in (1, 9, 4454, 3814):
        node = capture_witness(core, 100)
        record, states = verify_node(node)
        bound, shield = record["guard"], record["shield"]
        for tail in (1, 85):
            extended = (core & ((1 << bound) - 1)) | (tail << bound)
            after = core_history(extended, node.block)
            rows = physical_history(assemble(shield, extended), node.block)
            assert tuple(normalize(row) for row in rows) == tuple(
                (shield + debt, current) for debt, current in after)
            assert [debt for debt, _ in after] == [debt for debt, _ in states]
            assert after[-1][1] & 16383 == node.cap
        if core == 9:
            intervals = [[states[k][0], states[k + 1][0]] for k in (6, 21)]
            assert intervals == [[-1, 0], [-1, 0]]
            record["repeated_relative_intervals"] = intervals
        switches.append(record)
    assert sum(len(level) for level in tree) == 42158
    return {"substance": "certified finite computation; all-buffer cylinder implication proved separately",
            "levels": levels, "failed_cylinder_inequalities": failures, "switches": switches,
            "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest()}


if __name__ == "__main__":
    report = audit()
    (HERE / "support-core-cylinders-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"levels": [{key: value for key, value in level.items() if key != "records"}
                                 for level in report["levels"]],
                      "failed_cylinder_inequalities": report["failed_cylinder_inequalities"],
                      "switches": report["switches"]}), flush=True)

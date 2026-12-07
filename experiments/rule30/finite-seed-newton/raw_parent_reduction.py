"""Check quiet physical parents and raw unit-counter width descent."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from g_root_width import numbered_G_predecessor
from raw_unit_budget import FIXTURES
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_parent_reduction import exact_parent
from zero_suffix import DRIVE, cap_states, inverse_history


HERE = Path(__file__).resolve().parent


def physical_parent(row: int) -> int | None:
    direct = numbered_G_predecessor(row)
    old = inverse_history(row, 1)
    assert direct == (None if old is None else old[0])
    return direct


def quiet_parent(row: int) -> int | None:
    parent = physical_parent(row)
    return parent if parent is not None and parent & 3 == 2 else None


def raw_orbit(row: int, blocks: int) -> tuple[tuple[int, int], ...]:
    sigma, core = normalize(row)
    return tuple((sigma + debt, v) for debt, v in debt_orbit(core, blocks))


def numbered_raw_orbit(row: int, blocks: int) -> tuple[tuple[int, int], ...]:
    sigma, core = normalize(row)
    result = []
    for time, cells in enumerate(numbered_rows(assemble(sigma + 2, core), 4 * blocks, DRIVE)):
        if time % 4 == 0:
            layers, v = normalize(sum(bit << j for j, bit in enumerate(cells)))
            result.append((layers - 2, v))
    return tuple(result)


def audit() -> dict:
    relations = []
    for v in (310, 4454, 19874, 38316):
        parent = exact_parent(v)
        assert parent is not None
        u, change = parent
        for m in range(4):
            row = assemble(m, v)
            actual = quiet_parent(row)
            expected = assemble(m - change, u) if change <= m else None
            assert actual == expected
            if actual is not None:
                assert actual.bit_length() + 4 == row.bit_length()
                final = list(numbered_rows(actual, 4, DRIVE))[-1]
                assert sum(bit << j for j, bit in enumerate(final)) == row
            relations.append({"core": v, "T_parent": u, "delta": change, "sigma": m,
                              "raw_row": row, "quiet_parent": actual})

    lifts = []
    for row in FIXTURES + (34, 2050, 19874, 66434, 570114, 1121250):
        assert row & 3 == 2
        chain = [row]
        while True:
            parent = quiet_parent(chain[-1])
            if parent is None:
                break
            assert parent.bit_length() + 4 == chain[-1].bit_length()
            chain.append(parent)
        assert len(chain) - 1 <= (row.bit_length() - 2) // 4
        observed = raw_orbit(row, 100)
        stop = next((k for k, (debt, v) in enumerate(observed)
                     if debt < 0 or v & 16383 in cap_states()), None)
        end = stop if stop is not None else 100
        assert numbered_raw_orbit(row, end) == observed[:end + 1]
        sigma, core = normalize(row)
        last_admissible = stop - 1 if stop is not None else 100
        unit_ends = [k for k in range(1, last_admissible + 1)
                     if observed[k][0] - observed[k - 1][0] == 1]
        endpoint = unit_ends[-1] if unit_ends else last_admissible
        critical = max(int(core & 3 != 2), sigma - min(d for d, _ in observed[:endpoint + 1]))
        assert 0 <= critical <= sigma
        lowered = assemble(critical, core)
        lower_states = raw_orbit(lowered, endpoint)
        assert lower_states == tuple((d - sigma + critical, v) for d, v in observed[:endpoint + 1])
        assert all(d >= 0 and v & 16383 not in cap_states() for d, v in lower_states)
        assert numbered_raw_orbit(lowered, endpoint) == lower_states
        assert row.bit_length() - lowered.bit_length() == 7 * (sigma - critical)
        was_root = quiet_parent(row) is None
        if was_root:
            assert quiet_parent(lowered) is None
        zeros = [k for k, (d, _) in enumerate(lower_states) if d == 0]
        if unit_ends:
            assert zeros and zeros[0] < endpoint
        critical_case = {"endpoint": endpoint, "ends_at_unit": bool(unit_ends),
                         "initial_sigma": sigma, "least_buffer": critical,
                         "lowered_raw_row": lowered,
                         "physical_width_drop": row.bit_length() - lowered.bit_length(),
                         "was_quiet_root": was_root, "first_actual_zero": zeros[0] if zeros else None}
        parent = quiet_parent(row)
        lift = None
        if parent is not None:
            before = raw_orbit(parent, end + 1)
            assert before[1:] == observed[:end + 1]
            assert numbered_raw_orbit(parent, end + 1) == before
            first_unit = int(before[1][0] - before[0][0] == 1)
            last = stop - 1 if stop is not None else 100
            parent_units = first_unit
            child_units = 0
            for k in range(last + 1):
                if k:
                    child_units += observed[k][0] - observed[k - 1][0] == 1
                    parent_units += before[k + 1][0] - before[k][0] == 1
                assert parent_units == first_unit + child_units
            lift = {"parent": parent, "parent_width": parent.bit_length(),
                    "child_width": row.bit_length(), "parent_allowance": parent.bit_length() // 4,
                    "child_allowance": row.bit_length() // 4, "prepended_unit": first_unit,
                    "checked_child_endpoint": last, "child_units": child_units,
                    "parent_units": parent_units}
        lifts.append({"raw_row": row, "quiet_ancestor_chain": chain, "lift": lift,
                      "critical_buffer": critical_case})

    evidence = []
    assert exact_parent(33674, evidence) is None
    core_history = debt_orbit(33674, 24)
    assert all(d >= 0 and v & 16383 not in cap_states() for d, v in core_history[:-1])
    assert core_history[-1][1] & 16383 in cap_states()
    core_units = sum(core_history[k + 1][0] - core_history[k][0] == 1 for k in range(23))
    assert core_units == 4
    roots = []
    for m in (0, 1, 2, 3, 4, 8):
        row = assemble(m, 33674)
        parent = physical_parent(row)
        assert parent is None or parent & 3 != 2
        assert quiet_parent(row) is None
        actual = raw_orbit(row, 24)
        assert actual == tuple((m + d, v) for d, v in core_history)
        assert numbered_raw_orbit(row, 24) == actual
        assert row.bit_length() == 7 * m + 16
        assert row.bit_length() // 4 >= core_units
        roots.append({"sigma": m, "raw_row": row, "physical_width": row.bit_length(),
                      "physical_parent": parent, "quiet_parent": None,
                      "admissible_units": core_units, "first_X": 24})
    return {"substance": "certified finite computation; reductions and unboundedness are separate proofs",
            "parent_relations": relations, "lifts": lifts, "root_family": roots,
            "base_T_inverse_cases": evidence}


if __name__ == "__main__":
    report = audit()
    (HERE / "raw-parent-reduction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["root_family"]))
    print(json.dumps([{"row": item["raw_row"], "chain": item["quiet_ancestor_chain"]}
                      for item in report["lifts"] if len(item["quiet_ancestor_chain"]) > 1]))

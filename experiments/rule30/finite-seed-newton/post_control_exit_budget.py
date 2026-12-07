"""Decide the registered post-extinction unit budget on retained rows."""

from __future__ import annotations

from functools import cache
import hashlib
import json
from pathlib import Path

from defect_rank import assemble, normalize
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from surplus_ancestry import ROWS
from unit_deletion_signature import independent
from zero_suffix import Stop, cap_states, children


HERE = Path(__file__).resolve().parent
HORIZON = 100
FIXTURES = (4386, 1154, assemble(5, 1), 4454, 33674, 3814, 138)


@cache
def history(row: int, horizon: int) -> tuple:
    return raw_orbit(row, horizon)


def first_exit(states: tuple) -> int | None:
    caps = cap_states()
    return next((k for k, (debt, core) in enumerate(states)
                 if debt < 0 or core & 16383 in caps), None)


@cache
def at_endpoint(row: int, endpoint: int) -> dict:
    if row & 3 != 2:
        return {"eligible": False}
    states = history(row, endpoint)
    if first_exit(states) is not None:
        return {"eligible": False}
    ones = [j for j in range(row.bit_length()) if row >> j & 1]
    one_deletions = [row ^ (1 << j) for j in ones]
    controls = []
    seen = set()
    remaining = (row - 1) & row
    proper = list(one_deletions)
    while True:
        proper.append(remaining)
        if remaining == 0:
            break
        remaining = (remaining - 1) & row
    for control in proper:
        if control in seen:
            continue
        seen.add(control)
        exit_at = first_exit(history(control, endpoint))
        if exit_at is None:
            return {"eligible": True, "extinction_observed": False,
                    "surviving_proper_control": control}
        controls.append((control, exit_at))
    extinction = max(exit_at for _, exit_at in controls)
    count = sum(states[k + 1][0] - states[k][0] == 1
                for k in range(extinction, endpoint))
    sigma = normalize(row)[0]
    return {"eligible": True, "extinction_observed": True,
            "extinction": extinction, "proper_exits": sorted(controls),
            "sigma": sigma, "late_units": count,
            "violates": count > sigma + 1}


def analyze(row: int) -> dict:
    states = history(row, HORIZON)
    exit_at = first_exit(states)
    last = HORIZON if exit_at is None else exit_at - 1
    if last < 0 or row & 3 != 2:
        return {"row": str(row), "outside_domain": True, "first_exit": exit_at}
    final = at_endpoint(row, last)
    result = {"row": str(row), "initial_sigma": normalize(row)[0],
              "first_exit": exit_at, "last_checked_admissible_endpoint": last,
              **final}
    if final.get("violates"):
        extinction = final["extinction"]
        count = 0
        for endpoint in range(extinction + 1, last + 1):
            count += states[endpoint][0] - states[endpoint - 1][0] == 1
            if count > final["sigma"] + 1:
                result["first_failure"] = endpoint
                break
    return result


def minimize(row: int, endpoint: int) -> int:
    while True:
        for bit in range(row.bit_length() - 1, 1, -1):
            if row >> bit & 1:
                smaller = row ^ (1 << bit)
                if at_endpoint(smaller, endpoint).get("violates"):
                    row = smaller
                    break
        else:
            return row


def checked_counter(row: int, endpoint: int, producer: int) -> dict:
    data = at_endpoint(row, endpoint)
    assert data.get("violates")
    original = independent(row, endpoint)
    controls = []
    for control, exit_at in data["proper_exits"]:
        states = independent(control, endpoint)
        assert first_exit(states) == exit_at
        controls.append({"row": str(control), "initial_sigma": normalize(control)[0],
                         "first_exit": exit_at,
                         "states": [[d, str(core)] for d, core in states]})
    count = [0]
    for before, after in zip(original, original[1:]):
        count.append(count[-1] + int(after[0] - before[0] == 1))
    extinction, sigma = data["extinction"], data["sigma"]
    failed = next(n for n in range(extinction, endpoint + 1)
                  if count[n] - count[extinction] > sigma + 1)
    replay = independent(row, HORIZON)
    exit_at = first_exit(replay)
    if exit_at is not None:
        replay = replay[:exit_at + 1]
    for bit in range(row.bit_length() - 1, 1, -1):
        if row >> bit & 1:
            assert not at_endpoint(row ^ (1 << bit), endpoint).get("violates")
    return {
        "substance": "certified finite counter to202; not an infinite escape",
        "producer_row": str(producer), "minimized_row": str(row),
        "initial_sigma": sigma, "extinction": extinction,
        "fixed_minimization_endpoint": endpoint, "first_failed_endpoint": failed,
        "units_at_extinction": count[extinction], "units_at_failure": count[failed],
        "first_violated_inequality": [count[failed] - count[extinction], sigma + 1],
        "source_state": [failed - 1, *[str(x) for x in original[failed - 1]]],
        "endpoint_state": [failed, *[str(x) for x in original[failed]]],
        "original_states": [[d, str(core)] for d, core in original],
        "proper_controls": controls, "first_game_exit": exit_at,
        "exit_state": None if exit_at is None else [str(x) for x in replay[-1]],
        "replay_through_exit_or100": [[d, str(core)] for d, core in replay],
        "minimality": "no nonhead one deletion retains202 failure at the fixed endpoint",
    }


def scan_existing_nodes() -> dict:
    source = HERE / "initial-bit-certificate.json"
    certificate = json.loads(source.read_text())
    verified = json.loads((HERE / "support-stop-cylinders-verification.json").read_text())
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == verified["certificate_sha256"]
    expected = {2}
    reports = []
    levels = []
    for depth, encoded in enumerate(certificate["levels"], 1):
        witnesses = [Stop(int(case["seed"]), case["kind"], case["block"], case["prefix_width"])
                     for case in encoded]
        assert {w.seed for w in witnesses} == expected
        assert len(witnesses) == len(expected)
        assert all(w.seed.bit_count() == depth for w in witnesses)
        cases = [analyze(w.seed) for w in witnesses]
        reports.extend(cases)
        level = {"initial_ones": depth, "nodes": len(cases),
                 "failures": sum(bool(case.get("violates")) for case in cases)}
        levels.append(level)
        print(json.dumps(level), flush=True)
        if depth < len(certificate["levels"]):
            expected = {child for w in witnesses for child in children(w)}
    assert [level["nodes"] for level in levels] == [1, 20, 363, 5801]
    failures = [case for case in reports if case.get("violates")]
    report = {"substance": "registered existing-node decision; coverage check pending",
              "certificate_sha256": digest, "levels": levels, "cases": reports}
    (HERE / "post-control-exit-budget-existing-nodes.json").write_text(json.dumps(report, indent=2) + "\n")
    if failures:
        first = min(failures, key=lambda case: int(case["row"]))
        producer, endpoint = int(first["row"]), first["first_failure"]
        row = minimize(producer, endpoint)
        result = checked_counter(row, endpoint, producer)
        (HERE / "post-control-exit-budget-verification.json").write_text(json.dumps(result, indent=2) + "\n")
        return {key: result[key] for key in (
            "minimized_row", "initial_sigma", "extinction", "first_failed_endpoint",
            "first_violated_inequality", "first_game_exit")}
    return {"status": "all existing nodes pass; universal coverage still pending", "levels": levels}


def verify_existing_nodes() -> dict:
    certificate_path = HERE / "initial-bit-certificate.json"
    digest = hashlib.sha256(certificate_path.read_bytes()).hexdigest()
    certificate = json.loads(certificate_path.read_text())
    old = json.loads((HERE / "support-stop-cylinders-verification.json").read_text())
    decision = json.loads((HERE / "post-control-exit-budget-existing-nodes.json").read_text())
    assert digest == old["certificate_sha256"] == decision["certificate_sha256"]
    witnesses = {}
    certified = {}
    expected = {2}
    for depth, encoded in enumerate(certificate["levels"], 1):
        level = [Stop(int(case["seed"]), case["kind"], case["block"], case["prefix_width"])
                 for case in encoded]
        assert {w.seed for w in level} == expected and len(level) == len(expected)
        assert all(w.seed.bit_count() == depth for w in level)
        prior = {int(case["seed"]): case for case in old["levels"][depth - 1]["cases"]}
        for witness in level:
            checked = audit_witness(witness)
            assert checked == prior[witness.seed]
            witnesses[witness.seed] = witness
            certified[witness.seed] = checked
        print(json.dumps({"independently_checked_stop_level": depth, "nodes": len(level)}), flush=True)
        if depth < len(certificate["levels"]):
            expected = {child for w in level for child in children(w)}

    @cache
    def certified_exit(row: int) -> int:
        assert row.bit_count() <= 4
        if row & 3 != 2:
            states = independent(row, 1)
            result = first_exit(states)
            assert result is not None
            return result
        prefix = 2
        for bit in range(2, row.bit_length()):
            if not row >> bit & 1:
                continue
            witness = witnesses[prefix]
            if bit >= witness.cone_width:
                mask = (1 << witness.cone_width) - 1
                assert row & mask == prefix & mask
                break
            prefix |= 1 << bit
            assert prefix in witnesses
        witness = witnesses[prefix]
        bound = witness.block + int(witness.kind == "rise")
        observed = first_exit(independent(row, bound))
        assert observed is not None and observed <= bound
        return observed

    cases = {int(case["row"]): case for case in decision["cases"]}
    assert set(cases) == set(witnesses)
    active = []
    for row, case in cases.items():
        exit_at = certified_exit(row)
        assert case["first_exit"] == exit_at
        if case.get("outside_domain"):
            assert exit_at == 0
            continue
        last = exit_at - 1
        assert case["last_checked_admissible_endpoint"] == last
        states = history(row, last)
        units = [k for k in range(last) if states[k + 1][0] - states[k][0] == 1]
        assert units == [k for k in certified[row]["unit_indices"] if k < last]
        if not case["extinction_observed"]:
            control = case["surviving_proper_control"]
            assert control != row and control & row == control
            assert certified_exit(control) > last
            continue
        for control, observed_exit in case["proper_exits"]:
            assert control != row and control & row == control
            assert certified_exit(control) == observed_exit <= last
        expected_controls = set()
        submask = (row - 1) & row
        while True:
            expected_controls.add(submask)
            if submask == 0:
                break
            submask = (submask - 1) & row
        assert {control for control, _ in case["proper_exits"]} == expected_controls
        extinction = max(exit_at for _, exit_at in case["proper_exits"])
        late = sum(k >= extinction for k in units)
        sigma = normalize(row)[0]
        assert (extinction, late, sigma) == (case["extinction"], case["late_units"], case["sigma"])
        assert late <= sigma + 1 and not case["violates"]
        active.append({"row": str(row), "sigma": sigma, "extinction": extinction,
                       "last_admissible_endpoint": last, "late_units": late})
    report = {
        "substance": "certified finite computation; all-gap coverage proved in RESULTS.md151",
        "certificate_sha256": digest,
        "levels": [{"initial_ones": depth, "nodes": len(encoded)}
                   for depth, encoded in enumerate(certificate["levels"], 1)],
        "numbered_stop_witnesses_checked": len(witnesses),
        "proper_control_exit_cases_checked": certified_exit.cache_info().currsize,
        "extinction_active_nodes": active,
        "scope": "202 for every finite raw head01 row with at most four initial ones",
        "new_stopping_witnesses": 0,
    }
    (HERE / "post-control-exit-budget-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def inspect_current_debt(row: int) -> dict:
    checked = analyze(row)
    stop = checked["first_exit"]
    assert stop is not None and checked["extinction_observed"]
    original = independent(row, stop)
    data = at_endpoint(row, stop - 1)
    extinction = data["extinction"]
    debt = original[extinction][0]
    controls = []
    for control, exit_at in data["proper_exits"]:
        states = independent(control, exit_at)
        assert first_exit(states) == exit_at <= extinction
        controls.append({"row": str(control), "sigma": normalize(control)[0],
                         "first_exit": exit_at})
    units = [k for k in range(extinction, stop - 1) if original[k + 1][0] - original[k][0] == 1]
    failed = units[debt + 1] + 1 if len(units) > debt + 1 else None
    return {
        "row": str(row), "initial_sigma": normalize(row)[0], "extinction": extinction,
        "debt_at_extinction": debt, "proper_controls": controls,
        "post_extinction_units": units, "first_failed_endpoint": failed,
        "first_violated_inequality": None if failed is None else [debt + 2, debt + 1],
        "failed_natural_resource": None if failed is None else -1,
        "source_state": None if failed is None else [failed - 1, str(original[failed - 1][0]), str(original[failed - 1][1])],
        "endpoint_state": None if failed is None else [failed, str(original[failed][0]), str(original[failed][1])],
        "first_game_exit": stop,
        "exit_kind": "negative" if original[-1][0] < 0 else "X",
        "original_states": [[d, str(core)] for d, core in original],
        "initial_sigma_budget": [len(units), normalize(row)[0] + 1],
    }


def current_debt_check() -> dict:
    verified = json.loads((HERE / "post-control-exit-budget-verification.json").read_text())
    nodes = verified["extinction_active_nodes"]
    assert len(nodes) == 194
    fixture = inspect_current_debt(assemble(5, 1))
    assert (fixture["initial_sigma"], fixture["extinction"], fixture["debt_at_extinction"]) == (5, 19, 3)
    assert fixture["post_extinction_units"] == [20, 33, 44]
    cases = [inspect_current_debt(int(node["row"])) for node in nodes]
    failures = [case for case in cases if case["first_failed_endpoint"] is not None]
    report = {
        "substance": "certified finite decision on the registered extinction-active nodes",
        "certificate_sha256": verified["certificate_sha256"],
        "fixture": fixture, "node_cases": cases,
        "counter_found": bool(failures),
    }
    if failures:
        report["counter"] = min(failures, key=lambda case: int(case["row"]))
        report["counter"]["minimality"] = "every proper initial submask exits by E before the fixed failed endpoint"
    (HERE / "current-debt-post-exit-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main() -> None:
    sources = tuple(dict.fromkeys(FIXTURES + ROWS))
    checked = []
    for row in sources:
        report = analyze(row)
        checked.append(report)
        print(json.dumps({key: value for key, value in report.items()
                          if key != "proper_exits"}), flush=True)
    failures = [report for report in checked if report.get("violates")]
    if failures:
        first = min(failures, key=lambda report: int(report["row"]))
        producer, endpoint = int(first["row"]), first["first_failure"]
        row = minimize(producer, endpoint)
        result = checked_counter(row, endpoint, producer)
        (HERE / "post-control-exit-budget-verification.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({key: result[key] for key in (
            "minimized_row", "initial_sigma", "extinction", "first_failed_endpoint",
            "first_violated_inequality", "first_game_exit")}), flush=True)
    else:
        (HERE / "post-control-exit-budget-retained-rows.json").write_text(json.dumps(checked, indent=2) + "\n")
        print(json.dumps({"status": "no retained counter; registered iteration remains pending",
                          "checked_rows": len(checked)}), flush=True)


if __name__ == "__main__":
    main()

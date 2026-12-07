"""Decide the registered post-capture debt-lead ceiling on retained bodies."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from retained_double_family import proper_status
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CORES = (1, 9, 138, 3814, 4454, 33674, 130954, 336507429606)
HORIZON = 100


def capture(states: tuple) -> int | None:
    return next((i for i, (_, v) in enumerate(states) if v & 16383 in cap_states()), None)


def failure_at(row: int, endpoint: int) -> dict | None:
    p = erase(row)
    if row & 3 != 2 or p & 3 != 2:
        return None
    original, parent = raw_orbit(row, endpoint), raw_orbit(p, endpoint)
    if first_exit(original) is not None:
        return None
    c = first_exit(parent)
    if c is None or c < 2 or parent[c][0] < 0 or parent[c][1] & 16383 not in cap_states():
        return None
    lead = original[endpoint][0] - parent[c][0]
    if lead <= 2:
        return None
    return {"parent": str(p), "parent_actual_first_X": c,
            "sigma": normalize(row)[0], "parent_sigma": normalize(p)[0],
            "captured_debt": parent[c][0], "original_debt": original[endpoint][0], "lead": lead}


def audit() -> dict:
    records = []
    candidates = []
    for v in CORES:
        p = erase(v)
        assert normalize(v) == (0, v) and normalize(p) == (0, p)
        original, parent = independent(v, HORIZON), independent(p, HORIZON)
        own_c, parent_c = capture(original), capture(parent)
        assert own_c is not None
        record = {"core": v, "parent_core": p, "original_first_X": own_c,
                  "parent_first_X": parent_c, "leads": [], "violations": []}
        if parent_c is None or parent_c >= own_c:
            record["exclusion"] = "no normalized parent X before the original first X"
        elif parent_c < 2:
            record["exclusion"] = "parent X below the claimed C>=2 domain"
        else:
            for n in range(parent_c, own_c):
                lead = original[n][0] - parent[parent_c][0]
                record["leads"].append([n, lead])
                if lead <= 2:
                    continue
                b = max(int(v & 3 != 2 or p & 3 != 2),
                        -min(d for d, _ in original[:n + 1]),
                        -min(d for d, _ in parent[:parent_c + 1]))
                row = assemble(b, v)
                result = failure_at(row, n)
                assert result is not None
                record["violations"].append({"endpoint": n, "buffer": b, "row": str(row), **result})
                candidates.append((row, n))
        records.append(record)
    report = {"substance": "registered actual-capture debt-ceiling decision", "records": records}
    if candidates:
        producer, endpoint = min(candidates)
        reduced = producer
        greedy_steps = [str(reduced)]
        while True:
            eligible = [reduced ^ (1 << j) for j in range(reduced.bit_length())
                        if reduced >> j & 1 and failure_at(reduced ^ (1 << j), endpoint) is not None]
            if not eligible:
                break
            reduced = min(eligible)
            greedy_steps.append(str(reduced))
        matches = []
        tested = 0
        sub = reduced
        while True:
            tested += 1
            if (result := failure_at(sub, endpoint)) is not None:
                matches.append((sub, result))
            if sub == 0:
                break
            sub = (sub - 1) & reduced
        row, result = min(matches, key=lambda item: item[0])
        p, c = int(result["parent"]), result["parent_actual_first_X"]
        original, parent = independent(row, HORIZON), independent(p, HORIZON)
        stop = first_exit(original)
        assert first_exit(original[:endpoint + 1]) is None and first_exit(parent) == c
        assert parent[c][0] >= 0 and parent[c][1] & 16383 in cap_states()
        first_bad = next(n for n in range(c, endpoint + 1) if original[n][0] - parent[c][0] > 2)
        doubles = [j for j in range(c, HORIZON if stop is None else stop - 1)
                   if original[j + 1][0] - original[j][0] == 2]
        for j in doubles:
            assert j >= 3
        producer_states = independent(producer, HORIZON)
        report["counter"] = {"producer": str(producer), "producer_decision": failure_at(producer, endpoint),
                             "producer_actual_first_exit": first_exit(producer_states),
                             "greedy_steps": greedy_steps, "reduced_cube_root": str(reduced),
                             "row": str(row), **result, "fixed_minimization_endpoint": endpoint,
                             "first_violating_endpoint": first_bad,
                             "preceding_original_debts": [original[first_bad - 1][0], original[first_bad][0]],
                             "cube_size": tested,
                             "realizing_submasks": [str(w) for w, _ in sorted(matches, key=lambda item: item[0])],
                             "original_actual_first_exit": stop, "original_virtual_first_X": capture(original),
                             "exit_kind": None if stop is None else ("negative" if original[stop][0] < 0 else "X"),
                             "post_parent_X_double_sources": doubles,
                             "unrestricted_proper": {str(j): proper_status(row, j) for j in doubles},
                             "original_states": [[d, str(v)] for d, v in original[:None if stop is None else stop + 1]],
                             "parent_states": [[d, str(v)] for d, v in parent[:endpoint + 1]]}
    else:
        report["counter"] = None
    (HERE / "captured-debt-ceiling-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    counter = report["counter"]
    print(json.dumps({"records": [{k: v for k, v in r.items() if k != "violations"} for r in report["records"]],
                      "counter": None if counter is None else {k: v for k, v in counter.items()
                                                                if k not in ("original_states", "parent_states",
                                                                             "realizing_submasks")}}, indent=2), flush=True)

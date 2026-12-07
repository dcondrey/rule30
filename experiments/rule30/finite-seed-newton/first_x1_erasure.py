"""Decide the complete cap-preimage class for first-X1 highest erasure."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, inverse_prefix, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from retained_double_family import proper_status
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
HORIZON = 100


def shapes() -> tuple[list[dict], tuple[int, ...]]:
    preimages = []
    cores = set()
    for t in (-1, 0, 1, 2):
        cone = 18 + 7 * t
        width = 7 * (t + 1) + 14
        for c in sorted(cap_states()):
            target = assemble(t + 1, c)
            sources = inverse_prefix(target, width)
            assert sources == inverse_prefix(target, width, independent=True)
            for source in sources:
                if source & 127 != 2:
                    continue
                p = source >> 7
                if p.bit_length() > cone - 1 or normalize(p)[0] or p & 16383 in cap_states():
                    continue
                control = independent(p, 1)
                assert control[1][0] == t and control[1][1] & 16383 == c
                restored = []
                for s in range(p.bit_length(), cone):
                    v = p | (1 << s)
                    if normalize(v)[0] or v & 16383 in cap_states():
                        continue
                    initial = raw_orbit(v, 1)
                    if initial[1][1] & 16383 in cap_states():
                        continue
                    assert erase(v) == p
                    cores.add(v)
                    restored.append(v)
                preimages.append({"delta": t, "cap_word": c, "body_cone": cone,
                                  "control": p, "restored_cores": restored})
    return preimages, tuple(sorted(cores))


def counter_source(row: int) -> int | None:
    if row & 3 != 2:
        return None
    control = raw_orbit(erase(row), 1)
    if control[0][1] & 16383 in cap_states() or control[1][1] & 16383 not in cap_states():
        return None
    states = raw_orbit(row, HORIZON)
    stopped = first_exit(states)
    last = HORIZON if stopped is None else stopped - 1
    return next((j for j in range(1, last) if states[j + 1][0] - states[j][0] == 2), None)


def audit() -> dict:
    preimages, cores = shapes()
    records = []
    candidates = []
    for v in cores:
        states = raw_orbit(v, HORIZON)
        capture = next((i for i, (_, c) in enumerate(states) if c & 16383 in cap_states()), None)
        last = HORIZON if capture is None else capture - 1
        verified_endpoint = HORIZON if capture is None else capture
        assert independent(v, verified_endpoint) == states[:verified_endpoint + 1]
        doubles = []
        for j in range(1, last):
            if states[j + 1][0] - states[j][0] != 2:
                continue
            b = max(int(v & 3 != 2), -min(d for d, _ in states[:j + 2]))
            row = assemble(b, v)
            actual = independent(row, j + 1)
            assert first_exit(actual) is None
            assert first_exit(independent(erase(row), 1)) == 1
            doubles.append({"source": j, "critical_buffer": b, "row": str(row)})
            candidates.append((row, j))
        records.append({"core": v, "capture": capture, "doubles": doubles,
                        "states": [[d, str(c)] for d, c in states[:verified_endpoint + 1]]})
    report = {"substance": "complete first-X1 erasure shape decision", "preimages": preimages,
              "cores": list(cores), "shape_records": records,
              "all_captured": all(r["capture"] is not None for r in records)}
    if candidates:
        producer, source = min(candidates)
        smaller = []
        sub = producer
        while True:
            if (j := counter_source(sub)) is not None:
                smaller.append((sub, j))
            if sub == 0:
                break
            sub = (sub - 1) & producer
        row, source = min(smaller)
        states = independent(row, HORIZON)
        stopped = first_exit(states)
        assert first_exit(states[:source + 2]) is None
        assert states[source + 1][0] - states[source][0] == 2
        control = erase(row)
        assert first_exit(independent(control, 1)) == 1
        report["counter"] = {"producer": str(producer), "row": str(row), "source": source,
                             "sigma": normalize(row)[0], "erased": str(control),
                             "erased_sigma": normalize(control)[0], "erased_first_exit": 1,
                             "debts": [states[source][0], states[source + 1][0]],
                             "minimized_in_producer_cube": [[str(p), j] for p, j in sorted(smaller)],
                             "unrestricted_proper": proper_status(row, source),
                             "first_game_exit": stopped,
                             "exit_kind": None if stopped is None else
                             ("negative" if states[stopped][0] < 0 else "X"),
                             "states": [[d, str(c)] for d, c in states[:None if stopped is None else stopped + 1]]}
    else:
        report["counter"] = None
        if report["all_captured"]:
            report["uniform_first_X_bound"] = max((r["capture"] for r in records), default=0)
    (HERE / "first-x1-erasure-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    counter = report["counter"]
    print(json.dumps({"preimage_count": len(report["preimages"]), "cores": report["cores"],
                      "all_captured": report["all_captured"],
                      "captures": [[r["core"], r["capture"], r["doubles"]] for r in report["shape_records"]],
                      "counter": None if counter is None else {k: v for k, v in counter.items() if k != "states"}},
                     indent=2), flush=True)

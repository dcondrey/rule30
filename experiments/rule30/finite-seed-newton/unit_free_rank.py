"""Audit the finite-history natural rank between unit events."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_change_kernel import ZERO_CHANGE_BOUND
from zero_double_pairs import CERTIFICATE
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
FIXTURES = (130, 1154, 4454, 8194, 14730, 138, 3814, 262118, 943137930)


def audit() -> dict:
    certificate = json.loads(CERTIFICATE.read_text())
    component = set(certificate["positive_component"])
    outer = dict(certificate["outer_rank"])
    pairs = {(p, q): rank for p, q, rank in certificate["pair_rank"]}
    maximum_pair = certificate["maximum_pair_rank"]
    H = (maximum_pair + 2) * certificate["maximum_outer_rank"] + maximum_pair + 1
    B = ZERO_CHANGE_BOUND + 1
    assert (B, H) == (65051, 139)

    def theta(core: int, previous: int | None) -> int:
        head = core & ((1 << 18) - 1)
        if head not in outer:
            return 0
        inner = 0
        if head in component:
            inner = pairs[previous, head] if previous in component else maximum_pair + 1
        return (maximum_pair + 2) * outer[head] + inner

    def value(initial_debt, debt, core, previous, z, negative):
        assert debt >= 0 and 0 <= z < B
        if negative:
            return B * debt + B - 1 - z
        return B * (initial_debt + 2 * H) + B * theta(core, previous) + B - 1 - z

    cases = []
    for raw in FIXTURES:
        sigma, initial_core = normalize(raw)
        orbit = [(sigma + d, v) for d, v in debt_orbit(initial_core, 100)]
        stop = next((k for k, (d, v) in enumerate(orbit)
                     if d < 0 or v & 16383 in cap_states()), None)
        horizon = 100 if stop is None else stop
        observed = orbit[:horizon + 1]
        numbered = []
        for time, row in enumerate(numbered_rows(assemble(2 + sigma, initial_core),
                                                 4 * horizon, DRIVE)):
            if time % 4:
                continue
            layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
            numbered.append((layers - 2, core))
        assert numbered == observed
        units = doubles_count = consumptions = 0
        bank = []
        for n, (debt, core) in enumerate(observed):
            if debt < 0 or core & 16383 in cap_states():
                break
            if n:
                change = debt - observed[n - 1][0]
                units += change == 1
                doubles_count += change == 2
                consumptions += change == -1
            assert doubles_count <= H * (units + 1)
            assert consumptions <= sigma + units + 2 * doubles_count
            assert debt == sigma + units + 2 * doubles_count - consumptions
            credit = B * (sigma + (3 * H + 2) * units + 3 * H + 1) - 1 - n
            assert credit >= 0
            if bank:
                expected = B * (3 * H + 2) - 1 if change == 1 else -1
                assert credit - bank[-1]["credit"] == expected
            bank.append({"index": n, "units": units, "doubles": doubles_count,
                         "consumptions": consumptions, "credit": credit})
        starts = [0] + [j for j in range(1, horizon)
                        if observed[j][0] - observed[j - 1][0] == 1]
        intervals = []
        for start in starts:
            initial_debt = observed[start][0]
            previous = None
            negative = False
            z = doubles = 0
            rank = value(initial_debt, initial_debt, observed[start][1], previous, z, negative)
            bound = B * (initial_debt + 3 * H + 1)
            assert 0 <= rank < bound
            states = [{"index": start, "debt": initial_debt, "z": z,
                       "negative_seen": negative, "rank": rank}]
            ending = None
            for n in range(start, horizon):
                debt, core = observed[n]
                next_debt, next_core = observed[n + 1]
                change = next_debt - debt
                assert change in (-1, 0, 1, 2)
                if change == 1:
                    ending = {"kind": "unit", "index": n + 1}
                    break
                if next_debt < 0 or next_core & 16383 in cap_states():
                    ending = {"kind": "negative" if next_debt < 0 else "X", "index": n + 1}
                    break
                if negative:
                    assert change in (-1, 0)
                elif change == 2:
                    doubles += 1
                    assert doubles <= H
                negative = negative or change == -1
                z = z + 1 if change == 0 else 0
                previous = core & ((1 << 18) - 1)
                next_rank = value(initial_debt, next_debt, next_core, previous, z, negative)
                assert 0 <= next_rank <= rank - 1
                rank = next_rank
                states.append({"index": n + 1, "debt": next_debt, "z": z,
                               "negative_seen": negative, "rank": rank})
            if ending is not None:
                assert ending["index"] - start <= bound
            intervals.append({"start": start, "initial_debt": initial_debt,
                              "transition_bound": bound, "states": states, "exit": ending})
        cases.append({"raw_seed": raw, "sigma": sigma, "initial_core": initial_core,
                      "first_game_exit": stop, "intervals": intervals, "unit_bank": bank})
    return {"substance": "certified finite rank checks; universal proof is in section 72",
            "B": B, "H": H, "unit_wait_addend": 3 * H + 1,
            "unit_bank_refill": B * (3 * H + 2) - 1, "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "unit-free-rank-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"B": report["B"], "H": report["H"],
                      "unit_wait_addend": report["unit_wait_addend"],
                      "unit_bank_refill": report["unit_bank_refill"],
                      "case_intervals": [[c["raw_seed"], len(c["intervals"])] for c in report["cases"]]}))

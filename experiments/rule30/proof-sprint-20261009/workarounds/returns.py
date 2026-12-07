from __future__ import annotations

import json
from pathlib import Path

from core import block, singleton_history, singleton_right

HERE = Path(__file__).resolve().parent


def event(row: int) -> int:
    e, a, b, c, d = [(row >> i) & 1 for i in range(5)]
    return (c | d) & (((1 - e) & b) | (e & (1 - a) & (1 - b)))


def first_change(seed: int, cap: int = 128):
    value = seed & 1
    row = seed
    for k in range(1, cap + 1):
        row = block(row)
        if (row & 1) != value:
            return k, row
    return None


def main():
    transitions = []
    rise_prefixes, fall_prefixes = set(), set()
    for prefix in range(32):
        if prefix & 3 == 0:
            continue
        for incoming in range(16):
            source = prefix | (incoming << 5)
            target = block(source)
            delta = (source ^ target) & 1
            assert delta == event(source)
            assert target & 3
            if delta:
                (fall_prefixes if source & 1 else rise_prefixes).add(target & 7)
            transitions.append({"prefix": prefix, "incoming": incoming,
                                "target": target & 31, "change": delta})
    assert rise_prefixes == {7}
    seed94 = []
    row = 94
    for k in range(4):
        seed94.append({"block": k, "prefix": row & 511, "e": row & 1})
        row = block(row)
    assert [r["e"] for r in seed94] == [0, 1, 1, 0]
    collision = None
    search = []
    for width in range(1, 13):
        groups = {}
        complete = 0
        for seed in range(1 << width):
            if seed & 3 == 0:
                continue
            result = first_change(seed)
            if result is None:
                continue
            complete += 1
            wait, target = result
            prefix = seed & 31
            old = groups.get(prefix)
            if old and old["wait"] != wait:
                collision = {"width_bound": width, "prefix": prefix,
                             "seeds": [old, {"seed": seed, "wait": wait, "return_row": str(target)}]}
                break
            groups.setdefault(prefix, {"seed": seed, "wait": wait, "return_row": str(target)})
        search.append({"width_bound": width, "finite_returns_examined": complete,
                       "collision": collision is not None})
        if collision:
            break
    assert collision, "no collision within preregistered cap"
    for witness in collision["seeds"]:
        row = witness["seed"]
        witness["rows_through_return"] = [str(row)]
        for _ in range(witness["wait"]):
            row = block(row)
            witness["rows_through_return"].append(str(row))
    history = singleton_history(64)
    origin_groups, actual_collision = {}, None
    for onset, full_row in enumerate(history):
        seed = singleton_right(full_row, onset)
        if seed & 3 == 0:
            continue
        result = first_change(seed)
        if result is None:
            continue
        wait, target = result
        prefix = seed & 31
        witness = {"onset": onset, "seed": str(seed), "wait": wait,
                   "return_row": str(target), "prehistory": [str(y) for y in history[:onset + 1]]}
        old = origin_groups.get(prefix)
        if old and old["wait"] != wait:
            actual_collision = {"prefix": prefix, "seeds": [old, witness],
                                "scope": "Exact singleton prehistories followed by imposed 0011 drive; future center-tail compatibility is not asserted."}
            break
        origin_groups.setdefault(prefix, witness)
    out = {"schema": "rule30.period4.0011-return.v1", "states": 24,
           "transitions": transitions, "rise_prefixes": sorted(rise_prefixes),
           "fall_prefixes": sorted(fall_prefixes), "seed94": seed94,
           "first_change_collision": collision, "search": search,
           "actual_right_row_collision": actual_collision,
           "scope": "Exact input-driven return transducer; finite-prefix collision, not a refutation of Aux_0011."}
    (HERE / "returns.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"states": 24, "edges": len(transitions), "rise_prefixes": sorted(rise_prefixes),
                      "fall_prefixes": sorted(fall_prefixes), "collision": collision}))


if __name__ == "__main__":
    main()

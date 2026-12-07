from __future__ import annotations

import json

from two_domains import CAPS, HERE, WORDS, block, capture, number


def case(left, right, m, n, cap_name, cap_state):
    prefix = WORDS[left] * m + WORDS[right] * n
    seed = number(prefix) | (cap_state << len(prefix))
    row, changes, patterns = seed, [], []
    previous = row & 1
    for k in range(2049):
        certificate = capture(row)
        if certificate:
            wanted = "01" if left == "A" else "11"
            stable = all(p == wanted for p in patterns)
            stable = stable and (str(certificate["e"]) + ("0" if certificate["prefix"] else "1")) == wanted
            return {"left": left, "right": right, "m": m, "n": n,
                    "cap": cap_name, "cap_state": cap_state, "seed": str(seed),
                    "capture": {"block": k, "row": str(row), **certificate},
                    "changes": changes, "masked_patterns": patterns, "lifts": stable}
        masked = []
        next_row = row
        for t, drive in enumerate((0, 0, 1, 1)):
            if t < 2:
                masked.append(str(next_row & 1))
            next_row = ((next_row << 1) | drive) ^ (next_row | (next_row >> 1))
        patterns.append("".join(masked))
        if (next_row & 1) != previous:
            changes.append(k + 1)
        previous, row = next_row & 1, next_row
    return {"left": left, "right": right, "m": m, "n": n,
            "cap": cap_name, "cap_state": cap_state, "seed": str(seed),
            "capture": None, "changes": changes, "masked_patterns": patterns, "lifts": False}


def main():
    groups, exceptions = [], []
    for left, right, cap_name, bound in (("A", "B", "Y", 13), ("B", "A", "X", 4)):
        for n in range(bound):
            for cap_state in CAPS[cap_name]["states"]:
                cases = []
                for m in range(1, 25):
                    result = case(left, right, m, n, cap_name, cap_state)
                    cases.append(result)
                    if not result["capture"] or result["lifts"]:
                        break
                groups.append({"left": left, "right": right, "n": n, "cap": cap_name,
                               "cap_state": cap_state, "base_m": cases[-1]["m"] if cases[-1]["lifts"] else None,
                               "cases": cases})
            relevant = [g for g in groups if g["left"] == left and g["n"] == n]
            print(json.dumps({"left": left, "n": n, "groups": len(relevant),
                              "closed": sum(g["base_m"] is not None for g in relevant),
                              "max_base": max((g["base_m"] for g in relevant if g["base_m"]), default=None)}), flush=True)
    for n in range(13, 63):
        for state in CAPS["Y"]["states"]:
            exceptions.append(case("A", "B", 1, n, "Y", state))
        print(json.dumps({"exception_n": n, "captured": sum(r["capture"] is not None for r in exceptions if r["n"] == n)}), flush=True)
    closed = all(g["base_m"] is not None for g in groups) and all(r["capture"] for r in exceptions)
    out = {"schema": "rule30.period4.two-domain-pumping.v1", "groups": groups,
           "exceptions": exceptions, "finite_reduction_closed": bool(closed),
           "scope": "Finite proof bases and relay lifting. Entrance and relay traces must pass the independent checker before the all-m,n theorem is asserted."}
    (HERE / "pumping.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"finite_reduction_closed": bool(closed), "groups": len(groups),
                      "base_cases": sum(len(g["cases"]) for g in groups), "exceptions": len(exceptions)}), flush=True)


if __name__ == "__main__":
    main()

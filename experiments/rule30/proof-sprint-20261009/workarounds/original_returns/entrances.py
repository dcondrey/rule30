from __future__ import annotations

import json

from two_domains import HERE, WORDS, block, capture, number


def entrance(left, right, m, n):
    prefix = WORDS[left] * m + WORDS[right] * n
    length, row = len(prefix), number(prefix)
    for k in range(length // 4 + 1):
        certificate = capture(row)
        if certificate:
            required = len(certificate["prefix"]) + 7 * certificate["repetitions"]
            required += 14 if certificate["cap"] == "X" else 13
            if required <= length:
                return {"left": left, "right": right, "m": m, "n": n,
                        "initial_length": len(prefix), "block": k, "known_length": length,
                        "known_row": str(row), **certificate}
        if length < 4:
            break
        length -= 4
        row = block(row) & ((1 << length) - 1)
    return None


def main():
    cases = []
    for left, right in (("A", "B"), ("B", "A")):
        for m in range(1, 9):
            found = next((e for n in range(1, 65) if (e := entrance(left, right, m, n))), None)
            cases.append({"left": left, "right": right, "m": m, "entrance": found})
            print(json.dumps(cases[-1]), flush=True)
    (HERE / "entrances.json").write_text(json.dumps({"schema": "rule30.period4.arbitrary-tail-entrances.v1", "cases": cases,
        "scope": "Every found entrance is valid for all continuations by exact shrinking-cone locality. Missing entries are not impossibility results."}, indent=2) + "\n")


if __name__ == "__main__":
    main()

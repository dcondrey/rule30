from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CAP_FILE = ROOT / "experiments/rule30/safe-invariant-multi/caps.json"
CAPS = {c["name"]: c for c in json.loads(CAP_FILE.read_text())}
WORDS = {"A": "0100000", "B": "1111110"}


def number(bits):
    return sum(int(b) << i for i, b in enumerate(bits))


def block(row):
    for c in (0, 0, 1, 1):
        row = ((row << 1) | c) ^ (row | (row >> 1))
    return row


def capture(row):
    candidates = [("A", "X", "", 0), ("A", "X", "000", 0), ("B", "Y", "", 1)]
    for rep, cap_name, prefix, e in candidates:
        cap = CAPS[cap_name]
        pre = prefix
        while len(pre) + cap["window"] <= row.bit_length() + 20:
            length = len(pre)
            if row & ((1 << length) - 1) != number(pre):
                break
            tail = (row >> length) & ((1 << cap["window"]) - 1)
            if tail in cap["states"]:
                return {"family": rep, "cap": cap_name, "prefix": prefix,
                        "repetitions": (length - len(prefix)) // 7, "cap_state": tail, "e": e}
            pre += WORDS[rep]
    return None


def main():
    cases = []
    for left, right, cap_name in (("A", "B", "Y"), ("B", "A", "X")):
        for m in range(13):
            for n in range(4):
                prefix = WORDS[left] * m + WORDS[right] * n
                for cap_state in CAPS[cap_name]["states"]:
                    seed = number(prefix) | (cap_state << len(prefix))
                    row, previous, changes, found = seed, seed & 1, [], None
                    for k in range(513):
                        value = row & 1
                        if value != previous:
                            changes.append(k)
                        previous = value
                        certificate = capture(row)
                        if certificate:
                            found = {"block": k, "row": str(row), **certificate}
                            break
                        row = block(row)
                    cases.append({"left": left, "right": right, "m": m, "n": n,
                                  "initial_cap": cap_name, "cap_state": cap_state,
                                  "seed": str(seed), "changes": changes, "capture": found})
            relevant = [r for r in cases if r["left"] == left and r["m"] == m]
            print(json.dumps({"left": left, "m": m, "cases": len(relevant),
                              "captured": sum(r["capture"] is not None for r in relevant),
                              "max_capture": max((r["capture"]["block"] for r in relevant if r["capture"]), default=None),
                              "max_changes": max(len(r["changes"]) for r in relevant)}), flush=True)
    (HERE / "two_domains.json").write_text(json.dumps({"schema": "rule30.period4.two-domains.v1", "cases": cases,
        "scope": "Listed finite seeds only. Every saved capture is an all-future proof via an existing closed prefix family; no assertion for arbitrary m,n."}, indent=2) + "\n")


if __name__ == "__main__":
    main()

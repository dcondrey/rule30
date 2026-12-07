from __future__ import annotations

import argparse
import hashlib
import json
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def proof_data():
    receipt = json.loads((HERE / "verification.json").read_text())
    if not receipt["verified"]:
        raise ValueError("unverified return certificate")
    for name in ("pumping.json", "entrances.json"):
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != receipt["artifact_sha256"][name]:
            raise ValueError(f"changed return certificate: {name}")
    pumping = json.loads((HERE / "pumping.json").read_text())
    groups = {(g["left"], g["n"], g["cap_state"]): g for g in pumping["groups"]}
    exceptions = {(c["n"], c["cap_state"]): c for c in pumping["exceptions"]}
    entries = {(c["left"], c["m"]): c["entrance"] for c in json.loads((HERE / "entrances.json").read_text())["cases"]}
    return groups, exceptions, entries, receipt["entrance_masked_traces"]


def describe(left: str, m: int, n: int, cap_state: int):
    if left not in ("A", "B"):
        raise ValueError("left must be A or B")
    if any(type(v) is not int for v in (m, n, cap_state)):
        raise TypeError("m, n and cap_state must be integers")
    if m < 0 or n < 0:
        raise ValueError("m and n must be nonnegative")
    groups, exceptions, entries, traces = proof_data()
    if (left, 0, cap_state) not in groups:
        raise ValueError("cap state is outside the certified initial cap")
    if m == 0:
        family, cap, pattern = ("B", "Y", "11") if left == "A" else ("A", "X", "01")
        certificate = {"family": family, "cap": cap, "prefix": "", "repetitions": n, "cap_state": cap_state}
        patterns, blocks, mode, proof_base = [], 0, "closed_initial_family", None
    elif (left == "A" and m >= 2 and n >= 13) or (left == "A" and m == 1 and n >= 63) or (left == "B" and n >= 4):
        base_m = 2 if left == "A" and m >= 2 else 1
        entry = entries[left, base_m]
        certificate = {k: entry[k] for k in ("family", "cap", "prefix", "repetitions", "cap_state")}
        certificate["repetitions"] += m - base_m
        patterns = traces[f"{left}{base_m}"]
        pattern = "01" if certificate["cap"] == "X" else "11"
        blocks, mode = entry["block"], "arbitrary_tail_entrance_and_relay"
        proof_base = {"m": base_m, "n": entry["n"]}
    else:
        if left == "A" and m == 1 and n >= 13:
            case, extra = exceptions[n, cap_state], 0
        else:
            group = groups[left, n, cap_state]
            selected_m = min(m, group["base_m"])
            case, extra = group["cases"][selected_m - 1], m - selected_m
        certificate = {k: case["capture"][k] for k in ("family", "cap", "prefix", "repetitions", "cap_state")}
        certificate["repetitions"] += extra
        patterns, blocks = case["masked_patterns"], case["capture"]["block"]
        pattern = "01" if certificate["cap"] == "X" else "11"
        mode = "finite_base_and_relay" if extra else "finite_base"
        proof_base = {"m": case["m"], "n": case["n"], "cap_state": case["cap_state"]}
    values = [int(p[0]) for p in patterns] + [int(pattern[0])]
    changes = [k for k in range(1, len(values)) if values[k] != values[k - 1]]
    return {"left": left, "m": m, "n": n, "initial_cap_state": cap_state, "mode": mode,
            "capture_block": blocks, "masked_patterns_before_capture": patterns,
            "changes": changes, "eventual_masked_pattern": pattern,
            "closed_prefix_at_capture": certificate, "proof_base": proof_base}


def main():
    parser = argparse.ArgumentParser(description="Certified 0011 returns for A^m B^n Y or B^m A^n X; no large row is allocated.")
    parser.add_argument("left", choices=("A", "B"))
    parser.add_argument("m", type=int)
    parser.add_argument("n", type=int)
    parser.add_argument("cap_state", type=int)
    args = parser.parse_args()
    print(json.dumps(describe(args.left, args.m, args.n, args.cap_state), indent=2))


if __name__ == "__main__":
    main()

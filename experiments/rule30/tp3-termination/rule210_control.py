#!/usr/bin/env python3
"""Rule 210 control for the period-three zero-tail dual.

Part 1: brute force over finite rows whether a rule admits an eventually
period-three nonconstant centre column (rules 30, 90, 150, 210).
Part 2: the Rule 210 dual (same construction, ``g = NOT q AND r``): macro
constants, lifetimes on short words, immortal words with a pumping
certificate ``(d, p, u)`` such that ``D(p^m u) = p^(m+1) u`` for all ``m``.

Writes ``rule210-control.json``.
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from tp3_dual import RULE30, RULE210, Dual, Rule, _g_table, in_L, word_action  # noqa: E402

OUT = HERE / "rule210-control.json"


def ca_step_int(rule_number: int, x: int) -> int:
    """One step on a bit-packed row; bit i is cell i (cell 0 = bit OFFSET)."""
    p = x << 1          # left neighbour of cell i sits at bit i-1 -> shift up
    q = x
    r = x >> 1
    out = 0
    for idx in range(8):
        if (rule_number >> idx) & 1:
            pp, qq, rr = (idx >> 2) & 1, (idx >> 1) & 1, idx & 1
            term = (p if pp else ~p) & (q if qq else ~q) & (r if rr else ~r)
            out |= term
    return out


def centre_tail_period(rule_number: int, config_bits: int, width: int, steps: int, tail: int):
    """Centre column of a finite row (config occupies cells -width..width)."""
    offset = steps + width + 2
    x = config_bits << (offset - width)
    mask = (1 << (2 * offset + 1)) - 1
    col = []
    for _ in range(steps):
        col.append((x >> offset) & 1)
        x = ca_step_int(rule_number, x) & mask
    t = col[-tail:]
    periods = []
    for per in (1, 2, 3):
        if all(t[i] == t[i + per] for i in range(len(t) - per)):
            periods.append(per)
    return periods[0] if periods else None, t[-6:]


def ca_period_census(rule_number: int, max_width: int, steps: int, tail: int):
    counts = Counter()
    p3_witness = None
    for width in range(0, max_width + 1):
        for bits in range(1 << (2 * width + 1)):
            if width and not (bits >> (2 * width)) & 1 and not bits & 1:
                continue  # already counted at a smaller width
            per, last = centre_tail_period(rule_number, bits, width, steps, tail)
            counts[per] += 1
            if per == 3 and p3_witness is None:
                p3_witness = {"width": width, "bits": bits, "tail": "".join(map(str, last))}
    return {str(k): v for k, v in counts.items()}, p3_witness


def pumping_certificate(dual: Dual, max_u: int = 8):
    """Find (d, u): prefix P_d fixes B_d with section P_d and u sends B_d to 0 with section u."""
    certs = []
    for d, (b, p) in enumerate(zip(dual.blocks, dual.prefixes)):
        q, sec = word_action(dual.rule, p, b)
        if q != b or sec != p:
            continue
        for n in range(max_u + 1):
            for u in product(range(3), repeat=n):
                q2, sec2 = word_action(dual.rule, u, b)
                if q2 == 0 and sec2 == u:
                    certs.append({"branch": d, "block": b, "prefix": "".join(map(str, p)),
                                  "u": "".join(map(str, u))})
                    break
            if certs and certs[-1]["branch"] == d:
                break
    return certs


def dual_summary(rule: Rule, period, max_len: int, cap: int):
    dual = Dual.build(rule, period)
    rows = []
    immortal_example = None
    for n in range(max_len + 1):
        hist = Counter()
        longest = (-1, None)
        for w in product(range(3), repeat=n):
            life = dual.lifetime(w, cap)
            hist["cap" if life is None else life] += 1
            if life is None:
                if immortal_example is None:
                    immortal_example = "".join(map(str, w))
            elif life > longest[0]:
                longest = (life, "".join(map(str, w)))
        rows.append({"length": n, "words": 3 ** n,
                     "histogram": {str(k): v for k, v in sorted(hist.items(), key=lambda kv: (isinstance(kv[0], str), kv[0]))},
                     "longest_finite": longest})
    return dual, rows, immortal_example


def verify_pump(dual: Dual, cert, m_max: int = 40) -> bool:
    d = cert["branch"]
    p = tuple(int(c) for c in cert["prefix"])
    u = tuple(int(c) for c in cert["u"])
    for m in range(m_max):
        w = p * m + u
        st = dual.step(w)
        if st != (d, p * (m + 1) + u):
            return False
    return True


def main() -> None:
    t0 = time.time()
    result = {"date": "2026-09-29"}
    census = {}
    for rule_number in (30, 90, 150, 210):
        counts, wit = ca_period_census(rule_number, max_width=6, steps=260, tail=120)
        census[str(rule_number)] = {"tail_period_counts": counts, "period3_witness": wit}
        print(rule_number, counts, wit, flush=True)
    result["ca_census"] = {"max_width": 6, "steps": 260, "tail": 120, "rules": census}

    duals = {}
    for rule in (RULE30, RULE210):
        for period in ((0, 1, 1), (0, 0, 1)):
            dual, rows, immortal = dual_summary(rule, period, max_len=9, cap=400)
            certs = pumping_certificate(dual)
            certs_ok = [verify_pump(dual, c) for c in certs]
            key = f"{rule.name} {''.join(map(str, period))}"
            duals[key] = {
                "g_table": _g_table(rule.number),
                "absorbed_value": rule.absorbed,
                "toggle": rule.toggle,
                "root_xor": rule.root_xor,
                "section": rule.section,
                "blocks": dual.blocks,
                "prefixes": ["".join(map(str, p)) for p in dual.prefixes],
                "branches": dual.branches,
                "lifetimes": rows,
                "first_capped_word": immortal,
                "pumping_certificates": certs,
                "pumping_verified_m_lt_40": certs_ok,
            }
            print(key, "blocks", dual.blocks, "prefixes", duals[key]["prefixes"],
                  "capped", immortal, "certs", certs, certs_ok, flush=True)
            for r in rows:
                print("  ", r["length"], r["histogram"], r["longest_finite"], flush=True)
    result["duals"] = duals
    result["wall_seconds"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(result, indent=1) + "\n")
    print("wrote", OUT, result["wall_seconds"], "s")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Class (d): the pinned wall map on the binary signature as a delayed bit transducer.

Usage: uv run --offline --no-project -p 3.13 python -B signature.py [max_bits]

H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c(1-low(x))           (Rule 30)
H_c(x) = (x>>1) XOR (NOT x AND (x<<1)) XOR c(1-low(x))      (Rule 210)
Pins at centre-one phases: Rule 30 low(x_t) = 1 - c_(t+1); Rule 210 low(x_t) = c_(t+1).  The forced 001
schedule adds the pin low(x) = 0 at phase 0 (tp3-001-forced-phase, Theorem 1).

One step read least significant bit first is a transducer with one bit of delay: reading b_i (i >= 1)
emits y_(i-1) = b_i XOR f(b_(i-1), b_(i-2)) XOR [i = 1] c (1 - b_0), with f = OR (Rule 30) or
(NOT b_(i-1)) AND b_(i-2) (Rule 210), b_(-1) = 0; reading b_0 checks the pin.  A macro (three steps from
phase 0) is the cascade of three such layers; k macros cascade 3k layers, the rank comparing the input
with the output of layer 3.  Inputs are padded with zeros; the accepting state is all layers past their
first bit with zero memory, from which zero input emits zero output forever.

Running this file checks the cascade against direct iteration of H on every x < 2^max_bits for every
schedule, and writes signature-transducer.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

SCHEDULES = {
    # name: (rule, centre word, pins by phase)
    "rule30-011": (30, (0, 1, 1), {1: 0, 2: 1}),
    "rule30-001-forced": (30, (0, 0, 1), {0: 0, 2: 1}),
    "rule210-011": (210, (0, 1, 1), {1: 1, 2: 0}),
}


def h(rule, x, c):
    if rule == 30:
        return (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))
    return (x >> 1) ^ (~x & (x << 1)) ^ (c & (1 - (x & 1)))


def macro_direct(name, x, k=1):
    """Apply k phase-zero macros with pin checks; return the value after the first macro or None."""
    rule, word, pins = SCHEDULES[name]
    first = None
    for m in range(k):
        for t in range(3):
            if t in pins and (x & 1) != pins[t]:
                return None
            x = h(rule, x, word[t])
        if m == 0:
            first = x
    return first


def layer_step(rule, c, pin, state, b):
    """state = (phase, b1, b2) with phase 0 (nothing read), 1 (b_0 read), 2 (>= 2 bits read);
    b1 = previous bit, b2 = the one before.  Returns (new_state, emitted or None) or None if pin fails."""
    phase, b1, b2 = state
    if phase == 0:
        if pin is not None and b != pin:
            return None
        return (1, b, 0), None
    f = (b1 | b2) if rule == 30 else ((1 - b1) & b2)
    y = b ^ f
    if phase == 1:
        y ^= c & (1 - b1)
    return (2, b, b1), y


def cascade_step(rule, cs, pins, states, b):
    new = []
    sym = b
    for layer, st in enumerate(states):
        if sym is None:
            new.append(st)
            continue
        r = layer_step(rule, cs[layer], pins[layer], st, sym)
        if r is None:
            return None
        st2, sym = r
        new.append(st2)
    return tuple(new), sym


def layers_for(name, k):
    rule, word, pins = SCHEDULES[name]
    cs = tuple(word[t % 3] for t in range(3 * k))
    ps = tuple(pins.get(t % 3) for t in range(3 * k))
    return rule, cs, ps


def get_problem(dual_name: str, k: int):
    """RankProblem for sig-<schedule>: inputs are the bits of x, outputs the bits of the macro image."""
    import duals
    name = dual_name[len("sig-"):]
    rule, cs, ps = layers_for(name, k)
    nl = len(cs)
    start = tuple((0, 0, 0) for _ in range(nl))
    index = {start: 0}
    order = [start]
    edges = []
    i = 0
    while i < len(order):
        st = order[i]
        for b in (0, 1):
            r = cascade_step(rule, cs, ps, st, b)
            if r is None:
                continue
            st2, out = r
            # emitted letter: output of layer 3 only (deeper layers are lookahead)
            sym = b
            emitted = None
            tmp = st
            for layer in range(nl):
                rr = layer_step(rule, cs[layer], ps[layer], tmp[layer], sym) if sym is not None else None
                if sym is None:
                    break
                _, sym = rr
                if layer == 2:
                    emitted = sym
                    break
            if st2 not in index:
                index[st2] = len(order)
                order.append(st2)
            edges.append((i, b, () if emitted is None else (emitted,), index[st2]))
        i += 1
    zero = tuple((2, 0, 0) for _ in range(nl))
    accepting = {index[zero]} if zero in index else set()
    # trim to states that can reach the accepting state
    rev = {}
    for p, b, e, q in edges:
        rev.setdefault(q, []).append(p)
    live = set(accepting)
    stack = list(live)
    while stack:
        q = stack.pop()
        for p in rev.get(q, []):
            if p not in live:
                live.add(p)
                stack.append(p)
    keep = sorted(live)
    remap = {o: n for n, o in enumerate(keep)}
    edges = [(remap[p], b, e, remap[q]) for p, b, e, q in edges if p in live and q in live]
    return duals.RankProblem(f"sig-{name}/k{k}", 2, len(keep), edges, [((), remap[0])],
                             {remap[a] for a in accepting}, True, 0, [order[o] for o in keep])


def run_problem(prob, bits):
    """Follow the problem graph on an input bit list; return (final state, emitted bits) or None."""
    out = {}
    for p, b, e, q in prob.edges:
        out[(p, b)] = (e, q)
    p = prob.starts[0][1]
    em = []
    for b in bits:
        if (p, b) not in out:
            return None
        e, p = out[(p, b)]
        em.extend(e)
    return p, em


def crosscheck(max_bits: int) -> dict:
    report = {}
    for name in SCHEDULES:
        for k in (1, 2):
            prob = get_problem("sig-" + name, k)
            acc = next(iter(prob.accepting))
            n_ok = 0
            for x in range(1 << max_bits):
                bits = [(x >> j) & 1 for j in range(max_bits)] + [0] * (3 * 3 * k + 4)
                direct = macro_direct(name, x, k)
                r = run_problem(prob, bits)
                if direct is None:
                    assert r is None, (name, k, x)
                    continue
                assert r is not None, (name, k, x)
                p, em = r
                assert p == acc, (name, k, x, p)
                val = sum(b << j for j, b in enumerate(em))
                assert val == direct, (name, k, x, val, direct)
                n_ok += 1
            report[f"{name}/k{k}"] = {"states": prob.nstates, "edges": len(prob.edges), "accepted_inputs": n_ok}
    return report


def main() -> None:
    max_bits = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    rep = crosscheck(max_bits)
    rep = {"max_bits": max_bits, "mismatches": 0, "problems": rep}
    (HERE / "signature-transducer.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()

"""Minimal state count m(l) of the l-fold composite K_B^l (step 2a of SCOPE.md).

K_B is the output-driven Mealy machine of RESULTS-p3-itinerary-conjugacy.md
section 2, built for every rule p XOR g(q, r) from the rule table exactly as
p3_control_mealy.py does (state = canonical class of the emitted digit).  The
l-fold composite is a deterministic sequential transducer on base-four digit
strings; it is built by product with K_B, restricted to the reachable part,
and minimised by Moore partition refinement.  Recorded per l: reachable
product states before minimisation, m(l) after, the transient and period of
the zero-input path in the minimised machine (the states the actual query
visits), and wall time.  Stops when m(l) would exceed --max-states or the
time budget is spent.

Run: uv run --no-project python composite_transducer.py --max-states 1000000 --budget 1500
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RULES = {
    30: lambda q, r: q | r,
    90: lambda q, r: r,
    150: lambda q, r: q ^ r,
    210: lambda q, r: (1 - q) & r,
}


def digit_map(rule: int, e: int, d: int) -> int:
    """Low two bits of the state map y -> H(4y+e) at y = d (mod 4)."""
    g = RULES[rule]
    e0, e1 = e & 1, (e >> 1) & 1
    y0, y1 = d & 1, (d >> 1) & 1
    b0 = y0 ^ g(e1, e0)
    b1 = y1 ^ g(y0, e1)
    return b0 | (b1 << 1)


def signature(rule: int, e: int):
    g = RULES[rule]
    e0, e1 = e & 1, (e >> 1) & 1
    return (g(e1, e0), g(0, e1) ^ g(0, 0), g(1, e1) ^ g(1, 0))


class Mealy:
    def __init__(self, trans: np.ndarray, out: np.ndarray, start: int):
        self.trans = trans  # (m, 4) int64
        self.out = out  # (m, 4) int8
        self.start = start

    @property
    def m(self) -> int:
        return self.trans.shape[0]


def k_b(rule: int) -> Mealy:
    sigs = {e: signature(rule, e) for e in range(4)}
    canon = {e: min(f for f in range(4) if sigs[f] == sigs[e]) for e in range(4)}
    classes = sorted(set(canon.values()))
    index = {c: i for i, c in enumerate(classes)}
    m = len(classes)
    trans = np.zeros((m, 4), dtype=np.int64)
    out = np.zeros((m, 4), dtype=np.int8)
    for c in classes:
        for d in range(4):
            e = digit_map(rule, c, d)
            out[index[c], d] = e
            trans[index[c], d] = index[canon[e]]
    return Mealy(trans, out, index[canon[1]])


def compose(first: Mealy, second: Mealy) -> Mealy:
    """Machine computing second(first(x)); reachable part only."""
    k = second.m
    start = first.start * k + second.start
    visited = np.zeros(first.m * k, dtype=bool)
    visited[start] = True
    frontier = np.array([start], dtype=np.int64)
    order = [frontier]
    while frontier.size:
        s = frontier // k
        q = frontier % k
        nxt = []
        for d in range(4):
            e = first.out[s, d]
            s2 = first.trans[s, d]
            q2 = second.trans[q, e]
            nxt.append(s2 * k + q2)
        cand = np.unique(np.concatenate(nxt))
        cand = cand[~visited[cand]]
        visited[cand] = True
        frontier = cand
        if cand.size:
            order.append(cand)
    codes = np.concatenate(order)
    codes.sort()
    pos = np.full(first.m * k, -1, dtype=np.int64)
    pos[codes] = np.arange(codes.size)
    s = codes // k
    q = codes % k
    trans = np.zeros((codes.size, 4), dtype=np.int64)
    out = np.zeros((codes.size, 4), dtype=np.int8)
    for d in range(4):
        e = first.out[s, d]
        out[:, d] = second.out[q, e]
        trans[:, d] = pos[first.trans[s, d] * k + second.trans[q, e]]
    return Mealy(trans, out, int(pos[start]))


def minimise(M: Mealy) -> Mealy:
    m = M.m
    key = M.out.astype(np.int64) @ np.array([1, 4, 16, 64], dtype=np.int64)
    _, cls = np.unique(key, return_inverse=True)
    ncls = int(cls.max()) + 1
    while True:
        rows = np.empty((m, 5), dtype=np.int64)
        rows[:, 0] = cls
        for d in range(4):
            rows[:, d + 1] = cls[M.trans[:, d]]
        _, new = np.unique(rows, axis=0, return_inverse=True)
        new = new.reshape(-1)
        n2 = int(new.max()) + 1
        cls = new
        if n2 == ncls:
            break
        ncls = n2
    rep = np.zeros(ncls, dtype=np.int64)
    rep[cls] = np.arange(m)
    trans = cls[M.trans[rep]]
    out = M.out[rep]
    return Mealy(trans, out, int(cls[M.start]))


def zero_path(M: Mealy):
    seen = {}
    s = M.start
    k = 0
    while s not in seen:
        seen[s] = k
        s = int(M.trans[s, 0])
        k += 1
    mu = seen[s]
    return mu, k - mu


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-states", type=int, default=1_000_000)
    ap.add_argument("--budget", type=float, default=1500.0, help="seconds per rule")
    ap.add_argument("--rules", type=str, default="30,90,150,210")
    args = ap.parse_args()
    report = {}
    for rule in [int(r) for r in args.rules.split(",")]:
        K = k_b(rule)
        rows = []
        M = None
        t0 = time.time()
        l = 0
        while True:
            l += 1
            ts = time.time()
            P = K if M is None else compose(M, K)
            reach = P.m
            if reach > args.max_states:
                rows.append({"l": l, "reachable_product_states": reach, "m": None, "note": "over max-states before minimisation"})
                break
            Mn = minimise(P)
            mu, per = zero_path(Mn)
            rows.append({"l": l, "reachable_product_states": reach, "m": Mn.m, "zero_path_transient": mu, "zero_path_period": per,
                         "seconds": time.time() - ts})
            print(f"rule {rule} l={l} reach={reach} m={Mn.m} zero-path mu={mu} p={per} {time.time()-ts:.1f}s", flush=True)
            M = Mn
            if time.time() - t0 > args.budget or Mn.m * K.m > args.max_states:
                break
        ratios = [rows[i + 1]["m"] / rows[i]["m"] for i in range(len(rows) - 1) if rows[i]["m"] and rows[i + 1]["m"]]
        report[str(rule)] = {"k_b_states": K.m, "k_b_start": K.start,
                             "k_b_out": K.out.tolist(), "k_b_trans": K.trans.tolist(),
                             "rows": rows, "ratios_m": ratios, "wall_seconds": time.time() - t0}
    out = HERE / "composite_states.json"
    out.write_text(json.dumps(report, indent=1) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()

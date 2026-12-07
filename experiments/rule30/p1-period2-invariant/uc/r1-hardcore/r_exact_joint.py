#!/usr/bin/env python3
"""Exact joint run on the actual-right language R: RW restricted to R.

For every W in R_n, enumerated by the minimal-forbidden-factor automaton of
--exact-json (exact for n <= its max_length H, SAT-filtered above it), take the
H-forced continuation Q_n(W) (the vectorised kernel of hf_lang_survival.py,
gated against psi_kernel.psi) and per tail c:

    k_lang(W)   = first forced step at which W.Q leaves R
    k_E(W, c)   = first forced step at which the cut cell leaves c
    joint(W, c) = min(k_lang, k_E)                    (RW restricted to R)

The automaton decides membership of W.Q[:j] exactly while n + j <= H; every
longer word is decided by one CaDiCaL query on its complete right light cone
(r_exact_sat.Cone), so k_lang and joint are exact at every n whatever H is.
The automaton-only values (what hf_lang_survival.py reports, upper bounds) are
kept beside them as k_lang_L and joint_L.

Gates: |L_n| equals the JSON's counts for n <= H; joint_L at each n equals the
recorded Rexact30 lens log when --gate-log names it; the forcing kernel agrees
with psi_kernel.psi through n = --gate.

    uv run --no-project --with numpy --with python-sat python r_exact_joint.py \\
        --exact-json r_exact_language.json --min-n 13 --max-n 30 \\
        --gate-log hf_lang_survival_Rexact30_n13-40.log --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hf_lang_survival import CONE_FLAT, Dfa, build_columns, enumerate_prefixes, gate_kernel  # noqa: E402
from r_exact_sat import Cone  # noqa: E402


class Realizer:
    """One incremental solver per word length, built on first use."""

    def __init__(self) -> None:
        self.cones: dict[int, Cone] = {}
        self.calls = 0

    def realizable(self, bits: str) -> bool:
        cone = self.cones.get(len(bits))
        if cone is None:
            cone = self.cones[len(bits)] = Cone(len(bits))
        self.calls += 1
        return cone.realizable(bits)

    def close(self) -> None:
        for cone in self.cones.values():
            cone.close()
        self.cones.clear()


def forced_continuation(syms: np.ndarray, n: int, steps: int) -> tuple[np.ndarray, np.ndarray]:
    """Forced rho bits (N, steps) and the cut cell's low bit E (N, steps)."""
    N = syms.shape[0]
    col = build_columns(syms)
    bits = np.empty((N, steps), dtype=np.int8)
    E = np.empty((N, steps), dtype=np.int8)
    for j in range(steps):
        u = n + j
        zeros = (col == 0).sum(axis=1)
        high = (n + u + zeros) & 1
        e = np.where(high == 1, 2, 1).astype(np.int8)
        new = np.empty((N, n + u + 2), dtype=np.int8)
        new[:, 0] = e
        new[:, 1] = e ^ 3
        for i in range(2, n + u + 2):
            new[:, i] = CONE_FLAT[col[:, i - 2].astype(np.int16) * 4 + new[:, i - 1]]
        cell = new[:, n + u + 1]
        assert np.all(cell >> 1 == 1), "H-forcing failed to set the high bit"
        bits[:, j] = e == 1
        E[:, j] = cell & 1
        col = new[:, : n + u + 1]
    return bits, E


def first_index(mask: np.ndarray, default: int) -> np.ndarray:
    """Per row, the first column where mask is true, or default."""
    hit = mask.any(axis=1)
    first = mask.argmax(axis=1)
    return np.where(hit, first, default).astype(np.int32)


def automaton_k_lang(dfa: Dfa, states: np.ndarray, bits: np.ndarray, steps: int) -> np.ndarray:
    s = states.copy()
    dead = np.zeros(bits.shape, dtype=bool)
    for j in range(steps):
        s = dfa.delta[s, bits[:, j].astype(np.int32)]
        dead[:, j] = s == dfa.dead
        s = np.where(s == dfa.dead, 0, s)
    return first_index(dead, steps)


def exact_k_lang(words: list[str], bits: np.ndarray, k_lang_L: np.ndarray, n: int, H: int, realizer: Realizer) -> np.ndarray:
    """Refine the automaton value by SAT wherever W.Q[:j] is longer than H."""
    k = k_lang_L.copy()
    exact_below = H - n  # W.Q[:j] with j <= H - n is decided by the automaton
    for idx in np.nonzero(k_lang_L > exact_below)[0]:
        word = words[idx]
        forced = "".join(str(int(b)) for b in bits[idx])
        for j in range(max(1, exact_below + 1), int(k_lang_L[idx]) + 1):
            if not realizer.realizable(word + forced[:j]):
                k[idx] = j - 1
                break
    return k


def parse_gate_log(path: str) -> dict[int, tuple[int, int]]:
    table: dict[int, tuple[int, int]] = {}
    pattern = re.compile(r"^n=\s*(\d+) .*joint deepest c2=\s*(\d+) c3=\s*(\d+)")
    with open(path) as fh:
        for line in fh:
            hit = pattern.match(line)
            if hit:
                table[int(hit.group(1))] = (int(hit.group(2)), int(hit.group(3)))
    return table


def census(n: int, dfa: Dfa, H: int, realizer: Realizer, steps: int, nwit: int) -> dict:
    syms, states, words = enumerate_prefixes(dfa, n)
    N_L = len(words)
    if n > H:
        keep = np.array([realizer.realizable(w) for w in words], dtype=bool)
        syms, states = syms[keep], states[keep]
        words = [w for w, k in zip(words, keep) if k]
    N_R = len(words)
    bits, E = forced_continuation(syms, n, steps)
    k_lang_L = automaton_k_lang(dfa, states, bits, steps)
    k_lang = exact_k_lang(words, bits, k_lang_L, n, H, realizer)
    k_E = {2: first_index(E != 0, steps), 3: first_index(E != 1, steps)}
    out = {
        "n": n,
        "N_L": N_L,
        "N_R": N_R,
        "steps": steps,
        "lang_deepest_L": int(k_lang_L.max()),
        "lang_deepest": int(k_lang.max()),
        "full": int((k_lang >= steps).sum()),
        "tails": {},
    }
    for c in (2, 3):
        joint_L = np.minimum(k_lang_L, k_E[c])
        joint = np.minimum(k_lang, k_E[c])
        order = np.argsort(-joint, kind="stable")[:nwit]
        witnesses = [
            {
                "W": words[i],
                "forced": "".join(str(int(b)) for b in bits[i][: int(max(k_lang[i], k_E[c][i]))]),
                "k_lang": int(k_lang[i]),
                "k_E": int(k_E[c][i]),
                "joint": int(joint[i]),
            }
            for i in order
        ]
        out["tails"][str(c)] = {
            "E_deepest": int(k_E[c].max()),
            "joint_deepest_L": int(joint_L.max()),
            "joint_deepest": int(joint.max()),
            "joint_hist": {str(k): int(v) for k, v in sorted(Counter(int(x) for x in joint).items())},
            "half_scale": int((joint >= math.ceil(0.5 * n)).sum()),
            "witnesses": witnesses,
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exact-json", default=os.path.join(HERE, "r_exact_language.json"))
    ap.add_argument("--min-n", type=int, default=13)
    ap.add_argument("--max-n", type=int, default=30)
    ap.add_argument("--steps", default="n+2", help="'n+2', '2n+2' or an integer")
    ap.add_argument("--gate", type=int, default=9, help="psi_kernel.psi agreement through this n (0 to skip)")
    ap.add_argument("--gate-log", default="", help="hf_lang_survival log whose joint columns joint_L must reproduce")
    ap.add_argument("--nwit", type=int, default=3)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    with open(args.exact_json) as fh:
        data = json.load(fh)
    H = int(data["max_length"])
    counts = list(data["counts"])
    dfa = Dfa(list(data["forbidden"]))
    print(f"exact language: {len(data['forbidden'])} minimal forbidden factors through length H={H}")
    if args.gate:
        print(f"gate: {gate_kernel(args.gate)} binary prefixes agree with psi_kernel.psi through n={args.gate}")
    gate_log = parse_gate_log(args.gate_log) if args.gate_log else {}

    realizer = Realizer()
    rows = []
    failures = []
    known = {m + 1: c for m, c in enumerate(counts)}
    for n in range(args.min_n, args.max_n + 1):
        steps = 2 * n + 2 if args.steps == "2n+2" else n + 2 if args.steps == "n+2" else int(args.steps)
        t0 = time.time()
        calls0 = realizer.calls
        row = census(n, dfa, H, realizer, steps, args.nwit)
        if n <= H and row["N_L"] != counts[n - 1]:
            failures.append(f"n={n}: automaton count {row['N_L']} != recorded |R_n| {counts[n - 1]}")
        known[n] = row["N_R"]
        prev = known.get(n - 1)
        h = math.log2(row["N_R"] / prev) if prev else float("nan")
        row["h"] = h
        # Independence null: |R_n| sources, each forced step survives the
        # language with probability 2^(h-1) and the cut with 1/2, so the
        # survivor count 2^(log2|R_n| - (2-h) k) reaches one at this k.  The
        # lens's h n / (2 - h) is the same null under |L_n| = 2^(h n), which
        # holds for its finite-type supersets and not for R.
        row["null_joint"] = math.log2(row["N_R"]) / (2 - h) if prev else float("nan")
        row["null_lens"] = h * n / (2 - h) if prev else float("nan")
        row["sat_calls"] = realizer.calls - calls0
        row["seconds"] = round(time.time() - t0, 1)
        t2, t3 = row["tails"]["2"], row["tails"]["3"]
        gate_note = ""
        if n in gate_log:
            ok = (t2["joint_deepest_L"], t3["joint_deepest_L"]) == gate_log[n]
            gate_note = " gate=PASS" if ok else f" gate=FAIL(log {gate_log[n]})"
            if not ok:
                failures.append(f"n={n}: joint_L {(t2['joint_deepest_L'], t3['joint_deepest_L'])} != log {gate_log[n]}")
        print(
            f"n={n:2d} |L_n|={row['N_L']:6d} |R_n|={row['N_R']:6d} h={h:.3f} null={row['null_joint']:4.1f} (lens {row['null_lens']:3.1f}) | "
            f"LANG deepest L={row['lang_deepest_L']:2d} exact={row['lang_deepest']:2d} full={row['full']} | "
            f"E deepest c2={t2['E_deepest']:2d} c3={t3['E_deepest']:2d} | "
            f"joint c2 L={t2['joint_deepest_L']:2d} exact={t2['joint_deepest']:2d}  c3 L={t3['joint_deepest_L']:2d} exact={t3['joint_deepest']:2d} | "
            f"half-scale c2={t2['half_scale']} c3={t3['half_scale']} need={n + 2}  "
            f"({row['sat_calls']} sat, {row['seconds']}s){gate_note}"
        )
        for c in ("2", "3"):
            w = row["tails"][c]["witnesses"][0]
            print(f"    c={c} deepest: {w['W']}|{w['forced']}  k_lang={w['k_lang']} k_E={w['k_E']} joint={w['joint']}  hist={row['tails'][c]['joint_hist']}")
        sys.stdout.flush()
        rows.append(row)
    realizer.close()
    if args.out:
        with open(args.out, "w") as fh:
            json.dump({"exact_json": os.path.basename(args.exact_json), "H": H, "steps": args.steps, "rows": rows, "failures": failures}, fh, indent=1)
        print(f"wrote {args.out}")
    if failures:
        print("GATE FAILURES:\n  " + "\n  ".join(failures))
        sys.exit(2)


if __name__ == "__main__":
    main()

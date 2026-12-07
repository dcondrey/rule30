#!/usr/bin/env python3
"""Nerode residual counts S_m(p) of the pooled run language L_m(c) = {W : rho_c(W) >= m}.

Pre-registered in PREREGISTRATION-SOURCE-RESIDUALS.md.

  uv run --no-project python source_residuals.py PMAX Q OUT.json     (default 11 9)

One trie over all binary words of length <= PMAX + Q; per word and tail the run
capped at 3 (wide grammar, scale = word length). For each prefix length p the
signature of u is the membership vector over suffixes of length 1..Q; S_m(p) is
the number of distinct signatures, E(p) the number of distinct Endpoint states
at length p, and the hard-core control is the same count for the language
'uv has no 11'.  Exit 0 always; the kill is evaluated and printed per (m, c).
"""
import json
import os
import sys
import time
from itertools import product

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seam_history_inheritance as shi  # noqa: E402
from psi_kernel import Endpoint  # noqa: E402

MS = (1, 2, 3)
CS = (2, 3)


def main():
    pmax = int(sys.argv[1]) if len(sys.argv) > 1 else 11
    q = int(sys.argv[2]) if len(sys.argv) > 2 else 9
    out = sys.argv[3] if len(sys.argv) > 3 else None
    depth = pmax + q
    t0 = time.monotonic()
    # member[(c)][word] = rho capped at 3; states[p] = set of endpoint states at length p
    member = {c: {} for c in CS}
    states = {p: set() for p in range(4, pmax + 1)}
    hc = {}

    def rec(word, st):
        L = len(word)
        if L >= 1:
            for c in CS:
                r, _ = shi.run(st, word, L, c, "wide", 3)
                member[c][word] = r
            hc[word] = shi.in_grammar(word, "wide")
            if L in states:
                states[L].add((tuple(st.column), tuple(st.diagonal)))
        if L == depth:
            return
        for s in (1, 2):
            nxt = st.clone()
            nxt.append(s)
            rec(word + (s,), nxt)

    rec((), Endpoint())
    print(f"trie to depth {depth}: {sum(len(v) for v in member.values()) // 2} words, {time.monotonic() - t0:.1f}s", flush=True)

    suffixes = [v for ql in range(1, q + 1) for v in product((1, 2), repeat=ql)]
    rows = []
    print(" p      E(p)  hc-ctrl | " + " ".join(f"S_{m}(c={c})" for m in MS for c in CS))
    for p in range(4, pmax + 1):
        sig = {(m, c): set() for m in MS for c in CS}
        ctrl = set()
        for u in product((1, 2), repeat=p):
            for m in MS:
                for c in CS:
                    sig[(m, c)].add(bytes(1 if member[c][u + v] >= m else 0 for v in suffixes))
            ctrl.add(bytes(1 if hc[u + v] else 0 for v in suffixes))
        row = {"p": p, "E": len(states[p]), "control": len(ctrl),
               "S": {f"m{m}c{c}": len(sig[(m, c)]) for m in MS for c in CS}}
        rows.append(row)
        print(f"{p:2d}  {row['E']:8d}  {row['control']:7d} | " + " ".join(f"{row['S'][f'm{m}c{c}']:9d}" for m in MS for c in CS), flush=True)
    verdicts = {}
    for m in MS:
        for c in CS:
            key = f"m{m}c{c}"
            s = [r["S"][key] for r in rows]
            e = rows[-1]["E"]
            increasing = s[-1] > s[-2]
            doubled = s[-1] >= 2 * s[-4] if len(s) >= 4 else False
            tracks = s[-1] >= 0.25 * e
            fired = increasing and doubled and tracks
            verdicts[key] = {"increasing_at_pmax": increasing, "S_pmax_ge_2S_pmax-3": doubled,
                             "S_pmax_ge_quarter_E": tracks, "kill_REG": fired,
                             "ratio_S_over_E_at_pmax": round(s[-1] / e, 4)}
            print(f"m={m} c={c}: S = {s}; S/E at p={pmax} = {s[-1] / e:.3f}; "
                  f"{'KILL (REG-m): residuals track the state, no plateau' if fired else 'no kill'}")
    ctrl_ok = all(r["control"] <= 3 for r in rows)
    print(f"hard-core control <= 3 at every p: {ctrl_ok}")
    if out:
        with open(out, "w") as fh:
            json.dump({"script": os.path.basename(__file__), "pmax": pmax, "q": q, "rows": rows,
                       "verdicts": verdicts, "control_ok": ctrl_ok, "elapsed_s": round(time.monotonic() - t0, 1)}, fh, indent=1)
    print(f"elapsed {time.monotonic() - t0:.1f}s")


if __name__ == "__main__":
    main()

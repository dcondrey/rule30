#!/usr/bin/env python3
"""Seam = run inheritance: exact census of orphans for the RW seam descent.

Objects (RESULTS-DLP-ROTATED-WEDGE.md, RESULTS-RW-GUARDED-SEAM-DESCENT.md):
  scale n, tail c in {2,3}, source W in {1,2}^n, forced continuation Q_c(W),
  run rho_c(W) = number of leading forced rows whose cut cell P^n I(WQ)_u == c
  while the continuation stays admissible (hard-core incl. junction; the
  'narrow' grammar also forbids 22222 anywhere, as the seam report uses).
  seam(v, W) : P^(n-1) I(vW) == (c, c)   (the report's (SEAM) with k=1).
  Sh_c(S)    : S[1:] + Q_c(S)[:2]         (drop first source symbol, absorb two
                                            forced symbols), for rho_c(S) >= 2.
Claims checked here:
  (L1) rho_c(Sh_c(S)) == rho_c(S) - 2 whenever rho_c(S) >= 2      [uniform law]
  (L2) exists admissible v with seam(v, W') and W'[-3:] hard-core
         <=>  W' == Sh_c(S) for some admissible S with rho_c(S) >= 2 [uniform]
  census: at each scale, how many words at each run level are 'orphans'
         (no seam-passing prepend); by (L1) every W' with
         rho(W') > D_(n-1) - 2 is an orphan, D = deepest run.
"""
from __future__ import annotations

import sys
import time
from collections import defaultdict
from itertools import product
from pathlib import Path

REPO = str(Path(__file__).resolve().parent)
sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

from psi_kernel import Endpoint  # noqa: E402
from dyadic_periodicity_analyzer import inverse_cone_diagonal  # noqa: E402
from rank_zero_separator import peel_power  # noqa: E402


def wedge(endpoint, depth):
    return peel_power(inverse_cone_diagonal(tuple(endpoint)), depth)


def admissible(prev, s, grammar):
    """May symbol s follow the word prev (tuple) in this grammar?"""
    if s not in (1, 2):
        return False
    if prev and prev[-1] == 1 and s == 1:
        return False
    if grammar == "narrow" and s == 2 and len(prev) >= 4 and prev[-4:] == (2, 2, 2, 2):
        return False
    return True


def in_grammar(word, grammar):
    for i, s in enumerate(word):
        if not admissible(word[:i], s, grammar):
            return False
    return True


def sources(n, grammar):
    """Yield (W, Endpoint over W) through a trie so appends are shared."""
    def rec(word, state):
        if len(word) == n:
            yield word, state
            return
        for s in (1, 2):
            if grammar == "narrow" and not admissible(word, s, grammar):
                continue
            nxt = state.clone()
            nxt.append(s)
            yield from rec(word + (s,), nxt)
    yield from rec((), Endpoint())


def run(state, W, n, c, grammar, maxrows):
    """Return (rho, forced symbols of the run)."""
    st = state.clone()
    prev = tuple(W)
    rho = 0
    forced = []
    for _ in range(maxrows):
        hit = None
        for s in (1, 2):
            col, diag = st.peek(s)
            if diag[n] == c:
                hit = (s, col, diag)
                break
        if hit is None:
            break
        s, col, diag = hit
        if not admissible(prev, s, grammar):
            break
        rho += 1
        forced.append(s)
        prev = prev + (s,)
        st.column = col + [s]
        st.diagonal = diag
        st.length += 1
    return rho, tuple(forced)


def literal_seam(v, W, c):
    n = len(W)
    return wedge((v,) + tuple(W), n - 1) == (c, c)


def hard_core3(W):
    t = W[-3:]
    return all(not (a == b == 1) for a, b in zip(t, t[1:]))


def controls():
    # (a) four-guard witnesses from RESULTS-RW-GUARDED-SEAM-DESCENT.md section 3
    for n, r, c, Wtxt, Qtxt, cut_txt, seam_txt in (
        (3, 2, 3, "121", "2122122", "3333231", "31"),
        (7, 0, 2, "1222121", "222122122", "222213000", "33"),
    ):
        W = tuple(map(int, Wtxt)); Q = tuple(map(int, Qtxt))
        assert "".join(map(str, wedge(W + Q, n))) == cut_txt
        assert "".join(map(str, wedge((2,) + W, n - 1))) == seam_txt
        st = Endpoint()
        for s in W:
            st.append(s)
        rho, forced = run(st, W, n, c, "narrow", n + 4)
        assert rho == 4 and forced == Q[:4], (rho, forced)
        # the other prepend (v=1) creates 11 in the narrow grammar; in the wide
        # grammar report whether it seams
        print(f"control four-guard n={n} r={r} c={c} W={Wtxt}: cut {cut_txt} run={rho} "
              f"seam(v=2)={seam_txt} seam(v=1)={''.join(map(str, wedge((1,)+W, n-1)))}")
    # (b) deepest runs, wide grammar, against RESULTS-RW-LINEAR-SLACK.md section 3
    table = {7: (4, 4), 8: (3, 6), 9: (4, 8), 10: (5, 7), 11: (6, 7), 12: (9, 8)}
    for n, (d2, d3) in table.items():
        got = []
        for c in (2, 3):
            best = 0
            for W, st in sources(n, "wide"):
                rho, _ = run(st, W, n, c, "wide", n + 4)
                best = max(best, rho)
            got.append(best)
        assert tuple(got) == (d2, d3), (n, got, (d2, d3))
    print("control deepest wide n=7..12 matches RW-LINEAR-SLACK table:", table)


def census(n_max, grammar, c, equiv_max):
    prev = None  # dict W -> (rho, forced[:2]) at scale n-1
    rows = []
    for n in range(2, n_max + 1):
        cur = {}
        for W, st in sources(n, grammar):
            rho, forced = run(st, W, n, c, grammar, n + 4)
            cur[W] = (rho, forced[:2])
        D = max(r for r, _ in cur.values())
        if prev is None:
            prev = cur
            continue
        Dprev = max(r for r, _ in prev.values())
        parents = [(S, r, q) for S, (r, q) in prev.items() if r >= 2]
        children = defaultdict(list)
        for S, r, q in parents:
            children[S[1:] + q].append((S, r))
        # (L1) run law
        for child, plist in children.items():
            assert child in cur, (grammar, c, n, child)
            for S, r in plist:
                assert cur[child][0] == r - 2, (grammar, c, n, S, r, cur[child][0])
                COUNTS["L1_parent_child_pairs"] += 1
        collisions = len(parents) - len(children)
        # (L2) literal seam == inheritance, exhaustive at small n
        if n <= equiv_max:
            for W in cur:
                lit = False
                for v in (1, 2):
                    if grammar == "narrow" and not in_grammar((v,) + W, grammar):
                        continue
                    COUNTS["L2_literal_seam_evaluations"] += 1
                    if literal_seam(v, W, c):
                        lit = True
                        COUNTS["L2_literal_seams_found"] += 1
                assert (lit and hard_core3(W)) == (W in children), (grammar, c, n, W)
                COUNTS["L2_words_checked"] += 1
        # level table
        N = defaultdict(int); C = defaultdict(int)
        deep_orphan = None  # deepest orphan whose last three symbols are hard-core
        for W, (r, _) in cur.items():
            N[r] += 1
            if W in children:
                C[r] += 1
            elif hard_core3(W) and (deep_orphan is None or r > deep_orphan[1]):
                deep_orphan = (W, r)
        levels = " ".join(f"{L}:{C[L]}/{N[L]}" for L in sorted(N))
        # by (L1): every W with rho > Dprev-2 is an orphan
        assert all(W not in children for W, (r, _) in cur.items() if r > Dprev - 2)
        top = [W for W, (r, _) in cur.items() if r == D]
        top_orphans = sum(1 for W in top if W not in children)
        top_grammar = sum(1 for W in top if W not in children and not hard_core3(W))
        top_total = N[D]
        rows.append((n, D, Dprev, deep_orphan[1] if deep_orphan else -1, top_orphans, top_total,
                     collisions, levels, deep_orphan[0] if deep_orphan else None, top_grammar))
        prev = cur
    return rows


def complete_with_pull(W, c, grammar, n):
    """Extend the deepest orphan to full RW length with the grammar and the
    terminal pull 12a, keeping its run cells; return f or None."""
    st = Endpoint()
    for s in W:
        st.append(s)
    rho, forced = run(st, W, n, c, grammar, n + 4)
    base = tuple(W) + forced
    for r in (0, 1, 2):
        L = 2 * n + r + 2
        free = L - len(base)
        if free < 3:
            continue
        for tail in product((1, 2), repeat=free):
            if tail[-3:-1] != (1, 2):
                continue
            f = base + tail
            if not in_grammar(f[n:] if grammar == "wide" else f, grammar):
                continue
            if grammar == "wide" and not admissible(f[:n], f[n], grammar):
                continue
            cut = wedge(f, n)
            assert cut[:rho] == (c,) * rho and cut[rho] != c
            ok = all(
                not literal_seam(v, W, c)
                for v in (1, 2)
                if grammar == "wide" or in_grammar((v,) + tuple(W), grammar)
            )
            assert ok
            return f, r, rho, cut
    return None


COUNTS = defaultdict(int)


def main():
    t0 = time.monotonic()
    controls()
    n_max = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    for grammar in ("narrow", "wide"):
        for c in (2, 3):
            rows = census(n_max, grammar, c, equiv_max=10)
            print(f"\n=== grammar={grammar} c={c}   (L1),(L2) asserted; levels L:children/total ===")
            print(" n   D  Dprev  m*-1  top-orphans/top(grammar-only)  collisions   levels")
            for n, D, Dp, dor, topo, topt, coll, levels, W, topg in rows:
                print(f"{n:2d}  {D:2d}   {Dp:2d}    {dor:2d}    {topo:3d}/{topt:<3d}({topg:2d})      {coll:4d}      {levels}")
            # exhibit the deepest seam-orphan at every scale >= 4 as a full
            # RW-length word with the grammar and the terminal pull: the
            # four-guard shape with D_n guards
            for n, D, Dp, dor, topo, topt, coll, levels, W, topg in rows:
                if n < 4 or W is None:
                    continue
                res = complete_with_pull(W, c, grammar, n)
                assert res is not None, (grammar, c, n, W)
                f, r, rho, cut = res
                COUNTS["pull_completed_deepest_orphans"] += 1
                if n >= n_max - 2:
                    print(f"deepest orphan n={n} r={r} c={c} W={''.join(map(str,W))} "
                          f"f={''.join(map(str,f))} cut={''.join(map(str,cut))} "
                          f"leading-constant={rho} no seam-passing prepend")
    print("\ncounts:", dict(COUNTS))
    print(f"elapsed {time.monotonic()-t0:.1f}s")


if __name__ == "__main__":
    main()

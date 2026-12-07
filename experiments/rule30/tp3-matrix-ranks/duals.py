#!/usr/bin/env python3
"""Zero-tail duals as sequential transducers, their domain automata and product graphs.

Usage: uv run --offline --no-project -p 3.13 python -B duals.py [xcheck_len]

A dual is given by a three-bit Mealy machine (state q in 0..7; letter s maps q to
q' = h_s(q) and emits the section letter e), branch start states B_d and branch
prefixes P_d.  Branch d accepts u iff the run from B_d ends in state 0, and then
D(u) = P_d e_1 ... e_n.  At most one branch accepts because h_u is a permutation.

Running this file cross-checks the transducer form against the existing dual code
(period3_011_zero_tail_dual.zero_transition, tp3-001-forced-phase/dual_forced.step,
tp3-termination/tp3_dual.Dual) on every word through xcheck_len and writes
transducer.json.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULE30_DIR = HERE.parent
sys.path.insert(0, str(RULE30_DIR))
sys.path.insert(0, str(RULE30_DIR / "tp3-termination"))

Word = tuple[int, ...]


def generator_table(root_xor, section):
    """trans[s][q] = (q', e): the three-bit action of generator s and its section."""
    table = []
    for s in range(3):
        row = []
        for q in range(8):
            sym, out = s, 0
            for bit in range(3):
                old = (q >> bit) & 1
                out |= (old ^ root_xor[sym]) << bit
                sym = section[sym][old]
            row.append((out, sym))
        table.append(tuple(row))
    return tuple(table)


R30 = generator_table((0, 1, 1), ((0, 2), (2, 0), (2, 1)))
R210 = generator_table((0, 1, 0), ((0, 2), (2, 0), (1, 2)))


@dataclass(frozen=True)
class DualSpec:
    name: str
    trans: tuple
    blocks: tuple[int, ...]
    prefixes: tuple[Word, ...]

    def run(self, q: int, word: Word):
        out = []
        for s in word:
            q, e = self.trans[s][q]
            out.append(e)
        return q, tuple(out)

    def step(self, word: Word):
        found = None
        for d, b in enumerate(self.blocks):
            q, out = self.run(b, word)
            if q == 0:
                if found is not None:
                    raise AssertionError("two branches accept")
                found = (d, self.prefixes[d] + out)
        return found

    def lifetime(self, word: Word, cap: int = 100_000):
        n = 0
        while n < cap:
            nxt = self.step(word)
            if nxt is None:
                return n
            word = nxt[1]
            n += 1
        return None


D011 = DualSpec("rule30-011", R30, (0, 7), ((2, 0, 0), (2, 0, 2)))
DF001 = DualSpec("rule30-001-forced", R30, (4, 6), ((2, 2, 2), (2, 1, 2)))
D001_FOUR = DualSpec("rule30-001-four", R30, (4, 6, 3, 5),
                     ((2, 2, 2), (2, 1, 2), (2, 2, 1), (2, 1, 2)))
R210_011 = DualSpec("rule210-011", R210, (2, 3), ((1, 1, 1), (1, 1, 1)))


# ----------------------------------------------------------------------------- automata

@dataclass
class DFA:
    """Complete-on-defined-edges DFA over {0,1,2}; missing edge = reject forever."""
    start: int
    delta: list[dict[int, int]]
    accept: set[int]

    def run(self, word: Word):
        a = self.start
        for s in word:
            a = self.delta[a].get(s)
            if a is None:
                return None
        return a

    def accepts(self, word: Word) -> bool:
        a = self.run(word)
        return a is not None and a in self.accept


def determinize(nfa_start: frozenset, nfa_delta, nfa_accept) -> DFA:
    """Subset construction; nfa_delta(state, letter) -> iterable of states."""
    index = {nfa_start: 0}
    order = [nfa_start]
    delta: list[dict[int, int]] = []
    i = 0
    while i < len(order):
        cur = order[i]
        row = {}
        for s in range(3):
            nxt = frozenset(t for x in cur for t in nfa_delta(x, s))
            if not nxt:
                continue
            if nxt not in index:
                index[nxt] = len(order)
                order.append(nxt)
            row[s] = index[nxt]
        delta.append(row)
        i += 1
    accept = {index[S] for S in order if any(nfa_accept(x) for x in S)}
    return minimize(DFA(0, delta, accept))


def minimize(dfa: DFA) -> DFA:
    """Moore minimisation after trimming to co-reachable states."""
    n = len(dfa.delta)
    rev = [[] for _ in range(n)]
    for a in range(n):
        for s, b in dfa.delta[a].items():
            rev[b].append(a)
    live = set(dfa.accept)
    stack = list(live)
    while stack:
        b = stack.pop()
        for a in rev[b]:
            if a not in live:
                live.add(a)
                stack.append(a)
    if dfa.start not in live:
        return DFA(0, [{}], set())
    states = sorted(live)
    part = {a: (a in dfa.accept) for a in states}
    while True:
        sig = {a: (part[a], tuple(part.get(dfa.delta[a].get(s)) if dfa.delta[a].get(s) in live else None
                                  for s in range(3))) for a in states}
        ids = {}
        newpart = {a: ids.setdefault(sig[a], len(ids)) for a in states}
        if len(set(newpart.values())) == len(set(part.values())):
            part = newpart
            break
        part = newpart
    m = len(set(part.values()))
    delta = [dict() for _ in range(m)]
    for a in states:
        for s, b in dfa.delta[a].items():
            if b in live:
                delta[part[a]][s] = part[b]
    remap = {}
    order = [part[dfa.start]]
    remap[part[dfa.start]] = 0
    i = 0
    while i < len(order):
        c = order[i]
        for s in range(3):
            t = delta[c].get(s)
            if t is not None and t not in remap:
                remap[t] = len(order)
                order.append(t)
        i += 1
    newdelta = [{s: remap[t] for s, t in delta[c].items()} for c in order]
    accept = {remap[part[a]] for a in dfa.accept if a in live}
    return DFA(0, newdelta, accept)


def image_dfa(spec: DualSpec, domain: DFA | None = None) -> DFA:
    """Exact DFA of D(domain) (all words if domain is None)."""
    # NFA states: ('p', d, i) reading prefix position i of branch d; ('r', q, a)
    def nfa_delta(x, e):
        if x[0] == "p":
            _, d, i = x
            P = spec.prefixes[d]
            if P[i] != e:
                return ()
            if i + 1 < len(P):
                return (("p", d, i + 1),)
            a0 = domain.start if domain is not None else 0
            return (("r", spec.blocks[d], a0),)
        _, q, a = x
        out = []
        for s in range(3):
            q2, e2 = spec.trans[s][q]
            if e2 != e:
                continue
            if domain is not None:
                a2 = domain.delta[a].get(s)
                if a2 is None:
                    continue
            else:
                a2 = 0
            out.append(("r", q2, a2))
        return out

    def nfa_accept(x):
        if x[0] != "r":
            return False
        return x[1] == 0 and (domain is None or x[2] in domain.accept)

    start = frozenset(("p", d, 0) for d in range(len(spec.blocks)))
    return determinize(start, nfa_delta, nfa_accept)


def avoid_dfa(prefixes: tuple[Word, ...]) -> DFA:
    """L_P: words beginning with one of the prefixes and avoiding 01, 11, 220."""
    forbidden = ((0, 1), (1, 1), (2, 2, 0))

    def bad_suffix(w):
        return any(w[-len(f):] == f for f in forbidden if len(w) >= len(f))

    def nfa_delta(x, s):
        kind, w = x
        w2 = w + (s,)
        if kind == "p":
            if not any(P[:len(w2)] == w2 for P in prefixes):
                return ()
            if bad_suffix(w2):
                return ()
            if len(w2) == len(prefixes[0]):
                return (("l", w2[-2:]),)
            return (("p", w2),)
        if bad_suffix(w2):
            return ()
        return (("l", w2[-2:]),)

    return determinize(frozenset([("p", ())]), nfa_delta, lambda x: x[0] == "l")


# ----------------------------------------------------------------------------- product graph

@dataclass
class ProductGraph:
    """Trimmed product of k cascaded running actions with an input-domain DFA.

    A state is (q_1, ..., q_k, a).  An edge reads input s, emits e = output of layer 1.
    starts: list of (branch tuple, state); the first-step prefix is P_(d_1).
    accepting: states with all q_i = 0 and a accepting.
    """
    spec: DualSpec
    k: int
    states: list
    index: dict
    edges: list  # (src, s, e, dst)
    starts: list  # (branches, state_id)
    accepting: set = field(default_factory=set)


def composite_prefix(spec: DualSpec, branches) -> Word:
    """The first 3k letters of D^k(u) when the branches are d_1..d_k (independent of u)."""
    pre = ()
    for d in branches:
        _, sec = spec.run(spec.blocks[d], pre)
        pre = spec.prefixes[d] + sec
    return pre


def build_product(spec: DualSpec, domain: DFA, k: int = 1, emit_last: bool = False) -> ProductGraph:
    """emit_last=False: edges emit layer 1's letter (compare D(u) with u, lookahead k).
    emit_last=True: edges emit layer k's letter (compare D^k(u) with u)."""
    trans = spec.trans
    starts_raw = []
    for branches in product(range(len(spec.blocks)), repeat=k):
        # layer j starts at B_(d_j) run over the prefixes inserted by layers < j
        qs = []
        for j, d in enumerate(branches):
            q = spec.blocks[d]
            # layer j reads the output of layer j-1, which begins with P_(d_(j-1))
            # preceded by that layer's own reading of earlier prefixes.
            pre = ()
            for i in range(j):
                # output prefix of layer i: P_(d_i) followed by layer i's section of pre
                q_i_start = spec.blocks[branches[i]]
                _, sec = spec.run(q_i_start, pre)
                pre = spec.prefixes[branches[i]] + sec
            q, _ = spec.run(q, pre)
            qs.append(q)
        starts_raw.append((branches, tuple(qs) + (domain.start,)))

    def succ(state):
        *qs, a = state
        for s in range(3):
            a2 = domain.delta[a].get(s)
            if a2 is None:
                continue
            sym = s
            new = []
            e1 = None
            for q in qs:
                q2, sym = trans[sym][q]
                new.append(q2)
                if e1 is None:
                    e1 = sym
            yield s, (sym if emit_last else e1), tuple(new) + (a2,)

    seen = {}
    order = []
    stack = [st for _, st in starts_raw]
    for st in stack:
        if st not in seen:
            seen[st] = len(order)
            order.append(st)
    i = 0
    raw_edges = []
    while i < len(order):
        st = order[i]
        for s, e, nxt in succ(st):
            if nxt not in seen:
                seen[nxt] = len(order)
                order.append(nxt)
            raw_edges.append((seen[st], s, e, seen[nxt]))
        i += 1
    acc = {seen[st] for st in order if all(q == 0 for q in st[:-1]) and st[-1] in domain.accept}
    # co-reachability trim
    rev = [[] for _ in order]
    for (a, s, e, b) in raw_edges:
        rev[b].append(a)
    live = set(acc)
    stack = list(acc)
    while stack:
        b = stack.pop()
        for a in rev[b]:
            if a not in live:
                live.add(a)
                stack.append(a)
    keep = sorted(live)
    remap = {old: new for new, old in enumerate(keep)}
    states = [order[o] for o in keep]
    edges = [(remap[a], s, e, remap[b]) for (a, s, e, b) in raw_edges if a in live and b in live]
    starts = [(br, remap[seen[st]]) for br, st in starts_raw if seen[st] in live]
    return ProductGraph(spec, k, states, {st: i for i, st in enumerate(states)}, edges, starts,
                        {remap[a] for a in acc})


def get_spec(name: str) -> DualSpec:
    for spec in (D011, DF001, R210_011, D001_FOUR):
        if spec.name == name:
            return spec
    if name.startswith("control-"):
        import controls
        return controls.CONTROLS[name]
    raise SystemExit(f"unknown dual {name}")


def get_domain(spec, kind: str):
    if kind == "image":
        return image_dfa(spec)
    if kind == "image2":
        return image_dfa(spec, image_dfa(spec))
    if kind == "LP":
        return avoid_dfa(spec.prefixes)
    raise SystemExit(kind)





@dataclass
class RankProblem:
    """Input to the rank engines: a deterministic run graph on which the simulation conditions are imposed.

    edges (p, s, emit, p2): reading input letter s in state p goes to p2 and emits the word emit (length 0
    or 1).  starts (prefix, p0): the successor's output starts with prefix and the run starts in p0.
    accepting: states in which an accepted run may end.  zero_invariant: the rank must satisfy
    M(0) beta = beta (inputs and outputs are compared after padding by zeros)."""
    name: str
    alphabet: int
    nstates: int
    edges: list
    starts: list
    accepting: set
    zero_invariant: bool = False
    domain_states: int = 0
    state_keys: list = field(default_factory=list)
    domain: dict = field(default_factory=dict)

    def to_json(self):
        return {"name": self.name, "alphabet": self.alphabet, "nstates": self.nstates,
                "edges": [[p, s, list(e), q] for p, s, e, q in self.edges],
                "starts": [[list(P), p0] for P, p0 in self.starts], "accepting": sorted(self.accepting),
                "zero_invariant": self.zero_invariant, "state_keys": self.state_keys, "domain": self.domain}


def dual_problem(spec: DualSpec, domain: DFA, k: int, steps: bool = False) -> RankProblem:
    """steps=False: Phi(D u) <= Phi(u) - 1 whenever D^k(u) is defined; steps=True: Phi(D^k u) <= Phi(u) - 1."""
    g = build_product(spec, domain, k, emit_last=steps)
    starts = [((composite_prefix(spec, br) if steps else spec.prefixes[br[0]]), p0) for br, p0 in g.starts]
    return RankProblem(f"{spec.name}/k{k}{'/steps' if steps else ''}", 3, len(g.states),
                       [(p, s, (e,), q) for p, s, e, q in g.edges], starts, set(g.accepting), False,
                       len(domain.delta), [list(st) for st in g.states],
                       {"start": domain.start, "delta": [{str(s): b for s, b in row.items()} for row in domain.delta],
                        "accept": sorted(domain.accept)})


def get_problem(name: str, domain_kind: str, k: int, steps: bool = False) -> RankProblem:
    if name.startswith("sig-"):
        import signature
        return signature.get_problem(name, k)
    spec = get_spec(name)
    return dual_problem(spec, get_domain(spec, domain_kind), k, steps)


# ----------------------------------------------------------------------------- cross-checks

def crosscheck(max_len: int) -> dict:
    from period3_011_zero_tail_dual import zero_transition
    sys.path.insert(0, str(RULE30_DIR / "tp3-001-forced-phase"))
    sys.path.insert(0, str(RULE30_DIR / "tp3-001-dual"))
    import dual_forced
    import tp3_dual
    d210 = tp3_dual.Dual.build(tp3_dual.RULE210, (0, 1, 1))
    d30_001 = tp3_dual.Dual.build(tp3_dual.RULE30, (0, 0, 1))
    assert tuple(d30_001.blocks) == D001_FOUR.blocks and tuple(d30_001.prefixes) == D001_FOUR.prefixes
    assert tuple(d210.blocks) == R210_011.blocks and tuple(d210.prefixes) == R210_011.prefixes
    counts = {}
    for n in range(max_len + 1):
        c = 0
        for u in product(range(3), repeat=n):
            a = D011.step(u)
            b = zero_transition(u)
            assert a == b, ("011", u, a, b)
            a = DF001.step(u)
            b = dual_forced.step(u, dual_forced.BLOCK_F, dual_forced.PREFIX_F)
            # dual_forced.step scans the four blocks restricted to BLOCK_F
            assert a == b, ("001F", u, a, b)
            a = R210_011.step(u)
            b = d210.step(u)
            assert a == b, ("210", u, a, b)
            a = D001_FOUR.step(u)
            b = d30_001.step(u)
            assert a == b, ("001four", u, a, b)
            c += 1
        counts[n] = c
    return {"max_length": max_len, "words_per_length": counts, "mismatches": 0}


def emission_table(trans) -> dict:
    """Does the emitted letter depend only on the target state q'?"""
    by_target = {}
    for s in range(3):
        for q in range(8):
            q2, e = trans[s][q]
            by_target.setdefault(q2, set()).add(e)
    return {str(q2): sorted(v) for q2, v in sorted(by_target.items())}


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    report = {"crosscheck": crosscheck(n)}
    for spec in (D011, DF001, R210_011):
        lp = avoid_dfa(spec.prefixes)
        img = image_dfa(spec)
        img2 = image_dfa(spec, img)
        report[spec.name] = {
            "blocks": spec.blocks, "prefixes": spec.prefixes,
            "transducer": [[list(spec.trans[s][q]) for q in range(8)] for s in range(3)],
            "emission_by_target": emission_table(spec.trans),
            "image_dfa_states": len(img.delta), "image2_dfa_states": len(img2.delta),
            "LP_dfa_states": len(lp.delta),
        }
        for k in (1, 2):
            g = build_product(spec, img, k)
            report[spec.name][f"product_k{k}"] = {"states": len(g.states), "edges": len(g.edges),
                                                   "starts": len(g.starts)}
    (HERE / "transducer.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1)[:4000])


if __name__ == "__main__":
    main()

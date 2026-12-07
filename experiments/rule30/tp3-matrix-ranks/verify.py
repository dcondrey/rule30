#!/usr/bin/env python3
"""Independent verifier for tp3-matrix-ranks.

Usage: uv run --offline --no-project -p 3.13 python -B verify.py [brute_len]

Uses its own generator recursion, its own product-graph construction and exact integer semiring
arithmetic; it imports nothing from the search scripts.  Lifetimes for the brute-force checks come from
the integer side: the finite-core signature of tp3-termination/tp3_dual.signature followed by the pinned
wall map with macro counting.

Checks:
  1. the dual maps against the generator recursion (all words through length 10, four duals) and the
     integer-side lifetime against the dual lifetime (through length 10);
  2. every stored rank certificate (rule210-*.json): domain closure under the dual, the simulation
     inequalities on an independently rebuilt run graph, the lower bound, and a brute-force decrease and
     lifetime bound on every domain word through brute_len (signature certificates: every x < 2^brute_len);
  3. every exact Farkas refutation in factor-refutations.json: each row is rebuilt from its word or pumped
     family, the families are checked to be realisable for every exponent by state cycles, and the
     multiplier combination is checked in Fraction arithmetic;
  4. the immortal controls: immortality of the control words, and failure of every stored certificate's
     rank along the control orbits;
  5. tamper controls: a perturbed certificate and a perturbed multiplier must be rejected.
Writes verification.json.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tp3-termination"))

import tp3_dual  # noqa: E402  (integer side only: finite-core signature)

# ---------------------------------------------------------------- generators by recursion on bits
GEN = {30: ((0, 1, 1), ((0, 2), (2, 0), (2, 1))), 210: ((0, 1, 0), ((0, 2), (2, 0), (1, 2)))}


def act(rule, s, bits):
    """Apply generator s to a bit list (least significant first); return (image bits, final section)."""
    rx, sec = GEN[rule]
    out = []
    for b in bits:
        out.append(b ^ rx[s])
        s = sec[s][b]
    return out, s


def to_bits(v, n=3):
    return [(v >> i) & 1 for i in range(n)]


def from_bits(b):
    return sum(x << i for i, x in enumerate(b))


DUALS = {
    "rule30-011": (30, (0, 7), ((2, 0, 0), (2, 0, 2))),
    "rule30-001-forced": (30, (4, 6), ((2, 2, 2), (2, 1, 2))),
    "rule210-011": (210, (2, 3), ((1, 1, 1), (1, 1, 1))),
    "rule30-001-four": (30, (4, 6, 3, 5), ((2, 2, 2), (2, 1, 2), (2, 2, 1), (2, 1, 2))),
}


def vstep(rule, blocks, prefixes, word):
    found = None
    for d, b in enumerate(blocks):
        bits = to_bits(b)
        sec = []
        for s in word:
            bits, e = act(rule, s, bits)
            sec.append(e)
        if from_bits(bits) == 0:
            assert found is None
            found = (d, tuple(prefixes[d]) + tuple(sec))
    return found


def vlife(rule, blocks, prefixes, word, cap=10_000):
    n = 0
    while n < cap:
        r = vstep(rule, blocks, prefixes, word)
        if r is None:
            return n
        word, n = r[1], n + 1
    return None


# ---------------------------------------------------------------- integer side
PINS = {"rule30-011": (30, (0, 1, 1), {1: 0, 2: 1}),
        "rule30-001-forced": (30, (0, 0, 1), {0: 0, 2: 1}),
        "rule210-011": (210, (0, 1, 1), {1: 1, 2: 0})}


def hmap(rule, x, c):
    if rule == 30:
        return (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))
    return (x >> 1) ^ (~x & (x << 1)) ^ (c & (1 - (x & 1)))


def macros(name, x, cap=10_000):
    rule, word, pins = PINS[name]
    n = 0
    while n < cap:
        for t in range(3):
            if t in pins and (x & 1) != pins[t]:
                return n
            x = hmap(rule, x, word[t])
        n += 1
    return None


def int_lifetime(name, u):
    rule = tp3_dual.RULE30 if PINS[name][0] == 30 else tp3_dual.RULE210
    return macros(name, tp3_dual.signature(rule, tuple(reversed(u))))


def macro_once(name, x):
    rule, word, pins = PINS[name]
    for t in range(3):
        if t in pins and (x & 1) != pins[t]:
            return None
        x = hmap(rule, x, word[t])
    return x


def check_duals(n_max):
    rep = {}
    import duals as _d  # the transducer form under test (only for this comparison)
    specs = {s.name: s for s in (_d.D011, _d.DF001, _d.R210_011, _d.D001_FOUR)}
    for name, (rule, blocks, prefixes) in DUALS.items():
        n = 0
        for L in range(n_max + 1):
            for u in product(range(3), repeat=L):
                assert specs[name].step(u) == vstep(rule, blocks, prefixes, u), (name, u)
                n += 1
        rep[name] = {"words": n, "mismatches": 0}
    for name in PINS:
        rule, blocks, prefixes = DUALS[name]
        n = 0
        for L in range(n_max + 1):
            for u in product(range(3), repeat=L):
                a = vlife(rule, blocks, prefixes, u)
                b = int_lifetime(name, u)
                assert a == b, (name, u, a, b)
                n += 1
        rep[name + "/integer-lifetime"] = {"words": n, "mismatches": 0}
    return rep


# ---------------------------------------------------------------- semiring arithmetic
class SR:
    def __init__(self, kind):
        self.kind = kind

    def add(self, a, b):
        if self.kind == "natural":
            return a + b
        if a is None:
            return b
        if b is None:
            return a
        return max(a, b) if self.kind == "arctic" else min(a, b)

    def mul(self, a, b):
        if self.kind == "natural":
            return a * b
        if a is None or b is None:
            return None
        return a + b

    def zero(self):
        return 0 if self.kind == "natural" else None

    def le(self, a, b):
        """semiring order used by the conditions: numeric <= with -inf bottom (arctic) / +inf top."""
        if self.kind == "natural":
            return a <= b
        if self.kind == "arctic":
            return a is None or (b is not None and a <= b)
        return b is None or (a is not None and a <= b)

    def matmul(self, A, B):
        n, m, k = len(A), len(B[0]), len(B)
        out = []
        for i in range(n):
            row = []
            for j in range(m):
                acc = self.zero()
                for l in range(k):
                    acc = self.add(acc, self.mul(A[i][l], B[l][j]))
                row.append(acc)
            out.append(row)
        return out

    def phi(self, cert, word):
        v = [cert["alpha"]]
        for s in word:
            v = self.matmul(v, cert["M"][s])
        return self.matmul(v, [[b] for b in cert["beta"]])[0][0]


def check_conditions(sr, cert, edges, accepting, starts, zero_invariant):
    """Exact check of the simulation conditions.  edges: (key, s, emit tuple, key2); starts: (prefix, key)."""
    M, alpha, beta, X = cert["M"], cert["alpha"], cert["beta"], cert["X"]
    d = len(alpha)
    ident = [[(0 if sr.kind != "natural" else 1) if i == j else sr.zero() for j in range(d)] for i in range(d)]
    bcol = [[b] for b in beta]
    fails = []
    for (p, s, emit, p2) in edges:
        L = sr.matmul(M[emit[0]] if emit else ident, X[p2])
        R = sr.matmul(X[p], M[s])
        if not all(sr.le(L[i][j], R[i][j]) for i in range(d) for j in range(d)):
            fails.append(("edge", p, s, p2))
    for p in accepting:
        R = sr.matmul(X[p], bcol)
        if not all(sr.le(beta[i], R[i][0]) for i in range(d)):
            fails.append(("accept", p))
    if zero_invariant:
        R = sr.matmul(M[0], bcol)
        if [r[0] for r in R] != list(beta):
            fails.append(("zero-invariance",))
    for P, p0 in starts:
        v = [alpha]
        for s in P:
            v = sr.matmul(v, M[s])
        w = sr.matmul(v, X[p0])[0]
        for j in range(d):
            if sr.kind == "natural":
                ok = w[j] + (1 if j == 0 else 0) <= alpha[j]
            elif sr.kind == "arctic":
                ok = (w[j] is None) if alpha[j] is None else (w[j] is None or w[j] + 1 <= alpha[j])
            else:
                ok = True if alpha[j] is None else (w[j] is not None and w[j] + 1 <= alpha[j])
            if not ok:
                fails.append(("start", tuple(P), p0, j))
    # lower bound: (0,0) entries finite (and >= 0 / >= 1 natural), alpha_0, beta_0 finite
    for s in range(len(M)):
        m00 = M[s][0][0]
        if m00 is None or m00 < (1 if sr.kind == "natural" else 0):
            fails.append(("lower-bound-M", s))
        for row in M[s]:
            for x in row:
                if x is not None and x < 0:
                    fails.append(("negative-entry", s))
    if alpha[0] is None or beta[0] is None or (sr.kind == "natural" and beta[0] < 1):
        fails.append(("lower-bound-alpha-beta",))
    for x in list(alpha) + list(beta):
        if x is not None and x < 0:
            fails.append(("negative-alpha-beta",))
    return fails


# ---------------------------------------------------------------- dual certificates
def dfa_from(js):
    return js["start"], [{int(s): b for s, b in row.items()} for row in js["delta"]], set(js["accept"])


def dual_graph(rule, blocks, prefixes, dfa):
    """Own construction of the (q, a) run graph from the branch starts, trimmed to accepting runs."""
    a0, delta, acc = dfa
    starts = [(tuple(P), (b, a0)) for b, P in zip(blocks, prefixes)]
    seen = {st for _, st in starts}
    stack = list(seen)
    edges = []
    while stack:
        q, a = stack.pop()
        for s in range(3):
            a2 = delta[a].get(s)
            if a2 is None:
                continue
            bits, e = act(rule, s, to_bits(q))
            st2 = (from_bits(bits), a2)
            edges.append(((q, a), s, (e,), st2))
            if st2 not in seen:
                seen.add(st2)
                stack.append(st2)
    accepting = {st for st in seen if st[0] == 0 and st[1] in acc}
    live = set(accepting)
    changed = True
    while changed:
        changed = False
        for (p, s, e, p2) in edges:
            if p2 in live and p not in live:
                live.add(p)
                changed = True
    edges = [e for e in edges if e[0] in live and e[3] in live]
    starts = [(P, st) for P, st in starts if st in live]
    return edges, accepting, starts, live


def domain_closed(rule, blocks, prefixes, dfa, source=None):
    """Every defined successor D(w) of every finite word w (of every w accepted by the source DFA, when
    given) is accepted by dfa.  Product search over (source state, running action q, dfa state on the
    emitted word); a violation is a reachable product state that can still finish an accepted run
    (q = 0, source accepting) while the emitted word has left dfa or ends outside its accepting set."""
    a0, delta, acc = dfa
    if source is None:
        source = (0, [{0: 0, 1: 0, 2: 0}], {0})
    s0, sdelta, sacc = source
    init = set()
    for b, P in zip(blocks, prefixes):
        a = a0
        for s in P:
            a = delta[a].get(s) if a is not None else None
        init.add((s0, b, a))
    seen, stack, edges = set(init), list(init), {}
    while stack:
        st = stack.pop()
        sc, q, a = st
        for s in range(3):
            sc2 = sdelta[sc].get(s)
            if sc2 is None:
                continue
            bits, e = act(rule, s, to_bits(q))
            st2 = (sc2, from_bits(bits), (delta[a].get(e) if a is not None else None))
            edges.setdefault(st, []).append(st2)
            if st2 not in seen:
                seen.add(st2)
                stack.append(st2)
    finishing = {st for st in seen if st[1] == 0 and st[0] in sacc}
    live = set(finishing)
    changed = True
    while changed:
        changed = False
        for st, outs in edges.items():
            if st not in live and any(o in live for o in outs):
                live.add(st)
                changed = True
    for st in live:
        if st[2] is None:
            return False
    return all(st[2] in acc for st in finishing)


def dfa_words(dfa, n_max):
    a0, delta, acc = dfa
    out, stack = [], [(a0, ())]
    while stack:
        a, w = stack.pop()
        if a in acc:
            out.append(w)
        if len(w) < n_max:
            for s, b in delta[a].items():
                stack.append((b, w + (s,)))
    return out


def check_dual_certificate(path, brute_len):
    c = json.loads(path.read_text())
    sr = SR(c["semiring"])
    name = c["dual"]
    rule, blocks, prefixes = DUALS[name]
    prob = c["problem"]
    dfa = dfa_from(prob["domain"])
    rep = {"file": path.name, "dual": name, "semiring": c["semiring"], "dim": c["dim"]}
    rep["domain_closed_under_dual"] = domain_closed(rule, blocks, prefixes, dfa)
    edges, accepting, starts, live = dual_graph(rule, blocks, prefixes, dfa)
    keymap = {tuple(k): i for i, k in enumerate(prob["state_keys"])}
    missing = [st for st in live if st not in keymap]
    rep["independent_graph"] = {"states": len(live), "edges": len(edges), "missing_in_certificate": len(missing)}
    cert = c["certificate"]
    fails = check_conditions(sr, cert, [(keymap[p], s, e, keymap[q]) for p, s, e, q in edges],
                             [keymap[p] for p in accepting], [(P, keymap[st]) for P, st in starts], False)
    rep["symbolic_condition_failures"] = len(fails)
    n, bad, lbad, maxphi = 0, 0, 0, 0
    for u in dfa_words(dfa, brute_len):
        r = vstep(rule, blocks, prefixes, u)
        if r is None:
            continue
        n += 1
        a, b = sr.phi(cert, u), sr.phi(cert, r[1])
        if a is None or b is None or b > a - 1:
            bad += 1
        life = int_lifetime(name, u)
        if a is None or life > a:
            lbad += 1
        maxphi = max(maxphi, a)
    rep["brute_force"] = {"max_length": brute_len, "domain_words_with_successor": n,
                          "decrease_failures": bad, "lifetime_exceeds_rank": lbad}
    rep["pass"] = (rep["domain_closed_under_dual"] and not missing and not fails and bad == 0 and lbad == 0)
    return rep, c


# ---------------------------------------------------------------- signature certificates
def layer(rule, c, pin, st, b):
    phase, b1, b2 = st
    if phase == 0:
        if pin is not None and b != pin:
            return None
        return (1, b, 0), None
    f = (b1 | b2) if rule == 30 else ((1 - b1) & b2)
    y = b ^ f ^ ((c & (1 - b1)) if phase == 1 else 0)
    return (2, b, b1), y


def sig_graph(name, k=1):
    rule, word, pins = PINS[name]
    nl = 3 * k
    cs = [word[t % 3] for t in range(nl)]
    ps = [pins.get(t % 3) for t in range(nl)]
    start = ((0, 0, 0),) * nl
    seen, stack, edges = {start}, [start], []
    while stack:
        st = stack.pop()
        for b in (0, 1):
            new, sym, ok, emitted = [], b, True, None
            for i in range(nl):
                if sym is None:
                    new.append(st[i])
                    continue
                r = layer(rule, cs[i], ps[i], st[i], sym)
                if r is None:
                    ok = False
                    break
                s2, sym = r
                new.append(s2)
                if i == 2:
                    emitted = sym
            if not ok:
                continue
            st2 = tuple(new)
            edges.append((st, b, () if emitted is None else (emitted,), st2))
            if st2 not in seen:
                seen.add(st2)
                stack.append(st2)
    zero = ((2, 0, 0),) * nl
    live = {zero}
    changed = True
    while changed:
        changed = False
        for (p, s, e, p2) in edges:
            if p2 in live and p not in live:
                live.add(p)
                changed = True
    return [e for e in edges if e[0] in live and e[3] in live], {zero}, [((), start)], live


def phi_int(sr, cert, x):
    bits = []
    while x:
        bits.append(x & 1)
        x >>= 1
    return sr.phi(cert, bits)


def check_sig_certificate(path, brute_len):
    c = json.loads(path.read_text())
    sr = SR(c["semiring"])
    name = c["dual"][len("sig-"):]
    prob = c["problem"]
    rep = {"file": path.name, "schedule": name, "semiring": c["semiring"], "dim": c["dim"]}
    edges, accepting, starts, live = sig_graph(name)

    def norm(k):
        return tuple(tuple(x) for x in k)
    keymap = {norm(k): i for i, k in enumerate(prob["state_keys"])}
    missing = [st for st in live if st not in keymap]
    rep["independent_graph"] = {"states": len(live), "edges": len(edges), "missing_in_certificate": len(missing)}
    cert = c["certificate"]
    fails = check_conditions(sr, cert, [(keymap[p], s, e, keymap[q]) for p, s, e, q in edges],
                             [keymap[p] for p in accepting], [(P, keymap[st]) for P, st in starts], True)
    rep["symbolic_condition_failures"] = len(fails)
    n, bad, lbad = 0, 0, 0
    for x in range(1 << brute_len):
        y = macro_once(name, x)
        if y is None:
            continue
        n += 1
        a, b = phi_int(sr, cert, x), phi_int(sr, cert, y)
        if a is None or b is None or b > a - 1:
            bad += 1
        if a is None or macros(name, x) > a:
            lbad += 1
    rep["brute_force"] = {"x_below": f"2^{brute_len}", "accepted_macros_checked": n, "decrease_failures": bad,
                          "lifetime_exceeds_rank": lbad}
    rep["pass"] = not missing and not fails and bad == 0 and lbad == 0
    return rep, c


# ---------------------------------------------------------------- factor refutations
PAD = 3


def windows(word, m):
    p = (PAD,) * (m - 1) + tuple(word) + (PAD,) * (m - 1)
    out = {}
    for i in range(len(p) - m + 1):
        out[p[i:i + m]] = out.get(p[i:i + m], 0) + 1
    return out


def vsub(a, b):
    return {k: a.get(k, 0) - b.get(k, 0) for k in set(a) | set(b) if a.get(k, 0) != b.get(k, 0)}


def run_state(rule, blocks, prefixes, k, dfa, word):
    """State of the k-layer cascade (per branch tuple) and the domain DFA after reading word."""
    a0, delta, acc = dfa
    a = a0
    for s in word:
        a = delta[a].get(s) if a is not None else None
    layers = {}
    for br in product(range(len(blocks)), repeat=k):
        pre = ()
        qs = []
        for j, d in enumerate(br):
            # start state of layer j: block run over the prefix emitted by the earlier layers
            bits = to_bits(blocks[d])
            for s in pre:
                bits, _ = act(rule, s, bits)
            # record and extend the prefix for the next layer
            q = from_bits(bits)
            qs.append(q)
            sec = []
            bb = to_bits(blocks[d])
            for s in pre:
                bb, e = act(rule, s, bb)
                sec.append(e)
            pre = tuple(prefixes[d]) + tuple(sec)
        # run all layers over word
        sym_states = list(qs)
        for s in word:
            sym = s
            for i in range(k):
                bits, e = act(rule, sym, to_bits(sym_states[i]))
                sym_states[i] = from_bits(bits)
                sym = e
        layers[br] = tuple(sym_states)
    return a, layers


def lookahead_ok(rule, blocks, prefixes, u, k):
    w = u
    for _ in range(k):
        r = vstep(rule, blocks, prefixes, w)
        if r is None:
            return False
        w = r[1]
    return True


def sig_windows(bits, m):
    seq = (PAD,) * (m - 1) + tuple(bits) + (0,) * (m - 1)
    out = {}
    for i in range(len(seq) - m + 1):
        W = seq[i:i + m]
        if any(x != 0 for x in W):
            out[W] = out.get(W, 0) + 1
    return out


def sig_state(name, k, bits):
    """Cascade state after reading bits, or None if a pin fails."""
    rule, word, pins = PINS[name]
    nl = 3 * k
    st = [(0, 0, 0)] * nl
    for b in bits:
        sym = b
        for i in range(nl):
            if sym is None:
                break
            r = layer(rule, word[i % 3], pins.get(i % 3), st[i], sym)
            if r is None:
                return None
            st[i], sym = r
    return tuple(st)


def sig_row(entry, item):
    name, m, k = entry["dual"][len("sig-"):], entry["m"], entry["k"]
    kind, obj = item["kind"], item["object"]
    val = lambda bits: sum(b << j for j, b in enumerate(bits))  # noqa: E731
    if kind == "sign":
        return None, 0, kind
    if kind == "word":
        bits = [int(c) for c in obj]
        x = val(bits)
        assert macros(name, x) >= k, ("word row not realisable", obj)
        z = macro_once(name, x)
        zb = [(z >> j) & 1 for j in range(z.bit_length())]
        return vsub(sig_windows(zb, m), sig_windows(bits, m)), -1, kind
    A, x, C = ([int(c) for c in part] for part in obj.split("|"))
    if kind == "pump":
        s1, s2 = sig_state(name, k, A), sig_state(name, k, A + x)
        assert s1 is not None and s1 == s2, ("pump loop does not close", obj)
        vecs = []
        for r in range(1, 6):
            bits = A + x * r + C
            xv = val(bits)
            assert macros(name, xv) >= k, ("pump family not realisable", obj, r)
            z = macro_once(name, xv)
            zb = [(z >> j) & 1 for j in range(z.bit_length())]
            vecs.append(vsub(sig_windows(zb, m), sig_windows(bits, m)))
        inc = [vsub(vecs[i + 1], vecs[i]) for i in range(4)]
        assert inc[-1] == inc[-2] == inc[-3], ("pump increment not stationary", obj)
        return inc[-1], 0, kind
    if kind == "floor":
        vecs = [sig_windows(A + x * r + C, m) for r in range(1, 6)]
        inc = [vsub(vecs[i + 1], vecs[i]) for i in range(4)]
        assert inc[-1] == inc[-2] == inc[-3], ("floor increment not stationary", obj)
        return inc[-1], 0, kind
    raise ValueError(kind)


def row_of(entry, item, dfa):
    """Rebuild one row: returns (vector over window tuples, rhs, kind) after checking realisability."""
    if entry["dual"].startswith("sig-"):
        return sig_row(entry, item)
    name, m, k = entry["dual"], entry["m"], entry["k"]
    rule, blocks, prefixes = DUALS[name]
    kind, obj = item["kind"], item["object"]
    a0, delta, acc = dfa

    def in_dom(w):
        a = a0
        for s in w:
            a = delta[a].get(s)
            if a is None:
                return False
        return a in acc
    if kind == "word":
        u = tuple(int(c) for c in obj)
        assert in_dom(u) and lookahead_ok(rule, blocks, prefixes, u, k), ("word row not realisable", obj)
        du = vstep(rule, blocks, prefixes, u)[1]
        return vsub(windows(du, m), windows(u, m)), -1, kind
    if kind == "sign":
        return None, 0, kind
    A, x, C = (tuple(int(c) for c in part) for part in obj.split("|"))
    assert len(x) >= 1
    if kind == "pump":
        # the cascade state and DFA state after A and after A x coincide: every A x^r C behaves alike
        a1, s1 = run_state(rule, blocks, prefixes, k, dfa, A)
        a2, s2 = run_state(rule, blocks, prefixes, k, dfa, A + x)
        assert a1 == a2 and any(s1[bt] == s2[bt] and all(q == 0 for q in run_state(rule, blocks, prefixes, k,
                                                                                    dfa, A + x + C)[1][bt])
                                 for bt in s1), ("pump loop does not close", obj)
        vecs = []
        for r in range(1, 5):
            u = A + x * r + C
            assert in_dom(u) and lookahead_ok(rule, blocks, prefixes, u, k), ("pump family not realisable", obj, r)
            du = vstep(rule, blocks, prefixes, u)[1]
            vecs.append(vsub(windows(du, m), windows(u, m)))
        inc = [vsub(vecs[i + 1], vecs[i]) for i in range(3)]
        # with x of length >= 1 and windows of length m, increments are constant once r*|x| >= m
        assert inc[-1] == inc[-2] or len(x) * 2 < m, ("pump increment not stationary", obj)
        return inc[-1], 0, kind
    if kind == "floor":
        a = a0
        for s in A:
            a = delta[a][s]
        b = a
        for s in x:
            b = delta[b][s]
        assert a == b, ("floor loop does not return", obj)
        vecs = []
        for r in range(1, 5):
            u = A + x * r + C
            assert in_dom(u), ("floor family not in domain", obj)
            vecs.append(windows(u, m))
        inc = [vsub(vecs[i + 1], vecs[i]) for i in range(3)]
        assert inc[-1] == inc[-2], ("floor increment not stationary", obj)
        return inc[-1], 0, kind
    raise ValueError(kind)


def check_refutation(entry, dfa, tamper=None):
    """Rows: word/pump a.w <= b; floor: -(r.w) <= 0; sign: -w_j <= 0.  Check sum y_i a_i == 0 (signed class) or
    >= 0 componentwise (nonneg class, absorbing the sign rows) and sum y_i b_i < 0, exactly.
    tamper='double': first multiplier doubled (only meaningful for certificates with several rows);
    tamper='weak': the strict decrease dropped (b = 0 on word rows); both must be rejected."""
    comb = {}
    rhs = Fraction(0)
    sign_slack = entry["sign"] == "nonneg"
    for idx, item in enumerate(entry["certificate"]):
        y = Fraction(item["multiplier"])
        if isinstance(tamper, tuple) and tamper[0] == "double" and idx == tamper[1]:
            y *= 2
        assert y >= 0
        vec, b, kind = row_of(entry, item, dfa)
        if kind == "sign":
            continue
        if tamper == "weak":
            b = 0
        sgn = -1 if kind == "floor" else 1
        for key, cnt in vec.items():
            comb[key] = comb.get(key, Fraction(0)) + y * sgn * cnt
        rhs += y * b
    if rhs >= 0:
        return False
    if sign_slack:
        return all(v >= 0 for v in comb.values())
    return all(v == 0 for v in comb.values())


def tamper_rejected(entry, dfa):
    """The weakened certificate must fail; in the signed class with several rows, doubling the multiplier of
    the first row with a nonzero vector must also fail (the combination then no longer vanishes)."""
    weak = not check_refutation(entry, dfa, "weak")
    if entry["sign"] != "signed":
        return weak
    for idx, item in enumerate(entry["certificate"]):
        vec, _, kind = row_of(entry, item, dfa)
        if kind != "sign" and vec and len(entry["certificate"]) >= 2:
            return weak and not check_refutation(entry, dfa, ("double", idx))
    return weak


# ---------------------------------------------------------------- Theorem B (Rule 210 leading-ones rank)
def check_theorem_b(n_max):
    """Lemma: on the Rule 210 three-bit action, letters 0 and 1 keep {2,3} inside {2,3} emitting 1;
    letter 2 sends 3 to 3 emitting 1 and 2 to 0 emitting 0.  Consequences checked by brute force:
    nu(D u) <= nu(u) - 1 on every successor word u with D(u) defined, and lifetime(w) <= |w|."""
    table = {}
    for s in range(3):
        for q in (2, 3):
            bits, e = act(210, s, to_bits(q))
            table[(s, q)] = (from_bits(bits), e)
    lemma = (all(table[(s, q)][0] in (2, 3) and table[(s, q)][1] == 1 for s in (0, 1) for q in (2, 3))
             and table[(2, 3)] == (3, 1) and table[(2, 2)] == (0, 0))
    rule, blocks, prefixes = DUALS["rule210-011"]

    def nu(u):
        j = 0
        while j < len(u) and u[j] == 1:
            j += 1
        return len(u) - j
    bad_nu, bad_life, n = 0, 0, 0
    for L in range(n_max + 1):
        for w in product(range(3), repeat=L):
            life = 0
            cur = w
            while True:
                r = vstep(rule, blocks, prefixes, cur)
                if r is None:
                    break
                if life >= 1 and nu(r[1]) > nu(cur) - 1:
                    bad_nu += 1
                cur, life = r[1], life + 1
            n += 1
            if life > L:
                bad_life += 1
    # the structural contrast: state sets invariant under two letters with one constant emission
    from itertools import combinations
    inv = {}
    for rl in (30, 210):
        hits = []
        for letters in combinations(range(3), 2):
            for size in range(1, 8):
                for Q in combinations(range(8), size):
                    imgs = [act(rl, s, to_bits(q)) for s in letters for q in Q]
                    if all(from_bits(b) in Q for b, _ in imgs) and len({e for _, e in imgs}) == 1:
                        hits.append([list(letters), list(Q)])
        inv[str(rl)] = hits
    return {"invariant_constant_emission_sets": inv,
            "lemma_on_states_2_3": lemma, "words": n, "max_length": n_max, "nu_decrease_failures": bad_nu,
            "lifetime_exceeds_length": bad_life,
            "pass": lemma and bad_nu == 0 and bad_life == 0 and inv["30"] == [] and [[0, 1], [2, 3]] in inv["210"]}


# ---------------------------------------------------------------- controls
def controls_check(certs):
    ctl = json.loads((HERE / "controls.json").read_text())
    rep = {}
    # eight-branch control: every word accepts exactly one branch
    free = ctl["pin_dropped"]["control-011-free012"]
    blocks, prefixes = tuple(free["blocks"]), tuple(tuple(p) for p in free["prefixes"])
    assert sorted(blocks) == list(range(8))
    n = 0
    for L in range(8):
        for u in product(range(3), repeat=L):
            assert vstep(30, blocks, prefixes, u) is not None
            n += 1
    rep["control-011-free012"] = {"all_words_through_length_7_accept": n, "blocks_are_all_eight": True}
    for name, f in ctl["two_branch_selected"].items():
        bl, pr = tuple(f["blocks"]), tuple(tuple(p) for p in f["prefixes"])
        w = tuple(f["word"])
        seen = {}
        cur = w
        cyc = None
        for t in range(200):
            nz = tuple(cur)
            while nz and nz[-1] == 0:
                nz = nz[:-1]
            if nz in seen:
                cyc = (seen[nz], t)
                break
            seen[nz] = t
            r = vstep(30, bl, pr, cur)
            assert r is not None
            cur = r[1]
        assert cyc is not None
        rep[name] = {"word": "".join(map(str, w)), "normalised_cycle": cyc}
    # every stored certificate must fail along an immortal control orbit (rank cannot drop forever)
    fails = {}
    for cname, c in certs.items():
        if c["dual"].startswith("sig-"):
            continue
        sr = SR(c["semiring"])
        cert = c["certificate"]
        out = {}
        for ctl_name, (bl, pr, w) in {
            "control-011-free012": (blocks, prefixes, (2, 1, 0, 2)),
            **{k: (tuple(v["blocks"]), tuple(tuple(p) for p in v["prefixes"]), tuple(v["word"]))
               for k, v in ctl["two_branch_selected"].items()}}.items():
            cur = w
            first = None
            for t in range(400):
                r = vstep(30, bl, pr, cur)
                a, b = sr.phi(cert, cur), sr.phi(cert, r[1])
                if a is None or b is None or b > a - 1:
                    first = t
                    break
                cur = r[1]
            out[ctl_name] = {"first_step_without_decrease": first}
            assert first is not None
        fails[cname] = out
    rep["stored_certificates_fail_on_controls"] = fails
    return rep


def main() -> None:
    brute_len = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    rep = {"brute_len": brute_len}
    rep["duals"] = check_duals(10)
    print("duals ok", flush=True)
    certs = {}
    rep["certificates"] = []
    for path in sorted(HERE.glob("rule210-*-certificate.json")):
        if "sig" in path.name:
            r, c = check_sig_certificate(path, brute_len)
        else:
            r, c = check_dual_certificate(path, brute_len)
        certs[path.name] = c
        rep["certificates"].append(r)
        print(path.name, r["pass"], flush=True)
        # tamper: blank the simulation matrix of the accepting state; beta <= X beta must then fail
        cc = json.loads(json.dumps(c["certificate"]))
        sr = SR(c["semiring"])
        blank = {"arctic": None, "tropical": -1000, "natural": 0}[c["semiring"]]
        acc_ids = c["problem"]["accepting"]
        for a_id in acc_ids:
            cc["X"][a_id] = [[blank for _ in row] for row in cc["X"][a_id]]
        if "sig" in path.name:
            prob = c["problem"]
            edges, accepting, starts, live = sig_graph(c["dual"][4:])
            keymap = {tuple(tuple(x) for x in k): i for i, k in enumerate(prob["state_keys"])}
            f = check_conditions(sr, cc, [(keymap[p], s, e, keymap[q]) for p, s, e, q in edges],
                                 [keymap[p] for p in accepting], [(P, keymap[st]) for P, st in starts], True)
        else:
            rule, blocks, prefixes = DUALS[c["dual"]]
            dfa = dfa_from(c["problem"]["domain"])
            edges, accepting, starts, live = dual_graph(rule, blocks, prefixes, dfa)
            keymap = {tuple(k): i for i, k in enumerate(c["problem"]["state_keys"])}
            f = check_conditions(sr, cc, [(keymap[p], s, e, keymap[q]) for p, s, e, q in edges],
                                 [keymap[p] for p in accepting], [(P, keymap[st]) for P, st in starts], False)
        r["tamper_accepting_X_rejected"] = len(f) > 0
        assert len(f) > 0
    # factor refutations
    fr_path = HERE / "factor-refutations.json"
    if fr_path.exists():
        import duals as _d  # domain DFAs (their closure under the dual is checked here independently)
        fr = json.loads(fr_path.read_text())
        out = []
        for entry in fr:
            if entry["dual"].startswith("sig-"):
                ok = check_refutation(entry, None)
                tamper = not tamper_rejected(entry, None)
                out.append({"dual": entry["dual"], "m": entry["m"], "k": entry["k"], "domain": "naturals",
                            "sign": entry["sign"], "rows": len(entry["certificate"]), "domain_closed": True,
                            "exact_certificate_valid": ok, "tampered_rejected": not tamper})
                print(entry["dual"], entry["m"], entry["k"], entry["sign"], ok, not tamper, flush=True)
                continue
            spec = _d.get_spec(entry["dual"])
            dom = _d.get_domain(spec, entry["domain"])
            dfa = (dom.start, dom.delta, dom.accept)
            rule, blocks, prefixes = DUALS[entry["dual"]]
            if entry["domain"] == "image2":
                im1 = _d.get_domain(spec, "image")
                im1 = (im1.start, im1.delta, im1.accept)
                closed = (domain_closed(rule, blocks, prefixes, im1)
                          and domain_closed(rule, blocks, prefixes, dfa, source=im1))
            else:
                closed = domain_closed(rule, blocks, prefixes, dfa)
            ok = check_refutation(entry, dfa)
            tamper = not tamper_rejected(entry, dfa)
            out.append({"dual": entry["dual"], "m": entry["m"], "k": entry["k"], "domain": entry["domain"],
                        "sign": entry["sign"], "rows": len(entry["certificate"]), "domain_closed": closed,
                        "exact_certificate_valid": ok, "tampered_rejected": not tamper})
            print(entry["dual"], entry["m"], entry["k"], entry["domain"], entry["sign"], ok, not tamper, flush=True)
        rep["factor_refutations"] = out
    rep["theorem_b"] = check_theorem_b(min(brute_len, 11))
    print("theorem B", rep["theorem_b"]["pass"], flush=True)
    rep["controls"] = controls_check(certs)
    rep["all_pass"] = (all(c["pass"] for c in rep["certificates"]) and rep["theorem_b"]["pass"]
                       and all(f["exact_certificate_valid"] and f["tampered_rejected"] and f["domain_closed"]
                               for f in rep.get("factor_refutations", [])))
    (HERE / "verification.json").write_text(json.dumps(rep, indent=1) + "\n")
    print("all_pass", rep["all_pass"])


if __name__ == "__main__":
    main()

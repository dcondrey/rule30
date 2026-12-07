"""Shared helpers: necklaces, rule tables, catalog exclusions, a small CNF builder.

Not a script.  Rules are Wolfram numbers: f(l, c, r) = (rule >> (4l + 2c + r)) & 1.
Rules 30, 90 and 210 are left-permutive, f(l, c, r) = l XOR g(c, r) with g(c, r) = f(0, c, r).
"""
from __future__ import annotations


def f(rule, l, c, r):
    return (rule >> (4 * l + 2 * c + r)) & 1


def g(rule, c, r):
    return f(rule, 0, c, r)


def is_left_permutive(rule):
    return all(f(rule, 1, c, r) == 1 ^ f(rule, 0, c, r) for c in (0, 1) for r in (0, 1))


def canonical(w):
    """Least rotation of a binary string."""
    return min(w[i:] + w[:i] for i in range(len(w)))


def is_primitive(w):
    p = len(w)
    return all(w != w[d:] + w[:d] for d in range(1, p) if p % d == 0)


def necklaces(p):
    """Primitive binary necklaces of length p, each as its least rotation."""
    out = set()
    for x in range(1 << p):
        w = format(x, f"0{p}b")
        if is_primitive(w):
            out.add(canonical(w))
    return sorted(out)


def run_form(w):
    """(a, b) if the necklace is 1^a 0^b, else None."""
    c = canonical(w)
    a = c.count("1")
    b = len(c) - a
    return (a, b) if c == "0" * b + "1" * a else None


# Exclusions for every nonzero finite configuration, at every onset, as recorded in the catalog
# (data/research-metadata/rule30_research_db.jsonl).  Keyed by (a, b) for words 1^a 0^b.
EXCLUDED_RUN_WORDS = {}
for _b in (8, 9, 10):
    EXCLUDED_RUN_WORDS[(2, _b)] = "r30-dhs-residual-sieve-twentytwo-closed"
for _b in (10, 11):
    EXCLUDED_RUN_WORDS[(1, _b)] = "r30-dhs-residual-sieve-twentytwo-closed"
for _ab in ((1, 7), (4, 7), (8, 2)):
    EXCLUDED_RUN_WORDS[_ab] = "r30-dhs-refutation-sieve-fiftyeight-closed (solver-confirmed, not proof-checked)"
EXCLUDED_RUN_WORDS[(7, 1)] = "r30-dhs-01111111-excluded-cone-certificate"


def catalog_exclusion(w):
    """Catalog source excluding necklace w, or None when the catalog leaves it open."""
    if len(w) == 1:
        return "72eeb498d347f11a (period one)"
    rf = run_form(w)
    if rf is not None and rf in EXCLUDED_RUN_WORDS:
        return EXCLUDED_RUN_WORDS[rf]
    c = canonical(w)
    # every cyclic one-run of length >= 9 (r30-reset-mask-periodic-word-families, long-one-run class)
    runs = one_runs(c)
    if runs and min(runs) >= 9:
        return "r30-reset-mask-periodic-word-families (all one-runs >= 9)"
    zr = zero_runs(c)
    if zr and min(zr) >= 21 and runs:
        return "r30-uniform-21-wall-entry"
    return None


def _cyclic_runs(w, ch):
    p = len(w)
    if ch not in w:
        return []
    if all(x == ch for x in w):
        return [p]
    # rotate so the word starts just after a run boundary
    k = next(i for i in range(p) if w[i] != ch and w[(i + 1) % p] == ch)
    s = w[k + 1:] + w[:k + 1]
    runs, cur = [], 0
    for x in s:
        if x == ch:
            cur += 1
        elif cur:
            runs.append(cur)
            cur = 0
    if cur:
        runs.append(cur)
    return runs


def one_runs(w):
    return _cyclic_runs(w, "1")


def zero_runs(w):
    return _cyclic_runs(w, "0")


class CNF:
    """Truth-table encoder: one variable per cell, clauses from the eight rule rows."""

    def __init__(self):
        self.n = 0
        self.clauses = []
        self.true = self.new()
        self.clauses.append([self.true])

    def new(self):
        self.n += 1
        return self.n

    def const(self, b):
        return self.true if b else -self.true

    def gate3(self, rule, a, b, c):
        """New variable z = f_rule(a, b, c); a, b, c are literals."""
        z = self.new()
        for l in (0, 1):
            for m in (0, 1):
                for r in (0, 1):
                    out = f(rule, l, m, r)
                    lits = [(-a if l else a), (-b if m else b), (-c if r else c)]
                    self.clauses.append(lits + ([z] if out else [-z]))
        return z

    def xor_g(self, rule, x, cc, r):
        """New variable z = x XOR g_rule(cc, r) (left permutivity), encoded through the same table."""
        return self.gate3(rule, x, cc, r)

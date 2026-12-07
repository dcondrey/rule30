"""Bounded search for matrix interpretations proving the relative system wall0111_rule30.

A letter a is interpreted as an affine map x -> M_a x + v_a on N^d (natural) or on the arctic
semiring (max, +) with -inf.  A word is interpreted right to left as a composition.  A relative proof
by one interpretation needs [l] >= [r] for every weak rule and [l] > [r] for the strict rule, with
the strict decrease in the first coordinate of the constant part (natural: M_a[0][0] >= 1; arctic:
M_a[0][0] >= 0 i.e. finite, and absolute positivity).  This script asks z3 for such an interpretation
with dimension d and entries bounded by K.  UNSAT is a bounded non-existence statement only.

usage: interp_search.py natural|arctic D K TIMEOUT_S
"""

import json
import sys
import time

import z3

from wall_srs import build

STRICT, WEAK = build()
LETTERS = sorted({s for l, r in STRICT + WEAK for s in l + r})
NEG = None  # arctic -inf marker


def natural(d, k, timeout):
    bits = 20
    s = z3.Solver()
    s.set("timeout", timeout * 1000)
    M, V = {}, {}
    for a in LETTERS:
        M[a] = [[z3.BitVec(f"M_{a}_{i}_{j}", bits) for j in range(d)] for i in range(d)]
        V[a] = [z3.BitVec(f"v_{a}_{i}", bits) for i in range(d)]
        for row in M[a]:
            for e in row:
                s.add(z3.ULE(e, k))
        for e in V[a]:
            s.add(z3.ULE(e, k))
        s.add(z3.UGE(M[a][0][0], 1))

    def word(w):
        # identity affine map, then compose letters right to left: [a w](x) = M_a [w](x) + v_a
        A = [[z3.BitVecVal(int(i == j), bits) for j in range(d)] for i in range(d)]
        b = [z3.BitVecVal(0, bits) for _ in range(d)]
        for a in reversed(w):
            A = [[sum((M[a][i][t] * A[t][j] for t in range(d)), z3.BitVecVal(0, bits)) for j in range(d)] for i in range(d)]
            b = [sum((M[a][i][t] * b[t] for t in range(d)), z3.BitVecVal(0, bits)) + V[a][i] for i in range(d)]
        return A, b

    def geq(l, r, strict):
        (A1, b1), (A2, b2) = word(l), word(r)
        for i in range(d):
            for j in range(d):
                s.add(z3.UGE(A1[i][j], A2[i][j]))
            s.add(z3.UGE(b1[i], b2[i]))
        if strict:
            s.add(z3.UGT(b1[0], b2[0]))

    for l, r in WEAK:
        geq(l, r, False)
    for l, r in STRICT:
        geq(l, r, True)
    return s, M, V


def arctic(d, k, timeout):
    # entry = (fin, val); -inf when fin is false.  Values in [0, k].
    s = z3.Solver()
    s.set("timeout", timeout * 1000)
    M, V = {}, {}

    def ent(name):
        f, v = z3.Bool(name + "_f"), z3.Int(name + "_v")
        s.add(v >= 0, v <= k)
        return (f, v)

    for a in LETTERS:
        M[a] = [[ent(f"M_{a}_{i}_{j}") for j in range(d)] for i in range(d)]
        V[a] = [ent(f"v_{a}_{i}") for i in range(d)]
        s.add(M[a][0][0][0])  # absolute positivity: top-left finite

    def amax(xs):
        fin = z3.Or([x[0] for x in xs]) if xs else z3.BoolVal(False)
        fresh = z3.FreshInt("mx")
        for f, v in xs:
            s.add(z3.Implies(f, fresh >= v))
        s.add(z3.Implies(fin, z3.Or([z3.And(f, fresh == v) for f, v in xs])))
        s.add(z3.Implies(z3.Not(fin), fresh == 0))
        return (fin, fresh)

    def aplus(x, y):
        return (z3.And(x[0], y[0]), x[1] + y[1])

    def word(w):
        A = [[(z3.BoolVal(i == j), z3.IntVal(0)) for j in range(d)] for i in range(d)]
        b = [(z3.BoolVal(False), z3.IntVal(0)) for _ in range(d)]
        for a in reversed(w):
            A = [[amax([aplus(M[a][i][t], A[t][j]) for t in range(d)]) for j in range(d)] for i in range(d)]
            b = [amax([aplus(M[a][i][t], b[t]) for t in range(d)] + [V[a][i]]) for i in range(d)]
        return A, b

    def ge(x, y, strict):
        # x >= y in arctic order; strict: x > y or both -inf
        if strict:
            return z3.Or(z3.Not(y[0]), z3.And(x[0], x[1] > y[1]))
        return z3.Or(z3.Not(y[0]), z3.And(x[0], x[1] >= y[1]))

    for l, r in WEAK + STRICT:
        strict = (l, r) in STRICT
        (A1, b1), (A2, b2) = word(l), word(r)
        for i in range(d):
            for j in range(d):
                s.add(ge(A1[i][j], A2[i][j], strict))
            s.add(ge(b1[i], b2[i], strict))
    return s, M, V


def main():
    kind, d, k, timeout = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    t0 = time.time()
    s, M, V = (natural if kind == "natural" else arctic)(d, k, timeout)
    res = s.check()
    out = {"kind": kind, "dim": d, "max_entry": k, "result": str(res), "seconds": round(time.time() - t0, 1)}
    if res == z3.sat:
        m = s.model()
        out["model"] = {a: {"M": [[str(m.eval(e if kind == "natural" else e[1])) for e in row] for row in M[a]],
                            "v": [str(m.eval(e if kind == "natural" else e[1])) for e in V[a]]} for a in LETTERS}
    print(json.dumps(out))


if __name__ == "__main__":
    main()

"""Triangle signature for wall-trace sections.

For a prefix u of length n, the cells (t, j) with j + t <= n of the zero-wall diagram depend on u
alone. Signature: B_t = F^t(u)_(n-t), t = 0..n-1 (the hypotenuse), and, for t = 1..n with
B_(t-1) = 0, C_t = F^(t-1)(u)_(n-t) (the next diagonal in; cell 0 is the wall, 0).
Claim (refute-knot-theory.md, triangle theorem): g|_u = g|_v iff the signatures agree.

T1  partition check against the exact 2n-criterion oracle, all prefixes, n = 1..10.
T2  counts over all 2^n prefixes, n = 0..ALL.
T4  closure: prefixes with equal depth-n signatures have children with equal depth-(n+1)
    signatures (what T3's representative recursion relies on), all prefixes, n = 1..CLOS.
T3  counts by the class-representative recursion (g|_(ua) = (g|_u)|_a), n = 0..NMAX; must equal T2
    where both run.
Usage: uv run --no-project --with numpy python refute_knot-theory_triangle.py NMAX [ALL] [CLOS]
"""
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location(
    "rk", pathlib.Path(__file__).with_name("refute_knot-theory_recheck.py"))
rk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rk)


def tsig(u, n):
    rows, X = [], u
    for _ in range(n):
        rows.append(X)
        X = (X >> 1) ^ (X | (X << 1))

    def cell(t, j):
        return 0 if j <= 0 else (rows[t] >> (j - 1)) & 1

    B = tuple(cell(t, n - t) for t in range(n))
    C = tuple(-1 if B[t - 1] else cell(t - 1, n - t) for t in range(1, n + 1))
    return B, C


def t1(nmax=10):
    for n in range(1, nmax + 1):
        ex, tr = {}, {}
        for u in range(1 << n):
            ex.setdefault(rk.sig(u, n), set()).add(u)
            tr.setdefault(tsig(u, n), set()).add(u)
        same = sorted(map(sorted, ex.values())) == sorted(map(sorted, tr.values()))
        assert same, n
    print(f"T1 triangle partition == exact-criterion partition, all prefixes, n = 1..{nmax}: PASS",
          flush=True)


def t2(nall):
    out = [len({tsig(u, n) for u in range(1 << n)}) for n in range(nall + 1)]
    print(f"T2 all-prefix counts n=0..{nall}: {out}", flush=True)
    return out


def t4(nclos):
    for n in range(1, nclos + 1):
        rep = {}
        for u in range(1 << n):
            s = tsig(u, n)
            kids = (tsig(u, n + 1), tsig(u | (1 << n), n + 1))
            assert rep.setdefault(s, kids) == kids, (n, u)
    print(f"T4 equal signatures have equal children signatures, all prefixes, n = 1..{nclos}: PASS",
          flush=True)


def t3(nmax):
    reps, out = [0], [1]
    for n in range(1, nmax + 1):
        seen = {}
        for u in reps:
            for a in (0, 1):
                w = u | (a << (n - 1))
                seen.setdefault(tsig(w, n), w)
        reps = list(seen.values())
        out.append(len(reps))
        print(f"T3 n={n}: {len(reps)}", flush=True)
    print(f"T3 recursion counts n=0..{nmax}: {out}")
    print("T3 ratios: " + " ".join(f"{out[i] / out[i - 1]:.4f}" for i in range(1, len(out))))
    return out


if __name__ == "__main__":
    nmax = int(sys.argv[1])
    nall = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    nclos = int(sys.argv[3]) if len(sys.argv) > 3 else 14
    t1()
    t4(nclos)
    a = t2(nall)
    b = t3(nmax)
    assert a == b[:nall + 1], (a, b)
    known = [1, 2, 4, 7, 12, 21, 35, 60, 100, 168, 279, 465, 775, 1291, 2157]
    assert b[:len(known)] == known[:len(b)], b
    print(f"T2 == T3 on n <= {nall}, and both match the exact oracle counts through n = {min(len(b), len(known)) - 1}: PASS")

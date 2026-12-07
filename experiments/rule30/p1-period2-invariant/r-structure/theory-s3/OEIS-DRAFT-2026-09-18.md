# OEIS drafts, 2026-09-18 (not submitted)

Two candidate entries from `refute-knot-theory.md`. Both were absent from the OEIS on 2026-09-18
(term, window and first-difference searches). Submission is David's, through his OEIS account.
Each program below was run and reproduces the listed terms (sequence A through `n = 7`,
sequence B through `n = 14`); the larger terms of A come from the C oracle with every merge
verified table against table (`scripts/refute_knot-theory_verify_merges.log`).

Data for A through `n = 19` rest on the triangle theorem (`refute-knot-theory.md`, proved there and
checked against the direct criterion through `n = 14`). A faster program based on it would suit the
entry better than the direct one below, which is only practical to about `n = 8`.

## A. Distinct sections of the Rule 30 wall trace

```
%N Number of distinct maps y -> F^n(u y) over binary words u of length n, where F is elementary cellular automaton Rule 30 on the one-sided line with a fixed zero boundary cell.
%S 1,2,4,7,12,21,35,60,100,168,279,465,775,1291,2157,3605,6016,10017,16641,27659
%O 0,2
%C a(n) is also the number of distinct pairs (B, C) over u, where B_t = F^t(u)_(n-t) (t = 0..n-1) and C_t = F^(t-1)(u)_(n-t) recorded only where B_(t-1) = 0 (triangle theorem, see Links). This gives a(0)..a(19) from all 2^n words and a(20) = 45818, a(21) = 75742, a(22) = 125039 by recursion over class representatives. a(0)..a(13) were also computed directly from the 2n-cell criterion, with every merge verified.
%C Cells are x_1, x_2, ... with x_0 = 0 fixed; F updates x_j to x_{j+1} XOR (x_j OR x_{j-1}). The word u occupies cells 1..n and y is any binary sequence on cells n+1, n+2, ....
%C Equivalently, the number of distinct sections at depth n of the binary tree automorphism c(x) = (F^t(x)_1)_{t>=0} (the "wall trace"), which satisfies c o F = sigma o c, sigma the one-sided shift.
%C Two words give the same map iff F^n(u y) and F^n(v y) agree on cells 1..2n for every y in {0,1}^(2n).
%C a(n) >= n+1 for all n: the words 0^n and 0^(p-1) 1 0^(n-p), p = 1..n, give distinct maps, since the last 1 of F^n(u 0^oo) sits at (position of the last 1 of u) + n. Hence c is not a finite-state automorphism.
%C Ratios a(n)/a(n-1) fall from 1.671 (n = 15) to 1.651 (n = 22); exponential growth is conjectured, not proved.
%C a(n) >= (sequence B)(n), the number of distinct rows F^n(u), since distinct rows at y = 0 already give distinct maps.
%o (Python)
def a(n):
    m = (1 << 3*n) - 1
    def F(x): return ((x >> 1) ^ (x | (x << 1))) & m
    seen = set()
    for u in range(1 << n):
        t = []
        for y in range(1 << 2*n):
            x = (y << n) | u
            for _ in range(n): x = F(x)
            t.append(x & ((1 << 2*n) - 1))
        seen.add(tuple(t))
    return len(seen)
(Python) # faster, via the triangle theorem
def a(n):
    def sig(u):
        rows, x = [], u
        for _ in range(n):
            rows.append(x); x = (x >> 1) ^ (x | (x << 1))
        cell = lambda t, j: 0 if j <= 0 else (rows[t] >> (j-1)) & 1
        B = tuple(cell(t, n-t) for t in range(n))
        return B, tuple(-1 if B[t-1] else cell(t-1, n-t) for t in range(1, n+1))
    return len({sig(u) for u in range(1 << n)})
%Y Cf. A051023, A070950, A070952, A110240, (sequence B).
%K nonn,more
```

## B. Distinct rows reached by Rule 30 with a zero boundary

```
%N Number of distinct configurations F^n(u) over binary words u of length n, where F is elementary cellular automaton Rule 30 on the one-sided line with a fixed zero boundary cell and u is followed by zeros.
%S 1,2,4,6,11,17,28,47,80,130,205,343,571,935,1548
%O 0,2
%C Cells are x_1, x_2, ... with x_0 = 0 fixed; F updates x_j to x_{j+1} XOR (x_j OR x_{j-1}).
%C The outer edge of a finite configuration moves exactly one cell per step, so every F^n(u) with u nonzero has its last 1 at (last 1 of u) + n.
%C a(n) is a lower bound for (sequence A), the number of distinct maps y -> F^n(u y).
%o (Python)
def a(n):
    s = set()
    for u in range(1 << n):
        x = u
        for _ in range(n): x = (x >> 1) ^ (x | (x << 1))
        s.add(x)
    return len(s)
%Y Cf. A051023, A070950, A070952, (sequence A).
%K nonn
```

## Not a new entry

The number of finite rows of width L with exactly one finite preimage under F
(`1, 2, 2, 4, 8, 12, 20, 36, 60, 100, 172, 292, 492, 836, 1420, 2404, 4076`, L = 2..18,
`attempt-backward-tree.md` step 3) is |A078044|, g.f. `(1+x)/(1-x-2x^3)`, equal to
`A077949(n) + A077949(n-1)`. This is a candidate comment on A078044, not a new sequence.

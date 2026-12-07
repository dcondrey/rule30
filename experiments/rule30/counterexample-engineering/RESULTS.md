# Counterexample engineering for the singleton-tail statement

Date 2026-10-12. Scripts in this directory; every number below is reproduced by
the script named beside it (`uv run python <script>`). No record is attached
to this document.

## 0. Setting

Cells `x^t(i)`, `t >= 0`, `i` in `Z`, rule `x^{t+1}(i) = x^t(i-1) XOR (x^t(i) OR
x^t(i+1))`, written `F`. The singleton orbit is `x^0 = delta_0`, `x^t = F^t
delta_0`. Columns: `c_t = x^t(0)`, `l_t = x^t(-1)`, `rho_t = x^t(1)`, and
`a_m(t) = x^t(-m)` for `m >= -1` (so `a_{-1} = rho`, `a_0 = c`, `a_1 = l`).

## 1. Statement and negation

```
S:      for all p >= 1, for all T >= 0, there exists t >= T with c_{t+p} != c_t.
not S:  there exist p >= 1 and T >= 0 such that for all t >= T, c_{t+p} = c_t.
```

A witness is a pair `(p, T)`; the tail word is `w = c_T ... c_{T+p-1}`. If
`(p, T)` is a witness so is `(p, T')` for every `T' >= T` and `(kp, T)` for
every `k >= 1`; `T` cannot be decreased and `p` cannot be decreased below the
least period of the tail. Normalisation used below: `p` least, so `w` is
primitive, and the onset phase of `w` chosen freely by raising `T`.

## 2. Representations

R0 (witness pair). `(p, T)` against the fixed sequence `c`. Not constructible:
`c` is unknown beyond computed depth, and the computed prefix excludes every
witness with `T + p <= 8,388,564` (subword count at depth `2^23`, recorded in
the repository).

R1 (tail row). `y := x^T`. Then `not S` holds iff for some `T, p` the trace
`Tr(y)_k := (F^k y)(0)` satisfies `Tr(y)_{k+p} = Tr(y)_k` for all `k >= 0`. By
Lemma E, `y` is a finite row with support exactly `[-T, T]`, `y(-T) = y(T) =
1`. Relaxation R1': `y` any nonzero finite row with support `[-N, M]`. Every
witness is an instance of R1' with `N = M = T`, so an obstruction proved for
R1' is universal; a solution of R1' is a counterexample only if `y` is an
iterate of `delta_0`.

R2 (two columns and a right row). Left permutivity inverts the rule: `x^t(i-1)
= x^{t+1}(i) XOR (x^t(i) OR x^t(i+1))`, i.e.

```
(Lambda)   a_{m+1}(t) = a_m(t+1) XOR (a_m(t) OR a_{m-1}(t)),   m >= 0, t >= T.
```

So the half-plane `i <= 0, t >= T` is a function of the two columns `(c, rho)`
on `t >= T`, and the half-plane `i >= 1, t >= T` is the forward orbit of `R :=
y|_{[1, M]}` under the rule with boundary `x^t(0) = c_t`. The data is `(w, R,
N)`; the one non-automatic condition is that the row `(a_m(T))_{m >= 1}`
produced by (Lambda) is finitely supported with last 1 at `m = N` (Lemma F).

R3 (sideways sequence, period two). Defined in section 5: the single sequence
`e_k = x^{2k}(-1)`.

## 3. Local consistency conditions (every period)

From the rule at cells `(t+1, 0)` and `(t+1, 1)`:

```
(L1)  c_t = 1  =>  l_t = NOT c_{t+1}                       (pin)
(L2)  c_t = 0  =>  l_t = c_{t+1} XOR rho_t                 (zero-set coupling)
(R1)  c_t = 0  =>  rho_{t+1} = rho_t OR x^t(2)  >= rho_t   (monotone in zero runs)
      c_t = 1  =>  rho_{t+1} = NOT (rho_t OR x^t(2))        (reset at ones)
```

Together with (Lambda) and the edge pattern of Lemma E these are all the local
conditions; everything else is their composition.

## 4. Universal obstructions and structural lemmas

**Lemma E (edges).** Let `z` have leftmost 1 at `L`. Then `Fz` has leftmost 1
at `L-1`, `(Fz)(L) = 1` and `(F^2 z)(L) = 0`. If `z` has rightmost 1 at `R`,
`Fz` has rightmost 1 at `R+1`.
Proof. `(Fz)(i) = z(i-1) XOR (z(i) OR z(i+1))` is `0` for `i <= L-2`, equals
`0 XOR (0 OR 1) = 1` at `i = L-1`, and `(Fz)(L) = 0 XOR (1 OR z(L+1)) = 1`;
then `(F^2 z)(L) = (Fz)(L-1) XOR ((Fz)(L) OR (Fz)(L+1)) = 1 XOR 1 = 0`. On the
right, `(Fz)(R+1) = z(R) XOR 0 = 1` and `(Fz)(i) = 0` for `i >= R+2`. QED

**Lemma A (adjacent columns).** Let `z` be left-finite and nonzero. There are
no `i`, `p >= 1`, `T >= 0` such that columns `i` and `i+1` of the orbit of `z`
are both `p`-periodic from time `T`.
Proof. If columns `j` and `j+1` are `p`-periodic from `T`, applying the
inverted rule at times `t` and `t+p` (`t >= T`) shows column `j-1` is
`p`-periodic from the same `T`. By induction every column `j <= i+1` is
`p`-periodic from `T`. Let `L` be the leftmost 1 of `z`. By Lemma E,
`(F^s z)(j) = 0` for `s < L-j` and `(F^s z)(j) = 1` for `s = L-j`. Choose `j <=
i+1` with `L-j >= T+p` and put `s = L-j`: then `(F^s z)(j) = 1` but `(F^{s-p}
z)(j) = 0` with `s-p >= T`, contradicting `p`-periodicity from `T`. Different
periods and onsets reduce to this case through the lcm and the maximum. QED

**Lemma B (period one).** For left-finite nonzero `z`, no column of the orbit
is eventually constant.
Proof. Translate so the column is `0`. If `c_t = 1` for `t >= T`, the rule at
`(t+1, 0)` gives `c_{t+1} = l_t XOR 1`, so `l_t = 0` for `t >= T`; columns `-1`
and `0` are constant from `T`, contradicting Lemma A. If `c_t = 0` for `t >=
T`, (R1) gives `rho_{t+1} >= rho_t` for `t >= T`, so `rho` is eventually
constant; columns `0` and `1` are eventually constant, contradicting Lemma A.
QED

Consequence. Every witness has `p >= 2` and a nonconstant primitive `w`. The
first candidate is the necklace `{01, 10}`.

**Lemma F (the onset row suffices).** Let `c, rho` be given on `t >= T` and let
`a_m` be built by (Lambda). The array satisfies the rule at every cell `(t+1,
-m)`, `m >= 0`. If `(a_m(T))_{m >= 1}` is finitely supported with last 1 at `m
= N`, then for every `t >= T` the row `(a_m(t))_m` is finitely supported with
last 1 at `m = N + t - T`.
Proof. The region `i <= -1`, `t >= T` of the array satisfies `x^{t+1}(i) =
x^t(i-1) XOR (x^t(i) OR x^t(i+1))` with `x^t(0) = c_t`; so does the forward
evolution of its time-`T` row under the boundary `c`; induction on `t` shows
they coincide, and Lemma E gives the edge. QED

**Lemma H (zero-set response count, every period).** Let `c` be periodic with
period `p`, with `s` ones per period and zero runs of lengths `r_1, ..., r_s`
(`sum (r_i + 1) = p`). Over `n` periods the word `rho` restricted to the zero
set of `c` takes at most `prod_i (r_i + 1)^n` values, for every right
half-plane obeying the rule (finite or infinite data).
Proof. On a zero run `c_t = ... = c_{t+r-1} = 0`, (R1) gives `rho_t <=
rho_{t+1} <= ... <= rho_{t+r-1}`, a nondecreasing word with `r+1` values. QED
Since `log2(r+1) <= r` with equality only at `r = 1`, the zero-set response
carries at most `sum log2(r_i + 1) <= p - s < p` bits per period.

## 5. Candidate 1: period two

Take `c_t = t mod 2` on `t >= 0` after relabelling `T = 0` (the other phase is
the same necklace one step later). Then (L1) gives `l_{2k+1} = 1` and (L2)
gives `l_{2k} = NOT rho_{2k}`. Put

```
e_k := l_{2k} = x^{2k}(-1),      l = (e_0, 1, e_1, 1, e_2, 1, ...).
```

The central strip is forced: at even `t = 2k`, `(x(-2), x(-1), x(0), x(1)) =
(NOT e_k, e_k, 0, NOT e_k)`; at odd `t = 2k+1`, `(x(-2), x(-1), x(0)) = (NOT
e_{k+1}, 1, 1)` (`symcols.py`).

**Lemma C (right pin at period two).** `e_k = 0` implies `e_{k+1} = 1`, for
every right half-plane obeying the rule.
Proof. `e_k = 0` gives `rho_{2k} = 1` by (L2); then `rho_{2k+1} = 1 OR x^{2k}(2)
= 1` by (R1) at `c_{2k} = 0`; then `rho_{2k+2} = NOT (1 OR x^{2k+1}(2)) = 0` by
(R1) at `c_{2k+1} = 1`; then `e_{k+1} = NOT rho_{2k+2} = 1`. QED
The full set of achievable `e`-prefixes is strictly smaller (`rightlang.py`:
68 of 1024 words of length 10 are achievable by some right half-plane; the
minimal forbidden prefixes begin `00, 100, 0100, 1100, 01100, 10100, 11100,
11111`).

**Lemma D (dependence windows).** For `j >= 0`, `k >= 0`:
`a_{2j}(2k)` depends only on `e_k..e_{k+j-1}`; `a_{2j}(2k+1)` only on
`e_{k+1}..e_{k+j}`; `a_{2j+1}(2k)` only on `e_k..e_{k+j}`; `a_{2j+1}(2k+1)`
only on `e_{k+1}..e_{k+j}`.
Proof. Base `a_0 = c` (no variables), `a_1(2k) = e_k`, `a_1(2k+1) = 1`,
`a_2(2k) = NOT e_k`, `a_2(2k+1) = NOT e_{k+1}` (direct from (Lambda)). Step:
(Lambda) at `(m+1, t)` unions the windows of `a_m(t+1)`, `a_m(t)`, `a_{m-1}(t)`;
the four parity cases each give the stated window. QED

**Lemma G (permutivity in the newest bit).** For `j >= 1`:
`a_{2j+1}(2k) = e_{k+j} XOR g_{j,k}(e_k..e_{k+j-1})` and
`a_{2j}(2k+1) = e_{k+j} XOR h_{j,k}(e_{k+1}..e_{k+j-1})`.
Proof. In (Lambda) at `(m, t)` the top variable `e_{k+j}` of the left side
lies, by Lemma D, only in the window of `a_{m-1}(t+1)` and not in those of
`a_{m-1}(t)`, `a_{m-2}(t)`; so `a_m(t)` is permutive in `e_{k+j}` iff
`a_{m-1}(t+1)` is. Descending `(m, t) -> (m-1, t+1)` reaches `a_1(2k+2j) =
e_{k+j}`. QED
Lemmas D and G are also machine-checked for `m <= 17`, `t <= 8` (`anf.py`).

Explicit time-0 row (`anf.py`, GF(2) polynomials):

```
y(-1) = e0                     y(-2) = 1 + e0
y(-3) = e1                     y(-4) = 1 + e0 + e1 + e0 e1
y(-5) = e2 + e0 + e0 e1        y(-6) = 1 + e2 (e0 + e1 + e0 e1)
y(-7) = e3 + e1 + e2 + e0 e2 + e0 e1 e2
```

**Extension.** Left-finiteness at offset `N` is `y(-N) = 1` and `y(-m) = 0` for
all `m > N`, with `y(-m) = a_m(0)`. Writing `g_j := g_{j,0}` and `G_j :=
a_{2j}(0)`, a function of `e_0..e_{j-1}` by Lemma D, and `j_0 := ceil(N/2)`:

```
(i)   for j >= j_0:            y(-(2j+1)) = 0  <=>  e_j = g_j(e_0..e_{j-1})     (forced)
(ii)  for j >= floor(N/2)+1:   y(-2j) = 0      <=>  G_j(e_0..e_{j-1}) = 0        (checked)
(iii) y(-N) = 1: for odd N a value of e_{(N-1)/2}; for even N the check G_{N/2} = 1.
```

So a candidate is an initial block `(e_0..e_{j_0-1})` satisfying (iii); the
extension to the next odd column is always possible and unique by (i); the
extension to the next even column is a check (ii) with no new freedom. The
construction is generate, check, generate, check. In the full problem the block
is not free either: `e = (NOT rho_{2k}(R))_k` for a finite right row `R`, so
(i) is a check on `R` as well.

The sideways and forward views agree exactly: a candidate fails check (ii) at
column `2j` iff the forward run of the row `y(-m) = a_m(0)`, `m <= N`, under
the alternating drive first violates `x^t(-1) = 1` at the odd time `2j - 1`
(`sideways_check.py`, every initial block at `N = 8` and `N = 12`).

**First concrete candidate.** `N = 8`, `y(-8..-1) = 10000001`, the longest
left-finite survivor of its width (`leftfinite.py`, `death.py`). Its generated
sequence is `e = 101010110`; (ii) fails at column 18, i.e. the pin fails at
time 17. Lemma C does not kill it (no `00`), but the full response language
does: the prefix `101010110` is achievable by no right half-plane, finite or
infinite, although `10101011` is (`bias.py`). The widest two-sided candidates
searched, `W = N + M <= 18`, sustain the alternating centre for at most `W + 3`
steps (`twosided.py`; `W = 18`: row `1101101100101011001` on `[-17, 1]`,
mismatch at `t = 21`).

**Classification of the obstructions met.**

1. Death of every finite-`N` candidate (`leftfinite.py`, `N <= 20`, all
   `2^(N-1)` rows; last pin failure at times `7, 3, 5, 5, 9, 9, 9, 17, 15, 17,
   15, 29, 23, 27, 31, 25, 31, 33, 29, 37` for `N = 1..20`). Each death is a
   specific check (ii) at a specific `j` for a specific block. It is caused by
   the construction choice `N`: other blocks pass that `j`, and the envelope of
   failure times grows with `N` (about `2N`). It is not an obstruction to every
   counterexample. The repository's exact computations extend the same
   extinction to left width 114; that is finite evidence of the same kind.
2. Deaths by the right half-plane (Lemma C and the response language,
   `mechanism.py`: at `N = 12` the last survivor time drops from 28 to 11).
   These are universal constraints on `e` (every counterexample satisfies
   them), but they are not an obstruction by themselves: the language is
   infinite and non-empty.
3. Lemma A and Lemma B: universal. They exclude period one and every
   representation in which any column other than `0`, or `rho` on the zero
   set of `c`, is eventually periodic ((L1)-(L2) turn the latter into column
   `-1` eventually periodic). Every "finite-state strip" representation is
   dead.
4. The count. Along the generated sequence one check (ii) is imposed per
   forced bit (i), and in the full problem both are checks on finitely many
   bits of `R`; by Lemma H the response supplies strictly less than one bit
   per time step at every period, while left-finiteness imposes one check per
   column. Unconditionally the checks are biased but not degenerate
   (`bias.py`: `P[G_j = 0]` for uniform `e` is `0.50, 0.75, 0.375, 0.69,
   0.41, 0.61, 0.40, 0.54` for `j = 1..8`); conditionally on survival the
   measured retention per check is about `0.55` to `0.65` (`mechanism.py`,
   `N = 17`: survivors `256, 147, 52, 21, 9, 0` at times `15, 18, 22, 26, 30,
   34`). The count explains every observed death and predicts extinction at
   about column `2N`, but it is not a proof: nothing shows the conditional
   retention stays below `1` for all `j`, and a single block on which all
   checks pass is exactly a counterexample.

## 6. Outcome: the unresolved extension condition (C)

Let `P_m in GF(2)[e_0..e_{floor(m/2)}]` be the time-0 polynomial `a_m(0)` of
(Lambda) from `c = (01)^inf` and `l = (e_0, 1, e_1, 1, ...)`, and `Phi(e) :=
(P_m(e))_{m >= 1}`, the left part of the onset row read off `e`. By Lemmas D
and G, `P_{2j+1} = e_j + g_j(e_<j)` and `P_{2j} = G_j(e_<j)`.

```
(C)  There exist e in {0,1}^N and a finite right row R such that
       e_k = NOT x^{2k}(1) for the right half-plane evolved from R under c = (01)^inf,
     and Phi(e) is eventually zero, i.e. for some N:
       P_N(e) = 1,  e_j = g_j(e_<j) for all j >= ceil(N/2),  G_j(e_<j) = 0 for all j > N/2.
```

Proved: every period-two witness yields such an `e` with `N = T`, `R =
x^T|_{[1,T]}`; conversely any solution of (C) is a nonzero finite row with a
purely alternating centre trace, a counterexample to the relaxation R1' and a
witness iff the row is an iterate of `delta_0`. Left-finiteness is the entire
content: for left-infinite configurations (Lambda) builds a solution from any
`e` in the response language, so compactness limits of finite candidates with
growing sustain are not left-finite and prove nothing. Not proved, and not
provable by any finite computation: that `Phi(e)` has infinitely many ones for
every `e` in the response language. For each `N` the condition is an infinite
conjunction over `j`; the functions `g_j`, `G_j` do not depend on `N`, only the
index at which the checks begin does, so extinction at every `N <= N_0` has no
bearing on `N > N_0`.

A universal obstruction closing period two is exactly a proof that along every
sequence generated by (i) from a response-language block, some `G_j` is `1`.
Changing the period word does not evade the structure: for every nonconstant
`w` the free bits of `l` sit on the zero set of `c`, the checks are one per
column, and Lemma H bounds the zero-set response strictly below one bit per
step; the least constrained words are the isolated pulses `0^(p-1) 1`, with
ratio `p / log2 p` of checks to response bits, minimal (`1.89`) at `p = 3`.
Lemma C is the period-two instance of the response constraints; every other
word has its own, derived the same way from (R1).

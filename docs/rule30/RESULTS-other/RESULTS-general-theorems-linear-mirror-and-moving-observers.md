# Two Rule 30 statements as general theorems: mirror classification for additive rules, adjacent observers at rational speeds

Date: 2026-10-04. Evidence: `U` for the two proofs (written, complete, not
Lean-certified), `C` for the finite checkers in
`experiments/rule30/general-theorems/`. P1 is not touched by either result.

Two statements already in the tree are proved there for Rule 30 or for Rules 90
and 150 but hold for classes of rules. Each is restated below with the exact
hypotheses its proof uses, a complete proof, the Rule 30 corollary, the
literature it sits next to, and a standalone checker of the finite cases.

- **Theorem A** (section 1). For the additive rule
  `(L x)_j = beta x_(j-1) + alpha x_j + gamma x_(j+1)` over any field with
  `beta gamma != 0`, the trace of any cell `k` of a finitely supported row `a` is
  eventually periodic iff `2 a_k = 0` and `a_(k-n) = -(gamma/beta)^n a_(k+n)`
  for every `n >= 1`, and then the trace is `a_k alpha^t` (characteristic 2)
  or identically zero (odd characteristic). Over `GF(2)` with `beta = gamma`
  this is mirror symmetry of the row about the observed cell; over an odd
  characteristic it is antisymmetry with `a_k = 0`. Source:
  [hankel-lift RESULTS.md](../../../experiments/rule30/hankel-lift/RESULTS.md),
  the paragraph "An exact congruence removes the additive background", which
  states the `GF(2)`, `beta = gamma = 1`, centre-column case and attributes
  its proof to an external note; the proof is written out here.
- **Theorem B** (section 2). For a local rule `f` on a finite alphabet with
  quiescent `0`, `f(0,0,c) != 0` for `c != 0`, and left permutivity, no
  nonzero left-finite configuration has two adjacent observers moving along a
  path with eventually periodic increments in `{-1,0,1}` and mean speed
  strictly between `-1` and `1` whose traces are both eventually periodic.
  The elementary rules in the class are exactly 30, 90, 150 and 210. Source:
  [RESULTS-MOVING-OBSERVERS.md](../../../experiments/rule30/one-way-rise-wave/RESULTS-MOVING-OBSERVERS.md)
  section 3 (catalog record `r30-rational-moving-adjacent-obstruction`),
  which proves it for Rule 30 and paths `h + floor(pt/q)`.

No gap was found in either reconstruction; neither theorem is reported as a
conjecture. The novelty claims in sections 1.5 and 2.5 are relative to the
sources catalogued in this tree, not to a fresh literature search.

## 1. Theorem A: which cells of an additive rule have eventually periodic traces

### 1.1 Setting and statement

Let `K` be a field, `alpha, beta, gamma in K` with `beta gamma != 0`, and let
`L` act on configurations `x in K^Z` by

```text
(L x)_j = beta x_(j-1) + alpha x_j + gamma x_(j+1).
```

Over `GF(2)` with `beta = gamma = 1` these are Rule 90 (`alpha = 0`) and
Rule 150 (`alpha = 1`). A row `a` is finitely supported if `a_j = 0` outside
a finite set. For a cell `k` write `c_t = (L^t a)_k` and
`C(w) = sum_(t>=0) c_t w^t in K[[w]]`.

**Theorem A.** For every finitely supported row `a` and every cell `k`, the
following are equivalent:

1. `(c_t)_(t>=0)` is eventually periodic;
2. `C(w)` is a rational function in `K(w)`;
3. `2 a_k = 0` and `a_(k-n) = -(gamma/beta)^n a_(k+n)` for every `n >= 1`.

When they hold, `c_t = a_k alpha^t` for all `t` (with `alpha^0 = 1`) if
`char K = 2`, and `c_t = 0` for all `t` if `char K != 2`. In particular a
finitely supported row has a nonconstant eventually periodic trace at no cell,
and an eventually periodic trace is either `a_k alpha^t` or zero.

**Specialisations.** `beta = gamma`, `char K = 2`: eventually periodic iff
`a_(k-n) = a_(k+n)` for all `n >= 1` (mirror symmetry about `k`; the source's
statement for `k = 0`). `beta = gamma`, `char K` odd: eventually periodic iff
`a_k = 0` and `a_(k-n) = -a_(k+n)` (antisymmetry about `k`), and then the
trace is zero because `L` preserves antisymmetry. `K` finite: (1) and (2)
are equivalent for every sequence (a rational series has a linear recurrence
with finitely many states), so the content is (2) iff (3). `K` infinite: (2)
is weaker than (1) in general, and the theorem says the only rational traces
are the trivial ones.

No symmetry of the stencil is assumed. What the proof needs is that both
neighbours carry a nonzero coefficient, `beta gamma != 0`; the symmetry
condition on the row is then twisted by `(gamma/beta)^n`.

### 1.2 Proof

Throughout, `val` is the `w`-adic valuation on `K((w))` and
`Q(z) = beta z + alpha + gamma z^(-1)`, so that `L^t a` has generating
Laurent polynomial `Q(z)^t sum_j a_j z^j` and

```text
c_t = sum_j a_j [z^(k-j)] Q(z)^t.                                      (A.0)
```

**Lemma A.1 (the small root).** There is exactly one `rho in w K[[w]]` with

```text
beta w rho^2 - (1 - alpha w) rho + gamma w = 0.                        (A.1)
```

It has `rho = gamma w + alpha gamma w^2 + O(w^3)`. Put
`sigma = gamma / (beta rho)`, of valuation `-1`; then `rho` and `sigma` are
the two roots of (A.1), `rho + sigma = (1 - alpha w)/(beta w)` and
`rho sigma = gamma/beta`. Put

```text
Delta = beta w (sigma - rho) = 1 - alpha w - 2 beta w rho in K[[w]],
```

a unit with `Delta(0) = 1`, and `Delta^2 = D := (1 - alpha w)^2 - 4 beta gamma w^2`.

*Proof.* The map `Phi(r) = w (gamma + beta r^2) / (1 - alpha w)` sends
`w K[[w]]` into itself and `Phi(r) - Phi(r') = w beta (r + r')(r - r') / (1 - alpha w)`
has valuation at least `val(r - r') + 2` when `r, r' in w K[[w]]`, so `Phi`
has a unique fixed point there, which is (A.1) rearranged. Dividing (A.1) by
`beta w rho` gives `rho + gamma/(beta rho) = (1 - alpha w)/(beta w)`, so
`sigma` is the other root, and `Delta = beta w (rho + sigma) - 2 beta w rho`.
`Delta^2 = (beta w)^2 ((rho + sigma)^2 - 4 rho sigma) = D`. QED

**Lemma A.2 (propagator).** Let `G_n(w) = sum_(t>=0) ([z^n] Q(z)^t) w^t` for
`n in Z`. Then

```text
G_(-n) = rho^n / Delta,     G_n = (beta/gamma)^n rho^n / Delta     (n >= 0).
```

*Proof.* Extracting `[z^n]` from `Q^(t+1) = Q Q^t` and summing over `t` gives

```text
G_n = [n = 0] + w (beta G_(n-1) + alpha G_n + gamma G_(n+1))           (A.2)
```

for every `n`. For `n >= 1` this is the recurrence
`gamma w G_(n+1) - (1 - alpha w) G_n + beta w G_(n-1) = 0` over the field
`K((w))`. Its characteristic polynomial `gamma w X^2 - (1 - alpha w) X + beta w`
has the roots `1/rho` (valuation `-1`) and `beta rho / gamma = 1/sigma`
(valuation `1`): their product is `beta/gamma` and their sum is
`(gamma + beta rho^2)/(gamma rho) = (1 - alpha w)/(gamma w)` by (A.1). The
roots are distinct, so `G_n = C_1 (beta rho/gamma)^n + C_2 rho^(-n)` for
`n >= 0` with `C_1, C_2 in K((w))`. Since `[z^n] Q^t = 0` for `t < |n|`,
`val(G_n) >= n`; if `C_2 != 0` then `val(G_n) = val(C_2) - n` for all large
`n`, which is below `n`. So `C_2 = 0` and `G_n = G_0 (beta rho/gamma)^n`.
Replacing `z` by `1/z` exchanges `beta` with `gamma` and `n` with `-n`; the
small root of the exchanged quadratic is `beta rho/gamma`, so the same
argument gives `G_(-n) = G_0 (gamma/beta)^n (beta rho/gamma)^n = G_0 rho^n`.
Finally (A.2) at `n = 0` reads `G_0 (1 - alpha w - 2 beta w rho) = 1`, that
is `G_0 = 1/Delta`. QED

For `beta = gamma = 1`, `alpha = 0`, this is the central binomial series
`G_0 = (1 - 4 w^2)^(-1/2)`; for `alpha = 1` it is the central trinomial series
`(1 - 2w - 3w^2)^(-1/2)`. Both are classical; the lemma is recorded for
completeness and because the sign of `Delta` matters below.

**Lemma A.3 (trace formula).** With `N(X) = a_k + sum_(n>=1) b_n X^n in K[X]`,
`b_n = a_(k+n) + (beta/gamma)^n a_(k-n)`,

```text
C(w) = N(rho) / Delta.                                                 (A.3)
```

*Proof.* By (A.0), `C = sum_j a_j G_(k-j)`; split `j = k`, `j = k + n` and
`j = k - n` for `n >= 1` and apply Lemma A.2. QED

In the source's case (`K = GF(2)`, `beta = gamma = 1`, `k = 0`) `Delta = 1 + alpha w`
and (A.3) is the series quoted there.

**Lemma A.4 (the quadratic extension).** Let `F = K(w)`. The polynomial
`m(X) = beta w X^2 - (1 - alpha w) X + gamma w` is irreducible and separable
over `F`. Hence `E = F(rho)` is a subfield of `K((w))` of degree 2 over `F`,
with a unique nontrivial `F`-automorphism `tau`, and

```text
tau(rho) = sigma,     tau(Delta) = -Delta.
```

*Proof.* `K[w]` is a UFD, so a root of `m` in `F` has the form `r/s` with
`r | gamma w` and `s | beta w`, that is `c`, `c w` or `c/w` with `c in K^*`.
Substituting: `c` forces `c = 0`; `c w` forces `c = gamma` and then
`alpha gamma = 0` and `beta gamma^2 = 0`; `c/w` forces `gamma = 0`. Each
contradicts `beta gamma != 0`. Separability: the discriminant `D` has
`D(0) = 1`, so `D != 0`. `tau` permutes the roots, so `tau(rho) = sigma`, and
`tau(Delta) = beta w (rho - sigma) = -Delta`. QED

**Lemma A.5 (transcendence).** A nonconstant element `u in K[[w]]` is
transcendental over `K`.

*Proof.* If `P(u) = 0` for a nonzero `P in K[X]`, let `K'` be a splitting
field of `P` over `K`. In the integral domain `K'[[w]]`,
`P(u) = c prod_i (u - r_i) = 0` forces `u = r_i in K'`, a constant. QED

*Proof of Theorem A.* (1) implies (2): if `c_(t+P) = c_t` for `t >= m` then
`C(w) = (polynomial) + w^m R(w)/(1 - w^P)` with `R` a polynomial.

(2) implies (3): `C in F` means `tau(C) = C`. By (A.3) and Lemma A.4,
`tau(C) = N(sigma)/(-Delta)`, so `N(sigma) = -N(rho)`. Let `d` be the
degree of `N` and put

```text
P(X) = X^d N(X) + sum_(n=0)^d b_n (gamma/beta)^n X^(d-n) in K[X],   b_0 = a_k.
```

Since `sigma = (gamma/beta) rho^(-1)`, `P(rho) = rho^d (N(rho) + N(sigma)) = 0`.
By Lemma A.1 `rho` is nonconstant, so by Lemma A.5 `P = 0`. The coefficient of
`X^(d+n)` in `P` for `n >= 1` is `b_n` alone, so `b_n = 0`, which is
`a_(k-n) = -(gamma/beta)^n a_(k+n)`; the coefficient of `X^d` is `2 a_k`, so
`2 a_k = 0`.

(3) implies (1) and the closed form: under (3), `N = a_k`, so
`C = a_k/Delta`. If `char K != 2`, `a_k = 0` and `C = 0`. If `char K = 2`,
`Delta = 1 - alpha w - 2 beta w rho = 1 + alpha w`, so
`C = a_k sum_t alpha^t w^t`. Both are eventually periodic. QED

The proof also shows that for every finitely supported row the trace series
lies in `E`, so it is algebraic of degree at most 2 over `K(w)`; over a
finite field this is the automaticity of Christol's theorem made explicit,
and is not new (section 1.5).

### 1.3 What the hypotheses do and what fails outside them

- **`beta gamma != 0` is necessary.** If `gamma = 0` (a one-sided stencil,
  e.g. Rule 60 `x_(j-1) + x_j`), then `[z^(k-j)] (beta z + alpha)^t` is a
  binomial term and `C = sum_(j<=k) a_j (beta w)^(k-j) / (1 - alpha w)^(k-j+1)`
  is rational for every row and every cell: every column is eventually
  periodic, which is Jen 1986 Theorem 4 (columns of a range `[-d, 0]` rule
  from a finite row are eventually periodic, SOK literature table) in this
  special case. The twisted condition (3) is empty of content there.
- **Radius 1 is used.** For a wider stencil `sum_(|i|<=r) beta_i x_(j+i)`
  the denominator `1 - w Q(z)` has degree `2r` in `z`, the extension generated
  by its roots can have degree up to `2r` over `K(w)`, and the single
  conjugation `rho -> sigma` is replaced by a Galois group the argument does
  not control. Theorem A makes no claim for `r >= 2`.
- **Left-finite rows are not covered.** For a row with `a_j = 0` for `j < -M`
  and infinitely many nonzero `a_j`, the sum in (A.3) becomes a power series
  in `rho`, convergent in `K[[w]]` but not in general an element of `E`, so
  the Galois step has no object to act on. The equivalence is false there:
  under Rule 90 the row with `a_j = 1` at every odd `j >= 1` and `a_j = 0`
  elsewhere is not symmetric about `0`, yet `L a` is the lone seed, so the
  centre trace is `0, 1, 0, 0, ...` (checked in the receipt as
  `left_finite_rule90_odd_ones_centre`). What survives is the trivial
  remark that if `L^s a` is finitely supported for some `s` the theorem
  applies from time `s`.
- **Periodic rows are not covered, and the statement is false for them.** A
  spatially `m`-periodic row evolves inside `K^m`, so over a finite field every
  trace is eventually periodic whatever the row's symmetry; (3) fails for every
  nonzero periodic row (a periodic row satisfies (3) about `k` only if it
  vanishes). The argument fails for the same reason as above: there is no
  polynomial `N`.
- **Fields.** Any field, any characteristic; `GF(p^r)` included. The
  `GF(2)`, `beta = gamma = 1` case is the source; the odd-characteristic
  version has the opposite symmetry and the stronger conclusion (zero trace).

### 1.4 Rule 30 corollary: every Rule-30-then-additive hybrid switched at `T >= 2` is aperiodic at every cell

Let `s_t` be the lone-seed Rule 30 row, `s_(t+1)(j) = s_t(j-1) XOR (s_t(j) OR s_t(j+1))`,
with support `[-t, t]`.

**Lemma A.6 (edge identities).** For every `t >= 2`:
`(s_t(-t), s_t(-t+1), s_t(-t+2)) = (1, 1, 0)` and
`(s_t(t), s_t(t-1), s_t(t-2)) = (1, t mod 2, t mod 2)`.

*Proof.* At `t = 2` the row is `11001` on `[-2, 2]`. Suppose the identities
hold at `t`. Left edge at `t+1`: cell `-t-1` sees `(0, 0, 1)` and becomes `1`;
cell `-t` sees `(0, 1, 1)` and becomes `1`; cell `-t+1` sees `(1, 1, s_t(-t+2))`
and becomes `1 XOR 1 = 0`. Right edge at `t+1`: cell `t+1` sees `(1, 0, 0)`
and becomes `1`; cell `t` sees `(s_t(t-1), 1, 0)` and becomes
`s_t(t-1) XOR 1 = (t+1) mod 2`; cell `t-1` sees `(s_t(t-2), s_t(t-1), 1)` and
becomes `s_t(t-2) XOR 1 = (t+1) mod 2`. QED

**Corollary A.7.** For every `t >= 2` the row `s_t` is not of the form (3)
about any cell `k` for `K = GF(2)`, `beta = gamma = 1`: a row symmetric about
`k` has `k` at the centre of its support and reads the same three cells inward
from both edges, but `(1, 1, 0) != (1, t mod 2, t mod 2)` for either parity.
Hence, for every switch time `T >= 2`, every cell `k`, and `alpha in {0, 1}`,
the sequence `((L^t s_T)_k)_(t>=0)` (Rule 30 for `T` steps, then Rule 90 or
Rule 150 forever) is not eventually periodic. For `T in {0, 1}` the rows `1`
and `111` are symmetric about `0`, and the centre of the hybrid is `1, 1, 1, ...`
under Rule 150 and `1, 0, 0, ...` under Rule 90, while every other cell is
aperiodic.

The source states the centre case of this for six switch times and checks it
to a finite horizon; the all-cell, all-`T` statement is Theorem A plus
Lemma A.6. As the source also records with its Rule 158 control, this says
nothing about P1: Rule 158's own rows are asymmetric from `t = 2`, every
Rule-158-then-additive hybrid is aperiodic, and Rule 158's centre is
`(1110)^inf`.

### 1.5 Literature position

- **Rowland-Yassawi 2015**, Adv. Appl. Math. 63, Thm 1.1 as quoted in the SOK
  literature table and in
  [cryptanalysis-algebra.md](../../references/literature-2026-09-17/cryptanalysis-algebra.md)
  section 6: a sequence over `F_q` is `p`-automatic iff it is a column of a
  linear cellular automaton (with memory) started from an eventually periodic
  configuration. Every trace in Theorem A is such a column, so it is automatic
  by that theorem; the explicit degree-2 algebraicity of (A.3) is the Christol
  side of the same fact. Eventually periodic sequences are automatic, so the
  automaticity theorem is silent on which columns are eventually periodic.
  Theorem A answers that question for finite rows and radius-1 stencils: the
  eventually periodic columns are exactly the trivial ones `a_k alpha^t` and
  `0`, selected by the twisted symmetry (3). The 2026-10-04 sweep
  [ca-columns-periodicity.md](../../references/literature-2026-10-04/ca-columns-periodicity.md)
  lists the Rowland-Yassawi follow-ups found (the 2020 Canad. J. Math. paper
  on `(-p)`-automatic initial conditions, Nersissian 2026 on nonlinear
  columns); none is recorded there as stating an eventual-periodicity
  characterisation.
- **Christol et al. 1980** (SOK table): algebraic over `F_p(w)` iff
  `p`-automatic; rational iff eventually periodic. Used for the finite-field
  reading of (1) iff (2); not new.
- **Jen 1986 Thm 4** (SOK table): the one-sided boundary case of section 1.3,
  where every column is eventually periodic; Theorem A's `beta gamma != 0`
  is exactly the hypothesis that separates the two behaviours.
- **Martin-Odlyzko-Wolfram 1984** and Lucas (SOK table): Rule 90 from the
  lone seed is Pascal's triangle mod 2, and the parity of binomial
  coefficients decides the aperiodicity of each off-centre column of the lone
  seed directly. Theorem A contains these lone-seed statements as the case
  `a = delta_0`, `k != 0`, but its content is the converse direction for
  arbitrary finite rows, where no binomial formula is available.
- **The source** ([hankel-lift RESULTS.md](../../../experiments/rule30/hankel-lift/RESULTS.md))
  states the `GF(2)`, `beta = gamma = 1`, `k = 0` case, with the series (A.3)
  and the conjugation argument in one sentence, attributed to an external
  note; its checker `source_basis_check.py` tests six hybrids at the centre.
  New here relative to the source: the written proof (Lemmas A.1 to A.5), any
  cell, any field, the twisted condition for `beta != gamma`, the closed form
  of the periodic traces, the odd-characteristic antisymmetry, and the
  all-cell Rule 30 corollary through Lemma A.6.

What is claimed new is the characterisation (1) iff (3) with its closed form,
relative to the literature catalogued in this tree. No search of the external
literature for this statement was made for this document; a reader who finds
it in the additive-CA literature of the 1980s should cite that instead.

### 1.6 What this does not give

Nothing about Rule 30 itself beyond Corollary A.7, which concerns the
additive continuation of a Rule 30 row and not Rule 30's own columns. No
lower bound on `rank S_N` or any Hankel quantity (the source's point). No
statement for radius `>= 2`, for rules with memory, or for left-finite or
periodic rows (section 1.3). No formal certificate; the proof is written
mathematics checked on the finite cases of section 3.

## 2. Theorem B: adjacent observers at rational speeds

### 2.1 Setting and statement

Let `Sigma` be a finite set with a distinguished element `0`, and
`f : Sigma^3 -> Sigma` a local rule, acting by
`x_i(t+1) = f(x_(i-1)(t), x_i(t), x_(i+1)(t))`. Hypotheses:

- **(H1)** `f(0, 0, 0) = 0` (`0` is quiescent);
- **(H2)** `f(0, 0, c) != 0` for every `c != 0` (the cell left of a leftmost
  nonzero cell becomes nonzero);
- **(H3)** for every `b, c in Sigma` the map `a -> f(a, b, c)` is a bijection
  of `Sigma` (left permutivity). Write `g_(b,c)` for its inverse.

A configuration `x` is left-finite nonzero if there is `L_0` with `x_j = 0`
for all `j < L_0` and `x_(L_0) != 0`; nothing is assumed on the right.

An integer path is a sequence `a(0), a(1), ...` of integers with increments
`delta(t) = a(t+1) - a(t) in {-1, 0, 1}`. It is admissible if `delta` is
eventually periodic with period `q >= 1` and the sum `p` of `delta` over one
period of the periodic part satisfies `-q < p < q`. The path
`a(t) = h + floor(pt/q)` with `q > 0`, `-q < p < q` is admissible with purely
periodic increments (`a(t+q) = a(t) + p`); its speed is `p/q`.

**Theorem B.** Let `f` satisfy (H1), (H2), (H3), let `x(0)` be left-finite
nonzero, and let `a` be an admissible path. Then the two traces

```text
t -> x_(a(t))(t),      t -> x_(a(t)+1)(t)
```

are not both eventually periodic.

**Corollary B.1 (the source's statement, extended to the class).** For
`f in {Rule 30, Rule 90, Rule 150, Rule 210}` (the elementary rules satisfying
(H1) to (H3), enumerated by the checker), every nonzero left-finite row, every
integer `h`, and every rational `p/q` with `-q < p < q`, the traces
`x_(h+floor(pt/q))(t)` and `x_(h+floor(pt/q)+1)(t)` are not both eventually
periodic. At `p = 0` this is the stationary adjacent-column statement
(Jen 1990 Prop. 3 for the lone seed; Kopra 2023 Cor. 3.7 for `L_0`).

### 2.2 Proof

**Lemma B.2 (the left edge).** Under (H1), (H2), for every `t >= 0`:
`x_j(t) = 0` for all `j < L_0 - t`, and `x_(L_0 - t)(t) != 0`.

*Proof.* Induction on `t`. If it holds at `t`, then at `t+1` every cell
`j < L_0 - t - 1` sees `(0, 0, 0)` and is `0` by (H1), and cell `L_0 - t - 1`
sees `(0, 0, x_(L_0-t)(t))` with the last entry nonzero, so it is nonzero by
(H2). QED

**Lemma B.3 (the moving frame).** Put `z_j(t) = x_(a(t)+j)(t)`. Then for all
`j, t`,

```text
z_(j - delta(t))(t+1) = f(z_(j-1)(t), z_j(t), z_(j+1)(t)),
z_(j-1)(t) = g_(z_j(t), z_(j+1)(t)) ( z_(j - delta(t))(t+1) ).          (B.1)
```

*Proof.* `z_m(t+1) = x_(a(t+1)+m)(t+1) = f(x_(a(t)+delta+m-1)(t), ...)`; put
`m = j - delta(t)`. The second line is (H3). QED

*Proof of Theorem B.* Suppose both traces are eventually periodic. Any
multiple of a period is a period, so there are a common period `P` with
`q | P` and a common onset `T`, chosen also past the pre-period of `delta`.
Then `z_0, z_1` and `delta` are `P`-periodic on `[T, infinity)`.

*Clock.* For `t >= T` let `s(t) = min { r >= t : delta(r) != 1 }`. Among any
`q` consecutive increments at or after `T` the sum is `p < q`, so one of them
is not `1`: `t <= s(t) <= t + q - 1`. Since `delta(t + P) = delta(t)`,
`s(t + P) = s(t) + P`.

*Propagation to the left.* Claim: if `z_j` and `z_(j+1)` are `P`-periodic on
`[T, infinity)`, so is `z_(j-1)`. Fix `t >= T` and `s = s(t)`. For
`t <= r < s`, `delta(r) = 1` and (B.1) reads
`z_(j-1)(r) = g_(z_j(r), z_(j+1)(r))(z_(j-1)(r+1))`; at `r = s`,
`delta(s) in {0, -1}` and (B.1) reads
`z_(j-1)(s) = g_(z_j(s), z_(j+1)(s))(z_(j-delta(s))(s+1))` with
`j - delta(s) in {j, j+1}`. Composing,

```text
z_(j-1)(t) = g_(z_j(t), z_(j+1)(t)) o g_(z_j(t+1), z_(j+1)(t+1)) o ... o g_(z_j(s), z_(j+1)(s))
             ( z_(j - delta(s))(s+1) ).                                   (B.2)
```

Every quantity on the right is a value of `z_j` or `z_(j+1)` at a time in
`[t, s+1]`, a subset of `[T, infinity)`, and the shape of (B.2), the number
of factors `s(t) - t` and the terminal column `j - delta(s(t))`, is the same
at `t` and at `t + P`. So `z_(j-1)(t+P) = z_(j-1)(t)`. For the Rule 30 of the
source, `g_(b,c)(y) = y XOR (b OR c)` and (B.2) is its equation (4a).
Downward induction from `(z_0, z_1)` gives: every `z_j` with `j <= 1` is
`P`-periodic on `[T, infinity)`, with the same onset.

*Contradiction at the edge.* Let `e(t) = L_0 - t - a(t)`. By Lemma B.2,
`z_j(t) = 0` for `j < e(t)` and `z_(e(t))(t) != 0`. For `t >= T`,
`a(t+P) - a(t)` is a sum of `P/q` periods of `delta`, so

```text
e(t + P) = e(t) - P (q + p)/q,      P (q + p)/q > 0 since p > -q.
```

Hence `e(t + mP) -> -infinity`. Choose `t >= T` with `e(t) <= 1` and put
`j = e(t + P) < e(t) <= 1`. Then `z_j(t) = 0` but `z_j(t+P) != 0`, contrary
to the `P`-periodicity of `z_j` on `[T, infinity)`. QED

### 2.3 Hypotheses, and how each is used

- **(H1), (H2)** give Lemma B.2: the leftmost nonzero cell moves left by
  exactly one site per step, which is the displacement `P(q+p)/q` at the end.
  Without (H2) the conclusion fails: Rule 60 (`a XOR b`) satisfies (H1) and
  (H3) but `f(0,0,1) = 0`, and from the lone seed columns `0` and `1` have
  periods `1` and `2` (checker control `rule60 speed 0`).
- **(H3)** gives (B.1) and the propagation. Without it the conclusion fails:
  Rule 254 (`a OR b OR c`) satisfies (H1), (H2), and every column of the lone
  seed is eventually `1` (control `rule254 speed 0`).
- **Left-finiteness** is where the contradiction lives; nothing on the right
  is used, so right-infinite rows are allowed, and a spatially periodic row
  (no leftmost nonzero cell) is outside the theorem, as it must be, since
  its columns are all eventually periodic.
- **`-q < p`** makes the edge displacement positive. At speed `-1`
  (`a(t) = L_0 - t`) the displacement is `0`, and for Rule 30 the pair
  `(x_(L_0-t), x_(L_0-t+1))` is `(1, 1)` for every `t >= 1` (control
  `rule30 speed -1`).
- **`p < q`** guarantees `s(t)` exists. At speed `+1` every increment is `1`,
  (B.2) never terminates, and for a right-finite Rule 30 row the pair
  `(x_(R_0+t), x_(R_0+t+1))` is `(1, 0)` forever (control `rule30 speed +1`).
- **Increments in `{-1, 0, 1}`.** An increment `2` would make (B.1) involve
  `z_(j-2)(t+1)`, and `-2` would involve `z_(j+2)(t+1)`; neither is handled.
- **Mirror.** The reflected hypotheses (right-permutive, `f(c,0,0) != 0`)
  give the same theorem for right-finite rows by symmetry; Rule 30 is not
  right-permutive, so for Rule 30 only left-finite rows are covered.

### 2.4 Rule 30 corollary

For the lone seed and every rational speed strictly between `-1` and `1`, no
two adjacent moving observers both see an eventually periodic sequence, nor
along any admissible path (e.g. increments `1, 1, 0, -1` repeated, speed
`1/4` but not the floor path). The right-edge diagonals `x_(t-j)(t)` of the
lone seed, which are eventually periodic with power-of-two periods (Jen 1986,
Rowland 2006, SOK table), move at speed `+1` and are outside the theorem, as
section 2.3 explains.

### 2.5 Literature position

- **Jen 1990**, Physica D 45, Prop. 3 as quoted in the SOK table: from a
  single black cell, no two adjacent cells have a periodic colour sequence.
  Theorem B at `p = 0`, for the lone seed, for Rule 30.
- **Kopra 2023**, TCS 946, as quoted in the SOK table and verified in
  [RESULTS-kopra-eventual-verification.md](RESULTS-kopra-eventual-verification.md):
  Thm 3.5, "If F is rapidly left expansive with width w and x in L_0(Sigma),
  then Tr_[i,i+w-1](x) is not eventually periodic for any i"; Cor. 3.7
  specialises to width two for left-permutive, left-spreading elementary
  rules and credits Jen's Prop. 3; `L_0` is the nonzero configurations
  vanishing below some index. These are stationary windows `[i, i+w-1]`.
  Theorem B at `p = 0` for the four elementary rules is Cor. 3.7. The paper
  was read in full on 2026-10-05 from a local copy (not stored in the tree):
  Def. 3.4 makes F rapidly left expansive when it is left expansive with
  dimensions (h, d, w) and left spreading with speed s < 1/h; Cor. 3.6 covers
  every (m, n) left-permutive left-spreading CA, any radius; the observer is stationary.
- **What the moving observers add.** A rational speed `p/q` with `q >= 2` is
  not a shift conjugation. The composite `G = sigma^p o F^q` (shift by `p`
  after `q` steps) is a left-permutive rule with neighbourhood `[-q+p, q+p]`,
  and a stationary width-`2q` theorem for `G`, if its hypotheses were verified,
  would give only that the window of `2q` cells `x_(h+pm .. h+pm+2q-1)(qm)`
  sampled at times `qm` is not eventually periodic. Theorem B gives width two
  at every time, which is a stronger statement about the same observer, and
  its proof needs the clock `s(t)` precisely because the frame is not
  autonomous between multiples of `q`. The source states
  "No claim of historical novelty beyond this explicit extension is made";
  the same applies here. The 2026-10-04 sweep found exactly two works citing
  Kopra 2023, neither extending the width-two theorem
  ([ca-columns-periodicity.md](../../references/literature-2026-10-04/ca-columns-periodicity.md)).
- **Relative to the source** (section 3 of RESULTS-MOVING-OBSERVERS.md): the
  argument is the source's, with the XOR inverse replaced by the inverse
  bijections `g_(b,c)`, the floor path replaced by an admissible path, and the
  alphabet left arbitrary. The source's own Rule 90 remark (its section 4) is
  the instance `g_(b,c)(y) = y XOR c`. No step of the source's proof was
  found unjustified; the hypotheses it uses are exactly (H1) to (H3) and
  left-finiteness, as its section 4 says ("left permutivity and the expanding
  zero-background left edge").

### 2.6 What this does not give

No statement about a single trace: Rule 90 is in the class and its lone-seed
centre is `0` for all `t >= 1`, so no class-level argument of this kind can
decide P1 (Kopra's Problem 3.10, SOK). Nothing at speeds `+1` or `-1`, where
periodic pairs exist. No bound on how early or at what period a pair fails;
the theorem is a pure non-existence statement. No settling statement for
the neighbour on the zero set of a hypothetically periodic centre (the R1
condition), as the source already records. No formal certificate.

## 3. Checkers and results

Both scripts are standalone and write a JSON receipt beside themselves.
Both decide "eventually periodic" only within explicit bounds: a trace is
called periodic if some period `P <= PMAX` repeats it from the onset `T0` to
the horizon `H`. Since periodicity from an earlier onset implies periodicity
from `T0`, one comparison per `P` suffices. A row the theorem calls
aperiodic is thereby checked only to have no period `<= PMAX` after `T0`;
this is a finite consistency check of the aperiodic side and an exact check
of the periodic side.

**`mirror_classification_check.py`** (Theorem A; `H = 2048`, `T0 = 512`,
`PMAX = 128`, rows supported on `[-4, 4]`). For each rule and observer `k`
every row is evolved (through the propagator of Lemma A.2, applied as a
linear combination of lone-seed traces, with `GF(3)` arithmetic on
bit-planes), classified by condition (3), and tested for periodicity; the
rows found periodic must be exactly the rows satisfying (3), and their traces
must equal `a_k alpha^t` or `0`.

| field, rule | observer `k` | rows | satisfy (3) | found periodic | closed form | mismatches |
|---|---|---|---|---|---|---|
| `GF(2)` Rule 90 (`alpha = 0`) | 0 / 1 / 3 | 512 | 32 / 16 / 4 | 32 / 16 / 4 | all | 0 |
| `GF(2)` Rule 150 (`alpha = 1`) | 0 / 1 / 3 | 512 | 32 / 16 / 4 | 32 / 16 / 4 | all | 0 |
| `GF(3)` `beta = gamma = 1`, `alpha = 0` | 0 / 2 | 19683 | 81 / 9 | 81 / 9 | all | 0 |
| `GF(3)` `beta = gamma = 1`, `alpha = 1` | 0 / 2 | 19683 | 81 / 9 | 81 / 9 | all | 0 |
| `GF(3)` `beta = gamma = 1`, `alpha = 2` | 0 | 19683 | 81 | 81 | all | 0 |
| `GF(3)` `beta = 1`, `gamma = 2`, `alpha = 0` | 0 / 1 | 19683 | 81 / 27 | 81 / 27 | all | 0 |
| `GF(3)` `beta = 1`, `gamma = 2`, `alpha = 1` | 0 | 19683 | 81 | 81 | all | 0 |

The counts are the expected ones: `2^5` rows on `[-4, 4]` symmetric about
`0`, `2^4` about `1` (cells `-4, -3` forced zero), `2^2` about `3`; over
`GF(3)`, `3^4` antisymmetric rows with `a_0 = 0`, `3^2` about `2`; for
`gamma/beta = 2 = -1` the condition `a_(k-n) = (-1)^(n+1) a_(k+n)` gives
`3^3` rows about `1`. The Rule 30 corollary: at each `T = 2..32` the edge
identities of Lemma A.6 hold, the row is symmetric about no cell, and none of
the 14 hybrid traces (Rules 90 and 150, `k in [-3, 3]`) is periodic within
the bounds; at `T = 0, 1` the row is symmetric about `0` only and exactly the
two centre traces are periodic, with period 1. The left-finite Rule 90
example of section 1.3 gives the centre `0, 1, 0, 0, ...`.

**`moving_observers_check.py`** (Theorem B; `H = 4096`, `T0 = 2048`,
`PMAX = 64`). The elementary rules satisfying (H1) to (H3) are enumerated:
`[30, 90, 150, 210]`. For Rule 30 with five finite seeds (`1`, `11`, `101`,
`1101`, `10011`) and for Rules 90, 150, 210 with the lone seed, the 11 reduced
speeds `p/q` with `q <= 4` in `(-1, 1)` times offsets `h in [-3, 3]`, plus
five admissible increment patterns times `h in [-2, 2]`, give 102 observer
pairs per (rule, seed); none is periodic within the bounds (0 of 816). The
controls that must be detected as periodic are: Rule 30 at speed `-1`
(periods `1, 2, 3, ...` found), Rule 30 at speed `+1` (same), Rule 254 at
speed `0` (same), Rule 60 at speed `0` (periods `2, 4, 6, ...`), and the
Rule 90 centre on its own (period `1`), the single-trace control of
section 2.6.

## 4. Reproduction

```sh
cd experiments/rule30/general-theorems
uv run --offline --no-project python mirror_classification_check.py          # 29 s; H T0 PMAX optional
uv run --offline --no-project python moving_observers_check.py               # 3 s; H T0 PMAX optional
```

Receipts: `mirror_classification_check.json`, `moving_observers_check.json`
in the same directory. Both scripts exit nonzero on any failed assertion.
Nothing else in the tree is read or written; the catalog is not updated by
this document.

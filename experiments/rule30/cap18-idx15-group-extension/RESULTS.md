# The index-15 guarded lift as a group extension: what Haar measure fixes and what it cannot

Date: 2026-09-29. Node `cap18_idx15` (route `p1-cap18`). Family
`213(13)^a1213(13)^b03`, initial tape `00`. Scope and pre-registered criteria:
[SCOPE.md](SCOPE.md). Artifacts: `group-extension-decomposition.json` (per-layer
exact rationals), `per-column.json` (fibre masses, accepted lines and classes of
every column), `verification.json` (independent re-check).

**Outcome.** The layer transition is a group extension. Every fibre map is one of
the eight affine maps `(a,b) -> (a+tb+e, b+c)`, so the fibre action is bijective.
This was already proved by `r30-gtb-triangular-extension-lemma` and is re-validated
here on every saved route. What fails is the inference from that structure to a
kept fraction. The whole deviation of the kept fraction from 1/2 lies in one
two-dimensional irreducible representation of the fibre group. Haar measure gives
that component zero weight, and the fibre algebra cannot bound it. Two families
built on the same algebra reach kept fraction 0. A positive lower bound therefore
cannot come from the group-extension structure alone. The open step is unchanged:
a statement about where the guard lines fall relative to the transported entries.

## 1. Notation

Pairs are labelled `x = 2a+b`, and z is `(a,b) -> (a+1,b)`, that is `x -> x^2`.

- For a column q of G_n, `nu_q` is its survivor mass on its four lifts, computed as
  in `r30-gtb-survivor-mass-lemma`.
- `A(q)` is its accepted guard line: one of `{0,1}`, `{2,3}`, `{0,3}`, `{1,2}`
  (`r30-gtb-balanced-guard-recurrence`).
- `mu_n = sum_q |nu_q|`, and the kept fraction is
  `k_(n+1) = sum_q nu_q(A(q)) / mu_n`.

## 2. Character decomposition

**Character decomposition theorem.** Let `chi_1(a,b) = (-1)^a` and
`chi_2(a,b) = (-1)^(a+b)`, and set `beta_q = (nu_q(chi_1), nu_q(chi_2))`. The following
hold at every depth.

1. **Fibre representation.** For each of the eight fibre maps
   `g = (t,e,c)`, `chi_i o g` is `+-chi_j`. The matrix `rho(g)` is:
   - `diag((-1)^e, (-1)^(e+c))` when t = 0;
   - the anti-diagonal matrix with entries `(-1)^e` and `(-1)^(e+c)` when t = 1.

   So `rho` is the faithful two-dimensional irreducible representation of the
   dihedral group of order 8, with `rho(z) = -I`. The other two characters,
   1 and `(-1)^b`, are fixed by z.
2. **Kept mass.** Let `s_q` be the signed unit vector of the character that is +1
   on `A(q)`:
   - `{0,1}` gives `(1,0)` and `{2,3}` gives `(-1,0)`;
   - `{0,3}` gives `(0,1)` and `{1,2}` gives `(0,-1)`.

   Then `nu_q(A(q)) = (|nu_q| + <beta_q, s_q>)/2`.
3. **Transport.** beta is carried along every return edge by `rho(edge)`. It lies in
   the fixed space of `rho(M_q)`, where `M_q` is the column's monodromy. That fixed
   space is 0 for z and the four-cycles, a line for either kind of reflection, and
   the whole plane for the identity.
4. **Layer formula.** Write `b_n = sum_q |beta_q|_inf / mu_n` for the bias budget and
   `A_n = sum_q <beta_q, s_q> / sum_q |beta_q|_inf` for the alignment. Then

   ```text
   k_(n+1) = 1/2 + b_n * A_n / 2,     0 <= b_n <= 1 - s_n,     -1 <= A_n <= 1.
   ```

   Here `s_n` is the self-sufficient share of `r30-gtb-survivor-mass-lemma`. In
   particular `k_(n+1) = 0` if and only if `b_n = 1` and `A_n = -1`.

Proof. Parts 1 and 2 are direct evaluations over the eight maps and the four guard
lines. Part 3 holds because the fibre mass over a column is the transport of a mass
that is uniform on the monodromy orbits of the entries (survivor-mass lemma), and
beta is linear in the mass. Part 4 sums part 2. The bound
`|<beta_q,s_q>| <= |beta_q|_inf <= |nu_q|` holds, with `beta_q = 0` on z and
four-cycle columns by part 3. □

This theorem restates the survivor-mass lemma's table in one formula; it is not a
new mechanism. The rows of that table that equal 1/2 are exactly the cases where
the fixed space of `rho(M_q)` is 0, or where the entries carry no `rho`-component.
Z-pair and fibre entries are the second case, since their beta is 0. The deviating
entries (0, 1/4, 3/4 and 1) are the reflection and identity columns, whose beta is
nonzero.

**Checks (computed and verified).** `group_extension_decomposition.py` recomputes
`nu_q` on every column of index-15 layers 5-19 and of the two controls in §4. It
asserts parts 2-4 exactly as rationals, on every column and every return edge:
4,752 index-15 columns and as many return edges. It also asserts that every column mass and kept
mass equals the unchanged `cap18_survivor_mass.column_masses`. Every stored route
permutation and local map is one of the eight affine maps, and all eight occur at
every layer checked but one.

`verify.py` does not import the analysis code. From the saved per-column data it
re-derives every layer and re-proves part 1 by enumeration. It matches:

- the lifetime census masses `mu_4..mu_16` in `cap18-survivor-mass.json`;
- the grid census value `mu_19 = 10137/2^32` in `cap18-mass-census-23.json`;
- the control kept fractions and `s_n` in `cap18-self-sufficient-share.json`.

Two corrupted copies, one with a swapped guard line and one with a doubled fibre
mass, are rejected.

## 3. The Haar prediction against the measured kept fraction

**Haar-determination refutation.** The strong form of the group-extension
hypothesis is refuted. It says the kept fraction is fixed by the uniform measure
on the fibre, and so equals exactly 1/2 at every layer. The fibre measure over a
column is Haar only when beta is 0. At guard-line and point layers, beta is nonzero
on the reflection and identity columns. The exact kept fractions of index 15 are
not 1/2:

| Layer | Type | k (exact) | b_n | A_n | s at layer-1 |
|---:|---|---:|---:|---:|---:|
| 5 | guard line | 1/2 | 1/7 | 0 | 0.357 |
| 6 | point | 29/56 | 2/7 | 1/8 | 0.500 |
| 7 | point | 17/29 | 19/29 | 5/19 | 0.207 |
| 9 | point | 67/136 | 1/2 | -1/34 | 0.324 |
| 10 | point | 38/67 | 41/67 | 9/41 | 0.328 |
| 11 | point | 159/304 | 81/152 | 7/81 | 0.349 |
| 13 | guard line | 111/212 | 20/53 | 1/8 | 0.311 |
| 14 | guard line | 55/111 | 251/666 | -6/251 | 0.239 |
| 15 | guard line | 653/1320 | 159/440 | -14/477 | 0.292 |
| 16 | point | 2513/5224 | 571/1306 | -99/1142 | 0.409 |
| 19 | guard line | 10137/20104 | 1515/5026 | 17/606 | 0.362 |

Layers 8, 12, 17 and 18 are fibre or z-pair layers, where `b_n = 0` and `k = 1/2`
exactly. The census values at layers 20-23 (`r30-cap18-index15-mass-census-layers-19-20`,
`r30-cap18-index15-mass-census-layer-21`, `r30-cap18-index15-mass-census-layers-22-23`) are also different from 1/2. The kept fraction is also not a function of the
layer type: the guard-line layers alone give 1/2, 111/212, 55/111, 653/1320 and
10137/20104. That refutes only a per-type constant. A finite base driven from a
non-stationary distribution would also give varying values. The finite quotients
of the base are refuted separately by the records cited in §5.

**Bias budget and alignment on index 15.** At every computed guard-line or point layer of index 15, `b_n` lies
in [1/7, 19/29] = [0.143, 0.655], so no computed layer is near the necessary
condition `b_n = 1`. `|A_n|` is at most 5/19 = 0.263 over layers 5-19 and at most
99/1142 = 0.087 over layers 13-19. The guard's character is close to uncorrelated
with the transported bias. That is the quantitative content of the equidistribution
statement that section 9 of RESULTS-guarded-two-block-lift.md names as open. It is
measured on 11 layers, not proved.

## 4. Why the fibre structure cannot give a lower bound

**Fibre-algebra no-go.** Some hypotheses are shared by all six two-parameter
capacity-18 families:

- the fibre maps are dihedral;
- the fibre mass over a column is uniform on the monodromy orbits of its entries;
- entry types and monodromy classes are classified by the same scheme (not the
  same per-family distribution).

No proof that uses only these hypotheses can give a positive lower bound on the
kept fraction. It would apply unchanged to the two known-mortal families, and
those reach kept fraction 0. This does not exclude base statements about the
guarded columns themselves. For example, a proof that `s_n > 0` at every layer
would give `k >= s_n/2 > 0`, and index 15 differs from the controls in exactly
that quantity. Such a statement is about the base, not the fibre
(`r30-cap18-self-sufficient-share-not-a-finite-discriminator` records that a finite
prefix of `s_n` does not predict it).

Proof. Take the fibre masses `nu_q` as given. Suppose the only thing known about
each accepted line is that it is a guard line. Then both endpoints `(1-b_n)/2` and `(1+b_n)/2`
of the admissible range are attained: pick `s_q` against, or along, the larger
component of `beta_q` in each column. The fibre algebra constrains `nu_q` and `beta_q`, not
`s_q`. `s_q` is the fixed suffix scanned over the whole column, a function on the
base. The lower end is attained at `b_n = 1` in the controls below. □

**Control families (computed and verified).** Index 5 is `21213(13)^a031(31)^b303`,
empty at depth 23. Index 27 is `3031(31)^a3031(31)^b303`, empty at depth 16. Both
are closed by `r30-cap18-joint-three-closed` and
`r30-cap18-guarded-lift-reproduces-two-closed-seam-certificates`. They have the same
eight fibre maps, all present, and the same entry-type and monodromy classification.

- Their empty layers carry exactly the signature the theorem requires:
  `k = 0, b_n = 1, A_n = -1` (index 5 at layer 23, index 27 at layer 16).
- Before dying, index 5 keeps exactly 1/2 at every layer from 13 to 22, and
  index 27 at every layer from 12 to 15.
- `b_n = 1` also occurs without death: at 9 earlier layers of index 5 and 7 of
  index 27. There `A_n` is 1, 3/4, 0 or -3/7.

A run of kept fractions at or near 1/2 therefore does not predict the next layer.
Neither does `b_n = 1` on its own. Only `A_n = -1` does, and that is the same thing
as `k = 0`.

## 5. Non-injective maps and Perron-Frobenius

No fibre map is non-injective. The only loss of mass is the guard, which keeps two
of four pairs. The survivor process is a group extension with killing, over a base
G_n that grows at every layer: 8 columns at depth 4, 2,560 at depth 19. A
Perron-Frobenius lower bound needs a fixed finite nonnegative transfer matrix. Three
finite quotients of the base are already refuted:

- `r30-cap18-index15-window-quotient-refuted`;
- `r30-cap18-index15-monodromy-mask-nonfactorization`;
- `r30-cap18-index15-free-group-invariant-nonfactorization`.

The class-level flow changes with depth (`r30-cap18-index15-class-flow-dispersion`).
No invariant-measure argument is available on the data, so none is claimed. Measured: `mu_n <= 1.31 * 2^-n` at every computed
depth. Whether `mu_n -> 0` is not proved. It would need infinitely many halving
layers, or a bound on k below 1, and the schedule of halving layers is computed
only to depth 38.

## 6. What a positive kept fraction would and would not imply

**Kept-fraction equivalence.** The following are equivalent: `k_n > 0` at every
layer; `G_n` is nonempty for all n; `mu_n > 0` for all n; and the family is not
uniformly mortal. The last means that the lifetimes of its members are unbounded.
A uniform bound `k_n >= delta > 0` is sufficient for this, not necessary. Kept
fractions tending to 0 without reaching it would still give unbounded lifetimes.

It would not give an immortal member. Nonempty `G_n` for all n gives, by
compactness, a 2-adic parameter pair surviving every guard. An integer pair (a,b)
needs a surviving branch whose 2-adic expansions end in zeros, and nothing here
supplies one. The integer pairs are countable and so form a Haar-null set.
Individual mortality of every member therefore stays possible whatever the masses
are. For node `cap18_idx15`:

- A positive lower bound would refute the node's uniform-D conjecture. It would
  close the seam against the uniform-mortality route, not for it.
- `k = 0` at one layer, which this analysis shows is equivalent to `b_n = 1` and
  `A_n = -1` there, would close the seam by uniform mortality.

Neither is decided. Neither bears on P1 beyond this route obligation.

## 7. Status summary

- Proved: the character decomposition theorem (§2), the fibre-algebra no-go (§4),
  and the kept-fraction equivalence (§6).
- Computed and verified: the decomposition identities on every column of index-15
  layers 5-19 and of both controls, and the `b_n`, `A_n` and exact k table (§3).
- Refuted: the Haar-determination form of the group-extension hypothesis (§3).
- Open: a lower bound on `A_n` above -1, or on `b_n` below 1, at every guard-line and
  point layer. Either is a statement about the guard function `s_q` on the base, not
  about the fibre.

Reproduction:
`uv run --no-project --with numpy python group_extension_decomposition.py` (753 s,
mostly index 5's deepest layers), then `uv run --no-project python verify.py`.

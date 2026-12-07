# Eventually periodic future tapes lie outside every finite signed-word orbit

Date: 2026-09-29. Target node: `cap18_idx34`. Parent:
[RESULTS-ORDERED-DEFECT.md section 6](../cap18-prefix-relations/RESULTS-ORDERED-DEFECT.md#6-constant-targets-cannot-be-reached-with-negative-integer-parameters)
(`r30-cap18-idx34-ordered-defect-dictionary`).

Status: **proved** for every eventually periodic scalar tape, of every period
and preperiod, by a written argument. An explicit tail-cycle certificate is **computed**
for all 30,208 tapes with primitive period at most 8 and minimal preperiod at
most 6. The verifier re-derives each tape's (prefix, cycle) from the retained
signature for 566 of them, and checks all 24 tail-class orbits
independently. For the remaining tapes, only the producer assigns the tape
to its class. The pre-registered question in
[SCOPE.md](SCOPE.md) asked for a bound `P`; the written theorem removes it.

## Setting

A scalar tape is `t=(t_0,t_1,...)` in `{0,1}^N`; `sigma` is the left shift.
`sig(t)` is the infinite temporal column (pairs `x_0,x_1,...`) whose
length-`j` prefix is the retained guarded signature
`cumulative_history_transfer.signature(t[:j])`: the unique column that passes
every chronological guard with future scalars `t`. The map `sig` is
injective, since `t_j` is read off from `x_0..x_j`. A column is *finite* if
it is eventually zero. As in the parent, `H=A^-1`, `A=F_(0,0)`,
`V_N={x : H^N x finite}` and `V_inf` is the union of the `V_N`.

Inverting `A` (state `(U_(i-1), u_(i-1) OR V_(i-1))`, initial state zero)
gives the left-looking block form with zero padding

```text
(H O)_i = ( U_i XOR (V_i OR U_(i-1)),
            V_i XOR (V_(i-1) OR (U_(i-1) XOR U_(i-2))) ),    O_i = (U_i,V_i).   (1)
```

`tau` flips the low bit of pair 0; `c.y` prepends the pair `c` to column `y`.

## 1. The history-shift identity

**History-shift identity.** For every infinite scalar tape `t`,

```text
sig(t) = tau H( (3 - t_0) . sig(sigma t) ).                              (2)
```

The prepended pair `3-t_0` is the birth symbol appended after the first
update.

**Proof.** Let `y_j(k)`, `0<=k<=j`, be the pair after the incoming column pair
`x_j=y_j(0)` has crossed the first `k` symbols of the birth suffix at update
`j`. The suffix at update `j` is `y_(j-1)(1),...,y_(j-1)(j-1)` followed by the
birth symbol `3-t_(j-1)`; write `y_(j-1)(j) := 3-t_(j-1)`. The guard is
`y_j(j)=3 t_j`. One scan step sends `(u,v)` across the symbol `(a,b)` with
carried high bit `p` (the high bit of the preceding old symbol, or of
`x_(j-1)` at `k=0`) by `v'=v XOR (p OR b)`, `u'=u XOR (v' OR a)`. Its inverse is
the retained backward-scan recurrence, equation (4) of
[RESULTS-variable-length-episode-composition.md section 5](../../../docs/rule30/RESULTS-other/RESULTS-variable-length-episode-composition.md#5-a-stronger-uniform-bound-on-each-episode),
written here in `(j,k)` coordinates:

```text
y_j(k) = inv(y_j(k+1), y_(j-1)(k+1), high y_(j-1)(k)),
inv((U,V),(a,b),p) = (U XOR (V OR a), V XOR (p OR b)),       0<=k<j.       (3)
```

The recurrence (3) and its boundary data `y_i(i)=3t_i`,
`y_(i-1)(i)=3-t_(i-1)` are invariant under `(j,k) -> (j-m,k-m)`, and the
values in columns `k>=m` never read a column `k<m`. Hence the following
translation law, which is the principle the retained panel argument in
[panel/transcript4.md](../panel/transcript4.md) uses to identify site `p` at time
`n` with site zero at time `n-p`:

```text
y_j(k) = sig(sigma^k t)_(j-k)          for all j >= k >= 0.                (4)
```

Put `O_j=y_j(1)`, so `O=(3-t_0).sig(sigma t)` by (4). Then (3) at `k=0`
reads `x_j = inv(O_j, O_(j-1), high x_(j-1))` for `j>=1`, with `x_0=3t_0`.
At `j=0`, (1) gives `(H O)_0=(U_0 XOR V_0, V_0)`: `O_0=3` (`t_0=0`) gives `1`
and `O_0=2` (`t_0=1`) gives `2`, while `x_0` is `0` or `3` respectively. The
high bits agree and the low bits differ. Inductively, if the high bits of `x_(j-1)`
and `(H O)_(j-1)` agree, the high bit of `x_j` is `U_j XOR (V_j OR U_(j-1))`
and its low bit is
`V_j XOR (V_(j-1) OR (U_(j-1) XOR (V_(j-1) OR U_(j-2))))`, which equals
`V_j XOR (V_(j-1) OR (U_(j-1) XOR U_(j-2)))` by cases on `V_(j-1)`. That is
(1) at `j`. So `x` and `H O` differ exactly in the low bit of pair 0,
which is (2).

## 2. V-membership is shift-invariant

**Shift-invariance of V-membership.** For every tape `t` and `N>=0`,
`sig(t)` lies in `V_N` if and only if `sig(sigma t)` lies in `V_(N+1)`. In
particular `sig(t)` lies in `V_inf` iff `sig(sigma^m t)` does, for any `m`.

**Proof.** Three facts about (1). (a) `H` fixes zero and maps finite columns
to finite columns, so `V_N` is contained in `V_(N+1)`. (b) For `i>=2N`,
`(H^N z)_i` is one fixed function of `z_(i-2N),...,z_i`; so columns differing
only below index `m` have `H^N`-images differing only below `m+2N`. (c) By
the same locality, `(H^N (c.y))_i = (H^N y)_(i-1)` for `i>=2N+1`, so
`H^N(c.y)` is finite iff `H^N y` is. By (2),
`H^N sig(t) = H^N tau H((3-t_0).sig(sigma t))`; by (b) this is finite iff
`H^(N+1)((3-t_0).sig(sigma t))` is, and by (c) iff `H^(N+1) sig(sigma t)` is.
For the last sentence, if `sig(sigma t)` lies in `V_M` it lies in
`V_(max(M,1))` by (a), so `sig(t)` lies in `V_(max(M,1)-1)`.

## 3. No eventually periodic tape has a signature in any V_N

**Periodic-tape orbit obstruction.** For every eventually periodic scalar
tape `t = w v^infinity`, of any period and any preperiod, `sig(t)` lies in no
`V_N`. Consequently `sig(t) != W(0)` for every finite signed word `W` in the
four column-letter automorphisms.

**Proof.** First let `u=v^infinity` be purely periodic with period `p`, and
suppose `sig(u)` lies in `V_N`. Pick `k` with `kp>=N`. Then
`sig(sigma^(kp) u)=sig(u)` lies in `V_(kp)`, and `kp` applications of section 2
give `sig(u)` in `V_0`: `sig(u)` is finite. Every rotation `sigma^i u` is
periodic with signature in `V_inf` by section 2, so the same argument makes
every `sig(sigma^i u)` finite. By (4) and `sigma^p u=u` there is `D` with
`y_j(k)=0` whenever `j-k>=D`.

Write `R_d(k)=y_(k+d)(k)` for `d>=-1`, `k>=0`. By (4), `R_d(k)=sig(sigma^k u)_d`
is `p`-periodic in `k` for `d>=0`, and `R_(-1)(k)=3-u_(k-1)` for `k>=1`. Recurrence
(3) reads `R_d(k)=inv(R_(d-1)(k+1), R_(d-2)(k+1), high R_(d-1)(k))`, and
`inv(0,o,0)=o`. So if `R_d` and `R_(d-1)` vanish identically, `R_(d-2)(k)=0`
for all `k>=1`, hence for all `k>=0` when `d-2>=0` by periodicity. Descending
from `R_(D+1)=R_D=0` reaches `R_1=R_0=0`, and then `R_(-1)(k)=0` for
`k>=1`, contradicting `3-u_(k-1)` in `{2,3}`.

For `t=w v^infinity`, section 2 gives `sig(t)` in `V_N` iff
`sig(v^infinity)` in `V_(N+|w|)`, which was just excluded. The final sentence
is the parent's result that every `W(0)` lies in some `V_N`.

The constant case of the parent is the period-one instance: `sigma u=u`,
and (2) says `H` carries the tail of `(03)^infinity` to a shift of itself,
which is the parent's exchange of the tails `03` and `30`.

**Corollary (tail cycle).** For purely periodic `u`, (2) and fact (c) show that
`H` maps the periodic tail of `sig(sigma u)` to a shift of the tail of
`sig(u)`. On shift classes of periodic tails, `H` therefore permutes the
classes of `sig(sigma^i u)`, `0<=i<p`, cyclically, and none is the zero class.
This is the finite cycle of tails requested in [SCOPE.md](SCOPE.md), written
for every period at once.

## 4. Computed certificate

**Enumerated tail-cycle certificate.** For every primitive period `v` with
`|v|<=8` and minimal preperiod `w` with `|w|<=6` (30,208 tapes), the exact
signature is eventually periodic, its tail lies in one of 24 shift classes,
and the `H`-orbit of every class closes without the zero class. All 24
class orbits and 566 of the per-tape signatures are independently
re-derived.

[build_periodic_tapes.py](build_periodic_tapes.py) computes `sig(w v^inf)`
exactly as an eventually periodic column, by running the row recurrence of
section 3 on rows stored as a length-`|w|+1+p` window with periodic
extension (every row is periodic from index `|w|+1`, since (3) at `k` reads
only `k` and `k+1`), and stopping at the first repeated pair of rows. It then
iterates `H` on the shift class of the periodic tail until the class repeats.
The enumeration covers every primitive `v` with `|v|<=8` and every `w` with
`|w|<=6` whose last letter differs from the last letter of `v` (so `w` is the
minimal preperiod), 30,208 tapes in all. Every signature is eventually
periodic, as the finite row state forces. The periodic tails fall into 24
shift classes, with minimal periods 2, 28, 30, 90, 150, 276, 310, 644, 728,
1016, 1316 and 5200. For each class the `H`-orbit of classes closes after one
or three steps without meeting the zero class: no exception. Classes can be
shared across tape periods: the period-28 class of `(01)^infinity` is also
that of every primitive period-4 tape in the enumeration. The one- and
three-step closures match the corollary, since a cycle of rotation classes
has length dividing the tape period. These data corroborate sections 1-3;
they are not used in the proofs.

[verify_periodic_tapes.py](verify_periodic_tapes.py) does not import the
producer. It takes signatures from the retained constructor and `H` from the
inverted retained letter permutation, and checks: identity (2) on all 16,382 tapes of
length 1 to 13 and 60 seeded random tapes of length 160; the translation law
(4) cell by cell on 40 random tapes; every saved (prefix, cycle) against the
retained signature through `d0+2q` pairs, for all tapes with `|v|<=5`,
`|w|<=3` and a seeded sample of 150 further tapes with `d0+2q<=1500`; the
zero-free `H`-orbit of every one of the 24 tail classes, with `H` applied to
explicit periodic columns; and the rotation law `H[sig(sigma u)]=[sig(u)]` on
every purely periodic tape. Corrupted controls must fail and do: (2)
without `tau`, (2) with birth pair `3t_0`, a saved cycle with one flipped
pair, and the tails `2^infinity` and `(23)^infinity`, whose `H`-orbits reach
zero (in one and three steps). The finite checks test the implementation;
sections 1-3 prove the all-period statement.
Results are in [verification.json](verification.json).

```sh
uv run --no-project python experiments/rule30/cap18-idx34-periodic-tapes/build_periodic_tapes.py --max-period 8 --max-preperiod 6
uv run --no-project python experiments/rule30/cap18-idx34-periodic-tapes/verify_periodic_tapes.py
```

## 5. What this closes for seam 34, and what it leaves

Proved:

- For integer parameters `a,b` of either sign, including virtual negative
  exponents, the family-34 endpoint `D^2 S D^(a+b) E_(a+b-1)...E_a P(0)` is a
  finite signed word applied to zero, so if it passes every guard its future
  scalar tape is not eventually periodic. This replaces the parent's
  "constant tape" by "eventually periodic tape of any period". The argument
  uses only membership in some `V_N`, so it holds for every column of the
  form `W(0)`, not only for family 34.
- The set `S={t : sig(t) in V_inf}` is countable (`sig` is injective, `H` is
  a bijection and there are countably many finite columns), satisfies
  `t in S` iff `sigma t in S`, and contains no eventually periodic tape.

Retained, not new here: for physical finite frontiers (nonnegative
parameters realized by an actual original), an immortal survivor with an
eventually periodic scalar tail is already excluded by the panel argument
`L <= r+3p-1` in
[panel/transcript4.md](../panel/transcript4.md) ("exclusion of every
eventually periodic scalar tail"), which was not re-audited here and is not a
catalog record. The new scope is the virtual signed-word orbit, as in the
parent.

Open:

- Aperiodic tapes in `S`. Section 2 does not bound `N` along the shift orbit
  of an aperiodic tape, and `S` may or may not be empty. Nothing here bears
  on uniform mortality.
- Noninteger 2-adic parameters. A 2-adic pair `(alpha,beta)` defines a
  column, but that column need not lie in any `V_N`, and sections 2 and 3
  then give no constraint. The 2-adic limit is exactly where the obstruction
  has no hold. Remark, inherited from the parent's section 6 and not proved
  here: since the letters act at each finite depth by permutations of
  power-of-two order, each finite-depth prefix of a 2-adic endpoint is an
  integer endpoint's prefix. So a 2-adic column passing every guard would give
  integer endpoints surviving every prescribed finite horizon. That direction
  alone makes the alternative incompatible with uniform mortality. No
  finite-depth computation separates it from integer parameters.

Conjectured: none. Refuted: none.

New here: identity (2), the shift-invariance of section 2, and the
obstruction of section 3. Recurrence (3) and translation law (4) are
retained.

Not claimed: mortality of any member of seam 34, a lifetime bound, or any
statement about P1 beyond this family's virtual-parameter alternatives.

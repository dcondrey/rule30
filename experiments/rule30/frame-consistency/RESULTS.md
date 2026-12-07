# Frame consistency: the obligation, its collapse, and the Rule 210 analogue

Date 2026-09-29. Directory `experiments/rule30/frame-consistency/`. Pre-registration in
`SCOPE.md`; the one computation is `frame_check.py` (output `frame_check.json`, 2.5 s);
`verify.py` writes `verification.json`. Nothing here changes a status. The outcome is the
pre-registered collapse: the frame-consistency obligation is a restatement of P1, and every
variant that does not collapse is a strictly stronger open statement about a whole class of
seeds rather than a step towards the singleton.

## 0. Notation

`s(t,x)` is the lone-seed Rule 30 diagram, `c_t = s(t,0)`, `r_t = s(t,1)`, `l_t = s(t,-1)`.
The rule is `s(t+1,x) = s(t,x-1) XOR (s(t,x) OR s(t,x+1))`; left permutivity is the
rearrangement `s(t,x-1) = s(t+1,x) XOR (s(t,x) OR s(t,x+1))`. For two sequences
`c, r in {0,1}^N`, `Phi(c,r)` is the array on `{(t,x) : t >= 0, x <= 1}` obtained by
placing `r` in column 1, `c` in column 0, and filling column `x-1` from columns `x, x+1` by
the rearrangement (`Phi(c,r)(t,-1) = c_(t+1) XOR (c_t OR r_t)` is the pin,
`r30-gap-pin-biconditional-eventually-periodic`). Every cell of `Phi(c,r)` is a finite
function of `(c,r)`; the cell `(t,x)`, `x <= 0`, reads `c` and `r` on `[t, t-x+1]`. The
left light-cone frame of any array `a` on this domain is `L_j^a[t] = a(t,-t+j)`, defined for
`j <= t+1`, and the singleton's frame is `L*_j[t] = s(t,-t+j)` with the proved recurrence
`L*_j[t] = L*_(j-2)[t-1] XOR (L*_(j-1)[t-1] OR L*_j[t-1])` and `L*_j = 0` for `j < 0`
(`df6106beed811854`, `e186a5b52c7a2597`).

"`c` is eventually periodic" is written without an onset variable as: there is `p >= 1`
with `{t : c_(t+p) != c_t}` finite. Its negation, the form used below, is: for every
`p >= 1`, `c_(t+p) != c_t` for infinitely many `t`.

`E` is the class of Rule 30 diagrams whose seed `u = s(0,.)` is supported on `x >= 0` with
`u(0) = 1` (finite or infinite support). Every diagram in `E` has `s(t,x) = 0` for `x < -t`
and `s(t,-t) = 1`, so its frame satisfies the same recurrence with the same boundary
`L_(-1) = L_(-2) = 0`. The singleton is `u = 1`.

## 1. The obligation

**Frame-consistency obligation.** For a set `Pi` of frames containing the singleton's frame
`L*`, the frame-consistency obligation is

```text
FC_Pi :  for every pair (c, r) in {0,1}^N x {0,1}^N whose reconstruction Phi(c,r) has
         L^Phi(c,r) in Pi, and for every p >= 1,   c_(t+p) != c_t  for infinitely many t.
```

It quantifies over the tails of `c` only; no onset appears. Three choices of `Pi` are the
ones the task names, and they exhaust what the catalog proves about `L*` for all time:

- `Pi_cell = {L*}`: the frame cell by cell (the singleton's frame is computable, so it is
  "known" in the strongest sense).
- `Pi_edge = {L : L_j = 0 for j < 0, L_0 = 1}`: the empty left light cone with the edge
  cell on. This is the only boundary information the recurrence uses.
- `Pi_nest = {L : every L_j, j >= 0, is eventually periodic in t with period a power of 2}`,
  optionally sharpened by the depth table (`3, 8, 29, 400, 87867` for periods
  `2, 4, 8, 16, 32`). Its all-time part is proved (section 2); the depth table is computed.

For any `Pi` with `L* in Pi`, `FC_Pi` implies P1: instantiate `(c,r) = (c*,r*)`, whose
reconstruction is the singleton's closed left half-plane and whose frame is `L*`. So every
version of FC is at least as strong as P1, and the only question is what it adds.

## 2. What is proved about the frame holds for the whole class `E`

**Frame nested periodicity is a theorem for every diagram in `E` and for all four rules of
the control family.** With `L_(-1) = L_(-2) = 0`, the recurrence makes the vector
`(L_0[t], ..., L_D[t])` an autonomous finite-state system for every `D`, so each `L_j` is
eventually periodic. The periods are powers of two by induction on `j`: once `L_(j-2)` and
`L_(j-1)` are eventually `g`-periodic, `L_j[t] = a_t XOR (b_t OR L_j[t-1])` with `a, b`
eventually `g`-periodic, and each one-step map `x -> a XOR (b OR x)` is constant (`b = 1`)
or the affine map `x -> a XOR x` (`b = 0`); a composition of `g` such maps is constant, the
identity or `NOT`, so `L_j` is eventually `g`- or `2g`-periodic. The same argument runs for
Rule 210 (`x -> a XOR (NOT b AND x)`, again constant or `a XOR x`), Rule 150
(`x -> a XOR b XOR x`) and Rule 90 (`x -> a XOR x`). Nothing in it uses the seed beyond the
empty left cone, and nothing in it uses the absorbed value, `F(1^Z) = 0^Z`, `11` creation or
the right-trace exclusions: in the language of `ATTACK-REFORMULATION.md` it is column-blind
and Rule 210-shared. The first entries are explicit for all of `E`: `L_0 = L_1 = 1`,
`L_2 = 0`, `L_3` alternating from `t = 0`, `L_4` eventually `1`, `L_5 = NOT L_3`.

**The depth-table entries `3, 8, 29, 400` are seed-independent across the six seeds tested
(computed).** `frame_check.py` builds the diagram to `T = 3000`, extracts `L_j` for
`j <= 420`, checks the recurrence cell by cell (zero violations in all eight cases), and
reads eventual periods on `t in [1500, 3000)`. For the seeds `1`, `11`, `101`, `1001`,
`10001`, `1 0^7 1` the first depth whose eventual minimal period is `2, 4, 8, 16` is
`3, 8, 29, 400` in every case, and the eventual periods of `L_0 .. L_40` agree entry for
entry. This is a computation at six seeds and depth 420, not a proof of seed-independence;
it decides the only thing the pre-registration asked of it, namely that the depth table does
not single out the singleton inside `E`. Two readings of the table are distinguished: the
published numbers are the *first* depths at which the minimal period `g` occurs; the largest
depth `D` with every `L_i`, `i <= D`, eventually of period dividing `g` is one less than the
next entry (`7, 28, 399` for `g = 2, 4, 8`), because `L_3` is the first non-constant frame
and `L_4` is eventually constant.

**The empty-cone condition cannot be dropped from `Pi` (proved).** The zero array is a Rule
30 diagram with a nested-periodic frame and eventually periodic centre, and it is
`Phi(0,0)`. So `FC_(Pi_nest)` without the edge condition is false, not merely empty. With the
edge condition, `Pi_edge` and `Pi_edge AND Pi_nest` define the same obligation, because every
`Phi(c,r)` with an empty left cone and `L_0 = 1` is (the left part of) a diagram in `E`, and
section 2's theorem then supplies nested periodicity for free.

An incidental observation from the same run, computed only to 60 steps and not pursued: the
seeds `1`, `11`, `101` and `1011` have identical column 0 through `t = 60`, while `1001`
departs at `t = 7` and `111` at `t = 3`. Column 0 alone therefore does not identify the seed
inside `E`; the pair `(c, r)` does identify the closed left half-plane.

## 3. Classification

**Classification.** FC collapses. With `Pi_cell`, the hypothesis `L^Phi(c,r) = L*` forces
`Phi(c,r)(t,0) = L*_t[t] = c*_t` and `Phi(c,r)(t,1) = L*_(t+1)[t] = r*_t`, so the only
pair in the quantifier is `(c*, r*)` and `FC_(Pi_cell)` reads "for every `p`,
`c*_(t+p) != c*_t` infinitely often", which is P1 verbatim; by `23894e5200c348d9` and
`73a5bb062873a7de` it is also R1 verbatim. The reason is structural, not a matter of
phrasing: left-permutive reconstruction from `(c,r)` *is* the diagram, so demanding that
the reconstruction reproduce the singleton's frame demands `(c,r) = (c*,r*)`, and the
obligation is then a statement about `c*` and nothing else. `FC_(Pi_cell)` settles no finite
instance that P1 does not (Discipline (iii) of `ATTACK-REFORMULATION.md`), names no
closing step from (A)-(D), and is a restatement for `formal_reductions`, not a rung.

With the weakest admissible `Pi` (`Pi_edge`, equivalently `Pi_edge AND Pi_nest`, equivalently
the depth table to the computed depth), the obligation is

```text
FC_E :  no diagram in E has an eventually periodic column 0,
```

which implies P1 (the singleton is in `E`) and is strictly stronger in form: it is P1 asserted
simultaneously for every seed supported on `x >= 0` with `u(0) = 1`, including infinite seeds.
Whether `FC_E` is equivalent to P1 is open; the catalog's nearest fact is Kopra's theorem
that no nonzero finite seed has two adjacent eventually periodic columns (cited in
`73a5bb062873a7de`), which does not exclude a single eventually periodic column for some
seed in `E`. If some `u in E` had an eventually periodic column 0, `FC_E` would be false
while P1 could still be true. Either way `FC_E` is not a step towards P1: a proof of it is a
proof of P1 uniform over `E`, and it isolates no mechanism that the singleton case lacks.

Why no intermediate `Pi` helps. The centre column is the diagonal of the frame,
`c_t = L_t[t]`, which samples each `L_j` exactly once, at `t = j`, inside the transient of
`L_j` (the measured relative preperiod `d(j)` is `275` at `j = 1024` and `29,457` at
`j = 87,867`, `RESULTS-ordered-wedge-glide.md` section 2). Every proved all-time property of
`L*` concerns the periodic tails of the `L_j`, which are reached only after `c` has passed.
So the tail structure of the frame is logically silent about the tail of `c`, and any
non-collapsing `FC_Pi` must encode singleton-specific *transient* information about the
`L_j` (the phases and preperiods that determine the doubling depths, the unproved doubling
law of `RESULTS-ordered-wedge-glide.md` section 4). In `(c,r)`-coordinates that information
is nothing but the values of `(c*, r*)` on finite windows, and a `Pi` built from finitely
many of them is satisfied by every `(c,r)` agreeing with `(c*,r*)` on those windows, hence by
eventually periodic `c` (change `c*` beyond the window). A non-collapsing variant would need
an all-time frame property that (i) is proved for the singleton, (ii) fails for some diagram
in `E` with an eventually periodic column 0, and (iii) is derived from the OR (items (A)-(D)
of the admissibility test); no such property is in the catalog, and section 2 shows the
frame properties that are proved are shared by the entire class and by Rule 210.

## 4. The Rule 210 analogue

**Rule 210 analogue.** Rule 210's singleton coincides with Rule 90's
(`r30-control-rule-family`), so its frame is Pascal mod 2 in light-cone coordinates:
`L_j[t] = C(t, j/2) mod 2` for even `j` and `0` for odd `j`, exactly periodic from `t = 0`
with period `2^bitlength(j/2)` (Lucas), and its depth table under the "largest depth with
all periods dividing `g`" reading is `2^(k+1) - 1 = 3, 7, 15, 31, 63` for `g = 2^k`,
`k = 1..5`, confirmed by `frame_check.py` for both Rule 210 and Rule 90 with zero recurrence
violations. Its centre is `1 0 0 0 ...`, eventually periodic with period 1. Define
`FC^210_Pi` by replacing the rule in `Phi` and `L*` by Rule 210's. Then `FC^210_(Pi_cell)`
collapses in the same way to "the Rule 210 singleton centre is not eventually periodic",
which is false; and `FC^210_E` is false with the singleton itself as witness. So the
required control outcome holds: FC_210 is false, and FC is admissible on the letter of the
test. It is admissible for the same reason P1 itself is, because it *is* P1: the
admissibility test judges a proof's separating step, FC has no proof, and a restatement of a
prize statement passes the test vacuously. The Rule 210 frame also shows what the frame's
order does and does not carry: Rule 210's frame is globally structured (2-automatic) and
periodic at every depth with no transient, its centre is periodic, and the two facts are
consistent because the centre is the diagonal `L_t[t] = C(t, t/2) mod 2 = [t = 0]`; the
same diagonal sampling that makes Rule 30's frame tails silent about `c*` makes Rule 210's
frame consistent with a periodic centre.

## 5. Status summary

- Proved: section 1's implication `FC_Pi => P1` for every `Pi` containing `L*`; section 2's
  class-wide nested periodicity for all four rules; the empty-cone necessity; section 3's
  collapse `FC_(Pi_cell) <=> P1 <=> R1` and the reduction `FC_(Pi_edge) <=> FC_E`; section
  4's Rule 210 frame formula and the falsity of every `FC^210`.
- Computed: zero recurrence violations to `T = 3000`, depth 420, eight cases; the depth
  table `3, 8, 29, 400` at six seeds in `E` and `3, 7, 15, 31, 63` for Rules 210 and 90;
  the column-0 coincidence of `1`, `11`, `101`, `1011` to `t = 60`.
- Open: whether `FC_E` is equivalent to P1, i.e. whether some seed in `E` has an
  eventually periodic column 0.
- Refuted: FC as a candidate closing step. Its only non-collapsing form is a strict
  generalisation of P1 with no separating mechanism.

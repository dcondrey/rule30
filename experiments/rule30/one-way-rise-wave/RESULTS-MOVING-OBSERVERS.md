# Left-edge coordinates and adjacent moving observers

Date: 2026-09-25; positive-speed extension: 2026-09-27. Exact coordinate
identities and a written uniform extension of the adjacent-column
obstruction throughout the open light cone. P1, R1, and BWH+ / PSI remain open.

## 1. The lossless frame change and its boundary

Let `x_i(t)` be a nonzero left-finite Rule 30 diagram, with initial leftmost
one at `L_0`. Its left edge is `L(t)=L_0-t`: the cell just outside the old
edge becomes one, and every cell farther left remains zero. If the row is
also right-finite, its rightmost one satisfies `R(t)=R_0+t`, since the local
triple at the newly reached right cell is `100`, whose output is one. These
two facts do not assert reflection symmetry of the rule.

Define

```text
y_j(t) = x_(L_0+j-t)(t).
y_j(t+1) = y_(j-2)(t) XOR (y_(j-1)(t) OR y_j(t)).        (1)
```

All `j<0` are permanently zero, `y_0=1`, and `y_1(t)=1` for every `t>=1`.
For the singleton seed `y_1(0)=0`, so the permanent `11` boundary starts at
time one, not at time zero. The full field transformation is invertible:
`x_i(t)=y_(i-L_0+t)(t)`.

For the singleton at the origin this gives exactly

```text
c_t = y_t(t),          r_t = y_(t+1)(t).                 (2)
```

Thus the center and its neighbor are a diagonal and a superdiagonal of a
one-sided triangular system. The full coordinate change loses no information;
selecting only one observer trace is a restriction of that information.

This frame is already used by the repository's shifted generator and by
[RESULTS.md, section 3](RESULTS.md). That section proves every fixed prefix
`y_0,...,y_D` eventually periodic with power-of-two period, by composing the
four possible unary Boolean updates over the preceding prefix's period.
The index in (2) grows with time, so no fixed-prefix theorem controls it.
The [boundary-transfer report](RESULTS-POLAR-TRANSFER.md) also shows why
unbounded fixed-strip periods alone do not prove diagonal nonperiodicity.

## 2. Rational observers and their phase clock

For an integer path `a(t)`, set `z_j(t)=x_(a(t)+j)(t)` and
`delta(t)=a(t+1)-a(t)`. Direct substitution gives

```text
z_j(t+1) = z_(j+delta(t)-1)(t)
              XOR (z_(j+delta(t))(t) OR z_(j+delta(t)+1)(t)). (3)
```

For `a(t)=h+floor(p*t/q)`, where `q>0`, the increments have period `q`, and
`a(t+q)=a(t)+p`. A noninteger rational-speed frame therefore has a periodic
update clock; adjoining the phase `t mod q` makes the frame autonomous. The
left-edge frame is the special case `p=-1,q=1,h=L_0`.

## 3. Adjacent moving traces cannot both be periodic for -1 < p/q < 1

**Theorem.** For every nonzero left-finite Rule 30 row, every integer offset
`h`, and every pair of integers `p,q` with `q>0` and `-q<p<q`, the traces

```text
x_(h+floor(p*t/q))(t),    x_(h+floor(p*t/q)+1)(t)
```

are not both eventually periodic.

**Proof.** Suppose both are eventually periodic. Choose a common period
`P>0` divisible by `q` and a common onset `T`. Then `z_0,z_1` are
`P`-periodic for every `t>=T`, and `delta(t+P)=delta(t)`. In this speed range,
`delta(t)` belongs to `{-1,0,1}`. Every `q` consecutive increments sum to
`p<q`, so each such block has a step with `delta!=1`.

Rule 30 can be solved for its left input. In the moving frame this is

```text
z_(j-1)(t) = z_(j-delta(t))(t+1)
               XOR (z_j(t) OR z_(j+1)(t)).               (4)
```

Assume `z_j,z_(j+1)` have period `P` from `T`, and write
`A_j(t)=z_j(t) OR z_(j+1)(t)`. If `delta(t)=1`, equation (4) uses the
unknown column `z_(j-1)` at time `t+1`. This occurrence can be eliminated
by a finite backward substitution. Let `s(t)>=t` be the first time with
`delta(s(t))!=1`. The clock observation above gives

```text
0 <= s(t)-t <= q-1,             s(t+P)=s(t)+P.
```

For `t<=r<s(t)` equation (4) is
`z_(j-1)(r)=z_(j-1)(r+1) XOR A_j(r)`. At `s=s(t)` its future column has
index `j-delta(s)`, which is either `j` or `j+1` and is already known.
Substituting back through the finite interval gives exactly

```text
z_(j-1)(t) = z_(j-delta(s(t)))(s(t)+1)
                XOR XOR_(r=t)^s(t) A_j(r).                 (4a)
```

The shifted time `t+P` has the same clock phases and the same interval
length. Every time on the right of (4a) is at least `T`. The two known
columns and `A_j` therefore make the right side `P`-periodic from `T`.
For nonpositive speeds `s(t)=t`, recovering the earlier direct argument;
for positive speeds the finite future interval supplies the missing step.
Induction to the left proves that **every `z_j` with `j<=1` has the same
period `P` and the same onset `T`**. No onset is lost as the induction goes
farther left.

The leftmost one in this frame is at

```text
e(t) = L_0-t-a(t).
e(t+P) = e(t) - (P+p*P/q).                              (5)
```

The integer in parentheses is positive because `p>-q`. Also `e(t)` tends to
minus infinity. Choose `t>=T` large enough that `e(t)<=1`, and set
`j=e(t+P)`. Then `j<e(t)<=1`: at time `t` this site is strictly outside the
left support and `z_j(t)=0`, whereas at time `t+P` it is the leftmost one and
`z_j(t+P)=1`. This contradicts the common periodicity proved above. QED.

The stationary case `p=0` is the existing adjacent-column theorem. The
argument uses backward reconstruction with its phase clock retained, and
(4a) handles runs of rightward observer steps.
Its prior statement is
[the elementary left-finite obstruction](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-realization-scope.md).
No claim of historical novelty beyond this explicit extension is made.

## 4. Necessary restrictions and the remaining diagonal problem

**Boundary control.** At speed `-1`, choose `a(t)=L_0-t`. Then the adjacent
traces are both one for `t>=1`. The positive displacement in (5) vanishes,
so the theorem must exclude that speed. For a right-finite row, choosing
`a(t)=R_0+t` gives adjacent traces `1,0` forever, showing that an assertion
covering all moving observers would also be false.

At speed `+1` every increment is one, so `s(t)` does not exist and the
finite substitution (4a) is unavailable. At speed `-1` the positive edge
displacement in (5) vanishes. These are exact failures of the proof's
hypotheses, consistent with the two periodic boundary pairs.

Fixed-depth right-edge diagonals `x_(R_0+t-j)(t)` have speed `+1`, and
their retained powers-of-two periodicity is therefore consistent with
the theorem. For any fixed rational speed strictly inside the light cone,
a two-cell-wide moving strip cannot settle into an exact repeating
temporal pattern. This distinguishes edge-parallel diagonal regularity
from a uniform periodic description of the right interior.

**Scope.** The theorem is a statement about a pair of traces. It permits
one trace to be periodic while its neighbor is nonperiodic, so it does not
prove P1. In particular it supplies no settling theorem for the neighbor on
the zero set of a hypothetically periodic center, which is the unresolved
R1 condition. Moving the finite left boundary to a fixed coordinate makes
the geometry explicit but does not bound the growing diagonal index, the
ordered wedge ancestry, or the final defect bit required by BWH+ / PSI.

The proof uses left permutivity and the expanding zero-background left
edge. These properties also hold for the retained Rule 90 and Rule 210
controls, so the adjacent-pair conclusion alone is not specific enough
to prove the single-column P1 statement.

**Uniform Rule 90 control.** For `f_90(L,M,R)=L XOR R`, replace
`A_j(t)` in the proof by `z_(j+1)(t)`. The same clock substitution and
edge argument prove the moving-pair theorem at every rational speed
strictly between `-1` and `1`. Nevertheless, its singleton diagram is
reflection symmetric at every time, so its center at time `t+1` is
`x_(-1)(t) XOR x_1(t)=0`. Thus the Rule 90 center is zero for every
`t>=1` while its adjacent moving pairs obey the theorem. This is an
all-time counterexample to inferring single-column nonperiodicity from
the moving-pair result.

## 5. Verification

The [independent checker](verify_moving_observers.py) checks all eight
local inverse gates, symbolically unrolls (4a) at every phase of eight
small rational clocks, and verifies the gate identities establishing
both edge controls. It rejects a changed terminal-time index and the
attempt to use a reset at speed `+1`. The
[receipt](moving_observers_verification.json) records the control counts,
checker hash and source hash. The arbitrary-period, arbitrary-onset and
all-speed claims follow from the written proof, not from the selected
clock controls.

```sh
uv run --no-project python experiments/rule30/one-way-rise-wave/verify_moving_observers.py
```

No Rule 30 trajectory search, diagonal-period census, or previous
experiment is repeated. The moving-observer extension is a written
proof, not a Lean certificate.

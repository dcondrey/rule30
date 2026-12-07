# A sharp all-period isolated-pulse bound from four right columns

Date: 2026-09-24. **An infinite-family zero-sample conjecture is proved.
P1, P2, and P3 remain open.**

For every integer `p>=5`, drive the Rule 30 right half-line by

```
c_t = 1 when t = p-1 (mod p), and 0 otherwise.
```

Let `r_t=x_1(t)`, and sample `r` only at times with `c_t=0`. Then:

1. No run of consecutive zero samples has length greater than `p+2`.
2. A finite initial right row attains `p+2`, so the bound is sharp.
3. The archive's initialization, including its unsampled preceding drive
   steps, also attains this bound. For its other rotations the exact prefix
   bound is `k+3`, where `k` is the number of zero samples before the next
   boundary one. This proves the measured rotation sawtooth for every `p>=5`.
4. Four right columns, with arbitrary exterior input, suffice for the upper
   bound at every period. Three do not: an explicit controlled three-column
   cycle has zero at every sampled time forever.

The proof resolves the all-period extension of atlas records
`4e17f657da4b8206`, `a09844403c7a21f5`, and `550e0e90f3b76807`, whose prior
evidence covered finite period ranges. It does not extend the formula to
other boundary necklaces or to clusters of two or more ones. The
[scope document](SCOPE.md) identifies the original reports and frozen code.

## 1. A seven-time local obstruction

Write the first five right columns as `r,s,u,v,w`, and use

```
f(a,b,c)=a XOR (b OR c).
```

**Lemma.** Under the boundary word `0010000` at times `0,...,6`, it is
impossible to have

```
r_0=r_1=r_3=r_4=r_5=r_6=0.                          (1)
```

The unobserved value `r_2` is unrestricted. No equation at the boundary
column is assumed. The rule equations at `r,s,u,v` suffice, with an arbitrary
sequence supplied at `w`.

**Proof.** Four consecutive zero observations `r_3,...,r_6`, under the three
intervening zero boundary updates, force

```
(r_3,s_3,u_3,v_3)=(0,0,0,0).
```

This follows by the zero triangle: `r_4=0` forces `s_3=0`; the next zero
forces `s_4=u_3=0`; the next forces `s_5=u_4=v_3=0`.

At time two the boundary is one. The four predecessor equations are

```
1 = r_2 OR s_2,
r_2 = s_2 OR u_2,
s_2 = u_2 OR v_2,
u_2 = v_2 OR w_2.
```

They force `r_2=s_2=u_2=1`. Indeed, the second equation and the first give
`r_2=1`. If `s_2=0`, the third gives `u_2=0`, contradicting the second;
if `u_2=0`, the fourth gives `v_2=0`, contradicting the third.

The two preceding zero observations give the opposite value for `u_2`.
From `c_0=r_0=r_1=0` obtain `s_0=0`. From `c_1=r_1=0` and `r_2=1`
obtain `s_1=1`. Then `s_1=f(r_0,s_0,u_0)` gives `u_0=1`, whence

```
u_1=f(0,1,v_0)=1,
u_2=f(1,1,v_1)=0.
```

This contradicts `u_2=1`. The value of `c_6` is used only to identify the
last time as a sampling time; the gate proof uses `c_0,...,c_5`.

[IsolatedPulse.lean](IsolatedPulse.lean), theorem `pulse_obstruction`,
proves the lemma for arbitrary infinite column streams satisfying the four
right-column equations. It does not enumerate periods or initial rows.

## 2. The upper bound at every period

During a zero boundary update,

```
r_(t+1)=r_t OR s_t.                                 (2)
```

In particular, `r_(t+1)=0` forces `r_t=0`.

Suppose a consecutive run of zero samples had length at least `p+3`.
Let `T` be the first boundary-one time after its first sample. At most
`p-1` samples of the run precede `T`, so it contains the four zero samples
at `T+1,...,T+4`. They are all boundary-zero times because `p>=5`.
The run also contains `r_(T-1)=0`. Since `c_(T-2)=0`, (2) gives
`r_(T-2)=0`, even if that preceding sample was not initially included in
the chosen run. The boundary word on `[T-2,T+4]` is `0010000`, contradicting
the lemma.

For the canonical boundary above, every relevant `T` satisfies `T>=p-1>=4`,
so all preceding times used in this argument exist, including for a run
starting at time zero. The bound holds for arbitrary initial right rows,
finite or infinite, and for every later run, not just the first one.

For an eventually periodic boundary, apply the statement after a canonical
phase-zero time beyond its onset. A finite earlier prefix is immaterial.

## 3. Finite rows attaining the bound

There is a compact sharpness construction from a fresh phase-zero row:

| Parity of `p` | Initial one positions on the right |
| --- | --- |
| even | `{p}` |
| odd | `{p,p+1,p+2}` |

All other right cells start at zero. Let `T=p-1`. Until time `T`, the boundary
updates used are zero. The leftmost one moves from position `p` to position
one, and the neighbor is zero at every time `0,...,T-1`.

To determine its first four cells at arrival, follow the moving left edge.
If their current values are `(a,b,d,e)`, the next four values are

```
R(a,b,d,e)=(a, a OR b, a XOR(b OR d), b XOR(d OR e)).   (3)
```

Here `a=1`, with zeros to its left. The update of this four-cell prefix
does not use any more distant right cells. Direct gate identities give

```
R^2(1000)=1100,
R^2(1110)=1101,
R(110b)=110(1-b).                                   (4)
```

Thus the parity choices above give exactly `1101` at time `T`, for every
`p>=5`. The Lean theorem `arrival` checks the resulting arbitrary-time
parity induction, not a bounded list of arrival times.

At `T` the boundary is one. Its update cancels this incoming front:

```
time T:     1101...
time T+1:   0001...
time T+2:   001...
time T+3:   01...
time T+4:   1...
```

The last four updates use boundary `1,0,0,0`. They hold for every exterior
continuation. The neighbor is therefore zero at the first `p-1` sampled
times, and at three more after `T`; it is one at the next sampled time.
The total zero run is exactly `p+2`. The theorem `pulse_response` proves
this four-update response for arbitrary column streams.

## 4. Matching the archive's initialization and every rotation

The old
[probe](../r1-general-period/survey.py) does not simply sample an arbitrary
right row at the first listed zero phase. It starts at the **previous**
zero phase with no observation imposed there, advances through the
inter-sample drive, and then takes its first zero sample. For the canonical
word that initial drive is `0,1`. Sharpness must survive these two updates.

### A finite prehistory for the canonical maximum

Use times `-2,-1,0` for the initial row, the row after the zero update, and
the row after the one update. Put

```
L=p-1,       q=p mod 2,
y_1...y_(p+2) = 1^L 00q.                            (5)
```

Here `y` is the desired row at time `-1`, with boundary value one at that
time. To obtain it from a finite row `z` at time `-2`, whose boundary is
zero, choose

```
(z_(p+2),z_(p+3)) = (1,0)   if L=1 (mod 3),
                     (0,q)   otherwise,
```

and backsolve, for `i=p+2,p+1,...,1`, by

```
z_(i-1) = y_i XOR (z_i OR z_(i+1)).                  (6)
```

Set every `z_i` for `i>p+3` to zero. This is a finite right row.
It remains to check that (6) produces the required boundary `z_0=0`.

For a target bit `b`, the backward pair map is

```
B_b(a,d)=(b XOR(a OR d),a).
```

Reading the suffix `00q` backward sends the chosen terminal pair to
`11` when `L=1 (mod 3)`, and to `00` otherwise. The remaining one-target
map has the exact transitions

```
00 -> 10 -> 01 -> 00,       11 -> 01.
```

After `L` steps its first coordinate is zero in both cases. This proves
`z_0=0`. [PrefixPreimage.lean](PrefixPreimage.lean), theorem `center_zero`,
checks this for every `L>=1` and both values of `q`; `back_gate` checks the
inverse rule itself.

After the boundary-one update at time `-1`, (5) gives at time zero a row
with first one at site `p`. Writing `h=y_(p+3)` and `j=y_(p+4)`, its four
front cells are

```
(1, q, q OR h, q XOR(h OR j)).                       (7)
```

For every `q,h,j`, applying (3) twice to (7) gives `110q`.
The remaining `p-3` moving-front steps toggle the last bit, producing
`1101` at time `p-1`, since `q=p mod 2`. These identities are checked by
`prehistory_front_two` and `arrival_from_two`. Section 3's pulse response
therefore applies unchanged. The archive's two-update initialization
attains `p+2` with a finite initial row of support at most `p+3`.

### The exact rotation formula

Normalize the time of the first sampled zero to zero. Let `k` be the number
of sampled zero phases through the last zero before the next one; thus
`1<=k<=p-1`, and the next one occurs at time `k`.

If `k>=2`, zero values at all first `k` samples include the two zeros before
that pulse. If `k=1`, the archive's preceding unsampled step has boundary
zero, so a zero at the first sample forces the preceding neighbor zero by
(2). In either case the pulse lemma prevents four further zero samples.
Thus the prefix bound is `k+3`.

For `k<p-1`, the unsampled preceding row is at time `-1`, and all drives
from there through time `k-1` are zero. Put its leftmost one at `k+2`:
use a single one when `k` is even and three adjacent ones when `k` is odd.
After `k+1` updates the front is `1101` at the boundary pulse. This is the
same induction (4), valid also at `k=1,2`. It attains `k+3` samples.
For `k=p-1`, the preceding update sequence is `0,1`; the finite prehistory
construction (5)--(7) gives sharpness.

Therefore the archive's exact all-period rotation values are

```
k+3,     k=1,...,p-1,
```

with the value `p+2` occurring twice among the `p` rotations: once when
the written word starts immediately after its one, and once when it starts
at that one and the first sample follows it. In the rotation order of
`0^(p-1)1`, the values are

```
p+2, p+1, ..., 4, p+2.
```

This is a proof for unbounded `p`, not an extrapolation from the stored
rotation table. The initialization convention is part of the statement.

## 5. Four columns are sufficient and necessary for this strip argument

The local proof in section 1 uses the rule at precisely four right sites,
with an arbitrary bit supplied outside them at every time. Hence a strip
of width four suffices for the upper bound, independently of `p`. Its
sharpness follows by projecting the actual finite-row constructions above.
There is no need to widen this strip to 12, 20, or 26 to settle this family.

The corresponding width-three strip has a false survivor at every `p>=5`.
Let `j` denote phase modulo `p`, and set

```
c_j=r_j = [j=p-1],
s_j     = [j in {p-2,p-1}],
u_j     = [j in {p-3,p-2}],
v_j     = [j in {p-4,p-1}].                          (8)
```

The equations at `r,s,u` hold at every phase when `v` is treated as a free
exterior input. This can be read directly from the four marked phases:
`u` rises when `v` first becomes one, remains one for the next phase, and
falls when `s` becomes one; the final pulse of `v` keeps `u` zero at the
period boundary. The equations at `r,s` give the displayed two other pulse
traces. All unmarked phases are zero and satisfy the same equations.

This controlled orbit has `r=c`, so every zero-phase sample is zero forever.
It cannot extend to a fourth evolving column: at phase `p-1`, `u=0,v=1`
would force `v_next=1` for either next exterior bit, whereas (8) prescribes
`v_0=0`. Thus four is the minimum width in this precise model: consecutive
right columns satisfying the rule, with one arbitrary exterior input each
microstep. No assertion of a full right-half-plane realization of (8) is made.

## 6. Prize scope and the Rule 90 control

The theorem excludes an all-zero sampled neighbor trace for this infinite
family of periodic boundary words. A hypothetical periodic singleton center
need not have zero neighbor samples. The actual finite-origin mismatch
argument still requires control of **shift disagreements** of those samples,
not merely a bound on zero runs. Neither neighbor periodicity nor the required
sublogarithmic mismatch bound follows here.

In particular, none of the center periods `p>=5` has been excluded by this
argument. The result is a necessary right-side condition under such a
hypothesis, not a proof of P1 for an isolated-one center. The general
[period-lock investigation](../../../docs/rule30/RESULTS-other/RESULTS-lock-driven-halfline.md)
already warns against promoting the sticky-OR/reset behavior to a locking
theorem; its unchanged finite measurements do not prove locking or nonlocking.

Rule 90 does not satisfy the local pulse obstruction. Given any periodic
boundary sequence `c`, prescribe `x_0=x_1=c` as temporal streams, and
recursively define

```
x_(i+1)(t)=x_i(t+1) XOR x_(i-1)(t),      i>=1.
```

This constructs a valid Rule 90 right half-plane with every zero-phase
neighbor sample zero. Truncating its initial row beyond any chosen finite
observation cone preserves those observations, giving arbitrarily long zero
runs from finite inputs. This is an exact control, not another simulation.

## 7. Verification

[IsolatedPulse.lean](IsolatedPulse.lean) proves the local obstruction, zero
predecessor implication, all-time moving-front induction, arbitrary-period
arrival formulas, and the four-update pulse response.
[PrefixPreimage.lean](PrefixPreimage.lean) proves the backward gate identity,
three-state inverse cycle, and correct zero boundary for every prefix length.
Both compile with Lean 4.33.1 without warnings or admissions. Their axioms
are at most `propext` and `Quot.sound`.

[The receipt](lean_verification.json) records exact source hashes and compiler
outputs. The temporal sampling argument, extraction of the moving frame from
the full row, finite-row padding/backsolving, rotation interpretation, and
width-three control are written proofs above. They are not claimed as extra
Lean theorems. No prior experiment, period sweep, width sweep, or trajectory
test was rerun; the historical engines and evidence files are unchanged.

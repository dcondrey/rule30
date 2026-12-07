# Black-path accounting does not force singleton balance

Date: 2026-09-28. **Written all-time control with exhaustive local checks.**
Rule 30 has a directed black-cell flow with births at `1000` and mergers
at `0100`. A different, explicit radius-two rule preserves this entire
flow account, starts from the same singleton, and has the same expanding
support edges, but its center is `(110)^infinity`, of density `2/3`.
Thus the flow account alone cannot prove P1 or P2. This is not a
counterexample for Rule 30, and it does not preserve the retained
quarter-wave identity.

## 1. Claim card and comparison

- **Question:** does the black-path account, together with the singleton
  origin and its moving finite support, supply cancellation of the combined
  potential and current needed for P2?
- **Retained information:** every canonical west/down edge, the exact local
  birth and merger words, and support edges `-t,t` from the singleton.
- **Closest controls:** the [moving-strip theorem](../quarter-wave-moving-blocks/RESULTS.md)
  rejects separate bounded block compensation; the [reset-current control](../p2-reset-current-scope/RESULTS.md)
  retains a driven right half rather than a singleton whole-row origin;
  the [zero-rectangle theorem](../quarter-wave-global-energy/RESULTS.md#7-actual-singleton-zero-rectangles-obstruct-bounded-perimeter-cancellation)
  concerns bounded two-current divergence in the actual Rule 30 interior.
  None tests the present black-path account.
- **Different test:** preserve the new account on every row under another
  quiescent, finite-radius rule, then solve its singleton orbit exactly.
  Finite singleton ancestry here is ancestry under that explicitly changed
  rule, not under Rule 30.
- **Decisive outcome:** a radius-two rule has the required account and an
  exact biased period-three center. Its local table and a finite set of
  boundary templates prove the all-time statement; a larger census is
  unnecessary.
- **Controls:** legal down edges are checked separately from the continuity
  equation; the original quarter-wave identity rejects the changed rule.
- **Remaining scope:** an argument retaining additional Rule-30-specific
  gate information or signed weights is not excluded. No actual-singleton
  cancellation estimate is supplied.

The entire catalog was searched for contour and black-path flow, equivalent
birth/source-merger and run-end-preserving descriptions, the exceptional
five-bit words below, and both encodings of the new rule. No equivalent
control was located. This is a duplicate-work check, not a literature
priority claim.

## 2. The exact black-path account

At a black vertex `(i,t)`, move west to `(i-1,t)` when `x_(i-1)(t)=1`.
Otherwise move down to `(i,t+1)`. The down edge is legal in Rule 30:
if the old left and center bits are `0,1`, the new center is one,
regardless of the right bit. Every black vertex therefore has exactly
one outgoing edge. Its incoming edges can arrive from the east and above.

Write

    V_i(t) = (1-x_(i-1)(t)) x_i(t),
    H_i(t) = x_i(t) x_(i+1)(t).

Here `H_i` is directed west across the edge from site `i+1` to site `i`.
For `t>=1`, define events by the preceding row:

    B_i(t) = 1[x_(i-1..i+2)(t-1)=1000],
    M_i(t) = 1[x_(i-1..i+2)(t-1)=0100].

**Flow identity.** At every vertex of every Rule 30 diagram,

    V_i(t)-V_i(t-1)+H_(i-1)(t)-H_i(t) = B_i(t)-M_i(t).    (1)

Moreover B and M are exactly the indicators of indegree zero and two
among black vertices, respectively; they are not merely formal sources.

To verify the statement, let `a,b,c,d` be the four old bits at
`i-1,...,i+2`, and put

    y=a XOR (b OR c),  z=b XOR (c OR d),  v=(1-a)b.

The incoming edges have indicators v and yz, and `v<=y`. Since the
outgoing indicators sum to y, their excess is `y-yz-v`. Checking the
sixteen four-bit words gives

    y(1-z)(1-v)=1[abcd=1000],
    yzv=1[abcd=0100],
    y-yz-v=1[abcd=1000]-1[abcd=0100].

This proves (1), including its orientation and the path interpretation.
There is no branching of outgoing paths; a merger has two incoming paths.

## 3. The combined cutoff expression

For a fixed integer `L>=0`, define

    R_L(t)=sum_(i=0)^L V_i(t),
    D_L(t)=sum_(i=0)^L [B_i(t)-M_i(t)].

Summing (1) spatially gives

    R_L(t)-R_L(t-1)+H_-1(t)-H_L(t)=D_L(t).

Since `x_0=V_0+H_-1`, the exact centered identity is

    x_0(t)-1/2 = J_L(t)-[R_L(t)-R_L(t-1)],
    J_L(t)=V_0(t)+H_L(t)+D_L(t)-1/2.                     (2)

Consequently

    sum_(t=1)^T [x_0(t)-1/2]
      =sum_(t=1)^T J_L(t)-R_L(T)+R_L(0).                (3)

The indicators V mark starts of one-runs, so no two consecutive V's are
one. Thus `0<=R_L<=ceil((L+1)/2)`. Choosing one cutoff `L=L(T)=o(T)`
for the entire sum makes the endpoint sublinear. A P2 proof would still
need cancellation of the combined expression J, including `H_L` and
both signs of D. Neither may be dropped.

For the singleton, one can instead use the actual moving support. Put
`R_+(t)=sum_(i>=0)V_i(t)` and `D_+(t)=sum_(i>=0)(B_i(t)-M_i(t))`.
These sums are finite, the exterior H vanishes, and (2) becomes

    x_0(t)-1/2 = V_0(t)+D_+(t)-1/2
                  -[R_+(t)-R_+(t-1)].                  (4)

There is no moving-cutoff error: all sites beyond the current right edge
are zero, and the newly included site was zero in the preceding row.
The endpoint now counts a growing region's run starts. Equation (4)
does not bound its coupled expression. The control below satisfies all
these same identities but has linear centered charge.

## 4. A radius-two rule preserves the whole account

**Countercontrol theorem.** There exists a quiescent radius-two binary
cellular automaton F* such that every row update has the legal black-path
edges and exactly the births and mergers in (1), every nonzero finite
row's support edges advance by one in each direction, and its singleton
center is `(110)^infinity`.

Define F* by the fixed five-bit table with rule number

    536609788 = 0x1ffc03fc.

For an input word written from `i-2` through `i+2`, read its usual binary
integer k, and take bit k of that number. Its outputs at indices 0 through
31, in increasing order, are

    00111111110000000011111111111000.

Equivalently, first compute `Y=F30(x)`. F* retains every black bit of Y
and also makes site i black precisely for the old five-bit words

    11010, 11011, 11100.                                 (5)

A useful geometric description of exactly the same table is

    (F*x)_i = Y_i OR [(1-Y_(i-1))(1-Y_i)Y_(i+1)
                         (x_(i-1) OR x_i OR x_(i+1))].   (6)

The equivalence of (5), (6) and the fixed table is a complete 32-case
Boolean calculation.

Every added black cell is the middle zero of `001` in Y. Its left
neighbor cannot also be added, because adding that neighbor would require
the old Y_i to be one. Its right neighbor is already black. Thus it adds
no new `10` run end. Conversely, an old run end `Y_j Y_(j+1)=10`
cannot lose its following zero, because adding site `j+1` would require
`Y_j=0`. All run ends and all original black vertices' eastern incoming
edges are unchanged.

Every old vertical incoming edge ends at a black vertex of Y, so it
remains legal after additions. A newly added black cell has no vertical
incoming edge, since otherwise it was already black in Y; it has exactly
one eastern incoming edge. It is neither a birth nor a merger. Original
black vertices retain their incoming degrees. Therefore (1), its birth
and merger words, and its full canonical-path interpretation hold for
F* on every row. This argument concerns actual edges, rather than merely
equality of total run counts.

The zero row is fixed. If a nonzero finite input has extreme sites L,R,
Rule 30 has black outputs at `L-1,R+1` and none outside that interval.
Condition (6) adds only at sites having an old black cell within distance
one, so it adds nothing outside the same interval. Thus F* has exactly
the same finite support-edge law.

## 5. Complete singleton induction and density

**Exact orbit formula.** At every integer time `t>=0`, the F* row is zero
outside `[-t,t]`. On that interval its word, written in increasing spatial
order, is

    the first 2t bits of (110)^infinity, followed by one final 1.          (7)

Equivalently, the zero sites inside the support interval are exactly

    {i : -t+2<=i<=t-1 and i=2-t modulo 3}.                (8)

The first three rows are `1`, `111`, `11011`; direct fixed-table updates
prove these bases. For the induction, all interior windows come from
`(110)^infinity`. The complete table on its three five-bit windows is

| Input | Output |
| --- | --- |
| `10110` | 1 |
| `01101` | 0 |
| `11011` | 1 |

Thus F* sends the periodic bulk `110` to `101`, exactly the phase change
in (7) when the left edge moves west. The three new leftmost cells are
given by

    00011 -> 1,  00110 -> 1,  01101 -> 0.

For `t>=3`, the only remaining sites are the four rightmost output cells.
The old last five bits, according to `t modulo 3`, and their four outputs
after padding by three exterior zeros are

| `t modulo 3` | Padded old suffix | Four outputs |
| --- | --- | --- |
| 0 | `01101000` | `0111` |
| 1 | `10111000` | `1011` |
| 2 | `11011000` | `1101` |

These are exactly the four new rightmost bits specified by (7).
The update from time two to three is separately `11011 -> 1101101`.
This proves (7) for every t. The finite templates cover every input
window in the induction; no observed period is extrapolated.

At site zero, (7) gives

    c_t^*=1 iff t is not 2 modulo 3.

Writing `T=3q+r`, `0<=r<3`, its exact prefix imbalance is

    sum_(0<=t<T)c_t^* - T/2 = T/6+r/3.                  (9)

In particular its density is `2/3`. For any cutoff `L(T)=o(T)`, (3)
therefore leaves a combined J sum of asymptotic slope `1/6`, since the
endpoint is `o(T)`. The same singleton start, moving support, path
legality and local birth/merger account do not force the requested
combined cancellation.

## 6. The exact lost information and original-rule control

The flow account permits the addition of black cells inside the gaps
before existing black runs. Each added cell receives its path from the
east and introduces neither a birth nor a merger. Rule 30's full gate
forbids these additions. Thus the account has forgotten some run-start
positions and path lengths even while retaining all the stated local
birth and merger rules. It does not retain the actual Rule 30 singleton's
event locations after the two diagrams diverge.

F* also does not retain Rule 30's local left-permutive inverse gate.
The five-bit words `10010` and `11010`, differing only at site `i-1`,
both produce one under F*. Their central Rule 30 neighborhoods are
`001` and `101`, whose outputs are one and zero. Thus this control
does not cover a proof using that inverse reconstruction, or establish
an obstruction for all left-permutive dynamics. F* has radius two;
it is not a different elementary Rule 30 gate.

In particular F* does **not** satisfy the retained
[quarter-wave potential/current identity](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md).
For input support `{-1,0,1}`, ordinary Rule 30 outputs `{-2,-1,2}`, while
F* outputs `{-2,-1,1,2}`. The old potential is P=1 and old current is K=2.
The two new potentials are respectively zero and one. Hence

    P(F30 x)-P(x)+K(x)=1=x_0,
    P(F* x)-P(x)+K(x)=2 != x_0.                          (10)

The countercontrol excludes inference from the new black-path account.
It does not refute an argument using that additional Rule 30 identity,
nor any assertion about the original singleton center's density or
eventual periodicity. A successful flow proof must retain further gate
information and prove its signed effect; the present accounting supplies
no such estimate.

## 7. Verification

Run the read-only checker with

```sh
uv run --no-project python experiments/rule30/black-path-flow-control/verify.py
```

The checker reads F* from the literal fixed table, independently compares
all 32 entries with both definitions, and checks every relevant local
input: 16 birth/merger cases and 32 full continuity cases for Rule 30;
64 birth/merger cases and 128 full continuity cases for F*. Vertical-edge
legality is checked separately in every birth/merger case. It checks the
complete bulk and boundary templates in the written induction, the small
bases, support-edge gate controls, and the cutoff index convention.
Negative controls reject reversing the horizontal divergence and reject
extending the quarter-wave identity or the local left-permutive inverse
gate to F*. All-time scope comes from the
written local and induction arguments, not a trajectory census.

`--write-receipt` explicitly refreshes `verification.json`; the default
does not write files. No Lean formalization is claimed.

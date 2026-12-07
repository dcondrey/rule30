# Backward tail profiles: a quantitative form of existing rank drift

Date: 2026-09-24. **No mortality, PT2, or prize-problem solution.**

The backward-profile argument does transfer to the cut system, but it
recovers the existing positive Peel-rank drift. Its explicit consequence
is that any immortal constant-tail orbit must have unbounded tail periods,
regardless of branching or transient lengths. This is a corollary of the
repository's existing identities, not a new route across the separator.

## 1. Exact absolute-phase map

Write `x_j=I(sigma^j e)`, and suppose `x_0` is eventually constant
`c in {2,3}`. The established rotated identity gives

```
P(x_(j+1)) = sigma^2 x_j,    P(x)_t=phi(x_t,x_(t+1)).
```

The [lift-monoid theorem](RESULTS-PEEL-LIFT-MONOID.md) makes every `x_j`
eventually periodic. Let its least tail period be `p_j`. Forward application
of `P` cannot increase period, and the inverse-lift theorem increases it
by at most a factor two. Consequently

```
p_0=1,    p_(j+1) in {p_j,2p_j}.
```

Fix `m` and use the common period `P=p_m`. Extend each cut's tail to a
profile `v_j` on `Z/PZ`, preserving its **absolute coordinate phase**.
For a canonical lasso with prefix length `a` and cycle `w`, this means
`v_j[t]=w[(t-a) mod |w|]`, not the cycle word started at position zero.
For each residue, evaluate the rotated identity at a sufficiently large
coordinate in that residue. This proves

```
B_P(v)[t] = phi(v[t-2],v[t-1]),
B_P(v_(j+1)) = v_j.                                   (1)
```

Transient lengths need no common bound over all `j`: only finitely many
cuts are used at a fixed `m`.

## 2. Exact depth and period consequence

The local table gives `B_P(0)=0` and `B_P(c)=0` for both constants
`c=2,3`. From (1),

```
B_P^j(v_j)=c,    B_P^(j+1)(v_j)=0.
```

The first hitting time of zero is exactly `j+1`: an earlier zero would
stay zero and contradict the first equality. Thus all the profiles
`0,v_0,...,v_m` are distinct. There are only `4^P` profiles, so

```
m+2 <= 4^(p_m),    p_m >= log_4(m+2).                  (2)
```

In particular, an immortal orbit has unbounded dyadic tail periods and
infinitely many strict doublings. This conclusion survives arbitrary
choices among tail branches. The previously proved prohibition on two
consecutive strict doublings still applies.

This is precisely positive rank drift in periodic-tail coordinates:
`nu(x_j)=j+1`. The underlying theorem is already in
[RESULTS-ROTATED-PEEL-IDENTITY.md](RESULTS-ROTATED-PEEL-IDENTITY.md), section 2.
The finite-basin depths 15 and 200 were also already recorded in
[RESULTS-RANK-ZERO-REDUCTION.md](RESULTS-RANK-ZERO-REDUCTION.md), section 4.
They are not new discoveries of this computation.

The transfer was prompted by Nersissian's backward-profile counting
argument for Rule 86 diagonals, Theorem 13 of
[Diagonal Periods and Newton Supports of Rules 30, 86 and 135](https://arxiv.org/abs/2609.25077v1).
That paper uses a different map. Its diagonal theorem does not establish
periodicity or aperiodicity of the center column.

## 3. Complete finite profile certificates

The checker builds every edge of `B_P`, then exhausts the predecessor
trees of the two constant targets. Depth zero denotes the target itself.
Each artifact includes every level count, a complete longest chain,
its least periods, and a hash of the complete finite map.

| Common period P | States checked | Tail 2: maximum shifts | Tail 2: tree size | Tail 3: maximum shifts | Tail 3: tree size |
|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 1 | 2 | 0 | 1 |
| 2 | 16 | 3 | 6 | 3 | 7 |
| 4 | 256 | 14 | 50 | 13 | 47 |
| 8 | 65,536 | 199 | 1,530 | 199 | 1,535 |

For example, if 200 endpoint shifts exist from an eventually constant
2 or 3 cut, the last tail has period at least 16. This is independent
of the initial finite prefix and any choices of lift entry state.
It is not a bound on the number of shifts before failure.

The only periodic profiles mapping to zero are the constant profiles
0, 2, and 3. Indeed `P(v)=0` gives `v[t+1]=g_0(v[t])`, where
`g_0=(0,3,2,3)` has only the three constant cycles. Thus these two
predecessor trees, together with zero, exhaust the nilpotent basin.
The two tree sizes at P=8 sum to 3,065; with zero, the basin has 3,066
profiles. Its maximum first-zero time is 200.

Independent local-table replay agrees on all 65,812 enumerated states.
There are also 282 actual hard-core lasso chains, comprising 1,808
verified shift edges. Ignoring the lasso's absolute phase gives a wrong
edge on 989 of these controls. All stored longest chains are replayed;
a changed edge and a changed maximum are rejected.

## 4. Why this does not close the problem

Hard-core legality is decided from the first two **actual** cut cells.
The profile in (1) describes sufficiently late cells. Those are different
data whenever the cut has a transient prefix. Distinct periodic tails
therefore do not force a failure of the hard-core decoder.

The rank-zero reduction already isolated this difficulty. Neither a
period cap nor eventual periodicity of the endpoint may be assumed:
the prior rank-drift theorem already excludes eventually periodic
endpoints, so a counterexample would have an aperiodic endpoint and the
unbounded period tower above. The finite small-period source certificates
concern finite source blocks and do not remove this possibility.

The useful next obligation remains to connect the growing tail rank to
the boundary symbols while retaining the finite prefix, or prove the
existing arbitrary-source RW separator. Equation (2) supplies no such
connection. No extension to P=16 is part of this experiment.

## 5. Reproduction

```
uv run --no-project python -B experiments/rule30/p1-period2-invariant/backward_tail_profiles.py --output experiments/rule30/p1-period2-invariant/backward_tail_profiles.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/backward_tail_profiles.py --verify experiments/rule30/p1-period2-invariant/backward_tail_profiles.json
```

The first invocation exposed an indexing bug at period one in the new
checker (`word[-2]` on a one-element tuple). Explicit modular indexing
fixed it before any certificate was written; it did not affect the
symbolic argument. Both final invocations pass.

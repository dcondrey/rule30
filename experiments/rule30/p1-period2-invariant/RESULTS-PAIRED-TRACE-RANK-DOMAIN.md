# Paired traces: the observation point cannot be removed from a rank

Date: 2026-09-24. **A uniform exclusion of translation-invariant ranks,
and a paired version of the existing causal mismatch budget. Neither
proves LE or a prize problem.**

The open target LE in `RESULTS-TRACE-LEFT-EDGE.md` says that equal infinite
center traces of nonzero finite rows imply equal left support edges. It
would imply full P1. The tail quotient from that report adds no obstruction
on the singleton orbit, so an attempted rank must address the unmerged pair.

## 1. A uniform no-go for a natural rank domain

Let F be Rule 30 on finite nonzero rows, let a(y) be the left support edge,
and fix any finite positive observation horizon h. Suppose a function
R(y,z) takes values in a well-founded ordered set and satisfies:

1. R is unchanged by translating both rows by the same amount.
2. Whenever a(y) differs from a(z) and their first h center bits agree,
   `R(F(y),F(z)) < R(y,z)`.

**Theorem.** Such an R does not exist.

**Proof.** Start with any pair with unequal left edges, for example the
singletons at 0 and 1. At each time t the two rows are finite. Translate
both sufficiently far right that all h observed center bits are zero.
The translated pair has unequal left edges, so property 2 applies.
Translation commutes with F, and property 1 removes the translation on
both sides of the resulting strict inequality. Consequently

```
R(F^(t+1)(y),F^(t+1)(z)) < R(F^t(y),F^t(z))
```

for every t. Their left-edge difference persists because each edge moves
left by one per step. This is an infinite descending chain, contradicting
well-foundedness. The translation may depend on t; invariance of R is
exactly what makes those separately obtained inequalities one chain. QED.

The result is not limited to additive or finite-window ranks. It also
excludes any rank of the complete ordered pair after discarding its
absolute position relative to the observed cell. Retaining relative edge
separation, word lengths, and all internal phases does not repair that loss.

The restriction on the domain is essential. This does not refute a rank
which retains the marked observation point, one whose decrease uses an
infinite equal-trace hypothesis, or a period-two rank whose admissibility
requires a nonconstant alternating boundary. Those domains are not the
finite-prefix domain used in the proof. The argument is a proof-design
obstruction, not a Rule-30-specific source of nonperiodicity.

## 2. The marked pair has a logarithmic mismatch budget

Assume y,z have identical infinite center traces c, but unequal left
edges. Write

```
delta(t,i) = F^t(y)_i XOR F^t(z)_i,
a = min(a(y),a(z)),
g_t = (1-c_t) * delta(t,1).
```

Subtracting the two center equations gives the exact identity

```
delta(t,-1) = g_t.                                    (1)
```

This is the familiar pin/pass identity for a general pair, rather than
only the same-orbit pair y,F^p(y).

**Proposition.** For every integer `T >= max(0,a+1)`,

```
sum_(T <= t < 2T-a) g_t >= 1.                        (2)
```

**Proof.** Put m=T-a>=1. At time T the leftmost disagreement is at -m:
one row has its expanding left edge there and the other row is still
zero there. Suppose all m bits g on `[T,T+m)` vanish. By (1), column -1
agrees on that interval, and column 0 agrees at every time. Reconstruct
leftward using

```
s(t,i-1) = s(t+1,i) XOR (s(t,i) OR s(t,i+1)).
```

Each additional column consumes one available time. Induction yields
agreement at column -m at time T, a contradiction. QED.

For `T_0 >= max(0,a+1)` define `T_j=a+2^j(T_0-a)`. The intervals
`[T_j,T_(j+1))` are disjoint and each contains an event. Thus for N>=T_0,

```
#{T_0 <= t < N : g_t=1}
  >= floor(log2((N-a)/(T_0-a))).                      (3)
```

The proof uses only the exact marked left edge, left reconstruction,
and the center identity. This extends the already established
finite-origin mismatch argument of
`../../../docs/rule30/RESULTS-r1/RESULTS-r1-mismatch-followup.md`; the
logarithmic mechanism is not new. Its paired formulation records precisely
what is still true without a periodic common trace or a same-orbit relation.

## 3. Rule 90 saturates the order of this budget

For Rule 90 take y to be the singleton at -1 and z the singleton at +1.
Their center traces agree by reflection. Here c is not used to gate the
right mismatch: subtraction gives `delta(t,-1)=delta(t,1)` directly.
The pair difference is the Rule 90 row with initial ones at -1 and +1,
which is one time step after the singleton at zero.

At time s the singleton's cell +1 is one exactly for
`s=2^k-1`, k>=1. To verify this, only odd s can reach +1; putting s=2m+1,
its value is `binom(2m+1,m+1) mod 2`. Lucas' no-carry condition is
`m & (m+1)=0`, equivalent to `m=2^j-1`. Hence for the paired difference

```
delta(t,1)=1 iff t=2^k-2, k>=1.                       (4)
```

This includes t=0. With a=-1 and T_0=1, the intervals from section 2 are
`[2^(j+1)-1, 2^(j+2)-1)`, each containing exactly one event, at its final
integer. The count grows logarithmically, so this method alone cannot
give a stronger order of growth. The common Rule 90 trace is not asserted
to be zero; the difference of the traces is zero.

This indexing also corrects an old statement in
`RESULTS-R1-ZERO-SET-INVENTORY.md`: for the initial *pair* {-1,+1}, the
right-neighbor event times are `2^k-2`; `2^k-1` are the event times for
the initial singleton at zero.

## 4. Consequence for the active target

A pair with unequal left edges and equal center traces would need infinitely
many gated right mismatches, with the explicit gap restriction (2).
The current right-half dynamics does not rule out that event schedule.
No positive-density lower bound, eventual equality, or contradiction follows.

The all-period route via eventual settling of a periodically driven right
seed also remains open. The failed bounded period searches in the older
inventory did not refute eventual settling; that scope error is now
corrected there. Settling for every periodic drive and every finite right
seed would make the adjacent column eventually periodic on any hypothesized
periodic-center finite orbit. Left reconstruction would then contradict the
moving left edge, as in the established two-column argument. No universal
settling theorem or exact all-time counterexample is supplied here.

The executable controls in `paired_trace_rank_domain.py` use only the
eight retained radius-at-most-eight extremal pairs, their finite matching
prefixes, and short scalar Rule 90 evolutions. They neither enlarge the
frozen census nor turn a finite match into an infinite collision.

The controls pass 104 Rule 30 pin identities and 41 admissible intervals.
They reproduce the first eight Rule 90 event times in (4) and seven
intervals with exactly one event each. The additional reflected Rule 90
pair `{-1,0}` / `{0,1}` has equal center traces, but at time zero its left
difference is 1 while the incorrectly applied Rule 30 gate would give 0.
This separates the rule-specific gate from the generic reconstruction bound.

```
uv run --no-project python -B experiments/rule30/p1-period2-invariant/paired_trace_rank_domain.py --verify experiments/rule30/p1-period2-invariant/paired_trace_rank_domain.json
```

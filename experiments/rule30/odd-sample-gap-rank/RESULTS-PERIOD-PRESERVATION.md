# Odd sampling preserves the exact eventual period

Date: 2026-09-24. **A uniform trace theorem with a checked finite rank.
No prize problem is solved.**

Under the prescribed boundary `s(t,0)=t mod 2`, let

```text
rho_k = s(2k,1),        q_k = s(2k+1,1).
```

**Theorem.** For every initial right half-line, finite or infinite, and
every positive integer `p`,

```text
rho is eventually p-periodic  <=>  q is eventually p-periodic.     (1)
```

Consequently, if these sequences are eventually periodic, their minimal
eventual periods are equal. The full first column has twice that minimal
period, by the earlier
[reconstruction theorem](../sampled-trace-reconstruction/RESULTS.md).

This removes the multiplier `m <= 3,636,649` from the earlier
[finite-fiber argument](RESULTS.md). It does not assert eventual
periodicity for a finite right seed whose trace is unresolved.

## 1. A rank for equal-output paths

The existing sound width-24 gap graph, refined by certified forbidden
words, contains every actual gap itinerary. Its 18,739 states have a
bounded level assignment nondecreasing on every edge. Every infinite
path therefore stays at one level from some point onward.

Inside each level use the existing token expansion

```text
gap 1 -> A,       gap 2 -> B,
gap 3 -> AA,      gap 4 -> BA,
A = 10,          B = 110.
```

An original vertex marks the start of a gap. The extra middle vertex
of a two-token gap does not. Put `b(v)=1` at an original vertex and
`b(v)=0` at a middle vertex. A token edge reconstructs rho as follows:

| Token | Starting vertex | Rho output |
|---|---|---|
| A | Original | `10` |
| A | Middle | `00` |
| B | Original | `100` |

No B edge starts at a middle vertex. The q output is always the binary
token itself. Thus two paths with the same token word disagree in their
rho outputs at exactly those token starts where their markers differ;
each such start contributes one bit of disagreement.

For each ordered pair `(u,v)` at a common level, the certificate supplies
an integer `R(u,v)` with `0 <= R(u,v) <= 4`. Define

```text
D(u,v) = 1[b(u) != b(v)].
```

The independently checked assertions are

```text
R(u,v) >= D(u,v),                                             (2)
R(u,v) >= D(u,v) + R(u',v')                                   (3)
```

for every pair of edges `u --a--> u'`, `v --a--> v'` with the
same token `a`. Iterating (3) along any synchronized paths gives

```text
sum_(j=0)^(N-1) D(u_j,v_j) <= R(u_0,v_0) <= 4.               (4)
```

This holds for every length N, hence also bounds the total disagreements
along infinite paths. No path realization is inferred from membership
in the graph: (4) holds on the whole overapproximation and therefore on
actual paths.

**Bounded-disagreement lemma.** Two infinite paths in one level with
the same token output reconstruct rho sequences that differ in at most
four bits, when their initial token boundaries are aligned.

The lemma compares paths within one level. It is not a claim about
arbitrary paths lying in different levels, nor an assertion that two
different initial right rows are equal or eventually merge.

## 2. Period preservation without a multiplier

Suppose q is p-periodic from index K. Start at a rho-one at index
`a > K`, after the actual gap path has reached its final level.
Such indices exist because rho has neither `11` nor `00000`.
The preceding q bit is zero, so a is a token boundary. By periodicity,
`a+p` is also a token boundary. It need not be a rho-one: allowing
middle vertices in the pair rank is essential here.

Let d be the number of q zeros in `[a,a+p)`. Each token ends at its
unique zero; hence `d > 0`, the token output is d-periodic, and the
first d tokens have total binary length p.

Compare the actual expanded path from a with the same path after d
token edges. Both remain at the same level and have the same infinite
token output. Their reconstructed rho strings are precisely the tails
starting at a and at `a+p`. The lemma therefore proves the stronger
finite-defect statement

```text
#{k >= a : rho_k != rho_(k+p)} <= 4.                         (5)
```

After the last of these finitely many disagreements, p is a period of
rho. Conversely, the exact earlier decoder

```text
q_k = rho_k OR NOT(rho_(k+1) OR rho_(k+3))
```

preserves every eventual period of rho. This proves (1), including
equality of the minimal eventual periods.

Neither the final level's entry time nor the locations of the at most
four exceptional bits are bounded here. In particular, (5) is not a
finite observation test for eventual periodicity.

## 3. Certificate and independent checks

The source remains
[`refined-graph-w24.npz`](../gap-set-automaton/refined-graph-w24.npz),
SHA-256

```text
3777a3949b889d20aa0b632c53db3e5cadae35f52b99e4dd0d98d8e24655cdc0
```

The old strip transitions and forbidden-word UNSAT certificates were
not regenerated. The checker binds to the graph hash and its existing
verification report, including that report's source-report hash.

[`build_period_rank.py`](build_period_rank.py) reuses the previous level
assignment and constructs product ranks by finite value iteration.
[`check_period_rank.py`](check_period_rank.py) imports no builder and
performs no component search or rank iteration. It reconstructs the
token edges, checks the level ordering on all 33,035 nonempty original
edges, then checks (2) and (3) for every same-level pair and every
matching-token edge pair.

There are 20,039 expanded vertices in 16,843 levels. Six levels need
explicit rank matrices:

| Level | Vertices | Maximum rank | Matching-token edge pairs |
|---:|---:|---:|---:|
| 9,548 | 2 | 1 | 2 |
| 13,042 | 2 | 0 | 4 |
| 13,154 | 1,907 | 4 | 3,972,068 |
| 15,747 | 589 | 2 | 245,362 |
| 16,199 | 4 | 1 | 8 |
| 16,842 | 698 | 1 | 443,290 |

Each other level consists of a single original vertex; its sole ordered
pair has cost and rank zero. Including those levels, the checker verifies
**4,487,635 pair costs and 4,660,737 edge inequalities**. It also rejects
an all-zero rank and a rank with one nonlocal entry lowered by one.
The latter mutation still dominates the local cost, so its rejection
checks the edge condition rather than just (2).

The compressed certificate [`period_rank.npz`](period_rank.npz) is
399,274 bytes, SHA-256

```text
cd6640fa916af7fccecf28451666780382950045c3036b91e9ba44094e038cb3
```

The complete check report is
[`period_rank_verification.json`](period_rank_verification.json).

```sh
uv run --no-project python -B experiments/rule30/odd-sample-gap-rank/check_period_rank.py
```

## 4. The finite-seed gap remains

If an actual full diagram had an alternating center and either sampled
right-neighbour trace were eventually periodic, the reconstructed left
neighbour would also be eventually periodic. Left permutivity would
propagate that periodicity through every left column. The moving left
edge of a nonzero finite initial row contradicts this, as already proved
in the [finite-left-partner argument](../p1-period2-invariant/RESULTS-RIGHT-SEED-MARGIN.md).

The missing claim is still that an unresolved finite right seed cannot
supply an aperiodic trace compatible with a finite left partner. The
rank compares identical token outputs; it places no bound on the number
of changes in a single unrestricted output. It therefore does not
establish that claim, PT2, or P1. The alternating boundary is also a
specific period-two assumption, not an arbitrary-period center argument.

The atlas search preceding this calculation covered odd-time sampling,
minimal periods, same-output paths, finite multiplicity, and period
multipliers. This extension uses the stored graph for a new rank
inequality; it does not extend any previously completed seed, cone,
period, or trace census.

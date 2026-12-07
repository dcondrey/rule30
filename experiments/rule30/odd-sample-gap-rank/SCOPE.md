# Reuse of the gap graph for the odd-time observation

Date: 2026-09-24.

Let `rho_k = s(2k,1)` and `q_k = s(2k+1,1)` under the
alternating boundary `s(t,0)=t mod 2`. The exact reconstruction law in
`../sampled-trace-reconstruction/RESULTS.md` implies that each gap between
consecutive ones in `rho` emits the following block of `q`:

```text
gap 1 -> 10,    gap 2 -> 110,
gap 3 -> 1010,  gap 4 -> 11010.
```

Therefore an alternating odd-time trace has, after its first subsequent
rho-one, only gaps 1 and 3. The existing graph has already excluded
periodic gap words `(3,1^m)^infinity`, but that alone does not exclude
aperiodic sequences of gaps 1 and 3.

The present work reads the already verified width-24 gap graph. It does
not regenerate its row subsets, rule transitions, cylinder certificates,
or seed sweeps. A preliminary analysis found no gap-3 edge inside a
strongly connected component when only gaps 1 and 3 are retained. The
resulting maximum gap-3 count is seven, including from the unrestricted
initial universe. The task is to extract and independently check the
rank assignment witnessing this all-path statement.

A separate check of states with an infinite continuation found that
the only gap-3 edges reachable from the universe have shortest distances
zero, one, or two. Shortest distance is not a bound on all occurrence
times. A stronger proposed certificate will therefore check a closed set
containing every viable state after three gap transitions, with no viable
gap-3 transition inside it. Failure of that check would leave only the
seven-event bound.

Catalog and source searches covered gap-3 recurrence, gap ranks, odd-time
periodicity, and reconstruction. The prior cyclic-family classification
and the full graph's recurrent gap-3 candidates are retained as relevant
limitations. Neither a general no-gap-3 theorem nor general eventual
periodicity is being assumed.

These are possible intermediate consequences for the period-two route.
A solution of a prize problem still requires a proof about the specified
singleton center column.

## Extension: arbitrary periodic odd-time output

The pulse blocks have the unique tokenization `A=10`, `B=110`, giving
the gap code `1->A`, `2->B`, `3->AA`, `4->BA`. An additional analysis of
the already verified refined width-24 graph found 628 equal-output forks
inside its recurrent components. Their synchronized continuations close
at 1,150 pairs, none with equal endpoints. The proposed proof consequence
is finite multiplicity of infinite paths with one fixed token output,
inside any recurrent component. If that certificate checks, periodic
odd-time output implies eventual periodicity of the gap sequence for
every period, not only for the alternating output.

This extension reads the existing refined graph and its verification
record. It does not rebuild the forbidden-word product or rerun the
underlying cone/UNSAT certificates. A separate checker will verify the
component ordering and all fork-pair closure conditions directly.

## Extension: preserving the exact period

A further analysis compares every pair of expanded vertices at the same
level, rather than only pairs descending from one fork. Charge one when
exactly one vertex is an original gap-start vertex. A rank bounded by
four was found that pays this charge on every matching-token transition.
The proposed consequence is at most four reconstructed rho differences
for any two equal-output paths within one level. Applying this to a path
and its shift by a period of q would give the same period for rho,
without the previous finite-fiber multiplier. The rank is to be stored
and checked independently on every same-level pair and transition.

This extension uses the same stored graph. The rank controls disagreement
between equal outputs, not changes along one output, so no eventual
periodicity claim for an unresolved finite seed is assumed.

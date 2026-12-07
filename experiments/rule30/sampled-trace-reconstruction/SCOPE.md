# Exact reconstruction of the omitted boundary samples

Date: 2026-09-24.

The setting is the right half-line driven by the alternating boundary
`s(t,0) = t mod 2`. Write `rho_k = s(2k,1)` and
`q_k = s(2k+1,1)`.

The proof question is whether the full first column contains information
absent from the sampled trace. The candidate identity is

```text
q_k = rho_k OR NOT(rho_(k+1) OR rho_(k+3)).
```

The existing no-five-zeros proof supplies the transition table on a zero
first bit. This table is reused, not a new finding. The proposed consequence
is a bounded-anticipation inverse to even-time sampling, and therefore an
equivalence of eventual periodicity for the two observations.

Prior-work search: all 2,056 live catalog records were searched across
problems for observer/shield, sampled/full trace, anticipation,
reconstruction of odd times, and zero-run parity. The relevant sources are
the no-five-zeros table, the right-language report, and the shield and tail
spot-check reports. No catalog statement of the displayed decoder was found.
This is a search result within that catalog, not a literature priority claim.

Verification is restricted to the new identity on its complete seven-cell
cone, a pair showing that anticipation two is insufficient, and controls
that change the proposed decoder. No singleton evolution, right-seed census,
buffer ladder, or longer-horizon periodicity test is authorized by this scope.

The identity can clarify the observable used in the period-two reduction.
It does not prove that any unresolved finite right seed settles, and it
does not prove P1, P2, or P3.

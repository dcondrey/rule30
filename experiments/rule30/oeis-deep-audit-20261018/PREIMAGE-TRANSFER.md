# Why the preimage counter is not a forward invariant

Reviewed October 18, 2026. This is a transfer obstruction, not a new
nonperiodicity theorem.

## The paired inverse state does not determine the next state

The [all-width counting proof](../oeis-research-audit-20261018/DIAGONALS-AND-PREIMAGES.md)
uses a fourteen-state observer for the zero-wall half-line map

\[
F(q)=(q\mathbin{\mathrm{OR}}2q)\mathbin{\mathrm{XOR}}\lfloor q/2\rfloor.
\]

Bit zero represents the cell next to the wall. For an output of exact
width L, scan its first L−1 bits using the paired inverse state
`(p,q,r,s)`, initially `(0,0,0,1)`, and transition

```text
(p,q,r,s) -> (q, b XOR (p OR q), s, b XOR (r OR s)).
```

Each terminal pair `(1,0)` gives one eventually-zero preimage. Denote the
resulting observer by s(y). The following two explicit rows show that
this observer, even together with the current width and boundary bit,
does not determine the next observer or boundary bit:

| Output y | Bits from the wall | s(y) | F(y) | s(F(y)) | Next boundary bit |
|---|---|---|---|---|---|
| 193 | 10000011 | (1,0,1,0) | 419 | (1,0,1,0) | 1 |
| 207 | 11110011 | (1,0,1,0) | 440 | (0,1,1,0) | 0 |

Both rows have width eight, boundary bit one, and two finite preimages.
Their successors have respectively two and one finite preimages. The
checker constructs both inverse candidates and checks them directly;
these are rows in the finite forward image, not inadmissible scanner
states. Thus no deterministic transition on these observer states can
represent F on all finite rows. The counting matrix still proves its
all-width enumeration theorem exactly.

This refutes only the proposed observer as a forward congruence. It
does not rule out a different invariant, a decreasing rank, or a summary
defined on a more restricted family of actual trajectories.

## Why exact boundary prediction needs an unbounded state space

There is also a general injectivity argument. Write the half-line row as
`x_1,x_2,...`, with wall `x_0=0`, and let c_t be its boundary observation
after t steps. Left permutivity in this orientation gives, by induction,

\[
c_t=x_{t+1}+G_t(x_1,\ldots,x_t)\quad\text{over }\mathbb F_2.
\]

Indeed, at depth t+1 the farthest input occurs only through the XOR
parent; the OR parents depend on inputs of depth at most t. The
triangular formula reconstructs x_1 from c_0, then x_2 from c_1, and so
on. Distinct finite rows therefore have distinct infinite boundary
traces. A deterministic summary with finitely many values, updated
autonomously and emitting the boundary bit, cannot represent every
finite row: two different rows would share a summary and hence an
entire future trace. This standard permutivity consequence concerns
exact trace reconstruction. It places no obstruction on a finite-valued
certificate that proves a property without reconstructing the trace.

The physical singleton half-row additionally receives the right-neighbor
feedback proved in [RULE30-LEADS.md](RULE30-LEADS.md). An exclusion argument
must retain that input and restrict actual trajectories; a recurrence for
the number of one-step inverse fibers supplies neither condition.

Reproduce the two witnesses with:

```sh
uv run --offline --no-project python -B experiments/rule30/oeis-deep-audit-20261018/check_preimage_transfer.py
```

The retained certificate checks exactly the stated rows and their inverse
candidates. It performs no window search or SAT enumeration.

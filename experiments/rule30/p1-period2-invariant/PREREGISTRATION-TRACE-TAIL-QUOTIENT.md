# Exact tail quotient for finite one-cell traces

Date: 2026-09-24. The derivation and bounded gate below precede this
registration; the finite-state all-word inclusion test has not run.

## Two sound tail expansions

All displayed words end at their rightmost one; everything farther right
is zero. An arbitrary common prefix is allowed.

* E: `u01 -> u011`. The only initial change is at the added position.
* O: `u11 -> u101`. The changed positions are the last old position and
  the added position.

Rule 30 sends an E pair to an O pair, with the shorter row's right edge
advanced by one; it sends an O pair to an E pair with the same advance.
This follows directly from the three cells adjacent to the shorter right
edge. The leftmost disagreement never moves left. Thus these expansions
preserve the entire center trace when their changed positions are positive.

Their inverses reduce right width, with disjoint conditions. Let N(x) be
the unique result of repeatedly applying them while the changed positions
remain positive. The initial finite gate on all rows in [-8,8] found
65,919 canonical nonzero rows and no collision of
`x -> (x_0, N(F(x)))` among canonical rows.

## Uniform claim to test

```
x_0=z_0 and N(F(x))=N(F(z))  =>  N(x)=N(z).          (Q)
```

Build a complete finite-state inclusion check, reading paired input rows
from right to left. Both F and N have bounded-delay transducers. Retain
the center marker, two positions immediately left of it, nonzero flags,
and the flag that the two normalized INPUTS differ. Reject whenever the
normalized SUCCESSOR outputs differ. A reachable accepting end state
is an exact finite counterexample to Q and must be replayed literally.
If no accepting state exists after exhaustive closure, retain the full
reachable graph and verify closure and nonacceptance separately.

The coordinate conventions are essential. On reading input coordinate j,
the input normalizer emits j+2 and the successor normalizer emits j+3.
E is allowed only for emitted coordinate >0; O only for >1. The negative
tail is flushed with four zero pairs before acceptance is checked.

## Scope

Even Q is not trace injectivity: unequal normalized states could keep
producing the same output without ever merging. Consequently Q alone
does not prove the left-edge conjecture, P1, or any finite distinguishing
time. It only makes finite-time merging in the sound quotient reversible
when the observed bit is retained.

This is a new all-word transducer test, not another radius or trace-horizon
extension. The first left-edge census remains frozen at radius eight.

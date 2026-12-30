# Midpoint seam: finite affine state and the remaining conjugacy

Date: 2026-12-30

Status: **ALGEBRAIC FINITE-STATE CANDIDATE IDENTIFIED; CYLINDER-TO-HALVING CONJUGACY NOT PROVED.**

This note records the strongest proof-relevant structure exposed by the current
source audit. It is deliberately narrower than a proof claim.

## 1. The boundary action is an eight-element affine group

The newest endpoint/newest cut map has the form

```text
(h,l) -> (h + alpha, l + beta*h + gamma)
```

over F_2.  Its state is the triple (alpha,beta,gamma) in F_2^3, so there
are exactly eight possible boundary maps.

If A=(a,b,g) is applied after B=(A0,B0,G0), composition is

```text
(a,b,g) o (A0,B0,G0)
  = (a+A0, b+B0, g+G0+b*A0).
```

All operations are over F_2.  For a local left endpoint symbol q, the
increment is

```text
g_q = (activity(q), 1+low(q), activity(q)),
activity(q) = 1 iff q != 0.
```

This is already implemented in `constant_tail_scale.py` and
`constant_tail_bitsliced_derivative.py`.  The latter composes the cocycle
coordinatewise over bit-sliced scenarios.  The local affine controls in
`constant_tail_scale.py` check all eight maps and all 64 ordered
compositions against literal permutation composition.

A constant cut tail c in {2,3} fixes the high output bit to one.  Given
the affine state, the forced endpoint high bit is therefore

```text
h = 1 + alpha.
```

The low output equation is

```text
low(c) = l + beta*h + gamma.
```

Thus a seam between a parent-scale recurrence and a child-scale recurrence
does not need an unbounded permutation object.  Its newest-boundary action
can be recorded by three bits.

## 2. Why this is not yet the missing lemma

A finite set of eight boundary maps is not, by itself, a finite-state proof
of the halving inequality.  The state update consumes the next local endpoint
symbol, and the relevant parent and child symbol streams are not literally
equal after the midpoint.  The existing half-block audit explicitly rules out
the naive claim that the residual parent endpoint continuation is a raw
prefix of one of the four child scale extensions.

The exact shift/Peel identity

```text
P^m I(sigma^m e) = sigma^(2m) I(e)
```

does establish a half-scale relation in the cut coordinates.  What remains
unresolved is the boundary condition at the splice: which affine state is
inherited by the child, how the parent tail condition is translated through
that state, and whether the translated child constraint is exactly tail 2
rather than a mixture of tail 2 and tail 3.

The required statement is not merely that the seam has one of eight states.
It is that the residual constraints on the left half are conjugate to the
tail-2 survival problem with a fixed, explicitly specified seam mode.

## 3. A precise finite-state proof-search target

For each hard-core word W of length n, set m=floor(n/2), and let
h=ceil(n/2)+1.  Let Q(W,c) be the forced endpoint continuation through h
steps under parent tail c.

A successful seam construction must provide:

1. A boundary-mode map M(W,c) in F_2^3 (or a rigorously justified quotient
   of it), computed from the exact affine cocycle at the midpoint.
2. A child input L=W[:m], with child tail fixed to 2.
3. A symbol-by-symbol conjugacy between the parent residual legality test
   after h and the child tail-2 legality test, with the mode M carried at
   the seam.
4. A proof that the conjugacy preserves the first illegal step.  This is
   essential: an eventual correspondence or a one-sided implication does
   not yield
   `s_c(W) <= h + s_2(L)`.
5. A complete table of the mode update and output translation, followed by
   an induction showing that the table applies at every scale.

The target inequality is

```text
s_c(W) <= ceil(n/2) + 1 + s_2(W[:floor(n/2)]).
```

If the seam map sometimes yields child tail 3, a single fixed tail-2
inequality is not justified.  The proof search must expose that as a
counterexample to the proposed fixed-mode reduction, not silently fold it
into a maximum.

## 4. Immediate falsification strategy

The next computational experiment should not merely recheck the scalar
inequality.  For each W and c, record at the midpoint:

- the full affine triple (alpha,beta,gamma);
- the last endpoint state and the complete dependency-edge state;
- the parent forced suffix after h;
- the child tail-2 forced trace on L;
- the first parent and child legality-failure indices.

Then group cases by the eight affine triples and test whether one
deterministic symbol translation and one fixed index offset works within
each group.  If a group requires two different translations or different
failure-index offsets, the proposed eight-state seam is insufficient as
stated.  If the table closes, it becomes a concrete candidate lemma to prove.

A crucial control: compare all eight triples, not just the affine output
permutation or the pair (alpha,beta).  Tail 2 and tail 3 distinguish the low
bit, so dropping gamma without a proven quotient would lose information.

## 5. Current conclusion

The midpoint rigidity evidence and the affine boundary algebra fit together
conceptually:

- midpoint survival appears to freeze the right half and forced continuation;
- the residual left-side problem is naturally a boundary-conjugacy problem;
- the boundary action itself has only eight affine states.

This is a plausible route to a finite induction.  It is not yet a finite
transducer, because no complete seam transition table has been derived, and
the affine triple alone has not been shown to determine the residual
legality language.

The exact next theorem is therefore a **midpoint seam conjugacy lemma**, not
the midpoint uniqueness conjecture by itself.

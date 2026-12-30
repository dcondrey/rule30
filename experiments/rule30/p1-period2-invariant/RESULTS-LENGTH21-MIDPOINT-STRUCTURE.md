# Length-21 midpoint survivor structure

Date: 2026-12-30

Status: exact finite structural observation; no all-length inference.

## The cylinder

At source length 21 and parent tail 2, the midpoint horizon is 12. The exact
survivor set has 52 words. Every survivor has the form

```text
L || 22221212122
```

where `L` is one of 52 distinct hard-core words of length 10. Every one of
those left prefixes ends in `2`. All 52 words have the same forced
continuation:

```text
221221222222
```

Thus the 52-fold multiplicity is entirely in the left half. The right half
and the next 12 forced symbols are rigid. The common seam symbol is also
rigid: `L[-1] = 2`.

This is the most useful finite instance of the midpoint phenomenon. Unlike
the length-23 cells with only four or five survivors, it exposes a
substantial residual language on the left while holding the right boundary
and continuation fixed.

## Smaller-scale diagnostic

For the 52 surviving left prefixes, the exact child survival histograms are:

| Child tail | Survival 0 | 1 | 2 | 3 | 4 | 5+ |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 20 | 24 | 6 | 0 | 2 | 0 |
| 3 | 32 | 11 | 8 | 0 | 1 | 0 |

The child tail-2 maximum is 4, consistent with the complete length-10
maximum. This is not itself the halving inequality: the parent survival is
12 for all 52 words, while the child survival varies from 0 to 4. The
midpoint charge is therefore doing real work; the residual left language is
not simply the set of child words with large tail-2 survival.

The number of distinct left prefixes after each position is:

```text
position:             0  1  2  3  4  5  6  7  8  9
distinct prefixes:    2  3  5  8 13 21 26 39 52 52
```

The final position is always `2`. This trie profile is a compact target for
a language/automaton explanation, not evidence of a Fibonacci law: the
sequence stops following the Fibonacci recurrence at position 6.

## What this rules out

1. The 52 survivors are not a single left prefix with small local
   perturbations. They are 52 distinct left words.
2. The right-half rigidity is not caused by a unique complete source word.
3. A proof cannot merely show that the left child has high survival. Most
   surviving left children have tail-2 survival 0 or 1.
4. The seam condition is not arbitrary: all surviving left prefixes end in
   2, matching the fixed right half without introducing a forbidden `11`.

## Next proof target

Construct the exact residual constraint imposed on `L` after fixing the
right half `R=22221212122` and continuation `Q=221221222222`. Then compare
that residual constraint with the smaller tail-2 boundary recurrence,
retaining the affine boundary mode at the seam.

The key object should be a residual *boundary state*, not a raw substring.
For each left prefix, compute the affine newest-cut state at the seam and
track how the fixed `R,Q` cylinder filters the 52 possible left words.
If those states fall into a small number of classes with a uniform
transition rule, that would give a plausible finite-state induction
candidate. If not, the length-21 cylinder may instead reveal a growing
state invariant.

## Reproduction

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 \
  experiments/rule30/p1-period2-invariant/length21_midpoint_structure.py
```

The script asserts the 52-word count, unique right half, unique continuation,
and common terminal seam symbol before reporting child survival histograms,
the prefix-trie profile, and the full left-prefix language.

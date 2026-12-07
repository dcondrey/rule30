# Internal run refill in the TP3-011 zero-tail dual

Date: 2026-09-26

Status: **WRITTEN ALL-LENGTH PROOFS; EXACT FINITE VERIFICATION.** The
normalized zero-run maximum and quadratic zero-run energy fail as descending
ranks, even across two accepted residual transitions. The entire arbitrary-size
refill family is nevertheless proved mortal, with sharp maximum six accepted
transitions. No period-three exclusion is claimed.

## Exact normalization and suffix geometry

Use the dual generators and branch prefixes in
`experiments/rule30/period3_011_zero_tail_dual.py`. A word acts from left to
right on a three-bit integer. The next branch is the unique input from
`{0,7}` whose output is zero; its section word is prefixed by `200` or `202`.
Write `D` for this partial word map and `N` for deletion of all trailing
generator-0 letters. The residual language `L` avoids `01`, `11`, and `220`.

**Trailing-zero deletion is an exact semiconjugacy.** For every word `v` and
integer `k >= 0`, `D(v 0^k)` exists exactly when `D(v)` exists, with the same
branch, and then `D(v 0^k)=D(v)0^k`. Consequently
`N(D(w))=N(D(N(w)))`, including equality of the domains and branch choices.

Proof. The three-bit action of generator 0 is a permutation fixing zero, so
its powers take a state to zero if and only if that state is zero. Its
section at zero is generator 0. Apply these two facts to the last `k`
letters. This proves the statements for both branch inputs separately.

**Normalized suffix law.** Suppose `w` is a nonempty normalized word in `L`
and `D(w)` exists. If `w` ends in 2, its successor ends in exactly one zero,
and `N(D(w))` ends in 1 and has length `|w|+2`. If `w` ends in 1, its
successor ends in exactly two zeros, and `N(D(w))` ends in 2 and has length
`|w|+1`. Thus two successful normalized transitions, with the intermediate
word also in `L`, increase the length by exactly three.

Proof. Read the action backward from its accepting terminal state zero.
For a fixed terminal state `q`, the emitted section letter is independent
of the consumed input letter:

| Terminal state `q` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Emitted section | 0 | 0 | 1 | 1 | 2 | 2 | 2 | 2 |

If the final input is 2, its preceding state is 3. The last two section
letters are therefore `10`, whatever the preceding input is. If the final
input is 1, its preceding state is 1. The previous input must be 2 because
`01` and `11` are forbidden; its preceding state is 6. The final three
section letters are therefore `200`. The prefixed branch word has length
three. Neither one-letter normalized word `1` or `2` accepts a branch, and
the possible two-letter residual word ending 1, namely `21`, accepts none.
These exclude the short cases where the stated section suffix would not
fit. The empty word accepts branch zero and normalizes to `2`, which dies
on its next step. Hence there is no unhandled empty boundary cycle.

The theorem concerns normalization of the dual generator word. It does not
alter the finite-core conjugacy or supply a decreasing size measure.

## An arbitrary-size internal refill family

**For every odd integer `k >= 1`, let**

```text
w_k = 2002002121 0^k 222121.
```

It lies in `L`, begins with the permitted prefix `200`, is normalized, and
admits three successive zero transitions, all with branch zero. Its first
two normalized successors are exactly

```text
N(D(w_k))       = 20020222212 0^(k+2) 2212,
N(D(N(D(w_k)))) = 2002022210221 0^(k+3) 221.
```

Both successors lie in `L`. The displayed zero blocks are internal, so the
increase persists after deleting inert trailing padding.

Proof. Cascade the three three-bit actions, retaining the prefixes inserted
between them. Their initial state is `(0,7,3)`. Reading `2002002121` changes
that state to `(0,0,7)`. The first two section outputs during this prefix
are respectively `2022221200` and `2210221000`. Each input zero thereafter
leaves the first two states at zero and toggles the third state between 7
and 1. Thus odd `k` gives state `(0,0,1)` before the fixed suffix `222121`.
That suffix takes all three states to zero. Its first two section outputs
are `221200` and `221000`. The first output also has the branch prefix
`200`; the second has prefix `200202`, accounting for the section of the
first inserted prefix. Removing their trailing two and three zeros gives
the formulas above. All calculations are identities on these fixed words
and a two-state zero loop; no bound on `k` is used.

Let `M(w)` be the largest length of a maximal internal zero run, and let
`E(w)` be the sum of squares of all maximal zero-run lengths of a normalized
word. For the family,

```text
M(w_k) = max(2,k),          M(N(D²(w_k))) = k+3,
E(w_k) = k²+8,              E(N(D²(w_k))) = (k+3)²+6.
```

In particular the energy difference is `6k+7 > 0`. For odd `k >= 3`, an
arbitrarily long internal zero run increases by three in two accepted
transitions. A fixed run-length cap therefore cannot repair maximum-run
descent. This does not exclude potentials retaining ordered ancestry,
additional coupled quantities, or different temporal grouping.

## Sharp uniform mortality of the refill family

**Every odd-parameter refill word has at most six accepted transitions.**
Count only successful applications of `D`; trailing-zero normalization does
not change this count. The exact lifetime of `w_k` is:

| Condition on the positive odd integer `k` | Accepted transitions |
| --- | --- |
| `k` is not `7 mod 8` | 3 |
| `k = 7 mod 8` but not `31 mod 32` | 4 |
| `k = 63 mod 64` | 5 |
| `k = 31 mod 64` | 6 |

In particular `k=31` attains six. The large internal zero run can grow as
proved above while the full ordered word approaches a guard failure. Its
growth is not a recurrence of the same parametric family.

Here is an all-parameter finite reduction. For a family `A B^r C`, fix a
branch input `z` in `{0,7}`. Let `p` be the state after reading `A`, and let
`q_j` be the successive states obtained by reading copies of `B`, starting
with `q_0=p`. Because each word acts as a permutation, this orbit is a cycle
of some length `ell`. Write `alpha` for the section of `A`, `e_j` for the
section of `B` starting at `q_j`, and `gamma_j` for the section of `C` at
`q_j`. For every `m >= 0` and `0 <= j < ell`,

```text
r = ell*m+j,
terminal state = action(C,q_j),
section(A B^r C,z) = alpha (e_0 ... e_(ell-1))^m
                          e_0 ... e_(j-1) gamma_j.
```

Thus each accepting residue gives exactly another fixed-prefix,
fixed-loop, fixed-suffix family after prepending its branch word and
normalizing. This identity covers every exponent, not just a finite sample.

The initial representation is

```text
A_0 = 20020021210, B_0 = 00, C_0 = 222121, k = 2r+1.
```

`mortality-certificate.json` supplies every resulting exact word triple
`(A_t,B_t,C_t)` through `t=6`, both closed state orbits, and their terminal
outputs after reading `C_t`. Each successive triple is obtained by the
displayed section identity. Its suffix after acceptance contains a nonzero
letter, so normalization removes only a fixed suffix of zeros and does not
require a special case at parameter zero. The acceptance data are:

| Already accepted `t` | Original parameter in this family | Branch-0 terminal outputs, in cycle order | Branch-1 terminal outputs |
| --- | --- | --- | --- |
| 0 | `k=2r+1` | `0` | `5` |
| 1 | `k=2r+1` | `0` | `3` |
| 2 | `k=2r+1` | `0` | `5` |
| 3 | `k=2r+1` | `7,6,5,0` | `4,3,2,1` |
| 4 | `k=8r+7` | `1,6,7,0` | `2,3,4,5` |
| 5 | `k=32r+31` | `0,5` | `7,2` |
| 6 | `k=64r+31` | `1,3,5,7` | `6,2` |

Only branch zero ever accepts. At `t=3` and `t=4` it requires parameter
`r=3 mod 4`. At `t=5` it requires `r=0 mod 2`, not another trailing-one
condition. At `t=6` neither closed orbit contains a zero terminal output.
This proves the sharp lifetime classification and rules out a seventh
accepted transition for every family member.

For clarity, the final certificate triple is

```text
A_6 = 20020222102120020222102121212
B_6 = 1202221212122120221212102210000020212100212121212020222102121212
C_6 = 120222121212212022121210221.
```

The branch-zero state cycle after `A_6` is `3,5,7,1`, with terminal outputs
`1,3,5,7` after `C_6`. The branch-one cycle is `4,0`, with terminal outputs
`6,2`. These cycles are the exact final obstruction for all powers of the
64-letter loop `B_6`.

The useful ordered information is the loop action together with both
boundaries. At the third transition the long zero block becomes an
alternating block; later guards read its exponent modulo four and two.
The final fixed boundary rejects both possible branch orbits. This is a
positive mortality theorem for the explicit refill family only, not a rank
or lifetime bound for all residual words.

## Decisive controls and scope

The smaller word `202021022` gives normalized successors
`20020212221` and `200202221202`, with a third branch-zero transition
available. Its zero-run quadratic energy rises from 3 to 6 in two steps.
The raw second successor has energy 15, illustrating why inert trailing
padding must be removed before testing this proposal.

The refill family was extracted from a finite-state reachability witness,
not inferred from a longer census. The product retains three running
three-bit actions, the mandatory input prefix, the input residual language,
an input zero-run cap of two, and a capped monitor detecting a completed
internal output zero-run of length at least three. Breadth-first search
finds `w_1` after discovering 4,229 states for the branch triple `000` and
input prefix `200`. This proves existence of the witness only; the written
two-state loop proof supplies the arbitrary-size conclusion.

`verify.py` independently folds an explicit transition table and compares
it with the retained recursive bit implementation on every three-bit
generator input. It checks the fixed-word identities and zero loop used
in the all-length proof, the short exceptions, both branch inputs in the
padding theorem, and complete residual-word controls through length eight.
It reproduces the finite-state witness search and rejects an even-`k`
branch-zero third-transition control. A separate certificate check uses the
retained recursive bit implementation to recompute every closed loop orbit,
every fixed-word section, and the complete family-to-family substitution.
It checks all accepting residues and both branch inputs, so the uniform
mortality proof is independent of an exponent census. The four direct
lifetime controls `k=1,7,63,31` attain respectively `3,4,5,6` accepted
transitions and then fail. `verification.json` records the results. The
command is:

```sh
uv run --no-project python experiments/rule30/tp3-run-energy/verify.py
```

The exact remaining obstacle is termination of the residual dual. The
eleven-component factor theorem still only forces an immortal orbit into
`L`; these results rule out the proposed scalar run measures and describe
the boundary transport. The explicit refill family is now uniformly mortal,
but no replacement well-founded rank for arbitrary residual words is proved.

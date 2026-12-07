# The carry signature evolves by the original driven Rule 30 map

Date: 2026-09-24. **Exact identification and height theorem. No
period-three mortality theorem or Rule 30 prize solution.**

The integer carry signature in the
[period-three active-core reduction](../../../docs/rule30/RESULTS-other/RESULTS-period3-active-core.md#5-finite-carry-signature)
has the following closed update, with all operations bitwise:

    H_c(S) = (S >> 1) XOR (S OR (S << 1))
               XOR (c * (1 - (S AND 1))).                (1)

This is exactly Rule 30 on a finite left half-line with right
boundary bit `c`, when bit zero stores the cell next to that
boundary. It is not a smaller autonomous dynamical model of that
half-line. Every nonzero signature gains exactly one binary digit
per successful step. In particular, its ordinary integer value
strictly increases; decreasing that value cannot prove mortality.

The result identifies the integer representation before an integer
potential search. The unresolved pin constraints remain essential.
The later [constructive signature-entry theorem](../tp3-image-rank/RESULTS-CORE-DUALITY.md#every-finite-integer-enters-the-signature-image)
shows that the strict initial signature-image restriction does not
separate the all-integer and finite-core mortality problems.

## 1. Each carry generator has a two-bit memory

Let `g_b` be the carry action obtained by feeding quotient symbol
`b in {0,1,2}` through an input bit stream `z_0,z_1,...`. In the
existing implementation, at position `j` the symbol is `b_j`, the
output bit is `z_j XOR [b_j!=0]`, and the next symbol is

    b_(j+1) = 2          if z_j=1,
              1          if z_j=0 and b_j=2,
              0          otherwise.                    (2)

After one bit,

    [b_1!=0] = z_0 OR [b=2].

After two bits, the initial symbol has disappeared from the
nonzero flag:

    [b_(j+2)!=0] = z_(j+1) OR z_j,   j>=0.              (3)

To prove (3), a one in the most recent input sets the next symbol
to two. If that input is zero, the next symbol is nonzero exactly
when the preceding input set the previous symbol to two. This
exhausts the cases independently of the earlier symbol.

Therefore

    g_b(z)_0 = z_0 XOR [b!=0],
    g_b(z)_1 = z_1 XOR (z_0 OR [b=2]),
    g_b(z)_j = z_j XOR (z_(j-1) OR z_(j-2)),   j>=2.     (4)

For a nonnegative integer `z`, put

    G(z) = z XOR ((z<<1) OR (z<<2)).

Equation (4) proves the exact integer formulas

    g_0(z)=G(z),
    g_1(z)=G(z) XOR 1,
    g_2(z)=G(z) XOR 1 XOR (2*(1-(z AND 1))).              (5)

These hold at every bit position, including the high zero tail.
They are not fitted to a finite list of signatures.

## 2. The phase-driven signature is the left-half-line update

The existing semiconjugacy uses `p=S AND 1`, `z=S>>1`, and

    b=2 if p=1, otherwise b=c,
    S_next=g_b(z).                                      (6)

Writing `S_j` for the bits of `S`, (4) gives

    (S_next)_0 = S_1 XOR (S_0 OR c),
    (S_next)_j = S_(j+1) XOR (S_j OR S_(j-1)),   j>=1.   (7)

If `S_j=x_(-j-1)`, equations (7) are the ordinary Rule 30 updates
at the negative spatial sites, with `x_0=c`. Combining their bits
is precisely (1). The identity holds for arbitrary bit streams,
not merely finite signatures or period-three drives.

The survival check is also the original center-one pin. At such a
phase it requires

    S_0 = 1 XOR c_next.                                 (8)

Thus the core signature retains the driven Rule 30 half-line and
its pin test. Expressing them with one integer does not turn the
unbounded binary state into a fixed amount of information.

The statement is a semiconjugacy, not a bijection of arbitrary
core words with arbitrary nonnegative integers. The initial domains
differ, although the finite-entry theorem below makes their mortality
claims equivalent for each periodic drive and starting phase.

## 3. Exact height growth and the signature input language

If `S!=0` has highest one at bit `m`, (7) gives a one at bit `m+1`
and zeros above it, independently of `c`. Consequently

    bit_length(H_c(S)) = bit_length(S)+1.                (9)

In particular `H_c(S)>S` for every nonzero `S`. This holds before
the pin test; every successful transition inherits it. The zero
state instead satisfies `H_0(0)=0`, `H_1(0)=1`.

There is a sharper size description of the core signature itself.
Let `w` be a normalized deep-to-shallow quotient word of length
`L>=1`, so its first symbol is one or two. The existing cascade
identity says that appending a symbol acts by its generator `g_b`.
On zero,

    g_0(0)=0, g_1(0)=1, g_2(0)=3.

For every nonzero input, each generator increases the highest-bit
index by exactly two, by (4). Induction on the word length gives

    bit_length(S(w)) = 2L-1 if w_0=1,
                      2L   if w_0=2.                    (10)

Thus the earlier nilpotence ceiling of `2L` also identifies the
last nonzero parity layer exactly, once the first symbol is known.
The signature is zero only for the empty normalized core.

The admissible language is a real restriction. The integer two is
not a signature: length one gives only one or three, and length at
least two gives at least three binary digits by (10). Conversely,
the map is not injective on cores:

    S(11)=g_1(1)=6=g_2(1)=S(12).

The initial image is therefore proper and the word map noninjective.
However, the later [finite-entry theorem](../tp3-image-rank/RESULTS-CORE-DUALITY.md#every-finite-integer-enters-the-signature-image)
proves that every finite integer `x` enters this image after at most
`bit_length(x)` free steps under every boundary history; guards can
only terminate the orbit before entry. For a periodic schedule,
waiting until a period multiple preserves the starting phase.
Consequently all-integer mortality and finite-core mortality are
equivalent, and an immortal out-of-image integer would produce an
immortal finite-core signature after finite time. This supersedes
the earlier claim here that all-integer mortality is a stronger
target. It does not change the time-zero image or the height theorem.

## 4. What this removes from the proof search

The integer signature does not support a decreasing-height
argument: its nonzero height always grows, rather than merely
sometimes growing. Applying a strictly increasing function to
that value cannot repair the direction. A negative height is not
a well-founded ranking. These facts do not exclude nonlocal,
lexicographic, or otherwise nonmonotone ranking constructions.

Nor does the short bitwise formula establish a fast solution to
P3. The integer has an increasing number of bits, and the
period-three pin-mortality problem is not the prize's center-bit
query. No complexity conclusion about that query is made.

An all-length exclusion still has to prove that every finite
initial signature eventually violates (8) under the specified drive;
equivalently, for periodic drives, it may start from any finite integer.
No source-mismatch upper bound follows from
the identification. The source-pin route and the core-signature
route still face their respective origin and survival obligations.

## 5. Verification

[SignatureWall.lean](SignatureWall.lean) checks the local symbol
identities, proves the update equality (7) for every bit of an
arbitrary stream, and proves the highest-bit advances by one for
the driven signature and by two for each generator. Lean 4.33.1
kernel-checks the final file without warnings or admissions, using
only `propext` and `Quot.sound`.

[The receipt](lean_verification.json) records the final source hash,
compiler output, and scope. The integer packing formulas and induction (10)
are written consequences of the checked bit identities and the
existing core-to-cascade theorem, not additional Lean claims.

No old core census, signature control, horizon automaton, or
factor-ranking search was rerun. The underlying historical
implementations are unchanged.

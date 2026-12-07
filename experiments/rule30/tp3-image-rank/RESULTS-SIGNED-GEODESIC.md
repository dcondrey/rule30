# Exact signed-word distance of finite carry signatures

Date: 2026-09-27. **Written uniform theorem with independent finite controls.**
If a signed word in the three carry generators takes zero to a nonnegative
integer of binary length `h`, it contains at least `ceil(h/2)` forward
generator occurrences. Every finite carry signature attains this bound.
Thus its normalized core is a shortest representative even when inverse
generators and arbitrary cancellations fixing zero are allowed.

An accepted nonzero `011` macro increases this distance by one or two.
The theorem closes a specific contraction loophole in the automaton-group
approach. It proves neither mortality nor a lower bound for general
algorithms computing the singleton center.

## 1. Claim card and comparison

**Exact target and domain.** The proposed contraction acts on the orbit
of `0` in the binary carry group, rather than on complete automorphisms.
All finite signed words are allowed, including words whose intermediate
values are nonintegral 2-adic integers or negative integers. Ordinary
expanded generator occurrences are counted.

**Closest retained results.** The
[automaton-2369 identification and localized-defect normal form](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md)
give a signed-degree homomorphism preserved by sections. Degree blocks
ordinary contraction of complete positive maps, but does not descend to
the orbit of zero: the degree-one generator `A` fixes zero. The
[signature height theorem](../signature-wall-audit/RESULTS.md#3-exact-height-growth-and-the-signature-input-language)
gives a positive representative of length `ceil(h/2)`, without excluding
a shorter representative using inverse letters. The
[normalized suffix law](../tp3-run-energy/RESULTS.md)
already identifies growth of the retained positive representative.

**Different question.** Can quotienting by the stabilizer of zero make
those representatives shorter? The theorem below answers no, by a bound
on every signed representative of the same point. It does not search
another factor-count rank or enlarge a survival census.

**Decisive verification and stopping condition.** Check the six literal
signed Mealy actions, including finite outputs after negative intermediate
values, against the proposed forward-letter bound. Independently compare
positive actions with packed integer formulas and dual macros with the
numbered Rule 30 update. The uniform conclusion must follow from defect
localization; finite controls alone cannot prove it. The positive outcome
rules out this shortening mechanism, so no larger signed-word census is
needed.

## 2. Generators, coordinates, and retained localization

Compositions in this section are ordinary: the rightmost map acts first.
Write

```text
A(x)=x XOR ((x<<1) OR (x<<2)),
tau(x)=x XOR 1,
sigma(x)=4 floor(x/4)+((x-1) mod 4).
```

On 2-adic integers the forward generators satisfy

```text
g_0=A,       g_1=tau A,       g_2=sigma A.
```

Put `d_0=id`, `d_1=tau`, `d_2=sigma`, so `g_a=d_a A` and
`h_a=g_a^(-1)=A^(-1)d_a^(-1)`. The finite group
`D=<tau,sigma>` changes only the first two bits. The retained localization
states, for every `r>=0` and `d in D`,

```text
Ad_A^r(d)=A^r d A^(-r)
changes no bit of index >=2+2r.                              (1)
```

Indeed, applying `d` changes an initial pair of bits and `r` forward
updates of `A` propagate that change at most `2r` places. Tree
compatibility makes the changed prefix independent of the untouched
tail. Consequently (1) is a finite prefix permutation on every 2-adic
input, not only on finite integers.

For every nonzero nonnegative integer `x`,

```text
bit_length(A(x))=bit_length(x)+2.                            (2)
```

The highest input one produces an uncancelled one two places higher.
Both (1) and (2) are retained all-length statements. Also `A(0)=0`,
so every positive or negative power of `A` fixes zero.

## 3. Forward-letter lower bound for every signed representative

**Theorem.** Let `s_1,...,s_L` be a chronological signed word, with
each `s_j` equal to some `g_a` or `h_a`. Let `P` be its number of
forward letters `g_a`, and let

```text
f=s_L ... s_1.
```

If `f(0)=x` is a nonnegative integer, then

```text
bit_length(x)<=2P.                                          (3)
```

No assumption is made about the intermediate values.

**Proof.** Give a forward letter degree `+1` and an inverse letter
degree `-1`. Let `k_j` be the sum through position `j`, with `k_0=0`,
and write `k=k_L`. Collecting powers of `A` to the right gives

```text
f=n A^k.
```

The defect contributed by a forward letter at position `j` is a
conjugate of `d_a` with index `k-k_j`; an inverse letter contributes
a conjugate of `d_a^(-1)` with index `k-k_(j-1)`. The factors retain
their original composition order. This formula follows directly by
substituting `g_a=d_a A` and `h_a=A^(-1)d_a^(-1)`.

Every nonidentity defect index is at most `P-1`. For a forward letter,
the index is the signed degree of the strict chronological suffix, which
contains at most `P-1` forward letters. For an inverse letter, it is
the degree of the suffix including that inverse, so it is at most
the number of forward letters in that suffix minus one, again at most
`P-1`.

If there are no nonidentity defect factors, `f=A^k` and `x=0`.
Otherwise let `p` and `q` be the smallest and largest of their indices.
Conjugate the entire ordered product by `A^(-p)`:

```text
n=A^p delta A^(-p),
w=2+2(q-p).
```

All conjugate indices of `delta` are nonnegative and at most `q-p`.
By (1), `delta` is a permutation of the first `w` bits, fixing every
higher bit. Thus `y=delta(0)` is a nonnegative integer of binary length
at most `w`, and

```text
x=A^p(y).                                                  (4)
```

If `x=0`, (3) holds immediately. Otherwise `y!=0`, because `A`
fixes zero and is invertible. If `p>=0`, (2) applied `p` times gives
`bit_length(x)=bit_length(y)+2p`. If `p<0`, do not apply an inverse
height law to an arbitrary finite input: rearrange (4) as
`y=A^(-p)(x)`, where both values are finite by hypothesis. Applying
the forward law (2) proves the same equality. Therefore

```text
bit_length(x)<=w+2p=2q+2<=2P.
```

This also treats negative `q`. In particular `q<=-1` makes a nonzero
finite output impossible. No assertion that inverse generators preserve
nonnegative integers has been used. QED.

## 4. Sharp distance for every finite signature

Let the orbit graph have the entire 2-adic orbit of zero as its vertex
set, with one edge for each application of any `g_a` or `h_a`. Distance
counts ordinary letters, and intermediate vertices need not be finite.

**Sharp-distance corollary.** For every finite quotient core `w` with
signature `S(w)`,

```text
distance(0,S(w))=ceil(bit_length(S(w))/2).                    (5)
```

The minimum number of forward letters in a signed representation has
the same value. If `w` is nonempty after deleting leading zeros, that
value is its normalized length.

**Proof.** Write the normalized length as `m`. The retained signature
cascade gives `S(w)=g_w(0)` with `m` forward letters, acting in the
chronological order of `w`. The retained height theorem gives length
`2m-1` if the first normalized letter is `1`, and `2m` if it is `2`.
Thus the displayed positive word attains the lower bound in (3).
Every signed word has total length at least its forward-letter count,
so it cannot improve that bound. The empty normalized core has zero
signature and distance zero. QED.

Equivalently, for a dual word `u`,
`I(u)=h_u^(-1)(0)=S(J(u))`, where `J` reverses the word. Deleting
trailing zeros from `u` gives a shortest representative of this point
after inversion. Equality is only a claim about the represented point;
the corresponding complete automorphisms need not be equal.

## 5. Consequence for the guarded 011 dual

Retain exactly the dual branches and guards

```text
B_0=0, B_1=7, P_0=200, P_1=202,
D(u)=P_d (u|B_d),       defined when h_u(B_d)=0.
```

The [finite-core duality](RESULTS-CORE-DUALITY.md) identifies this with
three driven signature steps for boundary `011`. Every nonzero
signature gains exactly one binary digit per individual step. Hence,
whenever `D(u)` is defined and `I(u)!=0`,

```text
bit_length(I(D(u)))=bit_length(I(u))+3.                      (6)
```

Combining (5) and (6), the exact orbit distance increases by two when
the old height is even, and by one when it is odd. Two consecutive
accepted macros increase it by three. The zero-signature case is
separate: its first macro produces `3`, of height two and distance one,
and the next macro is rejected.

Thus using arbitrary signed representatives modulo the stabilizer of
zero cannot turn this distance into a decreasing mortality resource.
The conclusion is stronger than observing growth of a chosen syntax:
it applies to the shortest ordinary signed representation of each
point, even through nonfinite intermediate values. It does not exclude
a different ordered, history-dependent, or nongeodesic rank.

There is no general computational lower bound here. Power-expression
nodes, packed arithmetic, compressed programs, and query-specific
representations are different cost models. In particular, (3) does not
exclude a sublinear algorithm for a singleton center bit. Neither
TP3-011 mortality nor any prize problem is settled.

## 6. Independent controls and reproduction

The [checker](verify_signed_geodesic.py) implements the six signed
Mealy actions literally and detects the eventual state cycle when
acting on the all-zero input. It classifies an output as a nonnegative
integer only when every output bit on that cycle is zero. This retains
negative and nonintegral intermediate actions instead of truncating
them to finite precision.

It checks all 1,555 signed words of length at most four, including 818
nonnegative-integer outputs. It independently compares positive words
with packed generator formulas, checks every one-bit inverse identity,
and compares dual macros with a direct numbered-Rule-30 half-line update.
Sharp forward-letter examples, a negative intermediate value, the
`p<0` localization case, zero signature, and both height parities are
included. Explicitly false bounds and a changed inverse transition
are rejected. These are controls for the implementation; the arbitrary
word length in (3)--(6) comes from the written proof.

The [receipt](signed_geodesic_verification.json) records exact counts,
witnesses, source hashes, and the checker hash.

```sh
uv run --offline --no-project python experiments/rule30/tp3-image-rank/verify_signed_geodesic.py
```

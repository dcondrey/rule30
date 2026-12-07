# Exact certificates for periodic source prefixes

Date: 2026-09-24.

Question: can the all-length alternating-source argument be extended to
prefixes of other periodic sources without increasing a source-length census?
This is a restricted-family attack on RW, not a proposed proof for all sources.

## Frozen target and stopping rule

Use the cyclically hard-core primitive source necklaces of periods at most
four: `2`, `12`, `122`, `1222`, including every rotation and every nonempty
prefix length. Inspect eight appended symbols. For each source phase and
tail `c in {2,3}`, test whether a binary continuation of length eight can
keep the depth-n cut equal to c while avoiding `11` across the source seam.
An exact returning finite state, rather than a guessed period or a cutoff in
n, must cover the unbounded source length. A surviving eight-symbol pattern
refutes this fixed-depth exclusion, not RW. Do not silently increase eight
after seeing the result. If the certificate does not close within 200,000
driver steps for a phase, record that case as unresolved.

If a family passes, test the finitely many n with n+2 < 8 separately against
the literal RW predicate, including the terminal `12a` and r=0,1,2. This
allows an all-n RW exclusion only for that named family.

## Proposed identities, to prove before using

For periodic endpoint e with period p, use the existing exact recurrence

    Z_0[k] = B(e_k)
    Z_1[k] = phi(e_k, B(e_(k+1)))
    Z_(t+2)[k] = phi(Z_t[k+1], Z_(t+1)[k+1]).

The proposed full source path after n appends is

    e_(n-1), Z_0[n-1], Z_1[n-2], ..., Z_(2n-2)[1-n].

It must equal the reversed column excluding its duplicated zero-depth cell,
followed by the complete dependency diagonal. Indices of e and Z are modulo
p. The derivation must justify the diagonal half; periodicity of I(e) alone
does not justify periodicity of the retained endpoint state.

For a fixed appended word, its cut vector is obtained by scanning that path
with the simultaneous append transducer from the alternating-source proof.
Retain the whole joint state and the driver phase. Repetition of that pair
is a finite certificate; equality only of cut outputs is insufficient.

## Checks and scope

Cross-check the path against Endpoint on all binary periods through length
four and source lengths through forty. Cross-check simultaneous appended
cuts against repeated Endpoint.peek/append and the original inverse-cone /
Peel construction at small lengths. Replay the alternating-source control,
including n=288 where the six-cell bound failed. Deliberately mutate a
certificate state or period and require rejection.

Neither bounded-period sources nor a fixed continuation depth represent all
RW sources. Even a complete success here leaves PT2 and P1 open. The Rule 30
cone table is load-bearing; generic left permutivity alone cannot justify
these certificates.

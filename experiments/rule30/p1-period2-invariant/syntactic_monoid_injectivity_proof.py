"""Machine-check the two finite facts that prove ``sig_A`` injective for ALL
lengths, closing the open gap in RESULTS-SYNTACTIC-MONOID-QUOTIENT.md.

That document verified ``#classes_A == #legal`` exhaustively for L=1..18 and
recorded, in its sections 5 and 6, that a proof for unbounded L "would need to
show the four trajectories (images of the four entering states through a shared
word) can never simultaneously re-synchronize, which this script does not
attempt."

The proof does not need a re-synchronization argument.  It needs two facts about
the 4x4 table ``QUEUE_INPUT_ACTIONS``, both finite and checked below:

  L1  For every symbol a in ALPHABET, ``delta_a := QUEUE_INPUT_ACTIONS[a]`` is a
      permutation of STATES.
  L2  For every pair a != b in ALPHABET, ``delta_a != delta_b`` as functions,
      i.e. ``diff(a, b) := {s : delta_a(s) != delta_b(s)}`` is nonempty.

Theorem.  For any two distinct words w != w' of the same length over ALPHABET,
``sig_A(w) != sig_A(w')``.

Proof.  Let i be the first index at which they differ, a = w_i, b = w'_i, and p
the common prefix w[:i].  By L1 the prefix map ``pi_p = delta_{p_{i-1}} o ... o
delta_{p_0}`` is a bijection of STATES, so as the global entering state q ranges
over STATES the state arriving at position i, ``pi_p(q)``, also ranges over all
of STATES.  By L2 pick s in diff(a, b) and set q = pi_p^{-1}(s).  The traces
``full_trace(q, w)`` and ``full_trace(q, w')`` agree at every position < i (the
prefix is shared) and differ at position i, since ``delta_a(s) != delta_b(s)``.
Hence the q-th components of sig_A differ.  QED

Three consequences the exhaustive run could not state:

  * Legality is not used.  Injectivity holds on the full product alphabet, not
    just on the {20, 22, 011}-avoiding sublanguage; the exhaustive check over
    legal words was measuring a strictly weaker statement.
  * Two entering states already suffice, and which two is decidable.  Only
    diff(1, 2) = {0, 1} is tight, so a subset S of STATES fails exactly when one
    of the 8 realizable prefix maps carries S into the agreement set {2, 3}.
    Enumerating them: 9 of the 15 nonempty subsets are sufficient, with minimal
    elements {0,2}, {0,3}, {1,2}, {1,3} -- one state from {0,1} and one from
    {2,3}.  The 6 insufficient ones (the four singletons, {0,1}, {2,3}) each get
    an explicit colliding pair printed.
  * The symbol quotient 3 -> 1 is exactly what makes L2 true.  delta_1 ==
    delta_3 identically, so on the un-normalized alphabet {0,1,2,3} sig_A is NOT
    injective and 1 ~ 3 is its only collision -- which is precisely the
    identification ``SYMBOL_QUOTIENT`` already performs.

Run:
    PYTHONDONTWRITEBYTECODE=1 uv run python \
      experiments/rule30/p1-period2-invariant/syntactic_monoid_injectivity_proof.py
"""

from __future__ import annotations

from itertools import combinations, product

from syntactic_monoid_quotient import (
    ALPHABET,
    STATES,
    QUEUE_INPUT_ACTIONS,
    full_trace,
    legal_words,
    sig_A,
)

Vector = tuple[int, ...]

RAW_ALPHABET = (0, 1, 2, 3)


def lemma_1_permutations() -> None:
    """Every symbol acts on STATES as a permutation."""

    for symbol in RAW_ALPHABET:
        action = QUEUE_INPUT_ACTIONS[symbol]
        assert len(action) == len(STATES), (symbol, action)
        assert set(action) == set(STATES), (symbol, action)
    print("L1  every symbol acts as a permutation of STATES: OK")


def diff_set(first: int, second: int) -> tuple[int, ...]:
    return tuple(
        state
        for state in STATES
        if QUEUE_INPUT_ACTIONS[first][state] != QUEUE_INPUT_ACTIONS[second][state]
    )


def lemma_2_separation() -> None:
    """Distinct normalized symbols act differently at some state."""

    for first, second in combinations(ALPHABET, 2):
        differing = diff_set(first, second)
        assert differing, (first, second)
        print(f"L2  delta_{first} vs delta_{second}: differ at states {differing}")
    collapsed = diff_set(1, 3)
    assert collapsed == (), collapsed
    print("L2  delta_1 == delta_3 identically -- why SYMBOL_QUOTIENT collapses 3 -> 1")


def prefix_map(prefix: Vector) -> tuple[int, ...]:
    """pi_p as a tuple, index = entering state, value = state at the split."""

    return tuple(full_trace(q, prefix)[-1] if prefix else q for q in STATES)


def theorem_witness(left: Vector, right: Vector) -> int:
    """Return the entering state the proof names for a distinct same-length pair.

    Constructive: no search over entering states, the proof picks one.
    """

    assert len(left) == len(right) and left != right
    index = next(i for i in range(len(left)) if left[i] != right[i])
    arriving = prefix_map(left[:index])
    target = diff_set(left[index], right[index])[0]
    return arriving.index(target)


def check_witness(left: Vector, right: Vector) -> None:
    entering = theorem_witness(left, right)
    assert full_trace(entering, left) != full_trace(entering, right), (left, right)
    assert sig_A(left) != sig_A(right), (left, right)


def exhaustive_full_alphabet(max_length: int) -> None:
    """Injectivity on the FULL product alphabet, legality unused."""

    for length in range(1, max_length + 1):
        words = list(product(ALPHABET, repeat=length))
        signatures = {sig_A(word) for word in words}
        assert len(signatures) == len(words), length
        legal = len(legal_words(length))
        print(
            f"    L={length:2d}  all words {len(words):7d} injective; "
            f"legal subset {legal:7d} (the exhaustive run's weaker claim)"
        )


def prefix_group() -> dict[tuple[int, ...], Vector]:
    """Every realizable prefix map pi_p, with a shortest word realizing it.

    BFS from the empty prefix (the identity).  peel_lift_monoid asserts this
    monoid has order 8; the identity is present because the empty prefix is a
    legal split point.
    """

    identity: tuple[int, ...] = tuple(STATES)
    group: dict[tuple[int, ...], Vector] = {identity: ()}
    frontier: list[tuple[int, ...]] = [identity]
    while frontier:
        current = frontier.pop()
        word = group[current]
        for symbol in ALPHABET:
            following = tuple(QUEUE_INPUT_ACTIONS[symbol][state] for state in current)
            if following not in group:
                group[following] = word + (symbol,)
                frontier.append(following)
    return group


def subset_classification() -> None:
    """Which subsets of entering states already decide injectivity, and why.

    Only the pair (1, 2) is tight: diff(1, 2) = {0, 1}, while diff(0, 1) and
    diff(0, 2) are all of STATES.  So a subset S fails exactly when some
    realizable prefix map carries S into the agreement set {2, 3}, and the
    colliding words are that prefix followed by 1 versus by 2.
    """

    group = prefix_group()
    print(f"    realizable prefix maps: {len(group)} (the D8 image, identity included)")
    agreement = tuple(state for state in STATES if state not in diff_set(1, 2))
    sufficient: list[tuple[int, ...]] = []
    failing: list[tuple[tuple[int, ...], Vector, Vector]] = []
    for size in range(1, len(STATES) + 1):
        for subset in combinations(STATES, size):
            escape = next(
                (
                    word
                    for image, word in group.items()
                    if all(image[state] in agreement for state in subset)
                ),
                None,
            )
            if escape is None:
                sufficient.append(subset)
                continue
            left, right = escape + (1,), escape + (2,)
            assert tuple(full_trace(q, left) for q in subset) == tuple(
                full_trace(q, right) for q in subset
            ), subset
            assert sig_A(left) != sig_A(right)
            failing.append((subset, left, right))
    minimal = [
        subset
        for subset in sufficient
        if not any(set(other) < set(subset) for other in sufficient)
    ]
    print(f"    sufficient entering-state sets: {len(sufficient)}; minimal: {minimal}")
    for subset, left, right in failing:
        print(f"    insufficient {subset}: {left} vs {right} collide on it")


def adversarial_witnesses() -> None:
    """Deterministic hard pairs far past the exhaustive horizon L=18."""

    hard_prefixes = [(), (0,), (1,), (2,), (0, 1, 2), (2, 1, 0)]
    for length in (19, 50, 200, 2000):
        for prefix in hard_prefixes:
            if len(prefix) >= length:
                continue
            filler = tuple((0, 1, 2)[i % 3] for i in range(length - len(prefix) - 1))
            for first, second in combinations(ALPHABET, 2):
                # The pair (1, 2) is the tight case: diff_set(1, 2) = {0, 1}.
                left = prefix + (first,) + filler
                right = prefix + (second,) + filler
                check_witness(left, right)
                # And the same difference pushed to the final position, where no
                # suffix can re-separate the traces.
                check_witness(filler + prefix + (first,), filler + prefix + (second,))
        print(f"    L={length:5d}  constructive witness verified for every hard pair")


def main() -> None:
    print("Finite facts:")
    lemma_1_permutations()
    lemma_2_separation()
    print("\nExhaustive corollary check (full alphabet, legality unused):")
    exhaustive_full_alphabet(8)
    print("\nWhich entering states the proof actually needs:")
    subset_classification()
    print("\nConstructive witness past the exhaustive horizon:")
    adversarial_witnesses()
    print("\nsig_A is injective on same-length words over {0,1,2}, for every length.")


if __name__ == "__main__":
    main()

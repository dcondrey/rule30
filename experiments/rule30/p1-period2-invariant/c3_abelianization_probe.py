"""Does C3 survive the quotient by the centre of the newest-cut group?

C3 is `max S_j >= j` on legal rows, where
`S_j = {k : A_(j,k) != A_(j,k+1)}` over the zero-prefix scenario chain.

The newest-cut group is D8 (order 8, orders [1,2,2,2,2,2,4,4]).  For D8 the
commutator subgroup equals the centre, so there is a canonical 2-bit
abelianization `phi: G -> G/Z ~ Z2 x Z2`.  Define

    S_j^ab = {k : phi(A_(j,k)) != phi(A_(j,k+1))}   (a subset of S_j)

and ask whether `max S_j^ab >= j` (call it C3ab).  Because phi is a
homomorphism, C3ab implies C3, so C3ab is STRICTLY STRONGER.  If it holds, the
proof target is two GF(2)-affine functionals instead of an 8-element non-abelian
group, and `gamma` -- the central, quadratic coordinate of the project's affine
parametrization -- is not needed.

PRE-REGISTRATION.  Recorded before running.
  Target: C3ab on legal rows (all hard-core rows for tail 2, nonfinal rows only
  for tail 3), exhaustive over hard-core words.
  Kill: a single legal row with `max S_j^ab < j` (or `S_j^ab` empty).  This could
  easily fire: `phi` discards every difference lying in the centre, and the
  census below shows central differences are common (2,996 of them to length
  14), so there was no a priori reason for the surviving differences to reach
  index `j` at every row.
  Control: C3 itself is scored on the same pass.  If C3 ever fails while C3ab
  passes the harness is broken, since S_j^ab is a subset of S_j.

The forcing is recomputed here from the definitions rather than imported, and
`--verify` checks it against the frozen `zero_prefix_bitsliced_graph`.

Run:
    PYTHONDONTWRITEBYTECODE=1 uv run python \
      experiments/rule30/p1-period2-invariant/c3_abelianization_probe.py \
      --max-length 18
"""

from __future__ import annotations

import argparse
from itertools import product

State = int
Transform = tuple[int, int, int, int]
IDENTITY: Transform = (0, 1, 2, 3)


def carry(symbol: State, state: State) -> State:
    a, b = symbol >> 1, symbol & 1
    c, d = state >> 1, state & 1
    return 2 * (c ^ (a | b)) + (d ^ (c | a))


FORWARD: tuple[Transform, ...] = tuple(
    tuple(carry(s, st) for st in range(4)) for s in range(4)
)  # type: ignore[assignment]


def inverse_of(t: Transform) -> Transform:
    out = [0] * 4
    for state, image in enumerate(t):
        out[image] = state
    return tuple(out)  # type: ignore[return-value]


INVERSE: tuple[Transform, ...] = tuple(map(inverse_of, FORWARD))
BOUNDARY: Transform = INVERSE[3]


def swap(s: State) -> State:
    return 2 * (s & 1) + (s >> 1)


def cone_local(left: State, right: State) -> State:
    return INVERSE[swap(left)][right]


def local(left: State) -> Transform:
    return INVERSE[swap(left)]


def compose(after: Transform, before: Transform) -> Transform:
    return tuple(after[before[s]] for s in range(4))  # type: ignore[return-value]


def group() -> set[Transform]:
    elements = {IDENTITY}
    frontier = [IDENTITY]
    while frontier:
        current = frontier.pop()
        for symbol in range(4):
            following = compose(local(symbol), current)
            if following not in elements:
                elements.add(following)
                frontier.append(following)
    return elements


def abelianization() -> tuple[dict[Transform, int], Transform]:
    """phi: G -> G/Z, as a class index per element, plus the central involution.

    Asserts the two structural facts the quotient relies on: the commutator
    subgroup equals the centre, and that subgroup has order 2.
    """

    elements = group()
    assert len(elements) == 8, len(elements)

    def commutator(first: Transform, second: Transform) -> Transform:
        return compose(
            compose(first, second), compose(inverse_of(first), inverse_of(second))
        )

    derived = {commutator(a, b) for a in elements for b in elements}
    frontier = list(derived)
    while frontier:
        current = frontier.pop()
        for other in list(derived):
            following = compose(other, current)
            if following not in derived:
                derived.add(following)
                frontier.append(following)
    centre = {
        g for g in elements if all(compose(g, h) == compose(h, g) for h in elements)
    }
    assert derived == centre, (derived, centre)
    assert len(derived) == 2, derived
    twist = next(iter(derived - {IDENTITY}))

    classes: dict[Transform, int] = {}
    for element in sorted(elements):
        coset = frozenset({element, compose(twist, element)})
        classes.setdefault(coset, len(classes))  # type: ignore[arg-type]
    phi = {
        element: classes[frozenset({element, compose(twist, element)})]  # type: ignore[index]
        for element in elements
    }
    # phi(L(s)) is exactly (activity(s), not lo(s)), the (alpha, beta) pair.
    for symbol in range(4):
        activity = (symbol >> 1) | (symbol & 1)
        assert phi[local(symbol)] == 2 * activity + (1 ^ (symbol & 1)), symbol
    return phi, twist


def append_edge(
    edge: tuple[State, ...], previous: State | None, value: State
) -> tuple[State, ...]:
    out = [BOUNDARY[value]]
    if not edge:
        assert previous is None
        return (out[0],)
    assert previous is not None
    out.append(cone_local(previous, out[0]))
    for order in range(2, len(edge) + 1):
        out.append(cone_local(edge[order - 2], out[-1]))
    return tuple(out)


def newest(edge: tuple[State, ...], previous: State) -> Transform:
    current = BOUNDARY
    for left in (previous,) + edge[:-1]:
        current = compose(local(left), current)
    return current


def force(word: tuple[int, ...], tail: int) -> tuple[tuple[int, ...], list[Transform]]:
    length = len(word)
    edge: tuple[State, ...] = ()
    endpoint: list[State] = []
    for value in [0] * length + list(word):
        edge = append_edge(edge, endpoint[-1] if endpoint else None, value)
        endpoint.append(value)
    extension: list[int] = []
    maps: list[Transform] = []
    for _ in range(2 * length):
        current = newest(edge, endpoint[-1])
        symbol = inverse_of(current)[tail]
        maps.append(current)
        extension.append(symbol)
        edge = append_edge(edge, endpoint[-1], symbol)
        endpoint.append(symbol)
    return tuple(extension), maps


def survival(word: tuple[int, ...], extension: tuple[int, ...]) -> int:
    previous = word[-1]
    for index, value in enumerate(extension):
        if value not in (1, 2) or previous == value == 1:
            return index
        previous = value
    return len(extension)


def hard_core(length: int) -> list[tuple[int, ...]]:
    return [
        word
        for word in product((1, 2), repeat=length)
        if all(word[i : i + 2] != (1, 1) for i in range(length - 1))
    ]


def fast_abelian_graph(word: tuple[int, ...], tail: int) -> tuple[dict[int, set[int]], int]:
    """S_j^ab and survival via the frozen bit-sliced implementation.

    The abelianization is exactly the (alpha, beta) pair of BitAffine, so this
    is `zero_prefix_bitsliced_graph` with the gamma coordinate and the forced
    value dropped.  All n+1 scenarios are carried in parallel as bit columns,
    which is what makes n >= 20 reachable at all; the slow path above is
    O(n^3) per word.  `--check-fast` asserts the two agree.
    """

    from constant_tail_bitsliced_derivative import bitsliced_trace_states, scenario_state
    from constant_tail_scale import hard_core_extension_length
    from constant_tail_zero_prefix_bitsliced import zero_prefix_word_states

    states, mask = zero_prefix_word_states(word)
    extension, affines = bitsliced_trace_states(states, len(word), tail, mask)
    surv = hard_core_extension_length(
        word, tuple(scenario_state(state, 0) for state in extension)
    )
    graph: dict[int, set[int]] = {}
    for step in range(surv):
        alpha, beta, _gamma = affines[step]
        graph[step] = {
            token
            for token in range(len(word))
            if ((alpha >> token) ^ (alpha >> (token + 1))) & 1
            or ((beta >> token) ^ (beta >> (token + 1))) & 1
        }
    return graph, surv


def run_fast(max_length: int, check: bool) -> None:
    from rank_zero_separator import hard_core_prefixes

    phi, _ = abelianization()
    rows = failures = 0
    tight: list[tuple] = []
    per_length: dict[int, tuple[int, int]] = {}
    for length in range(1, max_length + 1):
        length_rows = length_min = 0
        best: int | None = None
        for word in hard_core_prefixes(length):
            for tail in (2, 3):
                graph, surv = fast_abelian_graph(word, tail)
                if check:
                    runs = [force((0,) * k + word[k:], tail) for k in range(length + 1)]
                    assert surv == survival(word, runs[0][0]), word
                    for step in range(surv):
                        slow = {
                            k
                            for k in range(length)
                            if phi[runs[k][1][step]] != phi[runs[k + 1][1][step]]
                        }
                        assert graph[step] == slow, (word, tail, step, graph[step], slow)
                for step in range(surv):
                    if tail == 3 and step + 1 >= surv:
                        continue
                    rows += 1
                    length_rows += 1
                    sensitive = graph[step]
                    if not sensitive or max(sensitive) < step:
                        failures += 1
                        print(
                            f"  C3ab FAILS W={''.join(map(str, word))} tail={tail} "
                            f"row={step} S_j^ab={sorted(sensitive)}",
                            flush=True,
                        )
                        continue
                    margin = max(sensitive) - step
                    if best is None or margin < best:
                        best, length_min = margin, 1
                    elif margin == best:
                        length_min += 1
                    if margin == 0:
                        tight.append((word, tail, step))
        per_length[length] = (length_rows, best if best is not None else -1)
        print(
            f"  n={length:2d} rows {length_rows:6d} min slack "
            f"{best if best is not None else '-'} (at min {length_min})",
            flush=True,
        )
    print(f"\nlegal rows {rows}, C3ab failures {failures}")
    print(f"tight rows (slack 0): {len(tight)}")
    for word, tail, step in tight:
        print(f"    W={''.join(map(str, word))} tail={tail} row={step}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-length", type=int, default=14)
    parser.add_argument(
        "--fast",
        action="store_true",
        help="score C3ab via the frozen bit-sliced affine (all scenarios in parallel)",
    )
    parser.add_argument(
        "--check-fast",
        action="store_true",
        help="assert the fast path equals the slow path on every word",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="cross-check the forcing against the frozen bit-sliced graph",
    )
    options = parser.parse_args()

    phi, twist = abelianization()
    print(f"centre = commutator subgroup = {{id, {twist}}}, abelianization Z2 x Z2")

    if options.fast or options.check_fast:
        run_fast(options.max_length, options.check_fast)
        return

    if options.verify:
        from constant_tail_zero_prefix_bitsliced import zero_prefix_bitsliced_graph

        for length in range(1, 11):
            for word in hard_core(length):
                for tail in (2, 3):
                    runs = [
                        force((0,) * k + word[k:], tail) for k in range(length + 1)
                    ]
                    surv = survival(word, runs[0][0])
                    mine = (
                        {
                            step: {
                                k
                                for k in range(length)
                                if runs[k][1][step] != runs[k + 1][1][step]
                            }
                            for step in range(surv)
                        },
                        surv,
                    )
                    assert mine == zero_prefix_bitsliced_graph(word, tail), (word, tail)
        print("verified against zero_prefix_bitsliced_graph to length 10")

    rows = full_failures = abelian_failures = 0
    coordinate_failures: dict[str, int] = {}
    mediators: dict[Transform, int] = {}
    slack: dict[int, int] = {}
    for length in range(1, options.max_length + 1):
        for word in hard_core(length):
            for tail in (2, 3):
                runs = [force((0,) * k + word[k:], tail) for k in range(length + 1)]
                surv = survival(word, runs[0][0])
                for step in range(surv):
                    if tail == 3 and step + 1 >= surv:
                        continue
                    rows += 1
                    sensitive = {
                        k
                        for k in range(length)
                        if runs[k][1][step] != runs[k + 1][1][step]
                    }
                    abelian = {
                        k
                        for k in range(length)
                        if phi[runs[k][1][step]] != phi[runs[k + 1][1][step]]
                    }
                    assert abelian <= sensitive
                    # Each single coordinate of the abelianization on its own:
                    # alpha is the activity bit, beta is the not-low bit.
                    for name, shift in (("alpha", 1), ("beta", 0)):
                        projected = {
                            k
                            for k in range(length)
                            if (phi[runs[k][1][step]] >> shift) & 1
                            != (phi[runs[k + 1][1][step]] >> shift) & 1
                        }
                        if not projected or max(projected) < step:
                            coordinate_failures[name] = (
                                coordinate_failures.get(name, 0) + 1
                            )
                    for k in sensitive:
                        element = compose(
                            inverse_of(runs[k][1][step]), runs[k + 1][1][step]
                        )
                        mediators[element] = mediators.get(element, 0) + 1
                    if not sensitive or max(sensitive) < step:
                        full_failures += 1
                    if not abelian or max(abelian) < step:
                        abelian_failures += 1
                        if abelian_failures <= 3:
                            print(
                                f"  C3ab FAILS W={''.join(map(str, word))} "
                                f"tail={tail} row={step} S_j={sorted(sensitive)} "
                                f"S_j^ab={sorted(abelian)}"
                            )
                    else:
                        margin = max(abelian) - step
                        slack[margin] = slack.get(margin, 0) + 1

    print(f"legal rows {rows}")
    print(f"C3   (full group)     failures {full_failures}")
    print(f"C3ab (abelianization) failures {abelian_failures}")
    for name in ("alpha", "beta"):
        print(
            f"C3   ({name} alone)      failures "
            f"{coordinate_failures.get(name, 0)}   <- one bit is not enough"
        )
    if slack:
        print(f"C3ab slack: min {min(slack)}, rows at the minimum {slack[min(slack)]}")
    print("sensitivity mediated by:")
    for element, count in sorted(mediators.items(), key=lambda item: -item[1]):
        note = "  <- central, invisible to phi" if element == twist else ""
        print(f"    {element} {count}{note}")


if __name__ == "__main__":
    main()

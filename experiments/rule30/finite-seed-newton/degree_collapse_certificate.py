"""User-proposed toy ANF computation; no debt word or extinction is imposed.

The original four-step computation and degree assertion are retained.
A passing assertion is not a certificate of (219), (60), or Rule 30
nonperiodicity. Four microsteps are not four relay-debt transitions.
"""

from __future__ import annotations


def anf_add(p1: set[int], p2: set[int]) -> set[int]:
    return p1 ^ p2


def anf_mul(p1: set[int], p2: set[int]) -> set[int]:
    res = set()
    for m1 in p1:
        for m2 in p2:
            res ^= {m1 | m2}
    return res


def anf_rule30(left: set[int], center: set[int], right: set[int]) -> set[int]:
    return anf_add(anf_add(anf_add(left, center), right), anf_mul(center, right))


def certify_degree_collapse(a: int = 5) -> str:
    """Run the supplied toy calculation; its name asserts no theorem."""
    state = [set() for _ in range(10)]
    for i in range(a):
        state[i + 3] = {1 << i}

    def step_state(current_state: list[set[int]]) -> list[set[int]]:
        next_state = [set() for _ in range(len(current_state))]
        for i in range(1, len(current_state) - 1):
            next_state[i] = anf_rule30(current_state[i - 1], current_state[i],
                                      current_state[i + 1])
        return next_state

    def max_degree(poly: set[int]) -> int:
        return max((bin(m).count("1") for m in poly), default=0)

    history_degrees = []
    for _ in range(4):
        state = step_state(state)
        history_degrees.append(max_degree(state[1]))

    achieved_max_degree = max(history_degrees)
    assert achieved_max_degree < a, (
        f"Sequence sustained full degree {a}. The algebraic reduction failed."
    )
    return (
        f"Toy ANF degrees: {history_degrees}; maximum {achieved_max_degree} < {a}. "
        "No debt sequence, proper-control extinction, degree collapse from a "
        "post-extinction state, or surviving proper submask was certified."
    )


if __name__ == "__main__":
    print(certify_degree_collapse(a=5))

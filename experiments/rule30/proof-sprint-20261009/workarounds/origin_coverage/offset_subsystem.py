from __future__ import annotations

from collections import Counter

from verify_left_rank import INV, PREFIXES, dual, rank
from verify_second_origin_image import member


def word_geometry(word, front, origin):
    word = tuple(word)
    if word[:4] not in PREFIXES or not word[-1] or rank(word)[0]:
        return None
    state = front["initial"]
    for a in word:
        state = front["edges"][state][a]
    if not front["accepting"][state] or not member(origin, word[::-1]):
        return None
    branches, current = [], word
    for _ in range(3):
        following = dual(current)
        if following is None:
            return None
        branch, current = following
        branches.append(branch)
    return (PREFIXES.index(word[:4]), *branches)


def feature_difference(word, s, p, support):
    answer = dual(tuple(word))
    if answer is None or answer[0] != s & 1:
        raise ValueError("input does not admit the specified branch")
    vector = Counter()
    for control, letters, sign in ((s, word, -1), (p, answer[1], 1)):
        q = 15 * (control & 1)
        for a in letters:
            key = ("weight", control, q, a)
            if key in support:
                vector[key] += sign
            q, _ = INV[a, q]
        if q:
            raise ValueError("feature scan has nonzero final carry")
    return {key: coefficient for key, coefficient in vector.items() if coefficient}


def negative_cycle(pairs):
    vertices = sorted({s for s, p, bound in pairs} | {p for s, p, bound in pairs})
    distance, predecessor = dict.fromkeys(vertices, 0), {}
    changed = None
    for _ in vertices:
        changed = None
        for s, p, bound in pairs:
            if distance[p] > distance[s] + bound:
                distance[p] = distance[s] + bound
                predecessor[p] = s, bound
                changed = p
        if changed is None:
            return {"negative_cycle": None, "offsets": distance}
    node = changed
    for _ in vertices:
        node = predecessor[node][0]
    start, backwards = node, []
    while True:
        previous, bound = predecessor[node]
        backwards.append((previous, node, bound))
        node = previous
        if node == start:
            break
    cycle = list(reversed(backwards))
    if sum(bound for s, p, bound in cycle) >= 0:
        raise AssertionError("extracted difference-constraint circuit is not negative")
    return {"negative_cycle": cycle, "total_bound": sum(bound for s, p, bound in cycle)}



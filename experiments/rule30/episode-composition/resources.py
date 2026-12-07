"""Exact inverse counts for the transported suffix; no monotonicity assumed."""


def inverse_count(output, scalar, memory=None, legal_origin=False):
    """Count suffix inputs, optionally with a fixed entering scan memory.

    With memory=0 and legal_origin=True this counts all legal Z predecessors
    of the full output word. Otherwise it counts R_s predecessors, with the
    prefix compatibility guard imposed exactly when memory is supplied.
    """
    if scalar not in (0, 1):
        raise ValueError("The scalar must be a bit")
    if legal_origin and memory != 0:
        raise ValueError("A legal whole-word predecessor starts at memory zero")
    if not output or output[-1] != 3 - scalar:
        return 0
    n = len(output) - 1
    if n == 0:
        return int(not legal_origin and (memory is None or memory >> 1 == 3 * scalar))
    if output[-2] != 3 * scalar:
        return 0
    pairs = [(x >> 1, x & 1) for x in output[:-1]]
    if memory is None:
        allowed = [(0, 1)]
        first_low_choices = 2
    else:
        u, v, alpha = memory >> 2, (memory >> 1) & 1, memory & 1
        first_u, first_v = pairs[0]
        allowed = [tuple(a for a in (0, 1) if first_v | a == u ^ first_u)]
        first_low_choices = sum(alpha | b == v ^ first_v for b in (0, 1))
    if legal_origin:
        allowed[0] = tuple(a for a in allowed[0] if a == 1)
    for i in range(1, n):
        u, v = pairs[i]
        old_u = pairs[i - 1][0]
        allowed.append(tuple(a for a in (0, 1) if v | a == u ^ old_u))
    count = first_low_choices * len(allowed[-1])
    for i in range(n - 1):
        difference = pairs[i + 1][1] ^ pairs[i][1]
        count *= sum(a | b == difference for a in allowed[i] for b in (0, 1))
    return count


def has_birth_pattern(word):
    """The final two cells produced by a successful update, either scalar."""
    return len(word) >= 2 and word[-1] in (2, 3) and word[-2] == 3 * (3 - word[-1])

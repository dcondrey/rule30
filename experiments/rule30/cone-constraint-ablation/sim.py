"""Plain-list simulator of the right driven half-line, independent of enum_width.c (used for cross-checks and
witness replay).  x_1 trace of a right seed given as a list of cells 1..W, drive word from phase `phase`."""


def rule_fn(rule):
    return lambda l, c, r: (rule >> (4 * l + 2 * c + r)) & 1


def x1_trace(word, cells, H, rule=30, phase=0):
    f = rule_fn(rule)
    p = len(word)
    row = [0] + list(cells) + [0] * (H + 2)
    out = []
    for t in range(H + 1):
        row[0] = int(word[(t + phase) % p])
        out.append(row[1])
        n = len(row)
        row = [0] + [f(row[i - 1], row[i], row[i + 1] if i + 1 < n else 0) for i in range(1, n - 1)] + [0]
    return out


def seed_cells(s, w=None):
    w = w if w is not None else s.bit_length()
    return [(s >> j) & 1 for j in range(w)]


def last_diff(word, res, cells, H, rule=30, phase=0):
    a = x1_trace(word, cells, H, rule, phase)
    e = x1_trace(word, [], H, rule, phase)
    ts = [t for t in range(res, H + 1, len(word)) if a[t] != e[t]]
    return ts[-1] if ts else -1

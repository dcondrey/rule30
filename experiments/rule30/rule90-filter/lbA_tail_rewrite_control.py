"""Control replay of the two tail rewrites of RESULTS-TRACE-LEFT-EDGE.md section 2
(E: u01 -> u011, O: u11 -> u101, all changed positions strictly positive), which
are claimed to preserve the full centre trace. For each of the four rules of the
control family the pair of rows is iterated T steps and the number of (u, kind)
pairs whose centre traces diverge is counted. Rule 30 must give 0."""
import random

G = {30: lambda q, r: q | r, 210: lambda q, r: (1 - q) & r, 90: lambda q, r: r, 150: lambda q, r: q ^ r}


def step(row, g):
    lo, hi = min(row), max(row)
    return {i for i in range(lo - 1, hi + 2) if row.get(i - 1, 0) ^ g(row.get(i, 0), row.get(i + 1, 0))}


def diverging(rule, T=120, trials=300, seed=0):
    random.seed(seed)
    g, bad, total = G[rule], 0, 0
    for _ in range(trials):
        u = [random.randint(0, 1) for _ in range(random.randint(0, 8))]
        for kind in ('E', 'O'):
            a = u + ([0, 1] if kind == 'E' else [1, 1])
            b = u + ([0, 1, 1] if kind == 'E' else [1, 0, 1])
            ra = {i + 1 for i, v in enumerate(a) if v}
            rb = {i + 1 for i, v in enumerate(b) if v}
            total += 1
            for _t in range(T):
                if (0 in ra) != (0 in rb):
                    bad += 1
                    break
                ra = {i: 1 for i in step({i: 1 for i in ra}, g)}
                rb = {i: 1 for i in step({i: 1 for i in rb}, g)}
                ra, rb = set(ra), set(rb)
    return bad, total


if __name__ == '__main__':
    for rule in (30, 210, 90, 150):
        bad, total = diverging(rule)
        print(f'rule {rule}: {bad} of {total} rewrite pairs diverge in the centre trace within 120 steps')

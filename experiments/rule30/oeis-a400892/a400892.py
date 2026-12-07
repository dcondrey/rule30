"""A400892: number of distinct words x(0,1), x(2,1), ..., x(2n-2,1) of Rule 30 on the right half-line
with the cell x(t,0) = t mod 2 and cells x(0,i), i >= 1, arbitrary.

Method.  The word depends only on the triangle of cells x(t,i), 0 <= t <= 2n-2, 1 <= i <= 2n-1-t, because
x(t+1,i) reads x(t,i-1), x(t,i), x(t,i+1).  The set L_n of words is prefix-closed (a row realizing a word of
length n+1 realizes its prefix, and a row realizing a word of length n extends by arbitrary cells to one of
length n+1).  So L_n is obtained from L_(n-1) by testing the 2|L_(n-1)| one-letter extensions, each with one
SAT query on the triangle for nmax, the first n sample cells x(0,1), ..., x(2n-2,1) being assumed.

    uv run --with python-sat python a400892.py NMAX
"""
import sys
from pysat.solvers import Cadical153


def a400892_list(nmax):
    width = 2 * nmax - 1
    var = {}
    for t in range(2 * nmax - 1):
        for i in range(1, width - t + 1):
            var[t, i] = len(var) + 1
    solver = Cadical153()
    for t in range(2 * nmax - 2):
        for i in range(1, width - t):  # cells x(t+1, i)
            for left in (0, 1):
                if i == 1 and left != t % 2:
                    continue  # the left neighbour of cell 1 is the boundary cell x(t,0) = t mod 2
                for centre in (0, 1):
                    for right in (0, 1):
                        out = left ^ (centre | right)
                        clause = [(-1 if centre else 1) * var[t, i], (-1 if right else 1) * var[t, i + 1]]
                        if i > 1:
                            clause.append((-1 if left else 1) * var[t, i - 1])
                        clause.append((1 if out else -1) * var[t + 1, i])
                        solver.add_clause(clause)
    words, counts = [""], []
    for n in range(1, nmax + 1):
        words = [u + c for u in words for c in "01"
                 if solver.solve(assumptions=[(1 if d == "1" else -1) * var[2 * k, 1] for k, d in enumerate(u + c)])]
        counts.append(len(words))
    return counts


if __name__ == "__main__":
    print(a400892_list(int(sys.argv[1])))

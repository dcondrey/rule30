"""Cheap test of the Mersenne-index lead from arXiv:2604.00165.

The paper's epsilon(m) compares full-row support counts for Rules 30 and 22;
it is not a centre-column statistic.  This script reproduces the comparison
at Mersenne m and nearby values using exact finite rows.
"""
from center_column import center_column


def support(rule, m):
    row = 1 << (m + 2)
    mask = (1 << (2*m + 7)) - 1
    for _ in range(m):
        a, b, c = row << 1, row, row >> 1
        if rule == 30:
            row = (a ^ (b | c)) & mask
        elif rule == 22:
            row = (a ^ b ^ c ^ (a & b & c)) & mask
        else:
            raise ValueError(rule)
    return row.bit_count()


def main():
    rows = []
    for m in range(1, 1024):
        e = support(30, m) - support(22, m)
        if m <= 20 or (m & (m + 1)) == 0:
            rows.append(dict(m=m, epsilon=e, mersenne=((m & (m + 1)) == 0),
                             support30=support(30, m), support22=support(22, m)))
    import json
    out = dict(evidence='M', statistic='full-row support difference epsilon(m)',
               rows=rows, centre_column_not_used=True,
               interpretation='Mersenne sign pattern is a diagnostic coincidence candidate; no P2 implication.')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()

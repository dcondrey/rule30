"""Rule 46 has the Rule 30 pin pattern (f(000)=0; at c=1 the next centre is a
function of low(x) alone; at c=0 it depends on r) yet the empty row is immortal
under the 011 schedule: M(a_K) = a_{K+1} with a_K = 3(8^K - 1)/7.
Checks the base cases K = 0..4 used by the written induction in RESULTS.txt and,
as a redundant check, K <= 300; also lists the four rules in the pin class.
"""
from ablate_py import f3, macro


def pin_class():
    out = []
    for rule in range(256):
        if f3(rule, 0, 0, 0):
            continue
        ok = True
        for l in (0, 1):
            if f3(rule, l, 1, 0) != f3(rule, l, 1, 1):  # c=1: r irrelevant
                ok = False
            if f3(rule, l, 0, 0) == f3(rule, l, 0, 1):  # c=0: r decides
                ok = False
        if f3(rule, 0, 1, 0) == f3(rule, 1, 1, 0):      # c=1: low(x) decides
            ok = False
        if ok:
            out.append(rule)
    return out


def main():
    cls = pin_class()
    perm = [r for r in cls if all(f3(r, 0, c, q) != f3(r, 1, c, q) for c in (0, 1) for q in (0, 1))]
    print('rules with f(000)=0 and the Rule 30 pin pattern:', cls, '; left-permutive among them:', perm)
    a = [3 * (8 ** k - 1) // 7 for k in range(302)]
    for k in range(301):
        y = macro(46, (0, 1, 1), None, a[k])
        assert y == a[k + 1], k
    print('Rule 46, schedule 011: M(a_K) = a_(K+1) for K = 0..300 (base cases K <= 4 included)')


if __name__ == '__main__':
    main()

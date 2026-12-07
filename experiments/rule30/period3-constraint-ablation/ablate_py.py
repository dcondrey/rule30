"""Independent Python implementation of the ablatable pinned wall map, plus
the finiteness (C1) relaxations.

  uv run python ablate_py.py crosscheck NBITS     per-x lifetimes vs the
      imported period3-lifetime-bound/verify_integer.py (Rule 30, 011), and
      scan aggregates in the format of ablate.c for every configuration listed
      in CONFIGS (compare with ablate-scan12.log).
  uv run python ablate_py.py coding KMAX          r(v) for v = 0^K, 1^K,
      (01)^K, (10)^K: the immortal 2-adic rows of section 2(d) of
      period3-lifetime-bound/RESULTS.txt, with a test of eventual periodicity
      of their bits.
  uv run python ablate_py.py tails HEADBITS CAP   rows that are finite
      perturbations of a spatially periodic tail that the map leaves exactly
      invariant away from the wall; exact (z, phase) repeats prove immortality.
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    'vi', HERE.parent / 'period3-lifetime-bound' / 'verify_integer.py')
vi = importlib.util.module_from_spec(spec)
sys.argv, _argv = sys.argv[:1], sys.argv
spec.loader.exec_module(vi)
sys.argv = _argv


def F(rule, x, c, width=None):
    """One step on a finite row (or a window of `width` bits)."""
    n = (x.bit_length() + 2) if width is None else width
    mask = (1 << n) - 1
    L, C, R = x >> 1, x, ((x << 1) | c)
    out = 0
    for m in range(8):
        if (rule >> m) & 1:
            t = (L if m & 4 else ~L) & (C if m & 2 else ~C) & (R if m & 1 else ~R)
            out |= t
    return out & mask


def f3(rule, l, c, r):
    return (rule >> (4 * l + 2 * c + r)) & 1


def enforced(pins, d, p):
    """pins: set of (branch, phase) pairs, or None for all."""
    return pins is None or (d, p) in pins


def macro(rule, sched, pins, x):
    d = x & 1
    P = len(sched)
    for p in range(P):
        c, cn = sched[p], sched[(p + 1) % P]
        if enforced(pins, d, p):
            x0 = x & 1
            if f3(rule, x0, c, 0) != cn and f3(rule, x0, c, 1) != cn:
                return None
        x = F(rule, x, c)
    return x


def tau(rule, sched, pins, x, cap=200):
    seen = {x: 0}
    for t in range(cap):
        y = macro(rule, sched, pins, x)
        if y is None:
            return t
        x = y
        if x in seen:
            return -1
        seen[x] = t + 1
    return -2


def pinset(mask):
    """mask bits as in ablate.c with BRMASK = 4 (bit d*3 + p)."""
    return {(d, p) for d in (0, 1) for p in range(3) if (mask >> (3 * d + p)) & 1}


CONFIGS = [  # (label, rule, sched, pins)
    ('full', 30, '011', None),
    ('rule210', 210, '011', None),
    ('rule46', 46, '011', None),
    ('rule226', 226, '011', None),
    ('001', 30, '001', None),
    ('010', 30, '010', None),
] + [(f'pins{m}', 30, '011', pinset(m)) for m in (2, 4, 16, 32, 6, 48, 18, 36, 20, 34)]


def crosscheck(nbits):
    for x in range(1 << nbits):
        h = vi.run(x)
        t = tau(30, (0, 1, 1), None, x)
        assert t == len(h), (x, t, len(h))
    print(f'verify_integer.run == ablate_py.tau for Rule 30 011 on all x < 2^{nbits}')
    for label, rule, s, pins in CONFIGS:
        sched = tuple(int(ch) for ch in s)
        mx, arg, nim, ncap = -1, 0, 0, 0
        for x in range(1 << nbits):
            t = tau(rule, sched, pins, x)
            if t == -1:
                nim += 1
            elif t == -2:
                ncap += 1
            elif t > mx:
                mx, arg = t, x
        print(f'{label} rule={rule} sched={s} immortal={nim} cap_hits={ncap} '
              f'max_finite_tau={mx} argmax={arg}')


def history(x, k):
    h = []
    for _ in range(k):
        m = vi.macro(x)
        if m is None:
            return None
        h.append(m[0])
        x = m[1]
    return h


def residues(v):
    """Unique r < 8^K accepting K phase-0 macros of the full Rule 30 011 map with
    branch history v (period3-lifetime-bound RESULTS 2(b))."""
    r = 0
    for K in range(len(v)):
        cands = [r + q * 8 ** K for q in range(8) if history(r + q * 8 ** K, K + 1) == list(v[:K + 1])]
        assert len(cands) == 1, (K, cands)
        r = cands[0]
    return r


def coding(kmax):
    for name, unit in (('0^K', (0,)), ('1^K', (1,)), ('(01)^K', (0, 1)), ('(10)^K', (1, 0))):
        v = (unit * kmax)[:kmax]
        r = residues(v)
        bits = [(r >> j) & 1 for j in range(3 * kmax)]
        per = next((q for q in range(1, len(bits) // 3)
                    if all(bits[j] == bits[j + q] for j in range(len(bits) - q))), None)
        print(f'{name}: K={kmax} r mod 2^{3*kmax} low 96 bits (bit 0 first) '
              f'{"".join(map(str, bits[:96]))}; smallest pure period of all {len(bits)} bits: {per}')


def invariant_tails(rule, pmax):
    """Spatially periodic words T (period <= pmax, primitive) with F(T) = T away
    from the wall."""
    out = []
    for p in range(1, pmax + 1):
        for w in range(1 << p):
            word = [(w >> i) & 1 for i in range(p)]
            if any(p % q == 0 and q < p and word == (word[:q] * (p // q)) for q in range(1, p)):
                continue
            n = 6 * p + 6
            x = sum(word[j % p] << j for j in range(n))
            y = F(rule, x, 0, width=n)
            if all(((y >> j) & 1) == word[j % p] for j in range(2, n - 2)):
                out.append(word)
    return out


def tails(headbits, cap):
    rule, sched = 30, (0, 1, 1)
    inv = invariant_tails(rule, 6)
    print('invariant periodic tails (period <= 6, bit 0 first):', inv)
    for word in inv:
        if word == [0]:
            continue
        p = len(word)

        def tail(n, off=0):
            return sum(word[(j + off) % p] << j for j in range(n))

        found = None
        stats = {'dead': 0, 'immortal': 0, 'cap': 0}
        maxt = -1
        for z0 in range(1 << headbits):
            z, seen, res = z0, {}, None
            for t in range(cap):
                n = z.bit_length() + 3 * len(sched) + 2 * p + 8
                x = z ^ tail(n)
                ok = True
                for ph in range(3):
                    c, cn = sched[ph], sched[(ph + 1) % 3]
                    if ph in (1, 2) and (x & 1) != 1 - cn:
                        ok = False
                        break
                    x = F(rule, x, c, width=n)
                    n -= 1  # top bit of the window is wrong after one step
                    x &= (1 << n) - 1
                if not ok:
                    res = t
                    break
                znew = x ^ tail(n)
                assert znew.bit_length() < n - 2 * p, 'perturbation reached the window edge'
                z = znew
                if z in seen:
                    res = -1
                    break
                seen[z] = t
            else:
                res = -2
            if res == -1:
                stats['immortal'] += 1
                if found is None:
                    found = (z0, len(seen))
            elif res == -2:
                stats['cap'] += 1
            else:
                stats['dead'] += 1
                maxt = max(maxt, res)
        print(f'tail {word}: heads z < 2^{headbits}: {stats}, max finite tau {maxt}, '
              f'first immortal head z0 (row = z0 XOR tail) {found}')


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'crosscheck':
        crosscheck(int(sys.argv[2]))
    elif mode == 'coding':
        coding(int(sys.argv[2]))
    elif mode == 'tails':
        tails(int(sys.argv[2]), int(sys.argv[3]))


def ep_step(rule, head, tail, c):
    """Exact step on an eventually periodic row: bits = head then tail repeated."""
    p, n = len(tail), len(head)

    def bit(j):
        if j == -1:
            return c
        return head[j] if j < n else tail[(j - n) % p]

    new_head = [f3(rule, bit(j + 1), bit(j), bit(j - 1)) for j in range(n + 1)]
    new_tail = [f3(rule, bit(j + 1), bit(j), bit(j - 1)) for j in range(n + 1, n + 1 + p)]
    while new_head and new_head[-1] == new_tail[-1]:
        new_head.pop()
        new_tail = [new_tail[-1]] + new_tail[:-1]
    return new_head, new_tail


def rational(word, cap):
    """Run the full Rule 30 011 macro on the purely periodic row word^infinity
    (bit 0 first); exact repeat of the normalized (head, tail) proves immortality."""
    rule, sched = 30, (0, 1, 1)
    head, tail = [], list(word)
    seen = {}
    hist = []
    for t in range(cap):
        key = (tuple(head), tuple(tail))
        if key in seen:
            return f'IMMORTAL: state at macro {t} repeats macro {seen[key]}; branches {"".join(map(str, hist))}'
        seen[key] = t
        b = head[0] if head else tail[0]
        for ph in range(3):
            x0 = head[0] if head else tail[0]
            if ph in (1, 2) and x0 != 1 - sched[(ph + 1) % 3]:
                return f'dies in macro {t}; branches {"".join(map(str, hist))}'
            head, tail = ep_step(rule, head, tail, sched[ph])
        hist.append(b)
    return f'survives {cap} macros without repeat; head length {len(head)}'


if __name__ == '__main__' and sys.argv[1] == 'rational':
    print(sys.argv[2], rational([int(ch) for ch in sys.argv[2]], int(sys.argv[3])))


def ep_selftest():
    import random
    rnd = random.Random(1)
    for _ in range(300):
        x = rnd.getrandbits(rnd.randint(1, 40))
        c = rnd.randint(0, 1)
        h = [(x >> j) & 1 for j in range(x.bit_length())]
        nh, nt = ep_step(30, h, [0], c)
        y = F(30, x, c)
        assert nt == [0] and sum(b << j for j, b in enumerate(nh)) == y
    # truncations of the period-12 fixed rows: macro(x) agrees with x on low bits
    for word in ('000111110010', '111110010000'):
        W = sum(int(ch) << j for j, ch in enumerate(word))
        for m in (5, 10, 20):
            x = sum(W << (12 * i) for i in range(m))
            y = vi.macro(x)
            assert y is not None and y[0] == int(word[0])
            y = y[1]
            low = 12 * m - 6
            assert (x ^ y) & ((1 << low) - 1) == 0, (word, m)
    print('ep_step agrees with F on 300 random finite rows; integer macro of the '
          'truncated period-12 rows fixes their low 12m-6 bits (m = 5, 10, 20)')


def periodic_census(pmax, cap):
    from itertools import product
    rows = []
    for p in range(1, pmax + 1):
        for bits in product((0, 1), repeat=p):
            w = list(bits)
            if any(p % q == 0 and w == w[:q] * (p // q) for q in range(1, p)):
                continue
            r = rational(w, cap)
            if not r.startswith('dies'):
                rows.append((p, ''.join(map(str, w)), r))
    for p, w, r in rows:
        print(p, w, r)
    print(f'primitive periodic rows of period <= {pmax} not dying within {cap} macros: {len(rows)}')


if __name__ == '__main__' and sys.argv[1] == 'periodic':
    ep_selftest()
    periodic_census(int(sys.argv[2]), int(sys.argv[3]))
